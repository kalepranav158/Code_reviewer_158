"""Core domain entities and lifecycle transition rules."""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from app.core.exceptions import InvalidStateTransitionError
from app.domain.enums import (
    Confidence,
    DetectionMethod,
    EngineStatus,
    FeedbackType,
    FindingStatus,
    FindingType,
    IngestionStatus,
    ReviewStatus,
    RuleCategory,
    Severity,
)

VALID_REVIEW_TRANSITIONS: dict[ReviewStatus, set[ReviewStatus]] = {
    ReviewStatus.CREATED: {
        ReviewStatus.UPLOADING,
        ReviewStatus.QUEUED,
        ReviewStatus.CANCELLED,
    },
    ReviewStatus.UPLOADING: {
        ReviewStatus.CREATED,
        ReviewStatus.QUEUED,
        ReviewStatus.FAILED,
        ReviewStatus.CANCELLED,
    },
    ReviewStatus.QUEUED: {
        ReviewStatus.RUNNING,
        ReviewStatus.FAILED,
        ReviewStatus.CANCELLED,
    },
    ReviewStatus.RUNNING: {
        ReviewStatus.COMPLETED,
        ReviewStatus.PARTIALLY_COMPLETED,
        ReviewStatus.FAILED,
        ReviewStatus.CANCELLED,
    },
    ReviewStatus.COMPLETED: set(),
    ReviewStatus.PARTIALLY_COMPLETED: set(),
    ReviewStatus.FAILED: {ReviewStatus.QUEUED},  # explicit retry
    ReviewStatus.CANCELLED: set(),
}


def utc_now() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(UTC)


class Review(BaseModel):
    """Aggregate root representing a code review request and lifecycle."""

    id: UUID = Field(default_factory=uuid4)
    owner_id: UUID | None = None
    project_name: str
    status: ReviewStatus = ReviewStatus.CREATED
    configuration: dict[str, Any] = Field(default_factory=dict)
    rule_snapshot_id: UUID | None = None
    created_at: datetime = Field(default_factory=utc_now)
    started_at: datetime | None = None
    completed_at: datetime | None = None
    failure_summary: str | None = None

    def transition_to(self, target: ReviewStatus) -> None:
        """Validate and apply a review status transition."""
        allowed = VALID_REVIEW_TRANSITIONS.get(self.status, set())
        if target not in allowed:
            raise InvalidStateTransitionError(
                f"Cannot transition review from '{self.status}' to '{target}'."
            )
        self.status = target
        now = utc_now()
        if target == ReviewStatus.RUNNING and self.started_at is None:
            self.started_at = now
        if target in {
            ReviewStatus.COMPLETED,
            ReviewStatus.PARTIALLY_COMPLETED,
            ReviewStatus.FAILED,
            ReviewStatus.CANCELLED,
        }:
            self.completed_at = now


class CodeFile(BaseModel):
    """Normalized metadata for an ingested source file."""

    id: UUID = Field(default_factory=uuid4)
    review_id: UUID
    relative_path: str
    language: str
    storage_key: str
    content_hash: str
    byte_size: int
    line_count: int
    encoding: str = "utf-8"
    ingestion_status: IngestionStatus = IngestionStatus.ACCEPTED
    metadata: dict[str, Any] = Field(default_factory=dict)


class RuleScope(BaseModel):
    """Applicability scope for a rule."""

    languages: list[str] = Field(default_factory=list)
    file_patterns: list[str] = Field(default_factory=list)


class Rule(BaseModel):
    """Canonical normalized rule definition."""

    id: UUID = Field(default_factory=uuid4)
    rule_key: str
    title: str
    description: str
    category: RuleCategory
    severity: Severity
    detection_method: list[DetectionMethod] = Field(default_factory=lambda: [DetectionMethod.AI])
    scope: RuleScope = Field(default_factory=RuleScope)
    enabled: bool = True
    original_text: str | None = None
    guidance: str | None = None
    confidence: Confidence = Confidence.HIGH
    parameters: dict[str, Any] = Field(default_factory=dict)


class RuleSetVersion(BaseModel):
    """Immutable snapshot of a rule set attached to a review."""

    id: UUID = Field(default_factory=uuid4)
    rule_set_id: UUID
    version: int = 1
    schema_version: str = "1.0"
    original_content_key: str
    content_hash: str
    rules: list[Rule] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)


class Finding(BaseModel):
    """Traceable code-review finding produced by an analysis engine."""

    id: UUID = Field(default_factory=uuid4)
    review_id: UUID
    code_file_id: UUID | None = None
    relative_path: str | None = None
    rule_key: str | None = None
    title: str
    description: str
    severity: Severity
    confidence: Confidence
    finding_type: FindingType
    start_line: int | None = None
    end_line: int | None = None
    evidence: str | dict[str, Any] | None = None
    recommendation: str | None = None
    engine_name: str
    tool_or_model_version: str | None = None
    fingerprint: str
    status: FindingStatus = FindingStatus.OPEN
    created_at: datetime = Field(default_factory=utc_now)


class EngineResult(BaseModel):
    """Standardized output contract returned by every analysis engine."""

    engine_name: str
    status: EngineStatus
    findings: list[Finding] = Field(default_factory=list)
    duration_ms: int = 0
    tool_version: str | None = None
    model_name: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class AnalysisContext(BaseModel):
    """Immutable input bundle passed to analysis engines."""

    review_id: UUID
    correlation_id: str
    files: list[CodeFile]
    file_contents: dict[str, str] = Field(default_factory=dict)
    rules: list[Rule] = Field(default_factory=list)
    configuration: dict[str, Any] = Field(default_factory=dict)


class FindingFeedback(BaseModel):
    """Developer feedback on a finding."""

    id: UUID = Field(default_factory=uuid4)
    finding_id: UUID
    user_id: UUID | None = None
    feedback_type: FeedbackType
    comment: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
