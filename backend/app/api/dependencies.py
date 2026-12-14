"""FastAPI dependency wiring for services and infrastructure adapters."""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.domain.interfaces import LLMProvider, ReviewRepository, StorageBackend
from app.infrastructure.database.repository import SqlAlchemyReviewRepository
from app.infrastructure.database.session import get_db
from app.infrastructure.llm.ollama import OllamaLLMProvider
from app.infrastructure.storage.local import LocalStorageBackend
from app.ingestion.code.service import CodeIngestionService
from app.ingestion.rules.parser import RuleParserService


def get_review_repository(db: Session = Depends(get_db)) -> ReviewRepository:
    return SqlAlchemyReviewRepository(db)


def get_storage_backend(settings: Settings = Depends(get_settings)) -> StorageBackend:
    return LocalStorageBackend(settings.local_storage_path)


def get_llm_provider(settings: Settings = Depends(get_settings)) -> LLMProvider:
    return OllamaLLMProvider(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.llm_timeout_seconds,
        max_retries=settings.llm_max_retries,
    )


def get_code_ingestion_service(
    storage: StorageBackend = Depends(get_storage_backend),
    settings: Settings = Depends(get_settings),
) -> CodeIngestionService:
    return CodeIngestionService(storage=storage, settings=settings)


def get_rule_parser_service(
    storage: StorageBackend = Depends(get_storage_backend),
    llm: LLMProvider = Depends(get_llm_provider),
) -> RuleParserService:
    return RuleParserService(storage=storage, llm_provider=llm)
