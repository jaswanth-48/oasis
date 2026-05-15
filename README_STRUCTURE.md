# OASIS Implementation & Working Structure

## Project Overview

OASIS is an Oracle-centric agentic AI governance application built to:
- convert plain-English business scenarios into structured AI governance artifacts,
- evaluate Oracle automation readiness across six governance gates,
- provide a guided review workflow for each gate,
- generate a score report that assesses AI implementation suitability.

The application is split into two major parts:
- `backend/` — FastAPI service, AI orchestration, persistence, Oracle connector.
- `frontend/` — React UI, routing, forms, charts, API integration.

## High-Level Process Flow

1. **Use case creation**
   - User enters a business scenario in the frontend dashboard.
   - The frontend sends it to `POST /usecases/from-text`.
2. **AI extraction**
   - Backend uses Ollama to parse the scenario into title, summary, business function, and Oracle module.
3. **Use case persistence**
   - Backend stores the use case in SQLite using SQLAlchemy models.
4. **Gate autofill**
   - Frontend calls `POST /usecases/{id}/autofill-all`.
   - Backend uses `ai_prompts.py` to generate six gate prompts and calls Ollama for each.
   - Gate data objects are created for Gates 1 through 6.
5. **Gate review workflow**
   - User lands in `GateWizard.jsx`.
   - Each gate loads its existing data from `GET /usecases/{id}/gate/{gate_num}`.
   - User can auto-fill, review, edit, and save gate data.
   - Completed gates advance the use case progress.
6. **Score report**
   - After Gate 1, the frontend requests `GET /usecases/{id}/score`.
   - The backend computes a weighted score and returns a recommendation.

## Backend Implementation

### `backend/main.py`

This is the core backend entry point.

- `FastAPI` application configured with CORS allowing all origins.
- Database session dependency `get_db()` manages `SessionLocal()` lifetime.
- Ollama helpers:
  - `get_ollama_model()` discovers an available Ollama model.
  - `call_ollama(prompt, timeout)` sends prompts and retries on transient failures.
  - `extract_json(text)` robustly parses JSON from AI responses.
  - `sanitize_gate_data(data)` ensures stored gate data values are safe strings or integers.
- Use case endpoints:
  - `GET /usecases` — list all use cases.
  - `POST /usecases/from-text` — create a use case from a text scenario.
  - `GET /usecases/{id}` — retrieve a single use case.
  - `PUT /usecases/{id}` — update use case metadata.
  - `DELETE /usecases/{id}` — delete a use case.
- Gate endpoints:
  - `GET /usecases/{id}/gate/{gate_num}` — fetch gate data.
  - `POST /usecases/{id}/gate/{gate_num}` — save gate data and optionally mark completed.
  - `POST /usecases/{id}/autofill/{gate_num}` — auto-fill one gate with AI.
  - `POST /usecases/{id}/autofill-all` — auto-fill all gates in parallel.
- Score endpoint:
  - `GET /usecases/{id}/score` — compute a weighted score from Gate 1 fields.
- AI chat endpoint:
  - `POST /ai/suggest` — send a custom prompt to Ollama.
- Debug and health endpoints:
  - `GET /health`
  - `GET /debug/gate/{id}/{gate_num}`

### `backend/models.py`

Defines the SQLAlchemy ORM objects:

- `UseCase`
  - `id`, `title`, `description`, `business_fn`, `oracle_module`, `raw_input`, `status`, `current_gate`, `created_at`.
  - Relationship to `GateData`.
- `GateData`
  - `id`, `usecase_id`, `gate_num`, `data`, `completed`.
  - Back-populates to `UseCase`.

This structure stores the overall scenario and the six gate payloads separately.

### `backend/schemas.py`

Defines request validation models using Pydantic:
- `NaturalLanguageRequest` for scenario text ingestion.
- `UseCaseUpdate` for partial updates.
- `GateDataCreate` for gate save payloads.
- `AIRequest` for the chat prompt endpoint.

### `backend/ai_prompts.py`

Contains dynamic prompt templates for the six OASIS gates.

- `ORACLE_CORE` base prompt sets Oracle domain context.
- `inject_org_context(org_summary)` allows real Oracle context to be injected.
- `gate1_prompt()` through `gate6_prompt()` generate gate-specific prompts.
- `GATE_PROMPTS` maps gate numbers to prompt functions.

The prompts are intentionally strict:
- return only JSON,
- no markdown,
- use fields derived from the exact use case.

### `backend/oracle_connector.py`

Provides a universal Oracle Fusion REST API connector.

- `OracleConnector.__init__` creates an authenticated HTTPX client.
- `test_connection()` validates Oracle credentials across several endpoints.
- `fetch()` performs safe GET calls, removing problematic `fields` params.
- `describe()` fetches Oracle metadata.
- `sync_financials()` returns sample financial endpoint payloads.

This module is currently a reusable connector for Oracle integration and can be used for future real data enrichment.

### Optional backend modules

- `oracle_ai_resolver.py` and `oracle_endpoint_registry.py` appear to support endpoint resolution and query routing. They are not currently required by the main flow, but they are useful for future Oracle AI query resolution features.

