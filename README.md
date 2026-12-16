# ZestClaims.Ai – Open-Source Healthcare Claims Database Chatbot

A fully local, open-source, LLM-powered healthcare claims database chatbot built for learning Text-to-SQL architecture, secure database querying, and local AI integration.

> **Privacy Notice:** This project uses **100% synthetic healthcare claims data**. Never use real patient information (PHI).

---

## Architecture Overview

```text
User Question
   ↓
Streamlit Chat Interface (ui/, app.py)
   ↓
Application Backend (services/chatbot_service.py)
   ↓
Ollama Local LLM (ai/sql_generator.py) ──► Understands schema & generates SELECT SQL
   ↓
SQL Validator (ai/sql_validator.py via SQLGlot) ──► Enforces read-only AST safety
   ↓
Database (database/connection.py + services/query_service.py) ──► Read-only SQLite (fast-track) / PostgreSQL (later)
   ↓
Ollama Local LLM (ai/answer_generator.py) ──► Explains results in plain English
   ↓
Display Answer + Generated SQL + Result Table + CSV Export
```

---

## Technology Stack

- **Language:** Python 3.12+
- **Local LLM Runtime:** Ollama (`LiquidAI/lfm2.5-1.2b-instruct:latest` default for fast laptop inference; configurable via `OLLAMA_MODEL` in `.env`)
- **Database (Active Fast-Track):** SQLite (`sqlite.db`, table `synthetic_claims` from Kaggle)
- **Database (Planned Migration):** PostgreSQL (`zestrcm_ai` via SQLAlchemy + `psycopg`)
- **SQL Validation:** SQLGlot
- **Frontend:** Streamlit
- **Data Processing:** `kagglehub`, Pandas, Faker
- **Config:** `python-dotenv`

---

## Quick Start: How to Run the Project Locally

### 1. Clone & Create Virtual Environment

```powershell
git clone https://github.com/Rohit-bukke/ZestClaims.Ai.git
cd ZestClaims.Ai

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure Environment Variables (`.env`)

Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

Default fast-track `.env` settings:

```ini
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=LiquidAI/lfm2.5-1.2b-instruct:latest
OLLAMA_TEMPERATURE=0.1

DB_BACKEND=sqlite
SQLITE_DB_PATH=sqlite.db

QUERY_TIMEOUT_SECONDS=10
MAX_RESULT_ROWS=100
LOG_LEVEL=INFO
```

### 3. Start Ollama & Pull the Local Model (Terminal 1)

```powershell
ollama serve
```

In another terminal, pull the configured model:

```powershell
ollama pull LiquidAI/lfm2.5-1.2b-instruct:latest
ollama list
```

*(Optional: you can swap `OLLAMA_MODEL` in `.env` to `qwen3.5:4b` or any other Ollama model anytime.)*

### 4. Load the Synthetic Claims Database (Terminal 2)

Download the Kaggle dataset (`abuthahir1998/synthetic-healthcare-claims-dataset`), save a copy to `data/claim_data.csv`, and populate `sqlite.db` (`synthetic_claims` table, 1,000 rows):

```powershell
.\.venv\Scripts\Activate.ps1
python scripts\load_sqlite_data.py
```

### 5. Run the Frontend & Backend Chatbot App (Terminal 2)

```powershell
streamlit run app.py
```

> **Note:** There is no separate FastAPI/Flask server to launch—`app.py` invokes `services/chatbot_service.py`, `ai/`, and `database/` directly.

Open the URL printed by Streamlit (usually `http://localhost:8501`) and check the sidebar for:
- **DB:** `SQLite connected (1,000 claims)`
- **LLM:** `Ollama ready (LiquidAI/lfm2.5-1.2b-instruct:latest)`

---

## Basic Database I/O Operations (SQLite)

### Check Tables & Row Count

```powershell
python -c "import sqlite3; c=sqlite3.connect('sqlite.db'); print('Tables:', c.execute(\"SELECT name FROM sqlite_master WHERE type='table'\").fetchall()); print('Rows:', c.execute('SELECT COUNT(*) FROM synthetic_claims').fetchone()[0])"
```

### Inspect Table Schema (`synthetic_claims`)

```powershell
python -c "import sqlite3; c=sqlite3.connect('sqlite.db'); print('\n'.join(str(r) for r in c.execute('PRAGMA table_info(synthetic_claims)').fetchall()))"
```

### Read Sample Rows with Pandas

```powershell
python -c "import sqlite3, pandas as pd; c=sqlite3.connect('sqlite.db'); print(pd.read_sql_query('SELECT claim_id, date_of_service, billed_amount, paid_amount, insurance_type, outcome FROM synthetic_claims LIMIT 5', c))"
```

### Test Built-in Read-Only Backend Service

