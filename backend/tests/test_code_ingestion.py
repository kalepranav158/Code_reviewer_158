"""Unit and security tests for CodeIngestionService (04_CODE_INGESTION.md)."""

import io
import stat
import zipfile
from pathlib import Path
from uuid import uuid4

import pytest
from app.core.config import Settings
from app.core.exceptions import UploadTooLargeError
from app.infrastructure.storage.local import LocalStorageBackend
from app.ingestion.code.service import CodeIngestionService, UploadedFilePayload


def _make_service(tmp_path: Path, **setting_overrides) -> CodeIngestionService:
    storage = LocalStorageBackend(tmp_path / "storage")
    settings = Settings(local_storage_path=str(tmp_path / "storage"), **setting_overrides)
    return CodeIngestionService(storage=storage, settings=settings)


def _build_zip(entries: list[tuple[str, bytes, int | None]]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data, unix_mode in entries:
            info = zipfile.ZipInfo(name)
            if unix_mode is not None:
                info.external_attr = (unix_mode & 0xFFFF) << 16
            zf.writestr(info, data)
    return buf.getvalue()


def test_ingest_single_python_file_normalizes_crlf(tmp_path: Path) -> None:
    svc = _make_service(tmp_path)
    result = svc.ingest_files(
        uuid4(),
        [UploadedFilePayload("src/app.py", b"x = 1\r\ny = 2\r\n")],
    )
    assert len(result.accepted_files) == 1
    assert result.rejected_files == []
    cf = result.accepted_files[0]
    assert cf.relative_path == "src/app.py"
    assert cf.language == "python"
    assert cf.line_count == 2


def test_ingest_zip_rejects_traversal_symlink_and_nested_zip(tmp_path: Path) -> None:
    svc = _make_service(tmp_path)
    archive = _build_zip(
        [
            ("src/ok.py", b"print('ok')\n", None),
            ("../escape.py", b"print('bad')\n", None),
            ("/abs/path.py", b"print('abs')\n", None),
            ("link.py", b"target.py", stat.S_IFLNK | 0o777),
            ("nested/inner.zip", b"PK\x03\x04", None),
            ("node_modules/pkg/index.js", b"console.log(1);", None),
        ]
    )
    result = svc.ingest_files(uuid4(), [UploadedFilePayload("bundle.zip", archive)])
    assert [f.relative_path for f in result.accepted_files] == ["src/ok.py"]
    rejected_paths = {r.path for r in result.rejected_files}
    assert "../escape.py" in rejected_paths
    assert "/abs/path.py" in rejected_paths
    assert "link.py" in rejected_paths
    assert "nested/inner.zip" in rejected_paths


def test_ingest_zip_bomb_blocked(tmp_path: Path) -> None:
    svc = _make_service(tmp_path, max_expanded_archive_bytes=500, max_single_file_bytes=400)
    archive = _build_zip(
        [
            ("part1.py", b"a = 1\n" * 50, None),
            ("part2.py", b"b = 2\n" * 50, None),
        ]
    )
    with pytest.raises(UploadTooLargeError):
        svc.ingest_files(uuid4(), [UploadedFilePayload("bomb.zip", archive)])


def test_ingest_rejects_binary_empty_and_unknown_extension(tmp_path: Path) -> None:
    svc = _make_service(tmp_path)
    result = svc.ingest_files(
        uuid4(),
        [
            UploadedFilePayload("bin.py", b"\x00\x01\x02"),
            UploadedFilePayload("empty.py", b""),
            UploadedFilePayload("Makefile", b"all:\n\techo hi\n"),
        ],
    )
    assert len(result.accepted_files) == 1
    assert result.accepted_files[0].relative_path == "Makefile"
    assert result.accepted_files[0].language == "unknown"
    assert len(result.rejected_files) == 2
