# 10 --- Security Design and Threat Model

## 1. Security objective

Protect the application, user source code, rule files, model
credentials, review results and infrastructure from malicious or
malformed input and unauthorized access.

## 2. Trust boundaries

-   Browser to API.
-   Uploaded file to ingestion service.
-   Archive extractor to filesystem.
-   Source/rule text to LLM prompt.
-   Application to external LLM provider.
-   Application to static-analysis subprocess.
-   API to database and object storage.
-   Worker to queue and cache.

## 3. Threats and controls

### Malicious uploads

Threats: oversized files, malformed encodings, archive bombs, path
traversal, symlink attacks and disguised binaries. Controls: strict
size/count limits, archive inspection, safe extraction, canonical paths,
quarantine, timeouts and cleanup.

### Source code execution

Threat: uploaded source attempts to run commands or exploit analysis
tools. Controls: never execute uploaded application code; run scanners
in restricted subprocess/container environments where available; no
network by default; least privilege; bounded CPU, memory and time.

### Prompt injection

Threat: comments, strings, README content or rule text contain
instructions intended to override system behavior. Controls: treat all
uploaded text as untrusted data; delimit source and rules; use explicit
system policy; no arbitrary tools; no secret access in review context;
validate structured output; test adversarial fixtures.

### Data leakage

Threat: source code or credentials leak through logs, prompts, provider
calls or reports. Controls: redact likely secrets; minimize prompt
context; disclose provider data handling; avoid source logging;
configure retention; restrict report access; protect transport and
storage.

### Unauthorized access

Threat: user guesses another review ID. Controls: authenticate,
authorize every review/file/finding access, use tenant ownership filters
and audit sensitive operations.

### Dependency and tool risk

Threat: compromised or vulnerable parsers/scanners. Controls: pin and
scan dependencies, update regularly, use minimal tool permissions and
isolate subprocesses.

### LLM output manipulation

Threat: model fabricates file paths, line numbers or rule IDs. Controls:
schema validation, source-bound checks, rule registry checks, evidence
verification and uncertainty labels.

## 4. Secrets management

-   Store provider keys in environment/secret manager.
-   Never commit `.env`.
-   Provide `.env.example` with dummy placeholders.
-   Do not send secrets to the LLM.
-   Redact secret-like strings in logs and prompt context where
    feasible.
-   Rotate credentials and apply least privilege.

## 5. Privacy and retention

Define retention by artifact type: raw uploads, normalized code,
prompts, findings, reports, feedback and logs. Provide deletion behavior
and document any external provider processing. Avoid collecting
unnecessary user information.

## 6. Secure defaults

-   Reject unknown file types by default.
-   No code execution.
-   No outbound network from scanner subprocesses unless explicitly
    required.
-   Strict timeouts and resource limits.
-   Safe YAML parsing.
-   Parameterized database queries through ORM/query parameters.
-   CORS allowlist.
-   Rate limits on uploads and expensive review operations.
-   Generic client errors; detailed internal diagnostics only in
    protected logs.

## 7. Security test cases

-   ZIP path traversal.
-   ZIP bomb/decompression limit.
-   Symlink archive entry.
-   Malicious YAML tags.
-   Prompt injection in code comments and rule text.
-   Secret-like values in source.
-   Cross-user review access.
-   Oversized request and repeated job submission.
-   Scanner timeout and subprocess output flood.
-   Malformed LLM response and fabricated locations.

## 8. Residual risks

Static analysis and LLM reasoning cannot guarantee the absence of
vulnerabilities. Clearly communicate scope, tool coverage, unsupported
languages and uncertainty in reports.
