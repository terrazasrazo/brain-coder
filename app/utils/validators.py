"""Pydantic models for API payloads."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field, field_validator


class ZoteroCopyRequest(BaseModel):
    source_paths: list[str] = Field(min_length=1)
    destination_dir: str

    @field_validator("source_paths")
    @classmethod
    def validate_sources(cls, value: list[str]) -> list[str]:
        cleaned = [str(Path(path).expanduser()) for path in value if str(path).strip()]
        if not cleaned:
            raise ValueError("Se requiere al menos una ruta de origen válida")
        return cleaned

    @field_validator("destination_dir")
    @classmethod
    def validate_destination(cls, value: str) -> str:
        cleaned = str(Path(value).expanduser())
        if not cleaned.strip():
            raise ValueError("La carpeta destino es obligatoria")
        return cleaned

