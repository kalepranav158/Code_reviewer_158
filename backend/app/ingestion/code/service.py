"""Safe source code and archive ingestion service (04_CODE_INGESTION.md)."""

import hashlib
import io
import stat
import zipfile
from dataclasses import dataclass
from pathlib import PurePosixPath
from uuid import UUID

from pydantic import BaseModel, Field

from app.core.config import Settings
from app.core.exceptions import InvalidUploadError, UploadTooLargeError
from app.domain.entities import CodeFile
from app.domain.enums import IngestionStatus
from app.domain.interfaces import StorageBackend

EXTENSION_LANGUAGE_MAP: dict[str, str] = {
    ".py": "python",
    ".pyi": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".go": "go",
    ".rs": "rust",
    ".rb": "ruby",
    ".php": "php",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".hpp": "cpp",
    ".cs": "csharp",
    ".sql": "sql",
    ".sh": "shell",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".json": "json",
    ".md": "markdown",
    ".txt": "text",
}

EXCLUDED_DIRS: set[str] = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
    ".idea",
    ".vscode",
}

ALLOWED_SOURCE_EXTENSIONS: set[str] = set(EXTENSION_LANGUAGE_MAP.keys())


@dataclass(frozen=True)
class UploadedFilePayload:
    filename: str
    content: bytes


class RejectedFile(BaseModel):
    path: str
    reason: str


class IngestionResult(BaseModel):
    accepted_files: list[CodeFile] = Field(default_factory=list)
    rejected_files: list[RejectedFile] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    detected_languages: list[str] = Field(default_factory=list)


def normalize_relative_path(raw_path: str) -> str:
    """Normalize and validate a relative file path against traversal attacks."""
    replaced = raw_path.replace("\\", "/").strip()
    if not replaced or replaced.startswith("/"):
        raise InvalidUploadError(f"Absolute or empty path is not allowed: {raw_path}")
    if len(replaced) >= 2 and replaced[1] == ":":
        raise InvalidUploadError(f"Drive-prefixed path is not allowed: {raw_path}")

    parts = [part for part in replaced.split("/") if part not in ("", ".")]
    if not parts or any(part == ".." for part in parts):
        raise InvalidUploadError(f"Path traversal detected: {raw_path}")

    return str(PurePosixPath(*parts))


def is_excluded_path(relative_path: str) -> bool:
    """Return True if path resides inside an excluded directory."""
    parts = PurePosixPath(relative_path).parts
    return any(part in EXCLUDED_DIRS for part in parts[:-1])


def detect_language(
    relative_path: str,
    text: str,
    language_override: str | None = None,
) -> str:
    """Detect language using override, extension, and content heuristics."""
    if language_override and language_override.strip().lower() not in ("", "auto"):
        return language_override.strip().lower()

    suffix = PurePosixPath(relative_path).suffix.lower()
    if suffix in EXTENSION_LANGUAGE_MAP:
        return EXTENSION_LANGUAGE_MAP[suffix]

    first_line = text.splitlines()[0].strip() if text else ""
    if first_line.startswith("#!") and "python" in first_line.lower():
        return "python"
    if first_line.startswith("#!") and ("bash" in first_line.lower() or "sh" in first_line.lower()):
        return "shell"

    return "unknown"


