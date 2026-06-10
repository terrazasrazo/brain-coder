"""Helpers for PDF discovery and markdown persistence."""

from __future__ import annotations

from pathlib import Path


def get_pdf_list(source_dir: str) -> list[Path]:
    source = Path(source_dir).expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(f"No existe el directorio fuente: {source}")
    if not source.is_dir():
        raise NotADirectoryError(f"No es un directorio: {source}")

    return sorted(path for path in source.rglob("*.pdf") if path.is_file())


def save_markdown(markdown: str, destination_dir: str, pdf_path: str | Path) -> Path:
    dest_dir = Path(destination_dir).expanduser().resolve()
    if not dest_dir.exists():
        raise FileNotFoundError(f"No existe el directorio destino: {dest_dir}")
    if not dest_dir.is_dir():
        raise NotADirectoryError(f"No es un directorio: {dest_dir}")

    pdf = Path(pdf_path)
    md_path = dest_dir / f"{pdf.stem}.md"
    counter = 1
    while md_path.exists():
        md_path = dest_dir / f"{pdf.stem} ({counter}).md"
        counter += 1

    md_path.write_text(markdown, encoding="utf-8")
    return md_path

