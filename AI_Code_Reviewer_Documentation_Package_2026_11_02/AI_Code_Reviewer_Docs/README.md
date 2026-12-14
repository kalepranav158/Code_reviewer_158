# AI Code Reviewer --- Technical Documentation

## Purpose

This directory is the engineering source of truth for designing and
implementing a deployable, extensible AI Code Reviewer. The initial
problem accepts a source-code input of approximately 100 lines and a
user-provided rule file containing coding standards, security rules,
best practices, and review criteria.

The design must not be limited to 100 lines. It should support growth
toward multi-file projects and larger repositories without requiring a
fundamental redesign.

## Documentation map

1.  `01_REQUIREMENTS_SRS.md` --- scope, actors, functional and
    non-functional requirements, acceptance criteria.
2.  `02_HLD_ARCHITECTURE.md` --- architecture, components, boundaries,
    data flow, decisions and scalability.
3.  `03_LLD_COMPONENT_DESIGN.md` --- internal module design, interfaces,
    domain objects and error handling.
4.  `04_CODE_INGESTION.md` --- source upload, validation, language
    detection, normalization and storage.
5.  `05_RULE_ENGINE.md` --- rule formats, canonical schema, parsing,
    normalization, versioning and evaluation.
6.  `06_ANALYSIS_ENGINES.md` --- static, security, custom-rule and AI
    reasoning engines.
7.  `07_AI_ORCHESTRATION.md` --- LangGraph workflow, state, parallel
    execution, retries and aggregation.
8.  `08_DATABASE_DESIGN.md` --- relational model, tables, indexes and
    persistence strategy.
9.  `09_API_SPECIFICATION.md` --- REST API contracts and response
    conventions.
10. `10_SECURITY_DESIGN.md` --- threat model and controls for uploads,
    source code, LLMs and data.
11. `11_TESTING_EVALUATION.md` --- test strategy, benchmark design and
    quality metrics.
12. `12_IMPLEMENTATION_ROADMAP.md` --- phased implementation and exit
    criteria.
13. `13_CLAUDE_IMPLEMENTATION_PROMPT.md` --- master prompt for Claude.
14. `14_OVERVIEW.md` --- consolidated system overview and implementation
    guide.

## Baseline architectural decisions

-   Backend: Python + FastAPI.
-   Initial architecture: modular monolith with explicit internal module
    boundaries.
-   AI workflow orchestration: LangGraph, only where stateful
    orchestration is useful.
-   Persistence: PostgreSQL.
-   Background execution: task queue abstraction; Celery + Redis is the
    proposed first implementation when asynchronous processing is
    introduced.
-   Static analysis: language-specific parsers and tools; Python-first
    MVP may use `ast`, Ruff and Bandit.
-   LLM: provider abstraction; cloud API is the default MVP assumption,
    with local/hybrid providers kept possible.
-   Frontend: React + TypeScript, implemented after backend contracts
    stabilize.
-   Deployment is deliberately outside the current project scope.
    Produce deployment-ready code and configuration, but do not deploy.

## How to use these documents

Read `14_OVERVIEW.md` first for orientation, then read the SRS, HLD and
LLD. Read component specifications before implementing the corresponding
component. Treat the requirements and architecture decisions as binding
unless explicitly marked `TBD` or `ASSUMPTION`.

## Important implementation rules

-   Do not send an entire repository to an LLM by default.
-   Do not use an LLM for deterministic checks that a parser or
    static-analysis tool can perform reliably.
-   Treat source code and uploaded rule files as untrusted data.
-   Never execute uploaded source code as part of ordinary review.
-   Every finding must be traceable to a file, line range, rule or
    analysis source, and evidence.
-   Distinguish confirmed violations from potential issues and
    subjective recommendations.
-   Validate LLM output against schemas and actual source locations.
-   Preserve rule versions and review snapshots for reproducibility.
-   Keep business logic independent of FastAPI, database and
    LLM-provider implementations.
-   Do not introduce microservices prematurely.
