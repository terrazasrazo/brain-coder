"""Singleton wrapper around Docling's document converter."""

from __future__ import annotations

from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter


class DoclingEngine:
    _instance: DocumentConverter | None = None

    @classmethod
    def get_engine(cls) -> DocumentConverter:
        if cls._instance is None:
            pipeline_options = PdfPipelineOptions()
            pipeline_options.do_table_structure = True
            cls._instance = DocumentConverter(
                format_options={"pdf": {"pipeline_options": pipeline_options}}
            )
        return cls._instance


def extract_clean_markdown(pdf_path: str) -> str:
    engine = DoclingEngine.get_engine()
    doc_result = engine.convert(pdf_path)

    clean_markdown = []
    for item, _level in doc_result.document.iterate_items():
        label = getattr(item, "label", None)
        if label in {"header", "footer", "page_number"}:
            continue

        exporter = getattr(item, "export_to_markdown", None)
        if callable(exporter):
            markdown = exporter()
            if markdown:
                clean_markdown.append(markdown)

    return "\n\n".join(clean_markdown).strip() + ("\n" if clean_markdown else "")

