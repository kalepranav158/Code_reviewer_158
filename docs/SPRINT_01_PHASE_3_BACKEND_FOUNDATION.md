# Sprint 1 — Phase 3: Repository & Backend Foundation

## 1. Expected Deliverables (`12_IMPLEMENTATION_ROADMAP.md`)
- Create modular-monolith `backend/app/` package structure (`api`, `core`, `domain`, `application`, `ingestion`, `analysis`, `orchestration`, `reporting`, `infrastructure`, `workers`).
- Configure FastAPI application and Pydantic settings (`.env.example` with placeholders only, including Ollama Qwen config).
- Add structured logging (with correlation IDs) and typed exception handling mapped to standard HTTP error envelopes.
- Add PostgreSQL connection (SQLAlchemy 2.0) and Alembic migration setup with core schema (`users`, `reviews`, `code_files`, `rule_sets`, `rule_set_versions`, `engine_runs`, `findings`, `finding_feedback`).
- Add domain entities, enums, and repository interfaces (`Protocol`s) independent of FastAPI/SQLAlchemy.
- Add `GET /api/v1/health` (and `/health`) endpoint.
- Add `pytest` and `ruff` configuration and baseline unit/integration tests.

## 2. Implementation Status
- [x] Git repository initialized and connected to `https://github.com/kalepranav158/Code_reviewer_158.git`
- [x] `backend/pyproject.toml`, `backend/.env.example`, `.gitignore` (Docker deferred to deployment prep)
- [x] Core config (`app/core/config.py`), structured JSON logging (`app/core/logging.py`), typed exceptions (`app/core/exceptions.py`)
- [x] Domain enums (`app/domain/enums.py`), entities & lifecycle state machine (`app/domain/entities.py`), port protocols (`app/domain/interfaces.py`)
- [x] SQLAlchemy ORM models (`app/infrastructure/database/models.py`), session (`session.py`), `SqlAlchemyReviewRepository` (`repository.py`)
- [x] Alembic configuration (`alembic.ini`, `alembic/env.py`, `alembic/versions/0001_initial_schema.py`)
- [x] FastAPI app factory, correlation-ID middleware, error envelope handlers, and `/health` + `/api/v1/health` (`app/main.py`, `app/api/routes/health.py`, `app/api/schemas/common.py`)
- [x] Unit & integration tests (`tests/test_domain_review.py`, `tests/test_health_and_errors.py`, `tests/test_repository.py`)

## 3. Verification Results
- `backend\.venv\Scripts\ruff.exe check app tests`: **All checks passed (0 errors)**
- `backend\.venv\Scripts\pytest.exe -v`: **6 passed** (`test_review_valid_lifecycle_transitions`, `test_review_invalid_transition_raises`, `test_review_failed_can_retry`, `test_health_endpoint_ok`, `test_error_envelope_format`, `test_repository_create_get_list_and_save_findings`)

## 4. Notes & Decisions
- Authentication is deferred to the final phase (`reviews.owner_id` is nullable).
- Ollama is configured as the default local LLM provider (`OLLAMA_BASE_URL=http://localhost:11434`, `OLLAMA_MODEL=qwen2.5:3b`; `qwen2.5:0.5b` is also available locally).
- `feedback_type` includes `fixed` (`useful`, `incorrect`, `duplicate`, `accepted`, `fixed`).
- `findings.code_file_id` and `findings.rule_key` are nullable to support project-wide or general findings.
