# 04 --- Code Ingestion and Preprocessing Specification

## 1. Goal

Convert uploaded source files or archives into a safe, normalized,
traceable representation for downstream analysis.

## 2. MVP input formats

-   Individual source files.
-   ZIP archive containing source files.
-   Optional plain-text source pasted through a dedicated API field.

Do not accept arbitrary executable project bundles as something to run.
Review is static; uploaded code must never be executed.

## 3. Pipeline

1.  Receive upload into a temporary quarantine area.
2.  Check request authorization and configured size limits.
3.  Validate extension, MIME hint and file signature where practical.
4.  If archive: inspect entries before extraction.
5.  Reject absolute paths, `..` traversal, symlinks and suspicious
    entries.
6.  Enforce maximum compressed size, expanded size, entry count and
    nesting depth.
7.  Filter irrelevant/generated/vendor/binary files using configurable
    policy.
8.  Detect language using extension plus content heuristics; allow
    explicit override.
9.  Decode text using a documented encoding policy.
10. Normalize line endings for analysis while preserving source mapping.
11. Calculate SHA-256 hash and line count.
12. Store original artifact securely and create CodeFile metadata.
13. Return ingestion summary and warnings.

## 4. Canonical code file model

``` json
{
  "file_id": "uuid",
  "review_id": "uuid",
  "relative_path": "src/main.py",
  "language": "python",
  "content_reference": "storage-key",
  "content_hash": "sha256-hex",
  "byte_size": 2048,
  "line_count": 100,
  "encoding": "utf-8",
  "ingestion_status": "accepted"
}
```

Do not return full source content in ordinary metadata APIs.

## 5. Language detection

Use extension as the primary signal, content heuristics as a secondary
signal and explicit user selection as an override. If uncertain, return
`unknown` and request selection or skip unsupported analysis engines.
Never silently treat unknown content as Python.

## 6. Exclusion policy

Default exclusions should be configurable and include common generated
directories and binary artifacts. Examples: `.git`, `node_modules`,
virtual environments, build outputs, compiled binaries and dependency
caches. Do not exclude files solely because their names appear
unfamiliar.

## 7. Context preparation

For small source files, preserve the complete file. For larger inputs: -
Parse into syntax-aware units where supported. - Preserve file path,
line offsets and symbol names. - Retain imports and relevant
definitions. - Build bounded context bundles for each finding or rule. -
Avoid arbitrary truncation that destroys syntax or changes line mapping.

## 8. Security controls

-   Maximum upload bytes.
-   Maximum expanded archive bytes.
-   Maximum archive entry count.
-   Maximum file count.
-   Maximum individual file size.
-   Allowed language and file extensions.
-   Temporary-file cleanup.
-   Malware scanning integration point where required.
-   No execution, import or dynamic loading of uploaded code.
-   Restrict storage access by review ownership.

## 9. Output contract

Return an `IngestionResult` containing accepted files, rejected files,
warnings, aggregate counts, detected languages and processing metadata.
A partial ingestion should be explicit and should not silently discard
rejected files.

## 10. Tests

Test valid files, unsupported extensions, empty files, invalid
encodings, oversized uploads, ZIP bombs, path traversal, nested
archives, symlinks, duplicate paths, binary files, misleading extensions
and mixed-language archives.
