# config.py
import os

NOTION_TOKEN = os.getenv("NOTION_TOKEN", "123456789")
NOTION_VERSION = "2025-09-03"

NOTION_PAGE_ID = os.getenv("NOTION_PAGE_ID", "435345f9d4e")

CHUNK_SIZE = 10 * 1024 * 1024  # 10 MB recomendado por Notion

FLASK_DEBUG = True
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5050

