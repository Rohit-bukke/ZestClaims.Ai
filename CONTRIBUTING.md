# Contributing to ZestClaims.Ai

Welcome to **ZestRCM AI**! This guide defines how our two-person team collaborates in a single repository using separate feature branches while ensuring both members understand the entire end-to-end workflow.

---

## 1. Branching Strategy

We maintain **one shared repository** (`https://github.com/Rohit-bukke/Project_ZestRC`) with three primary branches:

| Branch | Purpose | Owner |
| :--- | :--- | :--- |
| `main` | Stable integration branch. Only tested, reviewed code is merged here. | Both (via PR) |
| `feature/frontend-ai` | Frontend (Streamlit UI) & AI Integration (Ollama, Prompts, SQLGen, SQLValidator, AnswerGen) | **Frontend** (Frontend & AI) |
| `feature/backend-db` | Backend Services & Database (PostgreSQL schema, Faker seeding, DB connection, Query & Metrics services) | **Backend** (Backend & DB) |

### Daily Git Workflow

1. **Start of Day — Sync with `main`:**
   ```bash
   git checkout main
   git pull origin main
   git checkout <your-branch>
   git merge main
   ```
2. **Work in Small, Phased Commits:**
   Commit after each completed subtask with clear messages:
   ```bash
   git add .
   git commit -m "Phase 1: add requirements.txt and verify Ollama setup"
   git push origin <your-branch>
   ```
3. **End of Phase — Open a Pull Request:**
   - Push your branch to GitHub.
   - Open a Pull Request into `main`.
   - The other team member reviews the PR so **both of you understand the full architecture** (Backend/DB + AI/Frontend).
   - Merge into `main` once verified.

---

## 2. Module Ownership

| Folder / File | Owner | Description |
| :--- | :--- | :--- |
| `app.py`, `ui/` | Frontend & AI | Streamlit chat interface, UI components, CSV export, session state |
| `ai/` | Frontend & AI | `ollama_client.py`, `schema_context.py`, `sql_generator.py`, `sql_validator.py`, `answer_generator.py`, `prompts.py` |
| `database/` | Backend & DB | `schema.sql`, `connection.py`, `seed_data.py`, `validate_data.py` |
| `scripts/` | Backend & DB | `setup_database.py`, `generate_data.py` |
| `services/` | Shared (Coordinated) | `query_service.py` & `metrics_service.py` (Backend/DB), `chatbot_service.py` (Frontend & AI) |
| `config.py`, `.env.example`, `requirements.txt` | Shared | Both update carefully via PRs |
| `tests/` | Both | Unit & integration tests for owned modules |

---

## 3. Tasks to Be Implemented

All 12 phases, timelines, subtasks, and daily progress are tracked in [PROJECT_PLAN.md](PROJECT_PLAN.md).

### Summary of Open Tasks by Owner

#### Frontend & AI Integration (`feature/frontend-ai`)
- [ ] **Phase 1:** Local Python venv & Ollama (`qwen3.5:4b`) setup
- [ ] **Phase 5:** `ai/ollama_client.py` — Connect Python to Ollama & test inference
- [ ] **Phase 6:** `ai/schema_context.py`, `ai/prompts.py`, `ai/sql_generator.py` — Text-to-SQL generation
- [ ] **Phase 7:** `ai/sql_validator.py` — SQLGlot AST validation (SELECT-only, no system catalogs, row limits)
- [ ] **Phase 8:** `ai/answer_generator.py` — Natural-language explanation from SQL results
- [ ] **Phase 9:** `app.py`, `ui/components.py`, `services/chatbot_service.py` — Streamlit Chat UI
- [ ] **Phase 10:** Conversation history, CSV export, error handling & logging
- [ ] **Phase 11 & 12:** 30-question RCM evaluation & final documentation

#### Backend & Database (`feature/backend-db`)
- [ ] **Phase 2:** `database/schema.sql`, `scripts/setup_database.py` — Create `zestrcm_ai` DB, 7 tables, FKs, indexes, read-only user
- [ ] **Phase 3:** `database/seed_data.py`, `database/validate_data.py`, `scripts/generate_data.py` — Generate & validate synthetic dataset (20k claims, etc.)
- [ ] **Phase 4:** `database/connection.py`, `services/query_service.py` — SQLAlchemy + psycopg connection & safe read-only execution
- [ ] **Phase 7 (Backend support):** `services/metrics_service.py` — Explicit RCM metric definitions & query timeout enforcement
- [ ] **Phase 11 & 12:** Database performance verification, `tests/test_database.py`, & deployment docs

---

## 4. Development Rules

1. **No Paid APIs:** Use local Ollama only. Never add OpenAI, Anthropic, or Gemini SDKs.
2. **Synthetic Data Only:** Never commit or use real patient data.
3. **Never Execute Unvalidated SQL:** Every LLM-generated query must pass `sql_validator.py` before reaching PostgreSQL.
4. **Update Daily Status:** Update your task status in `PROJECT_PLAN.md` at the end of each work session.