```powershell
python -c "from database.connection import test_connection; print(test_connection())"
python -c "from services.query_service import execute_safe_query; r = execute_safe_query('SELECT insurance_type, COUNT(*) AS claims, ROUND(SUM(billed_amount), 2) AS total_billed FROM synthetic_claims GROUP BY insurance_type'); print(r.df)"
```

> **Read-Only Safety:** `database/connection.py` opens `sqlite.db` with `?mode=ro` and `PRAGMA query_only = ON;`, and `ai/sql_validator.py` blocks all non-`SELECT` statements, multi-statement queries, and system catalog tables before execution.

### Reload / Reset Local SQLite Data

```powershell
python scripts\load_sqlite_data.py
```

---

## Running Tests

```powershell
python -m pytest -v -p no:cacheprovider
```

---

## Project Structure

```text
ZestClaims.Ai/
├── app.py                      # Streamlit chat interface entry point
├── config.py                   # Centralized .env configuration loader
├── requirements.txt            # Python dependencies
├── .env.example                # Environment template
├── database/
│   ├── connection.py           # Read-only SQLite / PostgreSQL engine & health check
│   ├── sqlite_schema.sql       # Fast-track SQLite synthetic_claims schema
│   └── schema.sql              # Multi-table PostgreSQL schema (for later migration)
├── ai/
│   ├── ollama_client.py        # Ollama Python SDK wrapper & health check
│   ├── schema_context.py       # Schema & categorical values sent to LLM
│   ├── prompts.py              # Text-to-SQL & plain-English answer prompts
│   ├── sql_generator.py        # Natural language -> SQLite SELECT generator
│   ├── sql_validator.py        # SQLGlot AST read-only SQL validator
│   └── answer_generator.py     # Query results -> plain-English explanation
├── services/
│   ├── query_service.py        # Safe query execution + row limit enforcement
│   └── chatbot_service.py      # End-to-end Question -> SQL -> Validate -> Execute -> Explain
├── ui/
│   └── components.py           # Sidebar status, example questions, SQL expander, CSV export
├── scripts/
│   ├── load_sqlite_data.py     # Downloads Kaggle dataset & loads sqlite.db
│   └── setup_database.py       # PostgreSQL schema setup (for later migration)
└── tests/
    ├── test_database.py        # SQLite connectivity & read-only enforcement tests
    └── test_sql_validator.py   # SQLGlot AST safety tests
```

---

## Switching LLM Providers (Local Ollama vs. Google Gemini API)

ZestRCM AI supports two configurable LLM providers via `LLM_PROVIDER`:

- **`ollama` (Default — Local):** Runs completely offline on your machine via `ollama serve`.
- **`gemini` (Cloud — Google Gen AI SDK):** Uses `google-genai` so deployed apps (such as Vercel) do not require a local Ollama server.

### 1. Get a Gemini API Key
1. Open [Google AI Studio](https://aistudio.google.com/apikey) and create an API key.
2. Never commit your `.env` file or paste real API keys into code or documentation.

### 2. Local `.env` Setup for Gemini
In your local `.env` file:
```ini
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
DB_BACKEND=sqlite
```

To switch back to local Ollama anytime:
```ini
LLM_PROVIDER=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=LiquidAI/lfm2.5-1.2b-instruct:latest
```

### 3. Vercel Deployment & SQLite Persistence Note
Set these Environment Variables in **Vercel → Project Settings → Environment Variables**:
- `LLM_PROVIDER=gemini`
- `GEMINI_API_KEY=<your-key>`
- `GEMINI_MODEL=gemini-2.5-flash`
- `DB_BACKEND=sqlite` *(or `postgres` for persistent external storage)*

> **Database Persistence Limitation on Vercel:** Vercel serverless functions use an ephemeral/read-only filesystem. `sqlite.db` works for read-only demo queries if bundled, but any runtime writes will not persist across cold starts. Use an external PostgreSQL database (`DB_BACKEND=postgres`) for persistent production storage.

### 4. Troubleshooting Common Gemini Errors
- **`GEMINI_API_KEY is missing`:** Ensure `GEMINI_API_KEY` is set in `.env` (local) or Vercel Environment Variables (cloud) and restart the server.
- **`429` / Quota Exceeded:** Check your Google AI Studio quota or switch temporarily to `LLM_PROVIDER=ollama` locally.
- **Invalid Model Name:** Verify `GEMINI_MODEL` (e.g., `gemini-2.5-flash`).

---

## Team & Branch Structure

- `main`: Protected integration branch (merged via Pull Requests).
- `feature/frontend-ai`: **Frontend & AI Integration** (Streamlit UI, Ollama integration, SQL generation, SQL validation, answer generation).
- `feature/backend-db`: **Backend & Database** (SQLite/PostgreSQL schema, data loading, DB connections, query/metrics services).

See [CONTRIBUTING.md](CONTRIBUTING.md) for workflow rules and [PROJECT_PLAN.md](PROJECT_PLAN.md) for the roadmap, timelines, and daily status tracker.
