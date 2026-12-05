# ZestClaims.Ai – Open-Source Healthcare Claims Database Chatbot

A fully local, open-source, LLM-powered healthcare claims database chatbot built for learning Text-to-SQL architecture, secure database querying, and local AI integration.

> **Privacy Notice:** This project uses **100% synthetic healthcare claims data** generated with Faker. Never use real patient information (PHI).

## Architecture Overview

```text
User Question
   ↓
Streamlit Chat Interface (ui/, app.py)
   ↓
Application Backend (services/)
   ↓
Ollama Local LLM (ai/) ──► Understands schema & generates PostgreSQL SELECT
   ↓
SQL Validator (ai/sql_validator.py via SQLGlot) ──► Enforces read-only safety
   ↓
PostgreSQL Database (database/) ──► Executes query as read-only user
   ↓
Ollama Local LLM (ai/answer_generator.py) ──► Explains results in plain English
   ↓
Display Answer + Generated SQL + Result Table + CSV Export
```

## Technology Stack

- **Language:** Python 3.12+
- **Local LLM Runtime:** Ollama (`qwen3.5:4b` default, configurable via `.env`)
- **Database:** PostgreSQL (`zestrcm_ai`)
- **DB Connectivity:** SQLAlchemy + `psycopg`
- **SQL Validation:** SQLGlot
- **Frontend:** Streamlit
- **Synthetic Data:** Faker + Pandas
- **Config:** `python-dotenv`

## Team & Branch Structure

- `main`: Protected integration branch (merged via Pull Requests).
- `feature/frontend-ai`: **Frontend & AI Integration** (Streamlit UI, Ollama integration, SQL generation, SQL validation, answer generation).
- `feature/backend-db`: **Backend & Database** (PostgreSQL schema, synthetic data generation, validation scripts, DB connections, query/metrics services).

See [CONTRIBUTING.md](CONTRIBUTING.md) for workflow rules and [PROJECT_PLAN.md](PROJECT_PLAN.md) for the 12-phase roadmap, timelines, and daily status tracker.
