# ZestRCM AI – Project Plan, Timelines & Daily Tracker

**Repository:** `https://github.com/Rohit-bukke/Project_ZestRC`  
**Total Estimated Timeline:** 4 Weeks (20 Working Days)  
**Team Split:**
- **Frontend & AI (`feature/frontend-ai`)**: Environment/Ollama, LLM integration, Text-to-SQL, SQL Validation, Answer Generation, Streamlit UI.
- **Backend & DB (`feature/backend-db`)**: Fast-Track SQLite (`sqlite.db` + `synthetic_claims` from Kaggle) first, then PostgreSQL migration, DB Connectivity, Safe Query Execution, RCM Metrics.

> **Fast-Track Decision (2026-12-06):** To accelerate end-to-end chatbot development, we use local SQLite (`sqlite.db`, table `synthetic_claims`, 1,000 rows from Kaggle `abuthahir1998/synthetic-healthcare-claims-dataset`) first (`DB_BACKEND=sqlite`), and will migrate to PostgreSQL (`DB_BACKEND=postgres`) in a later iteration.

---

## Timeline Overview

| Phase | Title | Timeline | Owner | Status |
| :--- | :--- | :--- | :--- | :--- |
| Phase 1 | Environment Setup & Ollama Installation | Day 1 | Both (Lead: Frontend & AI) | In Progress |
| Phase 2 | PostgreSQL Database & Schema Design | Day 2–3 | Backend & DB | Not Started |
| Phase 3 | Synthetic Healthcare Claims Data Generation | Day 4–5 | Backend & DB | Not Started |
| Phase 4 | Connect Python to PostgreSQL | Day 6 | Backend & DB | Not Started |
| Phase 5 | Connect Python to Ollama & Test Inference | Day 7 | Frontend & AI | Not Started |
| Phase 6 | Natural-Language-to-SQL Generator | Day 8–9 | Frontend & AI | Not Started |
| Phase 7 | SQL Validation & Secure Query Execution | Day 10–11 | Both | Not Started |
| Phase 8 | Natural-Language Explanation Generator | Day 12 | Frontend & AI | Not Started |
| Phase 9 | Streamlit Chatbot Interface | Day 13–14 | Frontend & AI | Not Started |
| Phase 10 | History, CSV Export & Error Handling | Day 15–16 | Frontend & AI | Not Started |
| Phase 11 | Test with 30 Healthcare RCM Questions | Day 17–18 | Both | Not Started |
| Phase 12 | Architecture & Deployment Documentation | Day 19–20 | Both | Not Started |

---

## Detailed Phases & Subtasks

### Phase 1: Environment Setup & Ollama Installation (Day 1)
**Owner:** Both (Lead: Frontend & AI)
- [ ] **1.1** Initialize Git repository, `main`, `feature/frontend-ai`, and `feature/backend-db` branches
- [ ] **1.2** Verify Python 3.12+ and create `.venv` virtual environment
- [ ] **1.3** Install Phase 1 dependencies (`python-dotenv`, `ollama`) and create `config.py`
- [ ] **1.4** Start Ollama service and pull `qwen3.5:4b` model
- [ ] **1.5** Run quick CLI/Python sanity check against Ollama

### Phase 2: PostgreSQL Database Creation & Schema Design (Days 2–3)
**Owner:** Backend & DB (`feature/backend-db`)
- [ ] **2.1** Install/verify PostgreSQL and create database `zestrcm_ai`
- [ ] **2.2** Design `database/schema.sql` with 7 tables (`patients`, `providers`, `payers`, `claims`, `claim_lines`, `payments`, `denials`, `adjustments` — 8 tables total)
- [ ] **2.3** Define primary keys, foreign keys, and performance indexes
- [ ] **2.4** Create dedicated read-only PostgreSQL user (`zestrcm_readonly`) with `SELECT`-only privileges
- [ ] **2.5** Build `scripts/setup_database.py` to automate schema creation

### Phase 3: Synthetic Healthcare Claims Data Generation (Days 4–5)
**Owner:** Backend & DB (`feature/backend-db`)
- [ ] **3.1** Build `database/seed_data.py` with fixed random seed for reproducibility
- [ ] **3.2** Generate realistic reference data: 5,000 patients, 100 providers, 15 payers
- [ ] **3.3** Generate 20,000 claims, 35,000 claim lines, 15,000 payments, 5,000 denials, 8,000 adjustments
- [ ] **3.4** Include realistic CPT codes, ICD-10 codes, CARC denial codes, and financial consistency
- [ ] **3.5** Build `database/validate_data.py` and `scripts/generate_data.py` to verify counts, nulls, duplicates, and FK integrity

### Phase 4: Connect Python to PostgreSQL (Day 6)
**Owner:** Backend & DB (`feature/backend-db`)
- [ ] **4.1** Implement `database/connection.py` using SQLAlchemy + `psycopg`
- [ ] **4.2** Separate admin engine (for seeding) and read-only engine (for chatbot)
- [ ] **4.3** Implement `services/query_service.py` with query timeout and row limits
- [ ] **4.4** Write `tests/test_database.py` to verify connectivity and read-only permissions

