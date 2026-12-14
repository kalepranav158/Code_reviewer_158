# 03 --- Low-Level Design (LLD)

## 1. Design principles

-   Domain-first typed models.
-   Dependency inversion: domain and application layers depend on
    interfaces, not concrete infrastructure.
-   Explicit input/output contracts for every engine.
-   No hidden global mutable state.
-   Deterministic components should be pure where practical.
-   All external calls have timeouts and bounded retries.
-   Preserve provenance for every finding.

## 2. Suggested package layout

``` text
backend/
  app/
    main.py
    api/
      routes/
      schemas/
      dependencies.py
    core/
      config.py
      logging.py
      exceptions.py
      security.py
    domain/
      entities/
      enums.py
      value_objects/
      interfaces/
    application/
      use_cases/
      services/
    ingestion/
      code/
      rules/
    analysis/
      static_analysis/
      custom_rules/
      security/
      ai/
    orchestration/
      graph.py
      nodes.py
      state.py
    reporting/
    infrastructure/
      database/
      storage/
      queue/
      llm/
      tools/
    workers/
  tests/
```

## 3. Core domain objects

### Review

Fields: `id`, `owner_id`, `project_name`, `status`, `created_at`,
`started_at`, `completed_at`, `rule_snapshot_id`, `configuration`,
`failure_summary`.

Statuses: `created`, `uploading`, `queued`, `running`, `completed`,
`partially_completed`, `failed`, `cancelled`.

### CodeFile

Fields: `id`, `review_id`, `relative_path`, `language`,
`content_reference`, `content_hash`, `byte_size`, `line_count`,
`encoding`, `metadata`.

### Rule

Fields: `id`, `rule_set_id`, `external_rule_key`, `title`,
`description`, `category`, `severity`, `detection_method`, `scope`,
`enabled`, `original_text`, `normalized_definition`, `confidence`,
`version`.

### Finding

Fields: `id`, `review_id`, `file_id`, `rule_id` (nullable for general
findings), `title`, `description`, `severity`, `confidence`,
`finding_type`, `start_line`, `end_line`, `evidence`, `recommendation`,
`engine`, `fingerprint`, `status`.

### EngineResult

Fields: `engine_name`, `status`, `findings`, `duration_ms`, `metadata`,
`errors`, `warnings`.

## 4. Core interfaces (illustrative Python contracts)

``` python
from typing import Protocol, Sequence

class CodeIngestionService(Protocol):
    def ingest(self, upload) -> Sequence["CodeFileInput"]: ...

class RuleParser(Protocol):
    def parse(self, raw_content: str, format: str) -> "RuleParseResult": ...

class AnalysisEngine(Protocol):
    @property
    def name(self) -> str: ...

    def analyze(self, context: "AnalysisContext") -> "EngineResult": ...

class ReviewRepository(Protocol):
    def get(self, review_id: str) -> "Review": ...
    def save(self, review: "Review") -> None: ...

class LLMProvider(Protocol):
    def generate_structured(self, request: "LLMRequest") -> "LLMResponse": ...
```

Actual implementations may be async. Choose a consistent async strategy
at the application boundary; do not mix blocking calls into the event
loop. Blocking static tools can run in a bounded process/thread
executor.

## 5. Module responsibilities

### Code ingestion

-   Validate extension, MIME hint and actual content.
-   Enforce byte, file-count, archive-depth and decompression limits.
-   Reject path traversal and symlink entries.
-   Decode using explicit policy; record decoding failures.
-   Produce normalized relative paths and hashes.

### Rule ingestion

-   Parse JSON/YAML safely.
-   Do not instantiate arbitrary YAML objects.
-   Preserve original text.
-   Normalize to canonical schema.
-   Record parse warnings and ambiguous rules.

### Analysis engine

-   Accept immutable AnalysisContext.
-   Return EngineResult.
-   Never persist directly.
-   Never mutate uploaded source.
-   Identify its tool/model version and configuration.

### Aggregator

-   Validate file references and line ranges.
-   Normalize severity and finding types.
-   Deduplicate using a stable fingerprint plus contextual comparison.
-   Preserve conflicting evidence rather than silently discarding it.
-   Mark unverified LLM claims as potential issues.

## 6. Error model

Use typed application errors: - `InvalidUploadError` -
`UnsupportedLanguageError` - `RuleParseError` - `RuleValidationError` -
`ReviewNotFoundError` - `AccessDeniedError` - `EngineTimeoutError` -
`ProviderRateLimitError` - `ProviderUnavailableError` -
`ResultValidationError`

HTTP mapping belongs in the API layer. Do not leak stack traces or
secrets to clients.

## 7. Configuration

Use validated settings loaded from environment variables or a secret
manager. Provide `.env.example` with placeholders only. Validate
required settings at startup. Do not commit API keys.

## 8. Logging and tracing

Log correlation ID, review ID, engine name, status, duration and error
category. Avoid raw code, full prompts, secrets and personal data in
ordinary logs. Use structured logs and trace spans around provider and
engine calls.

## 9. Definition of done for a component

-   Public interface documented.
-   Input/output schemas validated.
-   Unit tests cover normal, invalid and failure paths.
-   No infrastructure leakage into domain logic.
-   Timeouts and resource limits are defined.
-   Logs include correlation metadata but not sensitive source content.
