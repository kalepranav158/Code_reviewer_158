# 02 --- High-Level Design (HLD)

## 1. Architecture summary

Use a modular monolith with explicit domain and infrastructure
boundaries. The first release is small enough that microservices would
add operational overhead without clear benefit. Internal interfaces must
permit later extraction of workers or engines.

## 2. Logical architecture

``` mermaid
flowchart TD
    U[Developer] --> FE[React Web Client]
    FE --> API[FastAPI API Layer]
    API --> AUTH[Authentication and Authorization]
    API --> ING[Ingestion Services]
    ING --> CODE[Code Preprocessor]
    ING --> RULE[Rule Parser and Normalizer]
    API --> Q[Job Queue]
    Q --> ORCH[Review Orchestrator]
    ORCH --> STATIC[Static Analysis Engine]
    ORCH --> CUSTOM[Custom Rule Engine]
    ORCH --> SEC[Security Analysis Engine]
    ORCH --> AI[AI Reasoning Engine]
    STATIC --> AGG[Finding Aggregator and Validator]
    CUSTOM --> AGG
    SEC --> AGG
    AI --> AGG
    AGG --> REPORT[Report Service]
    REPORT --> DB[(PostgreSQL)]
    ING --> STORE[(File/Object Storage)]
    API --> REDIS[(Redis Cache/Queue)]
    FE --> API
```

## 3. Architectural layers

### Presentation

React + TypeScript. Responsible for upload, review configuration,
progress, findings and feedback. It must not contain review business
logic.

### API

FastAPI routes, request/response schemas, authentication dependencies,
authorization checks, rate limiting and orchestration of application
services.

### Application services

Use-case coordination: create review, attach code, attach rules, start
review, retrieve report and record feedback.

### Domain

Core entities and policies: Review, CodeFile, Rule, RuleSetSnapshot,
Finding, EngineResult and ReviewStatus. Domain logic must not depend on
FastAPI, SQLAlchemy, LangGraph or a specific LLM SDK.

### Analysis

Independent adapters for static analysis, security tools, custom rules
and AI reasoning.

### Orchestration

Coordinates the review lifecycle, engine execution, partial failure
handling, retries, aggregation and report finalization. LangGraph may
implement this workflow; do not use it for simple CRUD or deterministic
utility functions.

### Infrastructure

PostgreSQL repositories, file storage, queue, cache, LLM provider
adapters, static tool subprocess adapters, logging and telemetry.

## 4. Component responsibilities

  -----------------------------------------------------------------------
  Component               Owns                    Must not own
  ----------------------- ----------------------- -----------------------
  API                     HTTP contract and       Analysis implementation
                          access checks           

  Code ingestion          Safe file validation    LLM review
                          and normalization       

  Rule ingestion          Parse and normalize     Source-code mutation
                          rule definitions        

  Static engine           Deterministic checks    Subjective business
                                                  interpretation

  Custom rule engine      Evaluate canonical      Authentication
                          rules                   

  Security engine         Security-specific       Report persistence
                          checks                  

  AI engine               Contextual reasoning    Arbitrary tool
                                                  execution

  Orchestrator            Workflow and state      UI concerns
                          transitions             

  Aggregator              Normalize, validate and Invent evidence
                          deduplicate findings    

  Repository layer        Persistence             Business policy

  Report service          Stable report           Re-running analysis
                          representation          
  -----------------------------------------------------------------------

## 5. Main data flow

1.  Client creates a review.
2.  Client uploads code and rules.
3.  API validates ownership and input limits.
4.  Ingestion services store original artifacts and produce normalized
    representations.
5.  Rule parser creates a versioned rule-set snapshot.
6.  Client starts review; API queues an idempotent job.
7.  Orchestrator schedules applicable engines.
8.  Engines return normalized EngineResult objects.
9.  Aggregator validates source locations, maps rules, deduplicates and
    assigns status.
10. Report service persists results and marks review completed,
    partially completed or failed.
11. Client retrieves status and findings.

## 6. Execution model

-   Request/response APIs handle short operations.
-   Review analysis is a background job.
-   Each engine has timeout and resource limits.
-   Independent engines can run concurrently.
-   Engine results are persisted or checkpointed so a retry does not
    repeat completed expensive work unnecessarily.
-   Queue implementation is hidden behind a task-submission interface.

## 7. Scalability strategy

-   Start with one backend application and one worker process.
-   Add worker concurrency before considering service decomposition.
-   Partition large projects into file or dependency-aware analysis
    units.
-   Use bounded concurrency for LLM and static-analysis tasks.
-   Cache deterministic results using content hash + tool version +
    configuration hash.
-   Keep API instances stateless and store workflow state externally.
-   Use object storage behind a storage interface when local storage is
    no longer appropriate.
-   Introduce tenant-aware quotas and fairness controls before
    multi-tenant scale.

## 8. Architecture decisions (ADRs)

### ADR-001: Modular monolith

Decision: modular monolith initially. Reason: simplest reliable path for
a small initial product while preserving clear boundaries. Revisit when
independent scaling, ownership or release cadence justifies service
extraction.

### ADR-002: Deterministic checks before LLM reasoning

Decision: use parsers and static tools for deterministic checks; use LLM
for contextual reasoning. Reason: lower cost, more repeatable results
and reduced hallucination exposure.

### ADR-003: Background review processing

Decision: review execution is asynchronous. Reason: LLM and static
analysis can exceed normal HTTP request duration.

### ADR-004: Provider abstraction

Decision: isolate LLM provider SDK behind an interface. Reason: provider
changes, model routing, testing and local model support.

### ADR-005: PostgreSQL as source of truth

Decision: persist review metadata, rule snapshots and findings in
PostgreSQL. Reason: transactional integrity, relational querying and
JSONB support.

## 9. Key trade-offs

-   LangGraph adds stateful orchestration capability but also dependency
    and operational complexity. Keep graph nodes thin and testable.
-   Natural-language rules are flexible but ambiguous. Preserve original
    text and expose interpretation confidence.
-   Parallel analysis reduces latency but increases resource use and
    provider rate-limit pressure. Apply bounded concurrency.
-   Repository context improves reasoning but increases token cost. Use
    staged context selection rather than sending all files.

## 10. Quality attributes to verify

Reliability, security, traceability, explainability, performance,
maintainability, extensibility and reproducibility must be verified by
tests and operational metrics, not merely asserted in documentation.
