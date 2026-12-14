"""End-to-end API tests for review creation, code upload, rule upload, and listing."""

from collections.abc import Generator
from pathlib import Path

import pytest
from app.api.dependencies import get_llm_provider, get_storage_backend
from app.infrastructure.database.session import Base, get_db
from app.infrastructure.storage.local import LocalStorageBackend
from app.main import create_app
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool


@pytest.fixture()
def api_client(tmp_path: Path) -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    app = create_app()
    storage = LocalStorageBackend(tmp_path / "storage")

    def override_get_db() -> Generator[Session, None, None]:
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_storage_backend] = lambda: storage
    app.dependency_overrides[get_llm_provider] = lambda: None

    with TestClient(app) as client:
        yield client


def test_review_create_upload_code_and_rules_flow(api_client: TestClient) -> None:
    create_resp = api_client.post(
        "/api/v1/reviews",
        json={"project_name": "sample-100-lines", "language": "python"},
    )
    assert create_resp.status_code == 201
    review_id = create_resp.json()["review_id"]

    # Upload Python code via multipart
    code_resp = api_client.post(
        f"/api/v1/reviews/{review_id}/code",
        files={
            "files": ("main.py", b"def greet(name):\n    return f'hi {name}'\n", "text/x-python")
        },
    )
    assert code_resp.status_code == 200
    assert code_resp.json()["accepted_files"] == 1
    assert code_resp.json()["files"][0]["language"] == "python"

    # Upload structured JSON rules
    rules_json = (
        b'{"rules": [{"rule_key": "STY-001", "title": "Use docstrings", '
        b'"description": "Public functions should have docstrings.", '
        b'"category": "style", "severity": "low"}]}'
    )
    rules_resp = api_client.post(
        f"/api/v1/reviews/{review_id}/rules",
        files={"file": ("rules.json", rules_json, "application/json")},
    )
    assert rules_resp.status_code == 200
    assert rules_resp.json()["rule_count"] == 1

    # List reviews
    list_resp = api_client.get("/api/v1/reviews")
    assert list_resp.status_code == 200
    assert list_resp.json()["total"] == 1
    assert list_resp.json()["items"][0]["review_id"] == review_id
