import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
GENERATED_DIR = BASE_DIR / "data" / "generated"
TEMP_DIR = BASE_DIR / "data" / "temp"
PROMPT_DIR = BASE_DIR / "prompts"
LOG_DIR = BASE_DIR / "logs"

MYSQL_CONFIG = {
    "host": os.getenv("OWNLY_MYSQL_HOST", "127.0.0.1"),
    "port": int(os.getenv("OWNLY_MYSQL_PORT", "3306")),
    "user": os.getenv("OWNLY_MYSQL_USER", "root"),
    "password": os.getenv("OWNLY_MYSQL_PASSWORD", ""),
    "database": os.getenv("OWNLY_MYSQL_DATABASE", "ownly"),
    "charset": "utf8mb4",
}

API_HOST = os.getenv("OWNLY_API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("OWNLY_API_PORT", "8001"))
