"""Typed domain and application exceptions."""

from typing import Any


class AppError(Exception):
    """Base application error."""

    code: str = "INTERNAL_ERROR"
    http_status: int = 500

    def __init__(self, message: str, details: list[dict[str, Any]] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or []


class InvalidUploadError(AppError):
    code = "INVALID_UPLOAD"
    http_status = 400


class UploadTooLargeError(AppError):
    code = "UPLOAD_TOO_LARGE"
    http_status = 413


class UnsupportedMediaTypeError(AppError):
    code = "UNSUPPORTED_MEDIA_TYPE"
    http_status = 415


class UnsupportedLanguageError(AppError):
    code = "UNSUPPORTED_LANGUAGE"
    http_status = 422


class RuleParseError(AppError):
    code = "RULE_PARSE_ERROR"
    http_status = 422


class RuleValidationError(AppError):
    code = "RULE_VALIDATION_ERROR"
    http_status = 422


class ReviewNotFoundError(AppError):
    code = "REVIEW_NOT_FOUND"
    http_status = 404


class FindingNotFoundError(AppError):
    code = "FINDING_NOT_FOUND"
    http_status = 404


class AccessDeniedError(AppError):
    code = "ACCESS_DENIED"
    http_status = 403


class InvalidStateTransitionError(AppError):
    code = "INVALID_STATE_TRANSITION"
    http_status = 409


class EngineTimeoutError(AppError):
    code = "ENGINE_TIMEOUT"
    http_status = 504


class ProviderRateLimitError(AppError):
    code = "PROVIDER_RATE_LIMIT"
    http_status = 429


class ProviderUnavailableError(AppError):
    code = "PROVIDER_UNAVAILABLE"
    http_status = 503


class ResultValidationError(AppError):
    code = "RESULT_VALIDATION_ERROR"
    http_status = 500
