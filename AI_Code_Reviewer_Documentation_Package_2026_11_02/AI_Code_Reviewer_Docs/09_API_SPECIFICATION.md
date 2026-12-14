# 09 --- REST API Specification

## 1. Conventions

Base path: `/api/v1`. Content type: JSON unless uploading multipart
files. Use UUIDs in URLs even if examples use readable placeholders. All
endpoints require authentication once auth is implemented. Every
resource lookup must enforce ownership/authorization.

## 2. Create review

`POST /reviews`

Request:

``` json
{
  "project_name": "sample-project",
  "language": "python",
  "review_type": "comprehensive",
  "configuration": {
    "static_analysis": true,
    "security_analysis": true,
    "ai_analysis": true
  }
}
```

Response `201`:

``` json
{
  "review_id": "uuid",
  "status": "created",
  "created_at": "2026-11-02T00:00:00Z"
}
```

## 3. Upload code

`POST /reviews/{review_id}/code` --- multipart upload. Accept one or
more files or one archive according to configured policy.

Response:

``` json
{
  "review_id": "uuid",
  "accepted_files": 1,
  "rejected_files": 0,
  "warnings": [],
  "files": [
    {
      "file_id": "uuid",
      "path": "src/main.py",
      "language": "python",
      "line_count": 100
    }
  ]
}
```

## 4. Upload rules

`POST /reviews/{review_id}/rules` --- multipart upload or supported raw
text payload.

Response:

``` json
{
  "review_id": "uuid",
  "rule_snapshot_id": "uuid",
  "status": "validated",
  "rule_count": 5,
  "warnings": []
}
```

## 5. Start review

`POST /reviews/{review_id}/execute`

Request:

``` json
{
  "idempotency_key": "client-generated-unique-key",
  "engines": {
    "static": true,
    "custom_rules": true,
    "security": true,
    "ai": true
  }
}
```

Response `202`:

``` json
{
  "review_id": "uuid",
  "status": "queued",
  "status_url": "/api/v1/reviews/uuid"
}
```

## 6. Get review status

`GET /reviews/{review_id}`

Response:

``` json
{
  "review_id": "uuid",
  "status": "running",
  "progress": {
    "completed_engines": 1,
    "total_engines": 4
  },
  "engine_statuses": [
    {"engine": "static", "status": "success"},
    {"engine": "ai", "status": "running"}
  ]
}
```

Progress is best-effort unless a formal weighted progress model is
defined. Do not imply percentage precision without a defined
calculation.

## 7. List findings

`GET /reviews/{review_id}/findings?severity=high&category=security&file_id=...&page=1&page_size=20`

Response:

``` json
{
  "items": [
    {
      "finding_id": "uuid",
      "file": "src/main.py",
      "start_line": 12,
      "end_line": 12,
      "rule_key": "SEC-001",
      "severity": "high",
      "finding_type": "confirmed_violation",
      "title": "Potential hardcoded credential",
      "description": "A credential-like value is embedded in source.",
      "evidence": "Redacted evidence excerpt",
      "recommendation": "Load the secret from a managed secret source.",
      "engine": "security"
    }
  ],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

## 8. Get report

`GET /reviews/{review_id}/report` Returns the stable aggregate report,
including summary counts, findings, engine statuses, warnings, rule
snapshot and analysis metadata.

## 9. Feedback

`POST /findings/{finding_id}/feedback`

Request:

``` json
{
  "feedback_type": "incorrect",
  "comment": "This is an intentional test fixture."
}
```

Allowed feedback types: `useful`, `incorrect`, `duplicate`, `accepted`,
`fixed`.

## 10. Review history

`GET /reviews?page=1&page_size=20&status=completed`

## 11. Error format

Use a consistent structure:

``` json
{
  "error": {
    "code": "INVALID_UPLOAD",
    "message": "The uploaded file type is not supported.",
    "request_id": "correlation-id",
    "details": []
  }
}
```

## 12. HTTP status guidance

-   `200`: successful retrieval/update.
-   `201`: resource created.
-   `202`: asynchronous work accepted.
-   `400`: malformed request.
-   `401`: unauthenticated.
-   `403`: forbidden.
-   `404`: resource not found or not visible to caller.
-   `413`: upload too large.
-   `415`: unsupported media type.
-   `422`: schema/semantic validation failure.
-   `429`: rate limit.
-   `500`: unexpected internal error.
-   `503`: temporary dependency unavailability.

## 13. API implementation requirements

-   Validate with Pydantic schemas.
-   Use pagination for collection endpoints.
-   Enforce upload limits at proxy and application levels.
-   Add OpenAPI descriptions and examples.
-   Use idempotency for review execution.
-   Do not return source code or secrets in error messages.
