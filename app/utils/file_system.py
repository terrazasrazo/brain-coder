"""Filesystem helpers for Zotero extraction and safe copying."""

from __future__ import annotations

import os
import shutil
import sqlite3
import tempfile
from pathlib import Path


def create_shadow_copy_and_connect(original_db_path: str | Path) -> tuple[sqlite3.Connection, Path]:
    source = Path(original_db_path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"No existe la base de datos: {source}")

    temp_dir = Path(tempfile.gettempdir())
    shadow_db_path = temp_dir / "zotero_shadow.sqlite"
    shutil.copy2(source, shadow_db_path)

    uri = f"file:{shadow_db_path}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn, shadow_db_path


def ensure_directory(path: str | Path) -> Path:
    directory = Path(path).expanduser().resolve()
    if not directory.exists():
        raise FileNotFoundError(f"No existe el directorio: {directory}")
    if not directory.is_dir():
        raise NotADirectoryError(f"No es un directorio: {directory}")
    if not os.access(directory, os.W_OK):
        raise PermissionError(f"Sin permisos de escritura en: {directory}")
    return directory


def unique_destination_path(destination_dir: Path, filename: str) -> Path:
    base = Path(filename).stem
    suffix = Path(filename).suffix
    candidate = destination_dir / filename
    index = 1

    while candidate.exists():
        candidate = destination_dir / f"{base} ({index}){suffix}"
        index += 1

    return candidate


def copy_file_preserve_metadata(source_path: str | Path, destination_dir: str | Path) -> Path:
    source = Path(source_path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"No existe el archivo: {source}")

    dest_dir = ensure_directory(destination_dir)
    dest_path = unique_destination_path(dest_dir, source.name)
    shutil.copy2(source, dest_path)
    return dest_path


def resolve_zotero_storage_path(storage_dir: str | Path, relative_path: str) -> Path:
    storage = Path(storage_dir).expanduser().resolve()
    if not storage.exists():
        raise FileNotFoundError(f"No existe el directorio storage: {storage}")
    if not storage.is_dir():
        raise NotADirectoryError(f"No es un directorio: {storage}")

    if relative_path.startswith("storage:"):
        relative_path = relative_path.split(":", 1)[1]

    relative = relative_path.lstrip("/")
    full_path = storage / relative
    if not full_path.exists():
        raise FileNotFoundError(f"No existe el archivo en storage: {full_path}")

    return full_path
