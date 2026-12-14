# 12 --- Implementation Roadmap (Deployment Excluded)

## Guiding principle

Complete and review SRS, HLD and LLD before feature implementation.
Build vertical slices that produce a working end-to-end result early,
then strengthen quality and scale.

## Phase 0 --- Requirement discovery

Tasks: - Confirm supported languages and file formats. - Define maximum
input limits. - Define rule categories and severity. - Define finding
schema and report expectations. - Confirm authentication and data
retention assumptions. Deliverables: approved SRS, assumptions register
and acceptance criteria. Exit: no unresolved ambiguity that blocks HLD.

## Phase 1 --- HLD

Tasks: - Confirm modular-monolith boundaries. - Define component diagram
and data flow. - Choose sync/async boundaries. - Define storage, queue,
database and LLM abstractions. - Record ADRs and security trust
boundaries. Deliverables: HLD and ADR register. Exit: architecture
review accepted.

## Phase 2 --- LLD

Tasks: - Domain entities and state transitions. - Pydantic input/output
models. - Rule canonical schema. - Finding canonical schema. - Database
ERD and migrations plan. - API contracts. - Engine interfaces and
workflow state. - Error and retry policies. Deliverables: LLD, API spec,
DB spec and test plan. Exit: interfaces are implementable without major
unresolved decisions.

## Phase 3 --- Repository and backend foundation

Tasks: - Create project structure. - Configure FastAPI and settings. -
Add structured logging and exception handling. - Add PostgreSQL
connection and Alembic. - Add repository interfaces and health
endpoint. - Add test and lint configuration. Deliverables: runnable
backend foundation with automated checks. Exit: health endpoint,
database connection and CI-style local checks pass.

## Phase 4 --- Code and rule ingestion

Tasks: - Implement upload validation. - Implement safe ZIP
inspection/extraction. - Implement language detection. - Implement
content hashing and metadata. - Implement JSON/YAML parsing and
natural-language rule ingestion. - Normalize and persist rule snapshots.
Deliverables: tested ingestion services and API endpoints. Exit:
accepted/rejected inputs are explicit and safely handled.

## Phase 5 --- Deterministic analysis

Tasks: - Implement Python AST adapter. - Integrate Ruff and Bandit. -
Implement custom rule evaluator for selected deterministic rules. -
Normalize scanner output to EngineResult. Deliverables: independent
deterministic engines. Exit: fixture tests demonstrate source locations
and expected findings.

## Phase 6 --- AI reasoning

Tasks: - Implement LLM provider interface. - Implement prompt templates
and context selection. - Add structured output schema. - Add validation
and bounded repair behavior. - Add timeout, rate-limit and token budget
controls. - Add prompt-injection regression tests. Deliverables: AI
engine with traceable metadata. Exit: malformed or unsupported outputs
cannot enter persisted findings.

## Phase 7 --- Orchestration and report

Tasks: - Implement review lifecycle. - Add queue and worker
abstraction. - Implement LangGraph workflow. - Add bounded parallel
execution. - Add partial failure handling and idempotency. - Implement
aggregation, deduplication and report generation. Deliverables: complete
asynchronous review pipeline. Exit: end-to-end review passes with mixed
engine outcomes.

## Phase 8 --- Frontend

Tasks: - Upload code and rules. - Configure review. - Display status and
engine progress. - Display findings with file/line references. - Filter
findings and show evidence/remediation. - Submit feedback and view
history. Deliverables: usable web application. Exit: user can complete
the MVP workflow without API tooling.

## Phase 9 --- Quality, security and scale hardening

Tasks: - Expand benchmark. - Run security tests and dependency checks. -
Add resource limits and rate limits. - Optimize database indexes based
on query plans. - Add caching for deterministic analysis. - Test worker
concurrency and provider throttling. - Add observability and recovery
procedures. Deliverables: production-ready application package and
quality report. Exit: documented acceptance gates pass.

## Phase 10 --- Deployment preparation (not deployment)

Tasks: - Validate environment configuration. - Provide container/build
artifacts if required. - Document deployment prerequisites and
operational settings. - Document backups, migrations, secrets and
monitoring. - Perform a release-readiness review. Deliverables:
deployment-ready artifacts and runbook. No actual deployment is
included.

## Recommended implementation order

1.  Backend foundation.
2.  Ingestion and rule normalization.
3.  Static and custom rule engines.
4.  AI reasoning engine.
5.  Orchestration and persistence.
6.  Reporting APIs.
7.  Frontend.
8.  Evaluation and hardening.

## Change control

Any material architecture change must update the relevant document and
ADR before implementation. Keep docs synchronized with actual interfaces
and behavior.
