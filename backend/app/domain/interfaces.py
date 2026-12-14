"""Domain port interfaces (dependency inversion)."""

from collections.abc import Sequence
from typing import Any, Protocol
from uuid import UUID

from app.domain.entities import (
    AnalysisContext,
    CodeFile,
    EngineResult,
    Finding,
    FindingFeedback,
    Review,
    RuleSetVersion,
)


class StorageBackend(Protocol):
    """Abstraction over local filesystem or object storage."""

    def save_bytes(self, key: str, data: bytes) -> str: ...
    def read_bytes(self, key: str) -> bytes: ...
    def delete(self, key: str) -> None: ...


class LLMRequest(Protocol):
    """Marker protocol for structured LLM requests."""

    system_prompt: str
    user_prompt: str


class LLMProvider(Protocol):
    """Abstraction over cloud or local LLM providers (e.g., Ollama)."""

    @property
    def provider_name(self) -> str: ...

    @property
    def model_name(self) -> str: ...

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[Any],
    ) -> Any: ...


class AnalysisEngine(Protocol):
    """Contract implemented by static, custom, security, and AI engines."""

    @property
    def name(self) -> str: ...

    async def analyze(self, context: AnalysisContext) -> EngineResult: ...


class ReviewRepository(Protocol):
    """Persistence contract for reviews and associated records."""

    def create(self, review: Review) -> Review: ...
    def get(self, review_id: UUID) -> Review | None: ...
    def save(self, review: Review) -> Review: ...
    def list_reviews(
        self, page: int = 1, page_size: int = 20, status: str | None = None
    ) -> tuple[Sequence[Review], int]: ...
    def save_code_files(self, files: Sequence[CodeFile]) -> None: ...
    def save_rule_snapshot(self, snapshot: RuleSetVersion) -> None: ...
    def save_findings(self, findings: Sequence[Finding]) -> None: ...
    def save_feedback(self, feedback: FindingFeedback) -> FindingFeedback: ...
