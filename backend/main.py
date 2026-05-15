from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
import httpx, json, re, asyncio

from database import SessionLocal, engine
import models, schemas
from models import Base
from ai_prompts import GATE_PROMPTS

Base.metadata.create_all(bind=engine)

app = FastAPI(title="OASIS Testing API", version="10.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ── Ollama helpers ────────────────────────────────────────────────────────────

def get_ollama_model() -> str:
    try:
        resp = httpx.get("http://localhost:11434/api/tags", timeout=5)
        if resp.status_code == 200:
            models_list = resp.json().get("models", [])
            if models_list:
                return models_list[0]["name"]
    except Exception:
        pass
    return "llama3.1"


async def call_ollama(prompt: str, timeout: int = 600) -> str:
    """Call Ollama with generous timeout and one retry."""
    model = get_ollama_model()
    for attempt in range(3):
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.post(
                    "http://localhost:11434/api/generate",
                    json={"model": model, "prompt": prompt, "stream": False},
                )
                if resp.status_code == 200:
                    return resp.json().get("response", "")
        except httpx.ReadTimeout:
            if attempt < 2:
                await asyncio.sleep(3)
                continue
            raise HTTPException(504, "Ollama timed out. Try clicking Re-generate on the gate page.")
        except Exception as e:
            if attempt < 2:
                await asyncio.sleep(2)
                continue
            raise HTTPException(503, f"Ollama error: {str(e)}")
    return ""


def flatten_value(v) -> str:
    """
    Fix Issue 3: Convert any non-string value Ollama returns to a plain string.
    - arrays  → joined with comma
    - dicts   → JSON string
    - numbers → string
    - None    → empty string
    """
    if v is None:
        return ""
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        # Join list items — handles arrays Ollama returns instead of strings
        return ", ".join(str(i) if not isinstance(i, dict) else json.dumps(i) for i in v)
    if isinstance(v, dict):
        return json.dumps(v)
    return str(v)   # int, float, bool → string


def sanitize_gate_data(data: dict) -> dict:
    """
    Fix Issue 2 & 3: Ensure ALL values are strings (text inputs need strings)
    except known integer fields like *_score and total_scenarios.
    """
    INT_FIELDS = {
        "business_impact_score", "process_friction_score",
        "data_readiness_score", "governance_feasibility_score",
        "implementation_complexity_score", "total_scenarios",
    }
    result = {}
    for k, v in data.items():
        if k in INT_FIELDS:
            try:
                result[k] = int(v)
            except (TypeError, ValueError):
                result[k] = v
        else:
            result[k] = flatten_value(v)
    return result


def extract_json(text: str) -> dict:
    """Robustly extract JSON from Ollama response."""
    text = text.strip()

    # Remove markdown code fences
    text = re.sub(r'^```(?:json)?\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'\s*```\s*$', '', text, flags=re.MULTILINE)
    text = text.strip()

    # Try direct parse
    try:
        result = json.loads(text)
        if isinstance(result, dict):
            return sanitize_gate_data(result)
    except Exception:
        pass

    # Find outermost { }
    start = text.find('{')
    end   = text.rfind('}')
    if start != -1 and end != -1 and end > start:
        candidate = text[start:end+1]
        try:
            result = json.loads(candidate)
            if isinstance(result, dict):
                return sanitize_gate_data(result)
        except Exception:
            pass
        # Fix unescaped newlines inside strings
        try:
            fixed = re.sub(r'(?<!\\)\n', ' ', candidate)
            result = json.loads(fixed)
            if isinstance(result, dict):
                return sanitize_gate_data(result)
        except Exception:
            pass

    # Last resort: extract key-value pairs with regex
    pairs     = re.findall(r'"([^"]+)"\s*:\s*"([^"]*)"', text)
    int_pairs = re.findall(r'"([^"]+)"\s*:\s*(\d+)', text)
    if pairs or int_pairs:
        result = {k: v for k, v in pairs}
        result.update({k: int(v) for k, v in int_pairs})
        return sanitize_gate_data(result)

    return {}

# ── Use Case routes ───────────────────────────────────────────────────────────

@app.get("/usecases")
def get_usecases(db: Session = Depends(get_db)):
    return db.query(models.UseCase).order_by(models.UseCase.created_at.desc()).all()


@app.post("/usecases/from-text")
async def create_from_text(req: schemas.NaturalLanguageRequest, db: Session = Depends(get_db)):
    prompt = f"""Extract from this Oracle business scenario. Return ONLY a JSON object.
No explanation. No markdown. Start with {{ and end with }}.

Scenario: {req.text}

JSON:
{{"title":"short title under 8 words","description":"2 sentence summary of what the AI agent will do","business_fn":"one of: Finance, Procurement, Human Resources, Supply Chain, Sales, Operations, IT","oracle_module":"one of: Accounts Payable, Accounts Receivable, General Ledger, Purchasing, HCM, Order Management, SCM, Other"}}"""

    response = await call_ollama(prompt, timeout=120)
    data = extract_json(response)

    use_case = models.UseCase(
        title        = data.get("title", req.text[:60]),
        description  = data.get("description", req.text[:200]),
        business_fn  = data.get("business_fn", "Supply Chain"),
        oracle_module= data.get("oracle_module", "SCM"),
        raw_input    = req.text,
        status       = "active",
        current_gate = 1,
    )
    db.add(use_case)
    db.commit()
    db.refresh(use_case)
    return use_case


@app.get("/usecases/{id}")
def get_usecase(id: int, db: Session = Depends(get_db)):
    uc = db.query(models.UseCase).filter(models.UseCase.id == id).first()
    if not uc:
        raise HTTPException(404, "Not found")
    return uc


@app.put("/usecases/{id}")
def update_usecase(id: int, updates: schemas.UseCaseUpdate, db: Session = Depends(get_db)):
    uc = db.query(models.UseCase).filter(models.UseCase.id == id).first()
    if not uc:
        raise HTTPException(404, "Not found")
    for k, v in updates.model_dump(exclude_none=True).items():
        setattr(uc, k, v)
    db.commit()
    db.refresh(uc)
    return uc


@app.delete("/usecases/{id}")
def delete_usecase(id: int, db: Session = Depends(get_db)):
    uc = db.query(models.UseCase).filter(models.UseCase.id == id).first()
    if not uc:
        raise HTTPException(404, "Not found")
    db.delete(uc)
    db.commit()
    return {"ok": True}

# ── Gate routes ───────────────────────────────────────────────────────────────

@app.get("/usecases/{id}/gate/{gate_num}")
def get_gate(id: int, gate_num: int, db: Session = Depends(get_db)):
    gate = db.query(models.GateData).filter(
        models.GateData.usecase_id == id,
        models.GateData.gate_num   == gate_num,
    ).first()
    if not gate:
        return {"usecase_id": id, "gate_num": gate_num, "data": {}, "completed": False}

    raw = gate.data
    if isinstance(raw, str):
        try:    raw = json.loads(raw)
        except: raw = {}
    # Always sanitize on the way out — fix any stored [object Object] data
    raw = sanitize_gate_data(raw) if raw else {}
    return {
        "usecase_id": gate.usecase_id,
        "gate_num":   gate.gate_num,
        "data":       raw,
        "completed":  gate.completed or False,
    }


@app.post("/usecases/{id}/gate/{gate_num}")
def save_gate(id: int, gate_num: int, payload: schemas.GateDataCreate,
              db: Session = Depends(get_db)):
    gate = db.query(models.GateData).filter(
        models.GateData.usecase_id == id,
        models.GateData.gate_num   == gate_num,
    ).first()

    clean_data = sanitize_gate_data(payload.data)

    if gate:
        gate.data      = clean_data
        gate.completed = payload.completed
    else:
        gate = models.GateData(
            usecase_id = id,
            gate_num   = gate_num,
            data       = clean_data,
            completed  = payload.completed,
        )
        db.add(gate)

    uc = db.query(models.UseCase).filter(models.UseCase.id == id).first()
    if uc and payload.completed:
        uc.current_gate = min(max(uc.current_gate, gate_num + 1), 6)
        if gate_num == 6:
            uc.status = "completed"
    db.commit()
    return {"ok": True}

# ── Autofill single gate ──────────────────────────────────────────────────────

@app.post("/usecases/{id}/autofill/{gate_num}")
async def autofill_gate(id: int, gate_num: int, db: Session = Depends(get_db)):
    uc = db.query(models.UseCase).filter(models.UseCase.id == id).first()
    if not uc:
        raise HTTPException(404, "Not found")

    prompt_fn = GATE_PROMPTS.get(gate_num)
    if not prompt_fn:
        raise HTTPException(400, f"No prompt for gate {gate_num}")

    prompt = prompt_fn(
        title        = uc.title,
        description  = uc.raw_input or uc.description,
        business_fn  = uc.business_fn,
        oracle_module= uc.oracle_module,
        org_summary  = "",
    )

    response = await call_ollama(prompt, timeout=600)
    data     = extract_json(response)

    if not data:
        raise HTTPException(500, "AI returned empty data. Click Re-generate to try again.")

    gate = db.query(models.GateData).filter(
        models.GateData.usecase_id == id,
        models.GateData.gate_num   == gate_num,
    ).first()
    if gate:
        gate.data = data
    else:
        gate = models.GateData(
            usecase_id = id,
            gate_num   = gate_num,
            data       = data,
            completed  = False,
        )
        db.add(gate)
    db.commit()
    return {"ok": True, "data": data}

# ── Autofill all gates in parallel ────────────────────────────────────────────

@app.post("/usecases/{id}/autofill-all")
async def autofill_all(id: int, db: Session = Depends(get_db)):
    uc = db.query(models.UseCase).filter(models.UseCase.id == id).first()
    if not uc:
        raise HTTPException(404, "Not found")

    async def fill_one(gate_num: int):
        prompt_fn = GATE_PROMPTS.get(gate_num)
        if not prompt_fn:
            return gate_num, {}
        prompt = prompt_fn(
            title        = uc.title,
            description  = uc.raw_input or uc.description,
            business_fn  = uc.business_fn,
            oracle_module= uc.oracle_module,
            org_summary  = "",
        )
        try:
            response = await call_ollama(prompt, timeout=600)
            return gate_num, extract_json(response)
        except Exception:
            return gate_num, {}

    results = await asyncio.gather(*[fill_one(g) for g in range(1, 7)])

    for gate_num, data in results:
        if not data:
            continue
        gate = db.query(models.GateData).filter(
            models.GateData.usecase_id == id,
            models.GateData.gate_num   == gate_num,
        ).first()
        if gate:
            gate.data = data
        else:
            db.add(models.GateData(
                usecase_id = id,
                gate_num   = gate_num,
                data       = data,
                completed  = False,
            ))
    db.commit()
    return {"ok": True, "gates_filled": [g for g, d in results if d]}

# ── Score ─────────────────────────────────────────────────────────────────────

@app.get("/usecases/{id}/score")
def get_score(id: int, db: Session = Depends(get_db)):
    gate1 = db.query(models.GateData).filter(
        models.GateData.usecase_id == id,
        models.GateData.gate_num   == 1,
    ).first()

    if not gate1 or not gate1.data:
        return {"total": 0, "breakdown": {}, "recommendation": "Complete Gate 1 first"}

    d = gate1.data
    if isinstance(d, str):
        try:    d = json.loads(d)
        except: d = {}

    weights = {
        "business_impact":           0.30,
        "process_friction":          0.20,
        "data_readiness":            0.20,
        "governance_feasibility":    0.15,
        "implementation_complexity": 0.15,
    }
    scores = {}
    for k in weights:
        val = d.get(f"{k}_score", 0)
        try:    scores[k] = int(val)
        except: scores[k] = 0

    total = sum(scores[k] * weights[k] for k in weights) * 20

    if total >= 70:   rec = "✅ High Priority – Approved for OASIS Architecture Phase"
    elif total >= 50: rec = "⚠️ Medium Priority – Review & refine before proceeding"
    else:             rec = "❌ Low Priority – Not recommended at this time"

    return {"total": round(total, 1), "breakdown": scores, "weights": weights, "recommendation": rec}

# ── AI Chat ───────────────────────────────────────────────────────────────────

@app.post("/ai/suggest")
async def ai_suggest(req: schemas.AIRequest):
    try:
        response = await call_ollama(req.prompt, timeout=120)
        return {"response": response}
    except Exception as e:
        raise HTTPException(503, f"Ollama error: {str(e)}")

# ── Health ────────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "app": "OASIS Testing", "version": "10.1"}

# ── Debug endpoint ────────────────────────────────────────────────────────────

@app.get("/debug/gate/{id}/{gate_num}")
def debug_gate(id: int, gate_num: int, db: Session = Depends(get_db)):
    gate = db.query(models.GateData).filter(
        models.GateData.usecase_id == id,
        models.GateData.gate_num   == gate_num,
    ).first()
    if not gate:
        return {"exists": False, "message": "No data saved yet for this gate"}
    raw = gate.data
    return {
        "exists":    True,
        "data_type": str(type(raw).__name__),
        "data_len":  len(str(raw)),
        "completed": gate.completed,
        "data":      raw,
    }