## Frontend Implementation

### `frontend/src/App.jsx`

- Wraps the app in an `ErrorBoundary` to catch UI crashes.
- Configures React Router routes:
  - `/` → `Dashboard`
  - `/usecase/:id/gate/:gate` → `GateWizard`
  - `/usecase/:id/report` → `ScoreReport`

### `frontend/src/api.js`

Client wrapper around `axios` with base URL `http://localhost:8000`.
Exports backend functions for use case and gate actions:
- `getUseCases`, `createFromText`, `getUseCase`, `updateUseCase`, `deleteUseCase`
- `getGate`, `saveGate`, `autofillGate`, `autofillAllGates`
- `getScore`, `aiSuggest`, `debugGate`

### `frontend/src/pages/Dashboard.jsx`

Responsible for:
- displaying existing use cases,
- creating new use cases,
- showing gate progress,
- deleting use cases,
- launching the new use case modal.

It also triggers `autofillAllGates()` after creation so the six gates are generated automatically in the background.

### `frontend/src/pages/GateWizard.jsx`

The gate workflow page:
- loads `useCase` and specific `gateData`.
- auto-fills the gate with `/autofill/{gate_num}` if empty.
- shows gate progress and AI chat support.
- renders a gate-specific form component from `frontend/src/components/gates/Gate1`...`Gate6`.
- allows saving and marking a gate complete.
- advances the use case when a gate is completed.

### `frontend/src/pages/ScoreReport.jsx`

Displays a final score report:
- loads use case metadata and score.
- shows a radar chart and bar chart of Gate 1 scores.
- lists gate completion status and provides quick navigation.

### Key frontend components

- `Navbar.jsx` — top navigation bar.
- `GateProgress.jsx` — visual step indicator for the 6 gates.
- `AIAssistant.jsx` — chat-style prompt helper for additional AI questions.
- `ScoreGauge.jsx` — graphical score gauge.
- `components/gates/*` — per-gate form UIs for user review and editing.

## Data and Workflow Details

### Use case creation

1. User submits scenario text.
2. Backend prompt extracts structured metadata.
3. UseCase record is created with `current_gate=1` and `status='active'`.
4. The use case is immediately queued for autofill of all gates.

### Gate data lifecycle

- Each gate is stored separately in `GateData.data`.
- Gate forms receive JSON data and allow users to edit before saving.
- Completed gates update `UseCase.current_gate` and eventually `status='completed'`.

### AI autofill flow

- Gate prompts are generated from `GATE_PROMPTS[gate_num]`.
- `backend/main.py` calls `call_ollama()` for each gate.
- The response is parsed by `extract_json()`.
- If parsing fails, the backend tries fallback strategies and sanitizes the result.
- The frontend can also manually re-trigger autofill for a single gate.

### Scoring algorithm

- Only Gate 1 data is used for scoring.
- Five weighted score fields are read from Gate 1:
  - `business_impact_score` (30%)
  - `process_friction_score` (20%)
  - `data_readiness_score` (20%)
  - `governance_feasibility_score` (15%)
  - `implementation_complexity_score` (15%)
- Scores are scaled to a 0–100 total.
- The recommendation is returned as one of:
  - High Priority
  - Medium Priority
  - Low Priority

## Errors and Safeguards

- AI responses are normalized with `sanitize_gate_data()` to ensure all form values are valid strings or integers.
- `extract_json()` strips markdown fences and handles malformed JSON.
- Backend retries Ollama calls up to 3 times.
- The frontend shows clear messages if Ollama is unavailable.

## Setup and Running

### Backend

```powershell
cd c:\oasis\backend
python -m pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```powershell
cd c:\oasis\frontend
npm install
npm run dev
```

### Required external service

- Ollama must be running on `http://localhost:11434` for AI features.
- If Ollama is not available, the application still supports manual gate review but AI autofill will fail.

## File Reference

### Backend
- `backend/main.py`
- `backend/models.py`
- `backend/schemas.py`
- `backend/ai_prompts.py`
- `backend/oracle_connector.py`
- `backend/database.py`
- `backend/oracle_ai_resolver.py` (optional resolver logic)
- `backend/oracle_endpoint_registry.py` (endpoint metadata registry)

### Frontend
- `frontend/src/App.jsx`
- `frontend/src/api.js`
- `frontend/src/pages/Dashboard.jsx`
- `frontend/src/pages/GateWizard.jsx`
- `frontend/src/pages/ScoreReport.jsx`
- `frontend/src/components/Navbar.jsx`
- `frontend/src/components/GateProgress.jsx`
- `frontend/src/components/AIAssistant.jsx`
- `frontend/src/components/ScoreGauge.jsx`
- `frontend/src/components/gates/*`

## Summary

The OASIS application connects AI-driven decision support with Oracle use case governance. It is designed to quickly convert business scenarios into structured gate artifacts, allow expert review on every gate, and then assess implementation readiness through a score report.

For a compact explanation of the user flow, read `frontend/README.md`. For a detailed implementation guide, use this `README_STRUCTURE.md` file.
