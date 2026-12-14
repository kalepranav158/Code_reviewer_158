"""Pydantic schemas for review creation, ingestion, and listing."""

from datetime import datetime
from typing import Any
from uuid import UUID

from app.domain.enums import ReviewStatus
from pydantic import BaseModel, Field


class CreateReviewRequest(BaseModel):
    project_name: str = Field(min_length=1, max_length=255)
    language: str | None = Field(default=None, max_length=64)
    review_type: str = Field(default="comprehensive", max_length=64)
    configuration: dict[str, Any] = Field(default_factory=dict)


class CreateReviewResponse(BaseModel):
    review_id: UUID
    status: ReviewStatus
    created_at: datetime


class IngestedFileSummary(BaseModel):
    file_id: UUID
    path: str
    language: str
    line_count: int


class RejectedFileSummary(BaseModel):
    path: str
    reason: str


class CodeUploadResponse(BaseModel):
    review_id: UUID
    accepted_files: int
    rejected_files: int
    warnings: list[str] = Field(default_factory=list)
    files: list[IngestedFileSummary] = Field(default_factory=list)
    rejected: list[RejectedFileSummary] = Field(default_factory=list)


class RuleUploadResponse(BaseModel):
    review_id: UUID
    rule_snapshot_id: UUID
    status: str
    rule_count: int
    warnings: list[str] = Field(default_factory=list)


class ReviewSummary(BaseModel):
    review_id: UUID
    project_name: str
    status: ReviewStatus
    created_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None


class ReviewListResponse(BaseModel):
    items: list[ReviewSummary]
    page: int
    page_size: int
    total: int
