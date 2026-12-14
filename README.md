# Code_reviewer_158 — AI Code Reviewer

A modular, rule-driven, AI-assisted code review system built with **FastAPI**, **SQLAlchemy + Alembic**, and local **Ollama (`qwen2.5:3b`)**.

See [`docs/README.md`](./docs/README.md) for sprint/phase tracking and [`AI_Code_Reviewer_Documentation_Package_2026_11_02/AI_Code_Reviewer_Docs/README.md`](./AI_Code_Reviewer_Documentation_Package_2026_11_02/AI_Code_Reviewer_Docs/README.md) for the full technical specifications.

---

## Manual Testing Guide (Local Development — No Docker)

### 1. Prerequisites
- Python 3.12+ with the backend virtual environment already created at `backend/.venv`
- [Ollama](https://ollama.com/) installed and running locally with `qwen2.5:3b`:
  ```powershell
  ollama list
  ```
  *(If `qwen2.5:3b` is not running, start Ollama or run `ollama serve`.)*

---

### 2. Run Automated Tests & Linter
From the repository root:
```powershell
cd backend
.venv\Scripts\ruff.exe check app tests
.venv\Scripts\pytest.exe -v
```

---

### 3. Start the Backend Server Locally
From `backend/`:
```powershell
# 1. Create local .env from example (uses local SQLite + Ollama qwen2.5:3b)
Copy-Item .env.example .env -ErrorAction SilentlyContinue

# 2. Initialize the local SQLite database schema
.venv\Scripts\alembic.exe upgrade head

# 3. Start FastAPI with auto-reload
.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
```

Once running, open the interactive **Swagger UI** in your browser:
- **http://127.0.0.1:8000/docs**

---

### 4. Manual End-to-End API Test (PowerShell)
Open a **second** PowerShell terminal and run the following commands step by step:

#### A. Health Check
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/health" -Method Get
```
Expected: `status = "ok"`, `database = "ok"`, `llm_provider = "ollama"`, `llm_model = "qwen2.5:3b"`.

#### B. Create a Review
```powershell
$review = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/reviews" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"project_name":"manual-test-project","language":"python"}'

$reviewId = $review.review_id
$review
```

#### C. Upload Code (Plain Text or File)
**Option 1 — Paste code text directly:**
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/reviews/$reviewId/code" `
  -Method Post `
  -Form @{
    filename  = "sample.py"
    code_text = "def add(a, b):`n    return a + b`n"
  }
```

**Option 2 — Upload a local `.py` or `.zip` file:**
```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/v1/reviews/$reviewId/code" `
  -F "files=@path\to\your_file.py"
```

#### D. Upload Rules (Natural Language via Ollama Qwen or Structured JSON/YAML)
**Option 1 — Natural-language Markdown/TXT rules (normalized by Ollama `qwen2.5:3b`):**
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/reviews/$reviewId/rules" `
  -Method Post `
  -Form @{
    filename = "rules.md"
    raw_text = "- Never hardcode API keys or passwords.`n- All public functions must have type hints."
  }
```

**Option 2 — Structured JSON rules:**
```powershell
$jsonRules = '{"rules":[{"rule_key":"SEC-001","title":"No hardcoded secrets","description":"Avoid embedding secrets in code.","category":"security","severity":"critical","detection_method":["static","security"]}]}'
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/reviews/$reviewId/rules" `
  -Method Post `
  -Form @{
    filename = "rules.json"
    raw_text = $jsonRules
  }
```

#### E. List Reviews
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/reviews" -Method Get
```

---

### 5. Security Negative Tests (Optional Manual Checks)
You can also verify security controls via Swagger UI (`/docs`) or `curl.exe`:
- **Dangerous YAML tag**: Upload a `.yaml` file containing `!!python/object/apply:os.system ['echo hi']` → returns `422 RULE_PARSE_ERROR`.
- **ZIP path traversal / symlink**: Upload a `.zip` with `../evil.py` → file is rejected in `rejected[]` and never written outside storage.