class CodeIngestionService:
    """Validates, normalizes, hashes, and stores uploaded source code."""

    def __init__(self, storage: StorageBackend, settings: Settings) -> None:
        self._storage = storage
        self._settings = settings

    def ingest_files(
        self,
        review_id: UUID,
        uploads: list[UploadedFilePayload],
        language_override: str | None = None,
    ) -> IngestionResult:
        """Ingest one or more individual files or ZIP archives."""
        if not uploads:
            raise InvalidUploadError("No source files were provided.")

        total_upload_bytes = sum(len(item.content) for item in uploads)
        if total_upload_bytes > self._settings.max_upload_bytes:
            raise UploadTooLargeError(
                f"Total upload size ({total_upload_bytes} bytes) exceeds limit "
                f"({self._settings.max_upload_bytes} bytes)."
            )

        accepted: list[CodeFile] = []
        rejected: list[RejectedFile] = []
        warnings: list[str] = []
        seen_paths: set[str] = set()

        for upload in uploads:
            if upload.filename.lower().endswith(".zip"):
                self._ingest_zip(
                    review_id=review_id,
                    archive_bytes=upload.content,
                    language_override=language_override,
                    accepted=accepted,
                    rejected=rejected,
                    warnings=warnings,
                    seen_paths=seen_paths,
                )
            else:
                self._ingest_single_file(
                    review_id=review_id,
                    raw_path=upload.filename,
                    raw_bytes=upload.content,
                    language_override=language_override,
                    accepted=accepted,
                    rejected=rejected,
                    warnings=warnings,
                    seen_paths=seen_paths,
                )

        if len(accepted) > self._settings.max_file_count:
            raise UploadTooLargeError(
                f"Accepted file count ({len(accepted)}) exceeds limit "
                f"({self._settings.max_file_count})."
            )

        languages = sorted({f.language for f in accepted})
        return IngestionResult(
            accepted_files=accepted,
            rejected_files=rejected,
            warnings=warnings,
            detected_languages=languages,
        )

    def ingest_plain_text(
        self,
        review_id: UUID,
        code_text: str,
        filename: str = "snippet.py",
        language_override: str | None = None,
    ) -> IngestionResult:
        """Ingest pasted source code text."""
        if not code_text or not code_text.strip():
            raise InvalidUploadError("Pasted source code cannot be empty.")
        payload = UploadedFilePayload(filename=filename, content=code_text.encode("utf-8"))
        return self.ingest_files(review_id, [payload], language_override=language_override)

    def _ingest_zip(
        self,
        review_id: UUID,
        archive_bytes: bytes,
        language_override: str | None,
        accepted: list[CodeFile],
        rejected: list[RejectedFile],
        warnings: list[str],
        seen_paths: set[str],
    ) -> None:
        try:
            zf = zipfile.ZipFile(io.BytesIO(archive_bytes))
        except zipfile.BadZipFile as exc:
            raise InvalidUploadError("Uploaded ZIP archive is invalid or corrupted.") from exc

        with zf:
            entries = zf.infolist()
            if len(entries) > self._settings.max_archive_entries:
                raise UploadTooLargeError(
                    f"Archive entry count ({len(entries)}) exceeds limit "
                    f"({self._settings.max_archive_entries})."
                )

            expanded_bytes = 0
            for info in entries:
                if info.is_dir():
                    continue

                # Reject symlinks stored in Unix external_attr
                unix_mode = (info.external_attr >> 16) & 0o170000
                if unix_mode == stat.S_IFLNK:
                    rejected.append(RejectedFile(path=info.filename, reason="Symlink not allowed"))
                    continue

                try:
                    norm_path = normalize_relative_path(info.filename)
                except InvalidUploadError as exc:
                    rejected.append(RejectedFile(path=info.filename, reason=exc.message))
                    continue

                if norm_path.lower().endswith(".zip"):
                    rejected.append(
                        RejectedFile(path=norm_path, reason="Nested ZIP archives are not allowed")
                    )
                    continue

                if is_excluded_path(norm_path):
                    warnings.append(f"Excluded generated/vendor path: {norm_path}")
                    continue

                if info.file_size > self._settings.max_single_file_bytes:
                    rejected.append(
                        RejectedFile(path=norm_path, reason="File exceeds single-file size limit")
                    )
                    continue

                # Read with bounded decompression check to defeat spoofed ZIP headers
                with zf.open(info, "r") as member:
                    chunk_limit = self._settings.max_single_file_bytes + 1
                    raw_bytes = member.read(chunk_limit)

                if len(raw_bytes) > self._settings.max_single_file_bytes:
                    raise UploadTooLargeError(
                        f"Archive member '{norm_path}' exceeds single-file expanded size limit."
                    )

                expanded_bytes += len(raw_bytes)
                if expanded_bytes > self._settings.max_expanded_archive_bytes:
                    raise UploadTooLargeError(
                        f"Expanded archive size exceeds limit "
                        f"({self._settings.max_expanded_archive_bytes} bytes)."
                    )

                self._ingest_single_file(
                    review_id=review_id,
                    raw_path=norm_path,
                    raw_bytes=raw_bytes,
                    language_override=language_override,
                    accepted=accepted,
                    rejected=rejected,
                    warnings=warnings,
                    seen_paths=seen_paths,
                )

    def _ingest_single_file(
        self,
        review_id: UUID,
        raw_path: str,
        raw_bytes: bytes,
        language_override: str | None,
        accepted: list[CodeFile],
        rejected: list[RejectedFile],
        warnings: list[str],
        seen_paths: set[str],
    ) -> None:
        norm_path = normalize_relative_path(raw_path)

        if norm_path in seen_paths:
            rejected.append(RejectedFile(path=norm_path, reason="Duplicate file path"))
            warnings.append(f"Skipped duplicate path: {norm_path}")
            return

        if len(raw_bytes) > self._settings.max_single_file_bytes:
            rejected.append(
                RejectedFile(path=norm_path, reason="File exceeds single-file size limit")
            )
            return

        if len(raw_bytes) == 0:
            rejected.append(RejectedFile(path=norm_path, reason="File is empty"))
            return

        suffix = PurePosixPath(norm_path).suffix.lower()
        if suffix and suffix not in ALLOWED_SOURCE_EXTENSIONS:
            rejected.append(
                RejectedFile(path=norm_path, reason=f"Unsupported file extension: {suffix}")
            )
            return

        # Binary file heuristic (null bytes)
        if b"\x00" in raw_bytes:
            rejected.append(RejectedFile(path=norm_path, reason="Binary file content detected"))
            return

        encoding = "utf-8"
        try:
            decoded = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            try:
                decoded = raw_bytes.decode("latin-1")
                encoding = "latin-1"
                warnings.append(f"Decoded '{norm_path}' using latin-1 fallback.")
            except UnicodeDecodeError:
                rejected.append(RejectedFile(path=norm_path, reason="Unable to decode text file"))
                return

        normalized_text = decoded.replace("\r\n", "\n").replace("\r", "\n")
        line_count = len(normalized_text.splitlines()) or 1
        content_hash = hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()
        language = detect_language(norm_path, normalized_text, language_override)
        if language == "unknown":
            warnings.append(f"Language could not be detected for '{norm_path}'; marked unknown.")

        storage_key = f"reviews/{review_id}/code/{norm_path}"
        self._storage.save_bytes(storage_key, normalized_text.encode("utf-8"))

        seen_paths.add(norm_path)
        accepted.append(
            CodeFile(
                review_id=review_id,
                relative_path=norm_path,
                language=language,
                storage_key=storage_key,
                content_hash=content_hash,
                byte_size=len(raw_bytes),
                line_count=line_count,
                encoding=encoding,
                ingestion_status=IngestionStatus.ACCEPTED,
            )
        )
