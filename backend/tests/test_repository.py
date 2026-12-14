"""Repository persistence tests using in-memory SQLite."""

from app.domain.entities import CodeFile, Finding, Review
from app.domain.enums import Confidence, FindingType, ReviewStatus, Severity
from app.infrastructure.database.repository import SqlAlchemyReviewRepository
from app.infrastructure.database.session import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


def test_repository_create_get_list_and_save_findings() -> None:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    with session_local() as session:
        repo = SqlAlchemyReviewRepository(session)
        review = repo.create(Review(project_name="demo-repo", configuration={"language": "python"}))

        fetched = repo.get(review.id)
        assert fetched is not None
        assert fetched.project_name == "demo-repo"
        assert fetched.status == ReviewStatus.CREATED

        code_file = CodeFile(
            review_id=review.id,
            relative_path="src/main.py",
            language="python",
            storage_key="reviews/demo/main.py",
            content_hash="abc123",
            byte_size=120,
            line_count=10,
        )
        repo.save_code_files([code_file])

        finding = Finding(
            review_id=review.id,
            code_file_id=code_file.id,
            rule_key="SEC-001",
            title="Hardcoded secret",
            description="Avoid embedding secrets in source code.",
            severity=Severity.HIGH,
            confidence=Confidence.HIGH,
            finding_type=FindingType.CONFIRMED_VIOLATION,
            start_line=4,
            end_line=4,
            evidence="API_KEY = 'secret'",
            recommendation="Use environment variables.",
            engine_name="security",
            fingerprint="fp-1",
        )
        repo.save_findings([finding])

        items, total = repo.list_reviews(page=1, page_size=10)
        assert total == 1
        assert len(items) == 1
        assert items[0].id == review.id
