# 14 --- AI Code Reviewer: Project Overview and Implementation Guide

## 1. Executive overview

AI Code Reviewer is a rule-driven, AI-assisted software quality system.
It accepts source code and a user-provided rule file, evaluates the code
through deterministic and reasoning-based analysis engines, and returns
a structured report with evidence, severity, confidence and remediation
guidance.

The initial use case is approximately 100 lines of code. The system is
intentionally designed to grow toward multi-file projects and larger
repositories.

## 2. Problem and solution

A conventional LLM-only reviewer can be inconsistent, expensive and
prone to unsupported claims. A static-only reviewer cannot understand
every contextual or project-specific requirement.

This design combines: - Static analysis for deterministic syntax, style
and known patterns. - Custom rule evaluation for user-defined
criteria. - Security scanning for common vulnerability patterns. - LLM
reasoning for contextual logic, design and natural-language rules. -
Aggregation and validation to produce consistent, traceable findings.

## 3. High-level architecture

``` mermaid
flowchart TB
  USER[Developer] --> UI[React + TypeScript]
  UI --> API[FastAPI]
  API --> ING[Code and Rule Ingestion]
  ING --> DB[(PostgreSQL)]
  API --> QUEUE[Background Queue]
  QUEUE --> ORCH[LangGraph Review Orchestrator]
  ORCH --> S1[Static Analysis]
  ORCH --> S2[Custom Rule Engine]
  ORCH --> S3[Security Engine]
  ORCH --> S4[AI Reasoning Engine]
  S1 --> AGG[Finding Validation and Aggregation]
  S2 --> AGG
  S3 --> AGG
  S4 --> AGG
  AGG --> REPORT[Report Service]
  REPORT --> DB
  REPORT --> UI
```

## 4. Technology stack and rationale

  -----------------------------------------------------------------------
  Concern                 Technology              Rationale
  ----------------------- ----------------------- -----------------------
  Frontend                React + TypeScript      Component-driven
                                                  interface and typed
                                                  client

  API                     FastAPI                 Python ecosystem,
                                                  validation and OpenAPI

  Domain validation       Pydantic                Typed schemas and
                                                  boundary validation

  Orchestration           LangGraph               Stateful workflow,
                                                  retries and branching

  Static analysis         AST, Ruff, Bandit       Deterministic
                          initially               language-aware checks

  LLM                     Provider abstraction;   Reasoning capability
                          cloud API initially     and provider
                                                  flexibility

  Database                PostgreSQL              Transactional
                                                  relational persistence
                                                  and JSONB

  Queue/cache             Celery + Redis proposed Background work and
                                                  coordination

  ORM/migrations          SQLAlchemy + Alembic    Persistence and schema
                          proposed                evolution

  Tests                   Pytest                  Unit and integration
                                                  testing

  Observability           Structured              Correlation and
                          logging/OpenTelemetry   diagnostics
  -----------------------------------------------------------------------

Exact versions and provider choice must be pinned/recorded during
implementation. These are proposed defaults, not immutable requirements.

## 5. Core user journey

1.  Developer creates a review.
2.  Developer uploads source code.
3.  Developer uploads coding rules.
4.  System validates files and normalizes rules.
5.  Developer starts the review.
6.  Background workflow invokes applicable engines.
7.  Results are validated, merged and deduplicated.
8.  Report is persisted.
9.  Developer views findings, evidence and recommendations.
10. Developer can submit feedback.

## 6. Core components

### Code ingestion

Safely accepts files, validates and normalizes paths, detects language,
hashes content and prepares analysis inputs. Never executes source code.

### Rule engine

Parses structured or natural-language rule files into a canonical
versioned representation. Detects ambiguity and conflicts. Routes rules
to appropriate analysis engines.

### Static analysis engine

Runs syntax and deterministic checks through parsers and trusted tools.

### Security engine

Runs security-focused scanners and custom checks. Findings remain
candidates until contextual validation where needed.

### AI reasoning engine

Uses bounded, relevant code context and normalized rules to identify
contextual defects and recommendations. Returns strict structured
output.

### Orchestrator

Coordinates engines, parallelism, retries, checkpoints, partial failures
and finalization.

### Finding aggregator

Validates source references, normalizes severity and finding type,
deduplicates carefully and preserves provenance.

### Reporting service

Produces stable JSON reports and feeds the frontend.

## 7. Canonical review lifecycle

`created → uploading → queued → running → completed | partially_completed | failed`

A review may also be `cancelled`. State transitions must be validated.
Retrying a failed job must not accidentally duplicate results.

## 8. Finding model

A finding is not merely a text message. It is a traceable domain record
with: - file and line range, - applicable rule, - severity, -
confidence, - finding type, - evidence, - recommendation, - engine
provenance, - tool/model version.

Finding types: - `confirmed_violation` - `potential_issue` -
`recommendation` - `needs_context`

This distinction is essential for trust and explainability.

## 9. Implementation sequence

1.  Approve requirements and assumptions.
2.  Approve HLD and ADRs.
3.  Finalize LLD, rule schema, finding schema, API and database design.
4.  Scaffold backend and persistence.
5.  Implement code ingestion and rule normalization.
6.  Implement deterministic analysis engines.
7.  Implement AI provider and reasoning engine.
8.  Implement LangGraph orchestration and background processing.
9.  Implement finding aggregation and reports.
10. Implement React frontend.
11. Run benchmark, security, integration and performance tests.
12. Prepare deployment artifacts and runbooks, without deploying.

## 10. Scalability path

### Initial MVP

One backend application, one worker, Python support, small input,
bounded LLM calls and PostgreSQL.

### Intermediate

Multiple files, background queue, bounded parallel analysis, cached
deterministic results, review history and multiple model providers.

### Larger repository support

Syntax-aware file partitioning, dependency/context graph, incremental
analysis by content hash, distributed workers, object storage, tenant
quotas and model routing.

Do not split into microservices until metrics show a need for
independent deployment or scaling.

## 11. Security and privacy principles

-   No execution of uploaded code.
-   Safe archive extraction.
-   Strict input and resource limits.
-   Source and rule files are untrusted.
-   Prompt injection defenses.
-   No secrets in prompts or logs.
-   Authorization on every review resource.
-   Explicit retention and deletion policy.
-   LLM output validation before persistence.

## 12. Quality strategy

Measure precision, recall, F1, false-positive rate, line localization,
rule coverage, review completion rate, latency and token/cost
consumption. Report metrics by language and category. Do not claim
accuracy without a benchmark and human-validated labels.

## 13. Assumptions and decisions to finalize

-   Initial language: Python is the recommended MVP default.
-   Rule formats: JSON/YAML plus TXT/Markdown.
-   LLM: provider API behind an adapter; exact provider/model TBD.
-   Architecture: modular monolith.
-   Authentication: TBD.
-   Upload and archive limits: TBD.
-   Data retention: TBD.
-   Frontend: React + TypeScript.
-   Deployment: explicitly excluded.

## 14. Definition of a successful MVP

A user can upload a Python source file of approximately 100 lines and a
rule file, execute a review, and receive a persisted, validated report
containing findings from deterministic and AI-assisted engines. The
system handles invalid inputs and partial engine failures, does not
execute submitted code, and has automated tests for its critical
behavior.

## 15. How Claude should use this project

Start with the master prompt in `13_CLAUDE_IMPLEMENTATION_PROMPT.md`.
Claude must read all documents, report assumptions and conflicts, and
wait for approval before writing implementation code. Use the SRS as the
requirements baseline, HLD as the architecture baseline, LLD and
component documents as implementation contracts, and the roadmap as the
delivery sequence.
