"""Read-only access helpers for Zotero databases."""

from __future__ import annotations

from pathlib import Path

from app.utils.file_system import create_shadow_copy_and_connect


class ZoteroService:
    def __init__(self, database_path: str | Path):
        self.database_path = Path(database_path)

    def list_libraries(self) -> list[dict]:
        conn, shadow_path = create_shadow_copy_and_connect(self.database_path)
        try:
            cursor = conn.cursor()
            query = """
                SELECT
                    collections.collectionID,
                    collections.collectionName,
                    collections.key,
                    collections.libraryID,
                    collections.parentCollectionID,
                    parent_collections.collectionName AS parentCollectionName,
                    (
                        SELECT COUNT(DISTINCT collectionItems.itemID)
                        FROM collectionItems
                        WHERE collectionItems.collectionID = collections.collectionID
                    ) AS itemCount,
                    (
                        SELECT COUNT(DISTINCT collectionItems.itemID)
                        FROM collectionItems
                        JOIN itemAttachments ON itemAttachments.parentItemID = collectionItems.itemID
                        WHERE collectionItems.collectionID = collections.collectionID
                    ) AS itemWithAttachmentsCount,
                    (
                        SELECT COUNT(*)
                        FROM collectionItems
                        JOIN itemAttachments ON itemAttachments.parentItemID = collectionItems.itemID
                        WHERE collectionItems.collectionID = collections.collectionID
                    ) AS attachmentCount
                FROM collections
                LEFT JOIN collections AS parent_collections
                    ON parent_collections.collectionID = collections.parentCollectionID
                ORDER BY collections.collectionName COLLATE NOCASE ASC
            """
            rows = cursor.execute(query).fetchall()
            return [
                {
                    "collectionID": row["collectionID"],
                    "key": row["key"],
                    "name": row["collectionName"],
                    "libraryID": row["libraryID"],
                    "parentCollectionID": row["parentCollectionID"],
                    "parentCollectionName": row["parentCollectionName"],
                    "itemCount": row["itemCount"] or 0,
                    "itemWithAttachmentsCount": row["itemWithAttachmentsCount"] or 0,
                    "attachmentCount": row["attachmentCount"] or 0,
                }
                for row in rows
            ]
        finally:
            conn.close()
            if shadow_path.exists():
                shadow_path.unlink(missing_ok=True)

    def list_collection_items(self, collection_id: int) -> list[dict]:
        conn, shadow_path = create_shadow_copy_and_connect(self.database_path)
        try:
            cursor = conn.cursor()
            query = """
                SELECT
                    parent_items.itemID AS parentItemID,
                    parent_items.key AS parentItemKey,
                    itemDataValues.value AS title,
                    attachments.itemID AS attachmentItemID,
                    attachments.key AS attachmentKey,
                    itemAttachments.path AS attachmentPath,
                    itemAttachments.linkMode AS linkMode,
                    itemAttachments.contentType AS contentType
                FROM collectionItems
                JOIN items AS parent_items ON parent_items.itemID = collectionItems.itemID
                LEFT JOIN itemAttachments ON itemAttachments.parentItemID = parent_items.itemID
                LEFT JOIN items AS attachments ON attachments.itemID = itemAttachments.itemID
                LEFT JOIN itemData ON itemData.itemID = parent_items.itemID
                LEFT JOIN fieldsCombined ON fieldsCombined.fieldID = itemData.fieldID
                LEFT JOIN itemDataValues ON itemDataValues.valueID = itemData.valueID
                WHERE collectionItems.collectionID = ?
                  AND (fieldsCombined.fieldName = 'title' OR fieldsCombined.fieldName IS NULL)
                ORDER BY COALESCE(itemDataValues.value, parent_items.key) COLLATE NOCASE ASC
            """
            rows = cursor.execute(query, (collection_id,)).fetchall()

            items: dict[int, dict] = {}
            for row in rows:
                data = dict(row)
                parent_item_id = data["parentItemID"]
                item = items.setdefault(
                    parent_item_id,
                    {
                        "itemID": parent_item_id,
                        "title": data.get("title") or data.get("parentItemKey") or f"Item {parent_item_id}",
                        "attachments": [],
                    },
                )

                attachment_path = data.get("attachmentPath")
                if not attachment_path:
                    continue

                item["attachments"].append(
                    {
                        "attachmentItemID": data.get("attachmentItemID"),
                        "attachmentKey": data.get("attachmentKey"),
                        "relativePath": attachment_path,
                        "path": attachment_path,
                        "filename": Path(attachment_path).name,
                        "linkMode": data.get("linkMode"),
                        "contentType": data.get("contentType"),
                    }
                )

            return list(items.values())
        finally:
            conn.close()
            if shadow_path.exists():
                shadow_path.unlink(missing_ok=True)
