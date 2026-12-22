import os
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent

load_dotenv(PROJECT_ROOT / ".env")


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def _parse_list(value: str | None, default: list[str] | None = None) -> list[str]:
    if not value:
        return default or []
    return [item.strip() for item in value.split(",") if item.strip()]


SECRET_KEY = os.getenv("SECRET_KEY", "unsafe-dev-secret-key")
DEBUG = _parse_bool(os.getenv("DEBUG"), default=True)
ALLOWED_HOSTS = _parse_list(
    os.getenv("ALLOWED_HOSTS"), default=["127.0.0.1", "localhost"]
)

DATABASE = {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": os.getenv("DB_NAME", "my_cloud"),
    "USER": os.getenv("DB_USER", "postgres"),
    "PASSWORD": os.getenv("DB_PASSWORD", ""),
    "HOST": os.getenv("DB_HOST", "127.0.0.1"),
    "PORT": os.getenv("DB_PORT", "5432"),
}

_raw_storage_root = os.getenv("STORAGE_ROOT", "./storage")
_storage_path = Path(_raw_storage_root)
STORAGE_ROOT = (
    _storage_path
    if _storage_path.is_absolute()
    else (BACKEND_DIR / _storage_path).resolve()
)

DEFAULT_ADMIN = {
    "username": os.getenv("DEFAULT_ADMIN_USERNAME", "admin"),
    "email": os.getenv("DEFAULT_ADMIN_EMAIL", "admin@example.local"),
    "password": os.getenv("DEFAULT_ADMIN_PASSWORD", "admin123"),
}
