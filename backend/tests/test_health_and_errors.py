"""Health endpoint and error envelope tests using an in-memory SQLite DB."""

from collections.abc import Generator

import pytest
from app.core.exceptions import InvalidUploadError
from app.infrastructure.database.session import Base, get_db
from app.main import create_app
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    app = create_app()

    @app.get("/_test/error")
    def _trigger_error() -> None:
        raise InvalidUploadError("Unsupported file extension.", details=[{"field": "file"}])

    def override_get_db() -> Generator[Session, None, None]:
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint_ok(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["llm_provider"] == "ollama"
    assert body["llm_model"] == "qwen2.5:3b"
    assert "X-Request-ID" in response.headers


def test_error_envelope_format(client: TestClient) -> None:
    response = client.get("/_test/error", headers={"X-Request-ID": "req-123"})
    assert response.status_code == 400
    body = response.json()
    assert body["error"]["code"] == "INVALID_UPLOAD"
    assert body["error"]["message"] == "Unsupported file extension."
    assert body["error"]["request_id"] == "req-123"
    assert body["error"]["details"] == [{"field": "file"}]
