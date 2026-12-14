# AI Code Reviewer — Engineering & Sprint Tracking

This folder tracks the phase-by-phase implementation of the **AI Code Reviewer**, recording what is expected, what has been implemented, architectural decisions, and verification results for every sprint.

## Confirmed Project Decisions
- **Architecture**: Modular monolith (`backend/app/`) with strict domain/infrastructure separation.
- **Database**: PostgreSQL (SQLAlchemy + Alembic) as source of truth.
- **LLM (Local Dev)**: Ollama using a light Qwen model (`qwen2.5:3b` default, `qwen2.5:0.5b` supported) behind an `LLMProvider` abstraction.
- **Authentication**: Deferred to the final phase (reviews operate without auth enforcement in MVP).
- **Feedback Types**: `useful`, `incorrect`, `duplicate`, `accepted`, `fixed` (aligned with `09_API_SPECIFICATION.md`).
- **Repository**: Connected to `https://github.com/kalepranav158/Code_reviewer_158.git`.

## Sprint / Phase Index

| Sprint | Phase | Scope | Status | Document |
| :--- | :--- | :--- | :--- | :--- |
| Sprint 1 | Phase 3 | Repository & Backend Foundation | Completed | [SPRINT_01_PHASE_3_BACKEND_FOUNDATION.md](./SPRINT_01_PHASE_3_BACKEND_FOUNDATION.md) |
| Sprint 2 | Phase 4 | Code & Rule Ingestion | Completed | [SPRINT_02_PHASE_4_INGESTION.md](./SPRINT_02_PHASE_4_INGESTION.md) |
| Sprint 3 | Phase 5 | Deterministic Analysis Engines | Next | — |
| Sprint 4 | Phase 6 | AI Reasoning Engine (Ollama Qwen) | Planned | — |
| Sprint 5 | Phase 7 | LangGraph Orchestration & Reports | Planned | — |
| Sprint 6 | Phase 8 | React + TypeScript Frontend | Planned | — |
| Sprint 7 | Phase 9 | Quality, Security & Scale Hardening | Planned | — |
| Sprint 8 | Phase 10+ | Authentication & Deployment Prep | Planned | — |
