from __future__ import annotations

import json
from pathlib import Path

from flask import Blueprint, Response, jsonify, request

from app.services.docling_engine import extract_clean_markdown
from app.utils.converter import get_pdf_list, save_markdown

converter_bp = Blueprint("converter", __name__)


@converter_bp.get("/api/converter/health")
def health() -> tuple[dict, int]:
    return jsonify({"status": "ok", "module": "converter"}), 200


@converter_bp.post("/api/converter/count")
def count_pdfs() -> tuple[dict, int]:
    payload = request.get_json(force=True, silent=True) or {}
    source = payload.get("source")
    if not source:
        return jsonify({"status": "error", "error": "Falta `source`"}), 400

    try:
        pdf_files = get_pdf_list(source)
        return jsonify({"status": "success", "count": len(pdf_files)}), 200
    except Exception as exc:
        return jsonify({"status": "error", "error": str(exc)}), 400


@converter_bp.get("/api/converter/process")
def process_directory() -> Response:
    source = request.args.get("source")
    destination = request.args.get("destination")

    if not source or not destination:
        return Response(
            json.dumps({"status": "error", "error": "Faltan `source` o `destination`"}) + "\n",
            mimetype="text/event-stream",
            status=400,
        )

    pdf_files = get_pdf_list(source)
    total_files = len(pdf_files)

    def generate_progress():
        if total_files == 0:
            yield f"data: {json.dumps({'status': 'success', 'progress': 100, 'message': 'No se encontraron PDFs'})}\n\n"
            return

        for index, pdf in enumerate(pdf_files):
            try:
                md_content = extract_clean_markdown(str(pdf))
                output_path = save_markdown(md_content, destination, pdf)
                progress = int(((index + 1) / total_files) * 100)
                event_data = {
                    "status": "success",
                    "file": str(pdf),
                    "output": str(output_path),
                    "progress": progress,
                }
                yield f"data: {json.dumps(event_data)}\n\n"
            except Exception as exc:
                progress = int(((index + 1) / total_files) * 100)
                error_data = {
                    "status": "error",
                    "file": str(pdf),
                    "error": str(exc),
                    "progress": progress,
                }
                yield f"data: {json.dumps(error_data)}\n\n"

        yield f"data: {json.dumps({'status': 'done', 'progress': 100})}\n\n"

    return Response(generate_progress(), mimetype="text/event-stream")
