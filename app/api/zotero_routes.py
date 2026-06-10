from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.config import Config
from app.services.zotero_service import ZoteroService
from app.utils.file_system import copy_file_preserve_metadata, resolve_zotero_storage_path
from app.utils.validators import ZoteroCopyRequest

zotero_bp = Blueprint("zotero", __name__)


@zotero_bp.get("/api/zotero/health")
def health() -> tuple[dict, int]:
    return jsonify({"status": "ok", "module": "zotero"}), 200


@zotero_bp.get("/api/zotero/libraries")
def libraries() -> tuple[dict, int]:
    database_path = request.args.get("database_path") or Config.ZOTERO_DB_PATH
    if not database_path:
        return jsonify({"status": "error", "error": "Falta `database_path`"}), 400

    try:
        service = ZoteroService(database_path)
        libraries = service.list_libraries()
        return jsonify({"status": "success", "data": libraries}), 200
    except Exception as exc:
        return jsonify({"status": "error", "error": str(exc)}), 400


@zotero_bp.get("/api/zotero/libraries/<int:collection_id>/items")
def library_items(collection_id: int) -> tuple[dict, int]:
    database_path = request.args.get("database_path") or Config.ZOTERO_DB_PATH
    if not database_path:
        return jsonify({"status": "error", "error": "Falta `database_path`"}), 400

    storage_dir = request.args.get("storage_dir")

    try:
        service = ZoteroService(database_path)
        items = service.list_collection_items(collection_id)

        if storage_dir:
            for item in items:
                for attachment in item["attachments"]:
                    attachment["fullPath"] = str(resolve_zotero_storage_path(storage_dir, attachment["relativePath"]))

        return jsonify({"status": "success", "data": items}), 200
    except Exception as exc:
        return jsonify({"status": "error", "error": str(exc)}), 400


@zotero_bp.post("/api/zotero/copy")
def copy_files() -> tuple[dict, int]:
    try:
        payload = ZoteroCopyRequest.model_validate(request.get_json(force=True))
        copied = []

        for source_path in payload.source_paths:
            dest_path = copy_file_preserve_metadata(source_path, payload.destination_dir)
            copied.append(str(dest_path))

        return jsonify({"status": "success", "copied": copied, "count": len(copied)}), 200
    except Exception as exc:
        return jsonify({"status": "error", "error": str(exc)}), 400
