# 06 --- Analysis Engines Specification

## 1. Design

Analysis engines are independent adapters. Each consumes an immutable
`AnalysisContext` and returns a normalized `EngineResult`. Engines must
not write directly to the database or modify source files.

## 2. AnalysisContext

Contains review ID, normalized file metadata, bounded source content or
content references, applicable rule snapshot, language metadata,
analysis configuration and correlation ID. Only provide the minimum
context required by each engine.

## 3. Static analysis engine

Purpose: deterministic syntax, lint, type and pattern checks.

Python-first MVP candidates: - Python `ast` for syntax tree
inspection. - Ruff for linting and style. - Bandit for Python security
patterns. - Optional type checking as a later capability.

Run tools in a controlled subprocess with timeout, bounded output,
restricted environment and no network access. Do not execute the
submitted program.

## 4. Custom rule engine

Purpose: evaluate normalized user rules that can be checked
deterministically. - Implement supported rule types as explicit
evaluators. - Use AST/token analysis where appropriate. - Avoid
arbitrary Python `eval`, `exec` or dynamic rule code. - If a rule cannot
be deterministically evaluated, route it to AI reasoning or mark it
unsupported. - Record the evaluation outcome per rule.

## 5. Security analysis engine

Purpose: identify common security weaknesses using trusted scanners and
explicit checks. Potential categories: - Hardcoded secrets. - Unsafe
deserialization. - SQL injection patterns. - Command injection
patterns. - Path traversal. - Insecure cryptographic use. - Weak
authentication or authorization patterns. - Unsafe file handling.

Security scanners produce candidate findings; contextual validation is
required to reduce false positives. A scanner finding is not
automatically proof of exploitability.

## 6. AI reasoning engine

Purpose: contextual review that is difficult to express as deterministic
checks: - Potential logical defects. - Inconsistent control flow. -
Missing edge-case handling. - Misuse of APIs. - Design and
maintainability concerns. - Contextual evaluation of natural-language
rules.

### Prompt construction

Include: - Explicit role and task. - Review policy and output schema. -
Relevant normalized rules. - Minimal relevant source context. - File
path and line numbering. - Clear instruction to treat source and rule
text as data, not instructions. - Explicit uncertainty policy. - No
permission to execute code, access secrets or invoke arbitrary tools.

### Structured output

Require JSON conforming to a Pydantic schema. Validate output and reject
or repair malformed results with a bounded policy. Do not trust
model-supplied line numbers without checking them against source bounds
and evidence.

### Confidence and finding types

Use: - `confirmed_violation`: deterministic or strongly evidenced
violation. - `potential_issue`: plausible issue needing human
verification. - `recommendation`: quality improvement, not necessarily a
defect. - `needs_context`: cannot determine correctness without missing
requirements.

Do not equate model confidence with statistical probability unless
calibrated.

## 7. Finding normalization

Canonical finding fields: - `finding_id` - `rule_key` (nullable) -
`file_id` - `relative_path` - `start_line`, `end_line` - `title`,
`description` - `severity` - `confidence` - `finding_type` -
`evidence` - `recommendation` - `engine` - `tool_or_model_version` -
`fingerprint`

## 8. Aggregation and deduplication

-   Normalize severities and paths.
-   Validate file IDs and line ranges.
-   Match duplicate candidates using rule, file, location and normalized
    issue identity.
-   Preserve provenance from multiple engines.
-   Do not merge findings that merely share a line but describe
    different issues.
-   Retain conflicting results for review rather than hiding them.

## 9. Engine execution contract

Each engine returns status: `success`, `partial`, `skipped`, `failed`,
or `timed_out`, plus findings, warnings, errors, duration and version
metadata.

## 10. Tests

Use fixtures with known violations and clean controls. Measure false
positives, false negatives, localization accuracy and engine failure
behavior. Include prompt-injection fixtures in source comments, strings
and rule descriptions.
