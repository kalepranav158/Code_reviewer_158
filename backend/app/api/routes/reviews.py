"""Review lifecycle and ingestion endpoints (09_API_SPECIFICATION.md)."""

from uuid import UUID

from app.api.dependencies import (
    get_code_ingestion_service,
    get_review_repository,
    get_rule_parser_service,
)
from app.api.schemas.reviews import (
    CodeUploadResponse,
    CreateReviewRequest,
    CreateReviewResponse,
    IngestedFileSummary,
    RejectedFileSummary,
    ReviewListResponse,
    ReviewSummary,
    RuleUploadResponse,
)
from app.core.exceptions import InvalidUploadError, ReviewNotFoundError, RuleParseError
from app.domain.entities import Review
from app.domain.enums import ReviewStatus
from app.domain.interfaces import ReviewRepository
from app.ingestion.code.service import CodeIngestionService, UploadedFilePayload
from app.ingestion.rules.parser import RuleParserService
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile

router = APIRouter(prefix="/reviews", tags=["reviews"])


def _get_review_or_404(repo: ReviewRepository, review_id: UUID) -> Review:
    review = repo.get(review_id)
    if review is None:
        raise ReviewNotFoundError(f"Review '{review_id}' was not found.")
    return review


@router.post("", response_model=CreateReviewResponse, status_code=201)
def create_review(
    payload: CreateReviewRequest,
    repo: ReviewRepository = Depends(get_review_repository),
) -> CreateReviewResponse:
    """Create a new code review session."""
    config = dict(payload.configuration)
    if payload.language:
        config["language"] = payload.language
    config["review_type"] = payload.review_type

    review = repo.create(
        Review(
            project_name=payload.project_name,
            configuration=config,
        )
    )
    return CreateReviewResponse(
        review_id=review.id,
        status=review.status,
        created_at=review.created_at,
    )


@router.get("", response_model=ReviewListResponse)
def list_reviews(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status: str | None = Query(default=None),
    repo: ReviewRepository = Depends(get_review_repository),
) -> ReviewListResponse:
    """List paginated review history."""
    items, total = repo.list_reviews(page=page, page_size=page_size, status=status)
    return ReviewListResponse(
        items=[
            ReviewSummary(
                review_id=r.id,
                project_name=r.project_name,
                status=r.status,
                created_at=r.created_at,
                started_at=r.started_at,
                completed_at=r.completed_at,
            )
            for r in items
        ],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.post("/{review_id}/code", response_model=CodeUploadResponse)
async def upload_code(
    review_id: UUID,
    files: list[UploadFile] | None = File(default=None),
    code_text: str | None = Form(default=None),
    filename: str = Form(default="snippet.py"),
    language: str | None = Form(default=None),
    repo: ReviewRepository = Depends(get_review_repository),
    ingestion: CodeIngestionService = Depends(get_code_ingestion_service),
) -> CodeUploadResponse:
    """Upload source files, a ZIP archive, or pasted code text."""
    review = _get_review_or_404(repo, review_id)
    language_override = language or review.configuration.get("language")

    if files:
        payloads = [
            UploadedFilePayload(
                filename=f.filename or "uploaded_file",
                content=await f.read(),
            )
            for f in files
        ]
        result = ingestion.ingest_files(
            review_id=review.id,
            uploads=payloads,
            language_override=language_override,
        )
    elif code_text is not None:
        result = ingestion.ingest_plain_text(
            review_id=review.id,
            code_text=code_text,
            filename=filename,
            language_override=language_override,
        )
    else:
        raise InvalidUploadError("Provide multipart 'files' or form field 'code_text'.")

    if result.accepted_files:
        repo.save_code_files(result.accepted_files)
        if review.status == ReviewStatus.CREATED:
            review.transition_to(ReviewStatus.UPLOADING)
            repo.save(review)

    return CodeUploadResponse(
        review_id=review.id,
        accepted_files=len(result.accepted_files),
        rejected_files=len(result.rejected_files),
        warnings=result.warnings,
        files=[
            IngestedFileSummary(
                file_id=cf.id,
                path=cf.relative_path,
                language=cf.language,
                line_count=cf.line_count,
            )
            for cf in result.accepted_files
        ],
        rejected=[
            RejectedFileSummary(path=rf.path, reason=rf.reason)
            for rf in result.rejected_files
        ],
    )


@router.post("/{review_id}/rules", response_model=RuleUploadResponse)
async def upload_rules(
    review_id: UUID,
    file: UploadFile | None = File(default=None),
    raw_text: str | None = Form(default=None),
    filename: str = Form(default="rules.txt"),
    repo: ReviewRepository = Depends(get_review_repository),
    parser: RuleParserService = Depends(get_rule_parser_service),
) -> RuleUploadResponse:
    """Upload a structured (JSON/YAML) or natural-language (TXT/MD) rule file."""
    review = _get_review_or_404(repo, review_id)

    if file is not None:
        raw_bytes = await file.read()
        try:
            content = raw_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise RuleParseError("Rule file must be valid UTF-8 text.") from exc
        rule_filename = file.filename or filename
    elif raw_text is not None:
        content = raw_text
        rule_filename = filename
    else:
        raise RuleParseError("Provide multipart 'file' or form field 'raw_text'.")

    result = await parser.parse_and_snapshot(
        review_id=review.id,
        filename=rule_filename,
        raw_content=content,
    )
    repo.save_rule_snapshot(result.snapshot)
    review.rule_snapshot_id = result.snapshot.id
    repo.save(review)

    return RuleUploadResponse(
        review_id=review.id,
        rule_snapshot_id=result.snapshot.id,
        status="validated",
        rule_count=len(result.snapshot.rules),
        warnings=result.warnings,
    )
