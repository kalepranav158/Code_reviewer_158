"""SQLAlchemy implementation of ReviewRepository."""

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.entities import (
    CodeFile,
    Finding,
    FindingFeedback,
    Review,
    RuleSetVersion,
)
from app.domain.enums import IngestionStatus, ReviewStatus
from app.infrastructure.database.models import (
    CodeFileModel,
    FindingFeedbackModel,
    FindingModel,
    ReviewModel,
    RuleSetModel,
    RuleSetVersionModel,
)


class SqlAlchemyReviewRepository:
    """PostgreSQL-backed repository for reviews and related aggregates."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, review: Review) -> Review:
        model = ReviewModel(
            id=review.id,
            owner_id=review.owner_id,
            project_name=review.project_name,
            status=review.status.value,
            configuration=review.configuration,
            rule_snapshot_id=review.rule_snapshot_id,
            created_at=review.created_at,
            started_at=review.started_at,
            completed_at=review.completed_at,
            failure_summary=review.failure_summary,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return self._to_review_entity(model)

    def get(self, review_id: UUID) -> Review | None:
        model = self._session.get(ReviewModel, review_id)
        if model is None:
            return None
        return self._to_review_entity(model)

    def save(self, review: Review) -> Review:
        model = self._session.get(ReviewModel, review.id)
        if model is None:
            return self.create(review)
        model.status = review.status.value
        model.configuration = review.configuration
        model.rule_snapshot_id = review.rule_snapshot_id
        model.started_at = review.started_at
        model.completed_at = review.completed_at
        model.failure_summary = review.failure_summary
        self._session.commit()
        self._session.refresh(model)
        return self._to_review_entity(model)

    def list_reviews(
        self, page: int = 1, page_size: int = 20, status: str | None = None
    ) -> tuple[Sequence[Review], int]:
        stmt = select(ReviewModel)
        count_stmt = select(func.count()).select_from(ReviewModel)
        if status is not None:
            stmt = stmt.where(ReviewModel.status == status)
            count_stmt = count_stmt.where(ReviewModel.status == status)

        total = self._session.scalar(count_stmt) or 0
        offset = max(0, (page - 1) * page_size)
        rows = self._session.scalars(
            stmt.order_by(ReviewModel.created_at.desc()).offset(offset).limit(page_size)
        ).all()
        return [self._to_review_entity(row) for row in rows], int(total)

    def save_code_files(self, files: Sequence[CodeFile]) -> None:
        for file in files:
            model = CodeFileModel(
                id=file.id,
                review_id=file.review_id,
                relative_path=file.relative_path,
                language=file.language,
                content_hash=file.content_hash,
                storage_key=file.storage_key,
                byte_size=file.byte_size,
                line_count=file.line_count,
                encoding=file.encoding,
                ingestion_status=(
                    file.ingestion_status.value
                    if isinstance(file.ingestion_status, IngestionStatus)
                    else str(file.ingestion_status)
                ),
                file_metadata=file.metadata,
            )
            self._session.add(model)
        self._session.commit()

    def save_rule_snapshot(self, snapshot: RuleSetVersion) -> None:
        rule_set = self._session.get(RuleSetModel, snapshot.rule_set_id)
        if rule_set is None:
            rule_set = RuleSetModel(id=snapshot.rule_set_id, name="Uploaded Rule Set")
            self._session.add(rule_set)
            self._session.flush()

        model = RuleSetVersionModel(
            id=snapshot.id,
            rule_set_id=snapshot.rule_set_id,
            version=snapshot.version,
            schema_version=snapshot.schema_version,
            original_content_key=snapshot.original_content_key,
            normalized_definition={
                "rules": [rule.model_dump(mode="json") for rule in snapshot.rules],
                "warnings": snapshot.warnings,
            },
            content_hash=snapshot.content_hash,
            created_at=snapshot.created_at,
        )
        self._session.add(model)
        self._session.commit()

    def save_findings(self, findings: Sequence[Finding]) -> None:
        for finding in findings:
            evidence_payload = (
                {"text": finding.evidence}
                if isinstance(finding.evidence, str)
                else finding.evidence
            )
            model = FindingModel(
                id=finding.id,
                review_id=finding.review_id,
                code_file_id=finding.code_file_id,
                rule_key=finding.rule_key,
                title=finding.title,
                description=finding.description,
                severity=finding.severity.value,
                confidence=finding.confidence.value,
                finding_type=finding.finding_type.value,
                start_line=finding.start_line,
                end_line=finding.end_line,
                evidence=evidence_payload,
                recommendation=finding.recommendation,
                engine_name=finding.engine_name,
                fingerprint=finding.fingerprint,
                status=finding.status.value,
                created_at=finding.created_at,
            )
            self._session.add(model)
        self._session.commit()

    def save_feedback(self, feedback: FindingFeedback) -> FindingFeedback:
        model = FindingFeedbackModel(
            id=feedback.id,
            finding_id=feedback.finding_id,
            user_id=feedback.user_id,
            feedback_type=feedback.feedback_type.value,
            comment=feedback.comment,
            created_at=feedback.created_at,
        )
        self._session.add(model)
        self._session.commit()
        return feedback

    @staticmethod
    def _to_review_entity(model: ReviewModel) -> Review:
        return Review(
            id=model.id,
            owner_id=model.owner_id,
            project_name=model.project_name,
            status=ReviewStatus(model.status),
            configuration=model.configuration or {},
            rule_snapshot_id=model.rule_snapshot_id,
            created_at=model.created_at,
            started_at=model.started_at,
            completed_at=model.completed_at,
            failure_summary=model.failure_summary,
        )
