from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
import httpx, json, re, asyncio, time, os
from pathlib import Path

from database import SessionLocal, engine
import models, schemas
from models import Base
from ai_prompts import GATE_PROMPTS, GATE_DEFAULTS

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

# Debug logging
LOG_PATH = Path(__file__).parent / "ollama_debug.log"

def write_ollama_debug_entry(usecase_id, gate_num, attempt_label, prompt, response, duration_s, status, error=None):
    try:
        entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "usecase_id": usecase_id,
            "gate_num": gate_num,
            "attempt": attempt_label,
            "duration_s": round(duration_s, 3),
            "status": status,
            "error": str(error) if error else None,
            "prompt_snippet": (prompt[:4000] if isinstance(prompt, str) else str(prompt)),
            "response_snippet": (response[:8000] if isinstance(response, str) else str(response)),
        }
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception:
        pass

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
    return "llama3.2"

async def call_ollama(prompt: str, timeout: int = 600, uc_id=None, gate_num=None, attempt_label=None) -> str:
    model = get_ollama_model()
    for attempt in range(3):
        attempt_label_local = attempt_label or f"try_{attempt+1}"
        start = time.time()
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.post(
                    "http://localhost:11434/api/generate",
                    json={"model": model, "prompt": prompt, "stream": False},
                )
                duration = time.time() - start
                try:
                    resp_text = resp.json().get("response", "") if resp.status_code == 200 else resp.text
                except Exception:
                    resp_text = resp.text

                if resp.status_code == 200:
                    write_ollama_debug_entry(uc_id, gate_num, attempt_label_local, prompt, resp_text, duration, "ok")
                    return resp_text
                else:
                    write_ollama_debug_entry(uc_id, gate_num, attempt_label_local, prompt, resp_text, duration, f"status_{resp.status_code}")
        except httpx.ReadTimeout as e:
            duration = time.time() - start
            write_ollama_debug_entry(uc_id, gate_num, attempt_label_local, prompt, "", duration, "timeout", error=str(e))
            if attempt < 2:
                await asyncio.sleep(3)
                continue
            raise HTTPException(504, "Ollama timed out. Try clicking Re-generate on the gate page.")
        except Exception as e:
            duration = time.time() - start
            write_ollama_debug_entry(uc_id, gate_num, attempt_label_local, prompt, "", duration, "error", error=str(e))
            if attempt < 2:
                await asyncio.sleep(2)
                continue
            raise HTTPException(503, f"Ollama error: {str(e)}")
    return ""

def flatten_value(v) -> str:
    if v is None:
        return ""
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return ", ".join(str(i) if not isinstance(i, dict) else json.dumps(i) for i in v)
    if isinstance(v, dict):
        return json.dumps(v)
    return str(v)

def normalize_dropdowns(gate_num: int, data: dict) -> dict:
    result = {}
    for k, v in data.items():
        # Gate 5 checkboxes
        if gate_num == 5 and k in ['prompt_injection_tested', 'policy_breach_tested',
                                    'data_integrity_validated', 'performance_validated']:
            if isinstance(v, bool):
                result[k] = 'yes' if v else 'no'
            elif isinstance(v, str):
                result[k] = 'yes' if v.lower() in ['yes', 'true', '1'] else 'no'
            else:
                result[k] = 'no'
        # Gate 5 go-live status
        elif gate_num == 5 and k == 'go_live_status':
            if isinstance(v, str):
                val = v.lower()
                if 'pilot' in val:
                    result[k] = 'pilot'
                elif 'production' in val or 'prod' in val:
                    result[k] = 'production'
                else:
                    result[k] = 'refinement'
            else:
                result[k] = 'refinement'
        elif isinstance(v, list):
            result[k] = ", ".join(str(item) for item in v if item is not None)
        elif isinstance(v, dict):
            result[k] = json.dumps(v)
        elif v is None:
            result[k] = ""
        else:
            result[k] = str(v)
    return result

def sanitize_gate_data(data: dict) -> dict:
    INT_FIELDS = {
        "business_impact_score", "process_friction_score",
        "data_readiness_score", "governance_feasibility_score",
        "implementation_complexity_score", "total_scenarios",
    }
    result = {}
    for k, v in data.items():
        if k in INT_FIELDS:
            try:
                val = int(v)
                # Clamp score fields to 1-5 (total_scenarios can be any positive int)
                if k != "total_scenarios":
                    if val < 1:
                        val = 1
                    elif val > 5:
                        val = 5
                result[k] = val
            except (TypeError, ValueError):
                # If conversion fails, use default 3 for scores, 0 for total_scenarios
                if k == "total_scenarios":
                    result[k] = 0
                else:
                    result[k] = 3
        else:
            result[k] = flatten_value(v)
    return result