### Phase 5: Connect Python to Ollama & Test Local LLM Inference (Day 7)
**Owner:** Frontend & AI (`feature/frontend-ai`)
- [ ] **5.1** Implement `ai/ollama_client.py` using the `ollama` Python SDK
- [ ] **5.2** Make model name, host, and temperature configurable via `.env` and `config.py`
- [ ] **5.3** Test basic prompt/response inference and error handling when Ollama is offline

### Phase 6: Build the Natural-Language-to-SQL Generator (Days 8–9)
**Owner:** Frontend & AI (`feature/frontend-ai`)
- [ ] **6.1** Create `ai/schema_context.py` to format table/column/FK definitions for the LLM
- [ ] **6.2** Create `ai/prompts.py` with explicit RCM metric definitions (denial rate, claim vs line count, no double-counting)
- [ ] **6.3** Implement `ai/sql_generator.py` to send schema + question to Ollama and extract clean SQL
- [ ] **6.4** Log and inspect raw prompts and generated SQL before execution

### Phase 7: Implement SQL Validation & Secure Query Execution (Days 10–11)
**Owner:** Both (`ai/sql_validator.py` by Frontend & AI; `services/metrics_service.py` by Backend & DB)
- [ ] **7.1** Implement `ai/sql_validator.py` using `sqlglot` AST parsing
- [ ] **7.2** Enforce `SELECT`-only, reject DML/DDL (`INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE`)
- [ ] **7.3** Reject multiple statements, system catalog access (`pg_catalog`, `information_schema`), and enforce row `LIMIT`
- [ ] **7.4** Write `tests/test_sql_validator.py` covering valid queries and SQL injection/write attempts
- [ ] **7.5** Integrate validator with `services/query_service.py` and `services/metrics_service.py`

### Phase 8: Generate Natural-Language Explanations from Query Results (Day 12)
**Owner:** Frontend & AI (`feature/frontend-ai`)
- [ ] **8.1** Implement `ai/answer_generator.py` to convert SQL results + original question into plain English
- [ ] **8.2** Handle empty results, single-value metrics, and multi-row tables cleanly
- [ ] **8.3** Prevent hallucination by instructing the LLM to cite only returned rows

### Phase 9: Build the Streamlit Chatbot Interface (Days 13–14)
**Owner:** Frontend & AI (`feature/frontend-ai`)
- [ ] **9.1** Implement `services/chatbot_service.py` orchestrating Question → SQL → Validate → Execute → Explain
- [ ] **9.2** Build `ui/components.py` (status badges for DB & Ollama model, example questions, expandable SQL block)
- [ ] **9.3** Build `app.py` with `ZestRCM AI` title, chat input, result DataFrame display, and execution status

### Phase 10: Conversation History, CSV Export & Error Handling (Days 15–16)
**Owner:** Frontend & AI (`feature/frontend-ai`)
- [ ] **10.1** Add persistent Streamlit session conversation history and "Clear conversation" button
- [ ] **10.2** Add one-click CSV export for query result tables
- [ ] **10.3** Add graceful error handling & retry/feedback for invalid SQL or DB timeouts
- [ ] **10.4** Add structured logging across `ai/`, `services/`, and `database/`

### Phase 11: Test Chatbot with 30 Healthcare RCM Questions (Days 17–18)
**Owner:** Both
- [ ] **11.1** Curate 30 healthcare RCM test questions (volume, financials, denials, payers, providers, trends)
- [ ] **11.2** Write `tests/test_chatbot.py` and run end-to-end verification
- [ ] **11.3** Tune prompts/schema context for any miscalculated metrics or SQL edge cases

### Phase 12: Document Architecture & Deployment Process (Days 19–20)
**Owner:** Both
- [ ] **12.1** Finalize `README.md` with setup, architecture diagram, and screenshots/examples
- [ ] **12.2** Document how to swap Ollama models and extend into a SaaS architecture
- [ ] **12.3** Final PR merge to `main` and tag `v1.0.0`

---

## Daily Status Tracker

> Update this table at the end of each day before pushing to your branch.

| Date | Day | Branch | Member | Phase / Subtask | Status | Notes / Blockers |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-05 | Day 1 | `main` / `feature/frontend-ai` | Rohit | Repo init, branches, `PROJECT_PLAN.md`, `CONTRIBUTING.md`, Phase 1 setup | In Progress | Setting up venv & Ollama `qwen3.5:4b` |
| 2026-12-06 | Day 2 | `feature/backend-db` | Backend & DB | Fast-track SQLite migration: download Kaggle dataset, create `synthetic_claims` in `sqlite.db` | Done | 1,000 rows loaded into `sqlite.db`; CSV saved to `data/claim_data.csv` |
| 2026-12-08 | Day 3 | `feature/backend-db` | Both | Phases 4–11 (SQLite fast-track): DB connection, Ollama + Text-to-SQL + retry, SQLGlot validator, RCM metrics service, Streamlit KPI & chat UI, 30 RCM benchmark tests | Done | All modules implemented and verified locally |
| 2026-12-09 | Day 4 | `feature/backend-db` | Backend & DB | Finalize backend/DB (`seed_data.py`, `validate_data.py`, `generate_data.py`, Postgres schema/metrics support) & switch default LLM to `LiquidAI/lfm2.5-1.2b-instruct:latest` | Done | Ready for local run & PR merge |
