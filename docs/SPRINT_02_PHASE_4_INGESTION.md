# Sprint 2 — Phase 4: Code & Rule Ingestion

## 1. Expected Deliverables (`12_IMPLEMENTATION_ROADMAP.md`, `04_CODE_INGESTION.md`, `05_RULE_ENGINE.md`)
- `LocalStorageBackend` implementing `StorageBackend` for persisting uploaded code and original rule files safely.
- `OllamaLLMProvider` implementing `LLMProvider` using local Ollama (`qwen2.5:3b` default) for structured JSON generation.
- `CodeIngestionService`:
  - Individual source files, ZIP archives, and optional plain-text code paste.
  - Safe ZIP inspection before extraction: reject path traversal (`..`, absolute paths), symlinks, nested archive bombs, and enforce max upload bytes, expanded size, entry count, and single-file size.
  - Exclusion policy (`.git`, `node_modules`, `.venv`, `__pycache__`, binaries).
  - Language detection (extension + content heuristics + explicit override; never silently treat unknown as Python).
  - Encoding policy (UTF-8 / Latin-1 fallback) and line-ending normalization.
  - SHA-256 hashing and `CodeFile` metadata persistence.
- `RuleParserService`:
  - Safe JSON/YAML parsing (`yaml.safe_load` — reject dangerous YAML tags).
  - Natural-language TXT/Markdown parsing: split candidate rules, normalize via `OllamaLLMProvider` (with deterministic fallback if Ollama is unavailable), preserve `original_text`, detect duplicate keys/meanings and obvious contradictions.
  - Persist immutable `RuleSetVersion` snapshots.
- API Endpoints (`09_API_SPECIFICATION.md`):
  - `POST /api/v1/reviews`
  - `POST /api/v1/reviews/{review_id}/code` (multipart files/ZIP or `code_text` paste)
  - `POST /api/v1/reviews/{review_id}/rules` (multipart file or `raw_text` payload)
  - `GET /api/v1/reviews` (paginated review history)

## 2. Implementation Status
- [x] `LocalStorageBackend` (`app/infrastructure/storage/local.py`) with path-traversal protection
- [x] `OllamaLLMProvider` (`app/infrastructure/llm/ollama.py`) with JSON schema validation, retries, and timeouts
- [x] `CodeIngestionService` (`app/ingestion/code/service.py`)
- [x] `RuleParserService` (`app/ingestion/rules/parser.py`)
- [x] Review & Ingestion API routes and schemas (`app/api/routes/reviews.py`, `app/api/schemas/reviews.py`, `app/api/dependencies.py`)
- [x] Security, unit, and integration tests (`tests/test_code_ingestion.py`, `tests/test_rule_parser.py`, `tests/test_reviews_api.py`)

## 3. Verification Results
- `backend\.venv\Scripts\ruff.exe check app tests`: **All checks passed (0 errors)**
- `backend\.venv\Scripts\pytest.exe -v`: **15 passed** (6 from Sprint 1 + 9 new tests covering ZIP bombs, path traversal, symlinks, binary/empty/unknown files, dangerous YAML tags, duplicate rule keys, NL rule normalization/conflict detection, and full API upload flow)
