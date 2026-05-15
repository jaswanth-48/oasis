# OASIS Frontend

## Overview

This frontend is the user interface for the OASIS application: an Oracle-focused agentic AI governance tool.
It is built with React, Vite, and Tailwind CSS, and it connects to the backend API to create, review, and score Oracle AI use cases.

## OASIS Process Flow

1. User opens the OASIS dashboard and clicks **New Use Case**.
2. User describes a real Oracle business scenario in plain English.
3. Frontend sends the scenario to the backend `/usecases/from-text` endpoint.
4. Backend uses Ollama AI to extract:
   - title
   - description
   - business function
   - Oracle module
5. Backend stores the use case and then autofills all 6 OASIS gates using AI prompts.
6. The user navigates to `GateWizard` and reviews or edits each gate.
7. Each gate can be saved and completed; completion advances the use case to the next gate.
8. When all 6 gates are done, the use case status becomes `completed` and the user can view the score report.
9. The score report uses Gate 1 values and a weighted scoring algorithm to recommend whether the use case is ready for implementation.

## Architecture

- Frontend: `frontend/src`
  - `App.jsx` — routing and error boundary
  - `pages/Dashboard.jsx` — use case management and creation
  - `pages/GateWizard.jsx` — gate-by-gate workflow with AI autofill
  - `pages/ScoreReport.jsx` — scoring and visualization
  - `api.js` — Axios API client for backend communication
- Backend: `backend/`
  - `main.py` — FastAPI endpoints and business workflows
  - `ai_prompts.py` — dynamic gate prompt generation for Ollama
  - `models.py` — SQLAlchemy data model for use cases and gate data
  - `schemas.py` — request validation via Pydantic
  - `oracle_connector.py` — Oracle Fusion REST connector for future integrations

## Key Features

- AI-driven use case extraction from plain text
- Six governance gates aligned to Oracle AI implementation
- Auto-fill support using Ollama
- Manual review and edit workflow per gate
- Progress tracking, completion status, and score reporting
- Extra AI assistant chat helper on each gate

## Setup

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

### Notes

- The backend expects Ollama available at `http://localhost:11434`.
- If Ollama is not running, gate auto-fill and AI suggestions will fail.
- The backend uses SQLite and creates the database automatically on startup.

## Useful Commands

- Start backend: `backend\START_BACKEND.bat`
- Start frontend: `frontend\START_FRONTEND.bat`

## Why this README matters

This frontend README explains the OASIS process flow and how the application is wired end-to-end. For deeper implementation details, see `README_STRUCTURE.md` at the repository root.
