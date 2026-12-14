# 01 --- Software Requirements Specification (SRS)

## 1. Purpose

Specify the requirements for an AI-assisted code-review application. The
system accepts source code and a rule file, analyzes the code against
deterministic and reasoning-based criteria, and returns a structured
review report.

## 2. Product vision

Provide developers with explainable, evidence-backed code review that
combines conventional static analysis with configurable
organization-specific rules and LLM reasoning.

## 3. Scope

### In scope

-   Upload source files and supported archive formats.
-   Upload rule files in structured and natural-language formats.
-   Validate and normalize source and rules.
-   Run deterministic static checks, security checks, custom rule checks
    and AI-assisted reasoning.
-   Aggregate, validate, deduplicate and prioritize findings.
-   Return review status and structured findings.
-   Persist review metadata, rules snapshots, findings and feedback.
-   Provide an API-first backend and a web interface.
-   Support incremental expansion to more languages and larger projects.

### Out of scope for the current development scope

-   Actual cloud deployment or production release.
-   Automatic modification or committing of user code.
-   Executing uploaded code to determine behavior.
-   Full IDE plugins.
-   Guaranteed proof of correctness or absence of vulnerabilities.
-   Autonomous remediation without explicit user approval.

## 4. Users and actors

-   Developer: submits code and rules, views findings and provides
    feedback.
-   Reviewer/Team administrator (future): manages shared rules and team
    settings.
-   System operator: configures model providers, limits, logging and
    service settings.

## 5. Inputs

### 5.1 Code input

MVP: individual source files or a ZIP archive. Initial acceptance target
is approximately 100 lines, but architecture must support multiple files
and configurable limits.

Required metadata: - Original filename and normalized relative path. -
Detected language. - Content encoding. - Byte size and line count. -
SHA-256 content hash. - Review association.

### 5.2 Rule input

MVP formats: - Natural language: `.txt`, `.md`. - Structured: `.yaml`,
`.yml`, `.json`.

Rules may describe: - Security requirements. - Correctness and
reliability requirements. - Style and formatting. - Performance
expectations. - Maintainability and design. - Project-specific
conventions.

A natural-language rule may be ambiguous. The system must preserve its
original wording and represent uncertain interpretations as requiring
clarification or lower-confidence criteria.

## 6. Functional requirements

  -----------------------------------------------------------------------
  ID                      Requirement             Acceptance condition
  ----------------------- ----------------------- -----------------------
  FR-001                  Create review           Valid request creates a
                                                  unique review with
                                                  `created` status.

  FR-002                  Upload code             Supported files are
                                                  validated and
                                                  associated with the
                                                  review.

  FR-003                  Upload rules            Supported rule files
                                                  are stored and parsed
                                                  without executing
                                                  content.

  FR-004                  Detect language         Each source file
                                                  receives a detected or
                                                  explicitly supplied
                                                  language.

  FR-005                  Normalize rules         Parsed rules conform to
                                                  a versioned canonical
                                                  schema.

  FR-006                  Static analysis         Configured static tools
                                                  execute against
                                                  eligible files in a
                                                  controlled process.

  FR-007                  Rule evaluation         Applicable normalized
                                                  rules are evaluated
                                                  against relevant
                                                  source.

  FR-008                  Security analysis       Security checks produce
                                                  evidence-backed
                                                  findings.

  FR-009                  AI reasoning            LLM analysis returns
                                                  schema-constrained
                                                  findings and
                                                  uncertainty.

  FR-010                  Aggregate findings      Results are normalized,
                                                  deduplicated and linked
                                                  to evidence.

  FR-011                  Validate findings       File paths, line
                                                  ranges, rule IDs and
                                                  output schema are
                                                  checked.

  FR-012                  Review status           Client can retrieve
                                                  queued, running,
                                                  completed, failed or
                                                  partially completed
                                                  status.

  FR-013                  Retrieve findings       Client can filter
                                                  findings by severity,
                                                  category, file and
                                                  status.

  FR-014                  Generate report         System returns a stable
                                                  JSON report;
                                                  human-readable export
                                                  may follow.

  FR-015                  Feedback                User can mark a finding
                                                  useful, incorrect,
                                                  duplicate or accepted.

  FR-016                  Review history          Authorized user can
                                                  list and retrieve their
                                                  previous reviews.

  FR-017                  Reproducibility         Review records identify
                                                  rule snapshot, tool
                                                  versions and model
                                                  metadata where
                                                  available.

  FR-018                  Partial failure         Failure of one analysis
                                                  engine does not erase
                                                  successful results from
                                                  other engines.
  -----------------------------------------------------------------------

## 7. Non-functional requirements

### Reliability

-   A review must have an explicit lifecycle and terminal status.
-   Jobs must be idempotent or protected against duplicate execution.
-   Partial engine failure must be represented in the report.
-   Retry only transient failures and enforce retry limits.

### Performance

-   Establish measurable baseline latency for the 100-line MVP.
-   Avoid unnecessary LLM calls.
-   Apply configurable file, request, token and time limits.
-   Run independent analysis engines concurrently where safe.

### Scalability

-   API layer should be stateless where practical.
-   Separate request acceptance from long-running review processing.
-   Use file-level or module-level work units for larger inputs.
-   Keep provider, storage, queue and analysis tools behind interfaces.

### Security and privacy

-   Uploaded content is untrusted.
-   Do not execute uploaded code.
-   Enforce file type, size, archive path and decompression limits.
-   Protect secrets and credentials.
-   Apply access control to every review resource.
-   Avoid logging raw source code or secrets.
-   Define retention and deletion behavior.

### Maintainability

-   Use typed interfaces and domain models.
-   Separate domain logic from infrastructure.
-   Unit-test individual engines.
-   Document configuration and failure modes.

## 8. Finding quality requirements

Each finding should contain: - Stable finding ID. - Review ID and file
reference. - Start and end line where available. - Rule ID or analysis
category. - Severity and confidence. - Finding type: confirmed
violation, potential issue, recommendation or needs-context. - Title,
explanation and evidence. - Suggested remediation, if appropriate. -
Origin engine and tool/model metadata.

The system must not present an LLM hypothesis as a proven defect. A
missing business specification should produce a qualified finding, not
an unsupported assertion.

## 9. Initial assumptions and TBDs

-   ASSUMPTION: Python is the first supported language.
-   ASSUMPTION: cloud LLM provider is used through an abstraction;
    provider selection is configurable.
-   ASSUMPTION: PostgreSQL is the primary relational database.
-   ASSUMPTION: React + TypeScript is the frontend.
-   TBD: exact maximum upload size, archive size, file count and token
    budget.
-   TBD: authentication provider and tenant model.
-   TBD: final severity taxonomy and default rule catalog.
-   TBD: retention duration and user data deletion policy.

## 10. MVP acceptance criteria

The MVP is accepted when: 1. A user can submit a Python source file of
approximately 100 lines. 2. A user can submit a TXT/Markdown rule file
and a structured JSON/YAML rule file. 3. Invalid files and malformed
rules receive actionable validation errors. 4. The system runs
deterministic analysis and AI analysis through separate components. 5.
Findings are returned in a validated, documented JSON schema. 6.
Findings include accurate source locations where the engine can
establish them. 7. A review can complete with partial results if an
optional engine fails. 8. The review and its rule snapshot are
persisted. 9. Automated tests cover happy paths, invalid input, failures
and representative vulnerabilities. 10. No uploaded code is executed by
the review pipeline.
