# 07 --- AI Orchestration and LangGraph Specification

## 1. Goal

Coordinate the review lifecycle, engine execution, retries, partial
failures, result validation and report finalization.

## 2. Workflow

``` mermaid
flowchart TD
  A[Start] --> B[Load Review Snapshot]
  B --> C[Validate Inputs]
  C --> D[Prepare Analysis Context]
  D --> E[Select Applicable Engines]
  E --> F[Run Engines with Bounded Parallelism]
  F --> G[Collect Engine Results]
  G --> H[Validate and Normalize]
  H --> I[Deduplicate and Prioritize]
  I --> J[Persist Findings and Engine Status]
  J --> K[Finalize Review]
```

## 3. Graph state

Recommended typed state: - `review_id` - `correlation_id` -
`review_configuration` - `code_file_refs` - `rule_snapshot_ref` -
`selected_engines` - `engine_results` - `findings` - `warnings` -
`errors` - `started_at` - `completed_at` - `final_status`

Avoid storing large source blobs in graph state. Store references and
load bounded context as needed.

## 4. Nodes

-   `load_review`: retrieve immutable review input snapshot.
-   `validate_inputs`: ensure code and rules are ready.
-   `prepare_context`: build language-aware context bundles.
-   `select_engines`: select engines based on language, rules and
    configuration.
-   `run_static`: invoke static engine.
-   `run_custom_rules`: invoke custom rule engine.
-   `run_security`: invoke security engine.
-   `run_ai`: invoke AI engine with selected context.
-   `aggregate`: combine results.
-   `validate_findings`: validate schema, paths, lines and rule
    references.
-   `persist_results`: save findings and engine statuses.
-   `finalize`: set completed/partial/failed state.

## 5. Parallelism

Independent engines may run concurrently. Apply bounded concurrency at
review, file and provider levels. Respect provider rate limits. Avoid
spawning one task per line or unbounded task per file.

## 6. Failure policy

-   Invalid input: fail before engine execution.
-   Unsupported language: skip unsupported engines and record reason.
-   Static tool timeout: mark that engine timed out; continue other
    engines.
-   LLM rate limit: bounded backoff with jitter; do not retry
    indefinitely.
-   Invalid LLM output: one bounded repair attempt if configured, then
    mark failed.
-   Database failure: do not claim completion; use retry-safe
    persistence.
-   Partial engine success: report `partially_completed` if useful
    results exist and at least one requested engine failed.

## 7. Idempotency and checkpoints

Use review execution ID and engine-specific idempotency keys. Persist
engine completion and result references so retrying orchestration does
not repeat successful expensive work unnecessarily. Define how a
deliberate re-review differs from a retry.

## 8. LangGraph boundaries

Use LangGraph for workflow state and transitions. Keep node functions
thin; delegate business logic to application services. Do not place
database queries, prompt construction and domain policy in a single
graph node.

## 9. Observability

Record node start/end, engine status, duration, retry count, token usage
where provider exposes it, and error category. Never log raw source or
secrets by default.

## 10. Tests

Test success path, each engine failure, mixed success/failure, timeout,
retry cap, malformed state, duplicate job delivery, cancellation and
persistence recovery.
