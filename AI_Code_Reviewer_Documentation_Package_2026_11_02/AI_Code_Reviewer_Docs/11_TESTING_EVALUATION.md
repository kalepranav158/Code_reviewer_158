# 11 --- Testing and Evaluation Strategy

## 1. Goals

Verify functional correctness, security, reliability, finding quality,
source localization, latency and cost.

## 2. Test levels

### Unit tests

Test parsers, validators, normalizers, rule evaluators, finding schemas,
fingerprints, severity mapping and status transitions.

### Integration tests

Test FastAPI + database, upload + storage, queue + worker, each analysis
adapter and report persistence.

### End-to-end tests

Submit code and rules, execute review, poll status and retrieve final
report.

### Security tests

Test upload abuse, archive extraction, prompt injection, authorization,
secret redaction and subprocess restrictions.

### Performance tests

Measure API latency, ingestion throughput, worker concurrency, database
query latency, model latency, token usage and behavior under provider
throttling.

## 3. Benchmark dataset

Create version-controlled fixtures: - Clean source. - Known syntax
errors. - Known lint/style violations. - Known security weaknesses. -
Known logical bugs with explicit expected behavior. - Ambiguous
requirements. - Prompt-injection strings in comments, strings and rule
files. - Unsupported language and malformed files.

Every expected finding should include rule/category, file, line range,
severity and rationale.

## 4. Metrics

### Precision

`TP / (TP + FP)` --- proportion of reported findings that are valid.

### Recall

`TP / (TP + FN)` --- proportion of known seeded issues detected.

### F1

`2 * precision * recall / (precision + recall)`.

### False-positive rate

Track false findings relative to negative examples; define denominator
consistently for the benchmark.

### Localization accuracy

Percentage of findings whose reported line range overlaps the expected
vulnerable/violating source range, with exact-match and overlap metrics
reported separately.

### Rule coverage

Number of applicable rules evaluated divided by number of applicable
rules. Report skipped/unsupported rules separately.

### Operational metrics

-   Review completion rate.
-   Partial failure rate.
-   p50/p95 latency.
-   LLM calls and tokens per review.
-   Cost estimate per review where provider pricing is configured.
-   Retry rate and timeout rate.

## 5. Evaluation principles

-   Evaluate deterministic and AI engines separately and together.
-   Keep benchmark data separate from prompt-development examples where
    possible.
-   Avoid optimizing only for recall; false positives damage developer
    trust.
-   Track quality by language, rule category and severity.
-   Record model/provider/prompt version to compare changes.
-   Use human review for subjective findings.
-   Do not claim production accuracy from a small synthetic benchmark.

## 6. Suggested initial gates

Set numeric thresholds after building a baseline dataset. Do not invent
quality claims before measurement. MVP gate: all critical workflow tests
pass, no known severe security regression, finding schema validity is
100% for persisted findings, and seeded benchmark results are reported
transparently.

## 7. Regression testing

Every bug fix, prompt change, model change, rule parser change or
scanner upgrade should run relevant unit tests and the benchmark
regression suite. Keep expected outputs versioned and review intentional
changes.
