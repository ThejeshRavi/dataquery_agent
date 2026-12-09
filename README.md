# DataQuery AI

An intelligent full-stack data validation, retrieval, transformation and reconciliation platform powered by natural-language instructions.

## Features

- Multi-format dataset ingestion: CSV, XLSX, JSON, Parquet and TSV.
- Automated data quality profiling.
- Natural-language data retrieval.
- Structured AI operation planning.
- Data filtering and transformation.
- Cross-dataset lookup and enrichment.
- Independent output verification.
- Record-level reconciliation and modification tracking.
- Immutable source datasets and derived dataset persistence.
- Operation audit history and data lineage.
- CSV and Excel exports.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Backend | Python, FastAPI, Pydantic |
| AI Orchestration | LangChain, LangGraph |
| LLM Provider | Groq |
| Data Processing | Pandas |
| Database | DuckDB |
| Testing | Pytest, ESLint |
| Version Control | Git, GitHub |

## Architecture

User → React Frontend → FastAPI → LangGraph Agent → Groq LLM Planning → Python Data Processing → Verification → Reconciliation → DuckDB Persistence → Results

The LLM generates structured operation plans. Deterministic Python services execute and verify the requested data operations.

## Project Structure

```text
dataquery_agent/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── api/
│   │   ├── core/
│   │   ├── schemas/
│   │   └── services/
│   └── tests/
├── frontend/
├── data/
├── infrastructure/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Local Installation — Windows PowerShell

Create and activate a Python virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Configure environment variables:

```powershell
Copy-Item .env.example .env
```

Update the Groq API key in the `.env` file.

Start the backend:

```powershell
python -m uvicorn backend.app.main:app --reload --port 8000
```

Start the frontend in a separate terminal:

```powershell
cd frontend
npm ci
npm run dev
```

## Application URLs

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- API documentation: http://localhost:8000/docs
- Health endpoint: http://localhost:8000/health

## Testing

Backend:

```powershell
python -m pytest backend/tests -v
```

Frontend:

```powershell
cd frontend
npm run lint
npm run build
```

## Development Status

- Core backend: implemented
- Backend regression testing: 49 tests passed
- React frontend: implemented
- End-to-end integration: tested
- Conversational memory: extension under development
- Advanced data operations: planned
- Authentication and data isolation: planned
- Docker containerization: planned
- CI/CD automation: planned
- AWS deployment: planned

## Data Security

API credentials, uploaded datasets and local DuckDB database files are excluded from version control.

The application is currently intended for local development and is not yet production-ready.

## Author

Thejesh Ravikumar