def fill_missing_gate_keys(gate_num: int, data: dict) -> dict:
    defaults = GATE_DEFAULTS.get(gate_num, {})
    if not isinstance(data, dict):
        data = {}
    filled = {**defaults, **data}
    return sanitize_gate_data(filled)

def get_missing_gate_fields(gate_num: int, data: dict) -> list:
    missing = []
    if not isinstance(data, dict):
        return missing
    required = GATE_DEFAULTS.get(gate_num, {}).keys()
    for key in required:
        if key not in data:
            missing.append(key)
            continue
        value = data[key]
        if isinstance(value, str) and value.strip() == "":
            missing.append(key)
            continue
        if key in {"business_impact_score", "process_friction_score", "data_readiness_score",
                   "governance_feasibility_score", "implementation_complexity_score", "total_scenarios"}:
            try:
                if int(value) == 0:
                    missing.append(key)
            except Exception:
                missing.append(key)
    return missing

def append_completion_guard(prompt: str, gate_num: int) -> str:
    fields = ", ".join(GATE_DEFAULTS.get(gate_num, {}).keys())																							  
    return (
        prompt
        + "\n\nIMPORTANT: return a complete JSON object with all required keys exactly as shown. "
        + "Do not leave any field blank. If you cannot derive a value, provide a concise Oracle-specific explanation for that field instead. "
        + f"Required keys: {fields}."
    )

def build_field_retry_prompt(base_prompt: str, gate_num: int, existing_data: dict, missing_fields: list) -> str:
    existing_values = {k: v for k, v in existing_data.items() if k not in missing_fields and v != ""}
    prompt = base_prompt + "\n\nThe response above was parsed, and the following fields are still missing or empty:\n" + ", ".join(missing_fields) + "\n\nKeep all previously extracted values unchanged. Return ONLY a JSON object containing the missing fields and their values. Do not repeat other fields. If a missing field cannot be directly derived from the use case, provide a concise Oracle-specific explanation."
    if existing_values:
        prompt += "\nEXISTING_VALUES: " + json.dumps(existing_values, indent=2)
    return prompt

async def generate_gate_data(uc, gate_num: int) -> dict:
    prompt_fn = GATE_PROMPTS.get(gate_num)
    if not prompt_fn:
        return {}
    base_prompt = prompt_fn(
        title=uc.title,
        description=uc.raw_input or uc.description,
        business_fn=uc.business_fn,
        oracle_module=uc.oracle_module,
        org_summary="",
    )
    response = await call_ollama(base_prompt, timeout=600, uc_id=uc.id, gate_num=gate_num, attempt_label="base")
    data = fill_missing_gate_keys(gate_num, extract_json(response))
    data = normalize_dropdowns(gate_num, data)
    missing = get_missing_gate_fields(gate_num, data)
    if missing:
        if len(missing) <= 3:
            field_prompt = build_field_retry_prompt(base_prompt, gate_num, data, missing)
            response = await call_ollama(field_prompt, timeout=600, uc_id=uc.id, gate_num=gate_num, attempt_label="field_retry")
            partial = extract_json(response)
            if isinstance(partial, dict):
                data.update(partial)
                data = fill_missing_gate_keys(gate_num, data)
                data = normalize_dropdowns(gate_num, data)
            missing = get_missing_gate_fields(gate_num, data)
        else:
            retry_prompt = append_completion_guard(base_prompt, gate_num)
            response = await call_ollama(retry_prompt, timeout=600, uc_id=uc.id, gate_num=gate_num, attempt_label="full_retry")
            data = fill_missing_gate_keys(gate_num, extract_json(response))
            data = normalize_dropdowns(gate_num, data)
            missing = get_missing_gate_fields(gate_num, data)
            if missing and len(missing) <= 3:
                field_prompt = build_field_retry_prompt(base_prompt, gate_num, data, missing)
                response = await call_ollama(field_prompt, timeout=600, uc_id=uc.id, gate_num=gate_num, attempt_label="field_retry")
                partial = extract_json(response)
                if isinstance(partial, dict):
                    data.update(partial)
                    data = fill_missing_gate_keys(gate_num, data)
                    data = normalize_dropdowns(gate_num, data)
                missing = get_missing_gate_fields(gate_num, data)
    if missing:
        return {}
    return data

