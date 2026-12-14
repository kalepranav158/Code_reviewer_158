# 08 --- Database Design

## 1. Database

PostgreSQL is the source of truth for users, reviews, code-file
metadata, rule snapshots, findings, engine runs and feedback. Large
source artifacts should be stored through a storage abstraction rather
than as large database rows by default.

## 2. Logical entities

-   `users`
-   `reviews`
-   `code_files`
-   `rule_sets`
-   `rules`
-   `review_rule_snapshots` or immutable snapshot records
-   `engine_runs`
-   `findings`
-   `finding_feedback`
-   Optional `audit_events`

## 3. Suggested schema

### users

`id UUID PK`, `email`, `created_at`, `updated_at`.

### reviews

`id UUID PK`, `owner_id UUID FK`, `project_name`, `status`,
`configuration JSONB`, `rule_snapshot_id UUID`, `created_at`,
`started_at`, `completed_at`, `failure_summary`.

### code_files

`id UUID PK`, `review_id UUID FK`, `relative_path`, `language`,
`content_hash`, `storage_key`, `byte_size`, `line_count`, `encoding`,
`ingestion_status`, `metadata JSONB`.

Unique constraint: `(review_id, relative_path)` unless versioned
duplicate paths are explicitly supported.

### rule_sets

`id UUID PK`, `owner_id UUID FK`, `name`, `created_at`.

### rule_set_versions

`id UUID PK`, `rule_set_id UUID FK`, `version`, `schema_version`,
`original_content_key`, `normalized_definition JSONB`, `content_hash`,
`created_at`.

### rules

May be embedded in immutable JSONB snapshots initially. Normalize to a
separate table if rule-level querying, sharing or lifecycle management
requires it. If normalized: `id UUID PK`, `rule_set_version_id UUID FK`,
`rule_key`, `definition JSONB`.

### engine_runs

`id UUID PK`, `review_id UUID FK`, `engine_name`, `status`,
`tool_version`, `model_name`, `started_at`, `completed_at`,
`duration_ms`, `usage JSONB`, `error_summary`.

### findings

`id UUID PK`, `review_id UUID FK`, `code_file_id UUID FK`, `rule_key`,
`title`, `description`, `severity`, `confidence`, `finding_type`,
`start_line`, `end_line`, `evidence JSONB`, `recommendation`,
`engine_name`, `fingerprint`, `status`, `created_at`.

### finding_feedback

`id UUID PK`, `finding_id UUID FK`, `user_id UUID FK`, `feedback_type`,
`comment`, `created_at`.

## 4. Relationships

-   User 1:N Review.
-   Review 1:N CodeFile.
-   Review 1:N EngineRun.
-   Review 1:N Finding.
-   CodeFile 1:N Finding.
-   Rule-set version 1:N Rule.
-   Finding 1:N Feedback.

## 5. Indexes

-   `reviews(owner_id, created_at DESC)`
-   `reviews(status, created_at)`
-   `code_files(review_id)`
-   `findings(review_id, severity)`
-   `findings(code_file_id, start_line)`
-   `findings(fingerprint)`
-   `engine_runs(review_id, engine_name)`

Add indexes based on query plans and observed workload; avoid indexing
every JSONB field preemptively.

## 6. Data integrity

-   Use foreign keys.
-   Enforce owner authorization in application/service layer and
    consider PostgreSQL row-level security if multi-tenant requirements
    justify it.
-   Use transactions when finalizing a review and persisting findings.
-   Use immutable rule-set versions.
-   Store UTC timestamps.
-   Use soft deletion only where retention and audit policy require it.

## 7. Migration strategy

Use Alembic. Migrations must be reviewed, reversible where practical and
tested against a representative database. Never rely on runtime table
auto-creation in production-like environments.

## 8. Retention and privacy

Define configurable retention for source artifacts, prompts, reports and
logs. Deleting a review should remove or schedule deletion of associated
artifacts according to the retention policy. Do not retain raw source
indefinitely by accident.
