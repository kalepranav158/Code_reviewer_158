"""Canonical domain enumerations."""

from enum import StrEnum


class ReviewStatus(StrEnum):
    CREATED = "created"
    UPLOADING = "uploading"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    PARTIALLY_COMPLETED = "partially_completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class EngineStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    PARTIAL = "partial"
    SKIPPED = "skipped"
    FAILED = "failed"
    TIMED_OUT = "timed_out"


class EngineName(StrEnum):
    STATIC = "static"
    CUSTOM_RULES = "custom_rules"
    SECURITY = "security"
    AI = "ai"


class Severity(StrEnum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class Confidence(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class FindingType(StrEnum):
    CONFIRMED_VIOLATION = "confirmed_violation"
    POTENTIAL_ISSUE = "potential_issue"
    RECOMMENDATION = "recommendation"
    NEEDS_CONTEXT = "needs_context"


class FindingStatus(StrEnum):
    OPEN = "open"
    ACCEPTED = "accepted"
    DISMISSED = "dismissed"
    FIXED = "fixed"


class FeedbackType(StrEnum):
    USEFUL = "useful"
    INCORRECT = "incorrect"
    DUPLICATE = "duplicate"
    ACCEPTED = "accepted"
    FIXED = "fixed"


class RuleCategory(StrEnum):
    SECURITY = "security"
    CORRECTNESS = "correctness"
    PERFORMANCE = "performance"
    STYLE = "style"
    MAINTAINABILITY = "maintainability"
    RELIABILITY = "reliability"
    ARCHITECTURE = "architecture"
    CUSTOM = "custom"


class DetectionMethod(StrEnum):
    STATIC = "static"
    SECURITY = "security"
    CUSTOM = "custom"
    AI = "ai"
    MANUAL = "manual"


class IngestionStatus(StrEnum):
    ACCEPTED = "accepted"
    REJECTED = "rejected"
