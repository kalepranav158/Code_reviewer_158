"""Ollama LLM provider adapter supporting structured JSON outputs."""

import json
from typing import Any

import httpx
from pydantic import BaseModel, ValidationError

from app.core.exceptions import ProviderUnavailableError, ResultValidationError
from app.core.logging import get_logger

logger = get_logger(__name__)


class OllamaLLMProvider:
    """Adapter for local Ollama server using /api/chat."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen2.5:3b",
        timeout_seconds: int = 60,
        max_retries: int = 2,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout = timeout_seconds
        self._max_retries = max_retries

    @property
    def provider_name(self) -> str:
        return "ollama"

    @property
    def model_name(self) -> str:
        return self._model

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[BaseModel],
    ) -> Any:
        """Call Ollama chat API with JSON schema enforcement and validate with Pydantic."""
        payload = {
            "model": self._model,
            "stream": False,
            "format": response_schema.model_json_schema(),
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {
                "temperature": 0.1,
            },
        }

        last_error: Exception | None = None
        for attempt in range(self._max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self._timeout) as client:
                    response = await client.post(f"{self._base_url}/api/chat", json=payload)
                if response.status_code >= 500:
                    raise ProviderUnavailableError(
                        f"Ollama returned status {response.status_code}"
                    )
                response.raise_for_status()
                body = response.json()
                content = body.get("message", {}).get("content", "")
                parsed = json.loads(content)
                return response_schema.model_validate(parsed)
            except (httpx.ConnectError, httpx.TimeoutException, ProviderUnavailableError) as exc:
                last_error = exc
                logger.warning(
                    "Ollama request failed, retrying",
                    extra={"status": f"attempt_{attempt + 1}"},
                )
            except (json.JSONDecodeError, ValidationError, httpx.HTTPStatusError) as exc:
                raise ResultValidationError(
                    f"Ollama returned invalid structured output: {exc}"
                ) from exc

        raise ProviderUnavailableError(
            f"Ollama provider unavailable after {self._max_retries + 1} attempts: {last_error}"
        )
