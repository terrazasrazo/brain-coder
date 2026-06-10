"""Application configuration helpers."""

import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    HOST = os.getenv("HOST", "127.0.0.1")
    PORT = int(os.getenv("PORT", "5000"))
    DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"
    ZOTERO_DB_PATH = os.getenv("ZOTERO_DB_PATH", "/mnt/c/Users/terrazasrazo/Zotero/zotero.sqlite")
