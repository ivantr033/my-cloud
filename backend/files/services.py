import logging
import shutil
import uuid
from pathlib import Path
from django.conf import settings
from django.core.files.uploadedfile import UploadedFile
from accounts.models import User

logger = logging.getLogger("files")


def get_storage_root() -> Path:
    root = Path(settings.STORAGE_ROOT).resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def ensure_user_storage_dir(user: User) -> Path:
    root = get_storage_root()
    user_dir = (root / user.storage_path).resolve()
    if not user_dir.is_relative_to(root):
        raise ValueError("Invalid user storage path.")
    user_dir.mkdir(parents=True, exist_ok=True)
    return user_dir


def resolve_stored_file_path(storage_path: str) -> Path:
    root = get_storage_root()
    file_path = (root / storage_path).resolve()
    if not file_path.is_relative_to(root):
        raise ValueError("Invalid file storage path.")
    return file_path


def save_uploaded_file(user: User, uploaded_file: UploadedFile) -> tuple[str, int]:
    user_dir = ensure_user_storage_dir(user)
    unique_filename = uuid.uuid4().hex
    destination = user_dir / unique_filename
    relative_path = f"{user.storage_path}/{unique_filename}"

    total_bytes = 0
    try:
        with destination.open("wb") as target:
            for chunk in uploaded_file.chunks():
                target.write(chunk)
                total_bytes += len(chunk)
    except OSError as exc:
        logger.error('Failed to write file "%s" to disk: %s', relative_path, exc)
        if destination.exists():
            destination.unlink(missing_ok=True)
        raise

    logger.debug(
        'Saved file "%s" (%d bytes) for user "%s"',
        relative_path,
        total_bytes,
        user.username,
    )
    return relative_path, total_bytes


def delete_file_from_disk(storage_path: str) -> None:
    try:
        file_path = resolve_stored_file_path(storage_path)
        if file_path.exists() and file_path.is_file():
            file_path.unlink()
            logger.debug("Deleted file from disk: %s", storage_path)
        else:
            logger.warning("File not found on disk during delete: %s", storage_path)
    except (OSError, ValueError) as exc:
        logger.error('Failed to delete file "%s" from disk: %s', storage_path, exc)


def delete_user_storage_dir(user_storage_path: str) -> None:
    try:
        root = get_storage_root()
        user_dir = (root / user_storage_path).resolve()
        if not user_dir.is_relative_to(root) or user_dir == root:
            logger.error(
                "Refused unsafe storage directory deletion: %s", user_storage_path
            )
            return
        if user_dir.exists() and user_dir.is_dir():
            shutil.rmtree(user_dir)
            logger.info("Removed user storage directory: %s", user_storage_path)
    except OSError as exc:
        logger.error(
            'Failed to remove user storage directory "%s": %s', user_storage_path, exc
        )