def extract_json(text: str) -> dict:
    text = text.strip()
    text = re.sub(r'^```(?:json)?\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'\s*```\s*$', '', text, flags=re.MULTILINE)
    text = text.strip()
    try:
        result = json.loads(text)
        if isinstance(result, dict):
            return sanitize_gate_data(result)
    except Exception:
        pass
    start = text.find('{')
    end = text.rfind('}')
    if start != -1 and end != -1 and end > start:
        candidate = text[start:end+1]
        try:
            result = json.loads(candidate)
            if isinstance(result, dict):
                return sanitize_gate_data(result)
        except Exception:
            repair = candidate
            repair = re.sub(r'\"', '"', repair)
            repair = re.sub(r'\n', ' ', repair)
            repair = re.sub(r',\s*([}\]])', r'\1', repair)
            repair = re.sub(r'([\{,\s])([A-Za-z0-9_]+)\s*:', r'\1"\2":', repair)
            repair = re.sub(r"'(.*?)'", r'"\1"', repair)
            try:
                result = json.loads(repair)
                if isinstance(result, dict):
                    return sanitize_gate_data(result)
            except Exception:
                pass
            try:
                fixed = re.sub(r'(?<!\\)\n', ' ', candidate)
                result = json.loads(fixed)
                if isinstance(result, dict):
                    return sanitize_gate_data(result)
            except Exception:
                pass
    pairs = re.findall(r'"([^"]+)"\s*:\s*"([^"]*)"', text)
    int_pairs = re.findall(r'"([^"]+)"\s*:\s*(\d+)', text)
    if pairs or int_pairs:
        result = {k: v for k, v in pairs}
        result.update({k: int(v) for k, v in int_pairs})
        return sanitize_gate_data(result)
    return {}

async def generate_all_gates_background(usecase_id: int):
    from database import SessionLocal
    from models import UseCase, GateData
    db = SessionLocal()
    try:
        uc = db.query(UseCase).filter(UseCase.id == usecase_id).first()
        if not uc:
            return
        for gate_num in range(1, 7):
            print(f"[BACKGROUND] Generating Gate {gate_num} for usecase {usecase_id}")
            data = await generate_gate_data(uc, gate_num)
            if data:
                gate = db.query(GateData).filter(
                    GateData.usecase_id == usecase_id,
                    GateData.gate_num == gate_num
                ).first()
                if gate:
                    gate.data = data
                else:
                    gate = GateData(usecase_id=usecase_id, gate_num=gate_num, data=data, completed=False)
                    db.add(gate)
                db.commit()
                print(f"[BACKGROUND] Gate {gate_num} saved")
            else:
                print(f"[BACKGROUND] Gate {gate_num} returned empty data")
            await asyncio.sleep(2)
    except Exception as e:
        print(f"[BACKGROUND] Failed for usecase {usecase_id}: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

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
        title=data.get("title", req.text[:60]),
        description=data.get("description", req.text[:200]),
        business_fn=data.get("business_fn", "Supply Chain"),
        oracle_module=data.get("oracle_module", "SCM"),
        raw_input=req.text,
        status="active",
        current_gate=1,
    )
    db.add(use_case)
    db.commit()
    db.refresh(use_case)
    asyncio.create_task(generate_all_gates_background(use_case.id))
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
        models.GateData.gate_num == gate_num,
    ).first()
    if not gate:
        return {"usecase_id": id, "gate_num": gate_num, "data": {}, "completed": False}
    raw = gate.data
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except:
            raw = {}
    raw = sanitize_gate_data(raw) if raw else {}
    return {
        "usecase_id": gate.usecase_id,
        "gate_num": gate.gate_num,
        "data": raw,
        "completed": gate.completed or False,
    }

@app.post("/usecases/{id}/gate/{gate_num}")
def save_gate(id: int, gate_num: int, payload: schemas.GateDataCreate, db: Session = Depends(get_db)):
    gate = db.query(models.GateData).filter(
        models.GateData.usecase_id == id,
        models.GateData.gate_num == gate_num,
    ).first()
    clean_data = sanitize_gate_data(payload.data)
    if gate:
        gate.data = clean_data
        gate.completed = payload.completed
    else:
        gate = models.GateData(
            usecase_id=id,
            gate_num=gate_num,
            data=clean_data,
            completed=payload.completed,
        )
        db.add(gate)
    uc = db.query(models.UseCase).filter(models.UseCase.id == id).first()
    if uc and payload.completed:
        uc.current_gate = min(max(uc.current_gate, gate_num + 1), 6)
        if gate_num == 6:
            uc.status = "completed"
    db.commit()
    return {"ok": True}

# ── Gates status (only once) ───────────────────────────────────────────────────

@app.get("/usecases/{id}/gates-status")
def gates_status(id: int, db: Session = Depends(get_db)):
    gates = db.query(models.GateData).filter(models.GateData.usecase_id == id).all()
    completed_gates = [g.gate_num for g in gates if g.data and len(g.data) > 0]
    return {"total": 6, "completed": completed_gates, "ready": len(completed_gates) == 6}

# ── Autofill single gate ──────────────────────────────────────────────────────

@app.post("/usecases/{id}/autofill/{gate_num}")
async def autofill_gate(id: int, gate_num: int, db: Session = Depends(get_db)):
    uc = db.query(models.UseCase).filter(models.UseCase.id == id).first()
    if not uc:
        raise HTTPException(404, "Not found")
    prompt_fn = GATE_PROMPTS.get(gate_num)
    if not prompt_fn:
        raise HTTPException(400, f"No prompt for gate {gate_num}")
    data = await generate_gate_data(uc, gate_num)
    if not data:
        raise HTTPException(500, "AI returned empty data. Click Re-generate to try again.")
    data = normalize_dropdowns(gate_num, data)
    gate = db.query(models.GateData).filter(
        models.GateData.usecase_id == id,
        models.GateData.gate_num == gate_num,
    ).first()
    if gate:
        gate.data = data
    else:
        gate = models.GateData(
            usecase_id=id,
            gate_num=gate_num,
            data=data,
            completed=False,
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
        print(f"[AUTOFILL-ALL] Starting gate {gate_num} for usecase {id}")
        try:
            data = await generate_gate_data(uc, gate_num)
            print(f"[AUTOFILL-ALL] Gate {gate_num} completed, data length: {len(data) if data else 0}")
            return gate_num, data
        except Exception as e:
            print(f"[AUTOFILL-ALL] Gate {gate_num} failed: {e}")
            return gate_num, {}
    results = await asyncio.gather(*[fill_one(g) for g in range(1, 7)])
    for gate_num, data in results:
        if not data:
            continue
        gate = db.query(models.GateData).filter(
            models.GateData.usecase_id == id,
            models.GateData.gate_num == gate_num,
        ).first()
        if gate:
            gate.data = data
        else:
            db.add(models.GateData(
                usecase_id=id,
                gate_num=gate_num,
                data=data,
                completed=False,
            ))
    db.commit()
    return {"ok": True, "gates_filled": [g for g, d in results if d]}

# ── Score ─────────────────────────────────────────────────────────────────────

@app.get("/usecases/{id}/score")
def get_score(id: int, db: Session = Depends(get_db)):
    gate1 = db.query(models.GateData).filter(
        models.GateData.usecase_id == id,
        models.GateData.gate_num == 1,
    ).first()
    if not gate1 or not gate1.data:
        return {"total": 0, "breakdown": {}, "recommendation": "Complete Gate 1 first"}
    d = gate1.data
    if isinstance(d, str):
        try:
            d = json.loads(d)
        except:
            d = {}
    weights = {
        "business_impact": 0.30,
        "process_friction": 0.20,
        "data_readiness": 0.20,
        "governance_feasibility": 0.15,
        "implementation_complexity": 0.15,
    }
    scores = {}
    for k in weights:
        val = d.get(f"{k}_score", 0)
        try:
            scores[k] = int(val)
        except:
            scores[k] = 0
    total = sum(scores[k] * weights[k] for k in weights) * 20
    if total >= 70:
        rec = "✅ High Priority – Approved for OASIS Architecture Phase"
    elif total >= 50:
        rec = "⚠️ Medium Priority – Review & refine before proceeding"
    else:
        rec = "❌ Low Priority – Not recommended at this time"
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
        models.GateData.gate_num == gate_num,
    ).first()
    if not gate:
        return {"exists": False, "message": "No data saved yet for this gate"}
    raw = gate.data
    return {
        "exists": True,
        "data_type": str(type(raw).__name__),
        "data_len": len(str(raw)),
        "completed": gate.completed,
        "data": raw,
    }