"""
MTRX Animation Studio - Upload & File Path Security Validator
Enforces:
  1. Path traversal protection: Rejects paths attempting to escape storage root.
  2. Image upload validation: MIME type, file extension, max size (50MB), valid decoding via PIL.
  3. Audio upload validation: Extension, max size (100MB), valid audio probe.
"""

from pathlib import Path
from typing import Tuple, Optional
from PIL import Image
from app.config import settings
from app.utils.media_probe import probe_media

ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
ALLOWED_AUDIO_EXTENSIONS = {".wav", ".mp3", ".m4a", ".aac"}
MAX_IMAGE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB
MAX_AUDIO_SIZE_BYTES = 100 * 1024 * 1024  # 100 MB


class SecurityPathTraversalError(Exception):
    """Raised when a file path attempts to traverse outside permitted directories."""
    pass


class FileValidationError(Exception):
    """Raised when an uploaded/replaced asset fails type, size, or integrity validation."""
    pass


def validate_safe_storage_path(target_path: str, storage_root: Optional[str] = None) -> Path:
    """
    Validates that target_path resolves strictly within the authorized storage directory.
    Prevents path traversal vulnerabilities (e.g. ../../Windows/System32).
    """
    root = Path(storage_root or settings.STORAGE_PATH).resolve()
    resolved = Path(target_path).resolve()

    try:
        resolved.relative_to(root)
    except ValueError:
        raise SecurityPathTraversalError(
            f"Access Denied: Path '{target_path}' resolves outside storage directory '{root}'."
        )
    return resolved


def validate_image_file(file_path: str) -> Tuple[int, int]:
    """
    Validates image file existence, extension, size, and decodes image bytes with PIL.
    Returns (width, height) on success.
    """
    p = Path(file_path).resolve()
    if not p.exists():
        raise FileValidationError(f"Image file not found: {file_path}")

    if p.suffix.lower() not in ALLOWED_IMAGE_EXTENSIONS:
        raise FileValidationError(
            f"Invalid image extension '{p.suffix}'. Allowed: {sorted(ALLOWED_IMAGE_EXTENSIONS)}"
        )

    file_size = p.stat().st_size
    if file_size == 0:
        raise FileValidationError("Image file is empty (0 bytes)")
    if file_size > MAX_IMAGE_SIZE_BYTES:
        raise FileValidationError(f"Image exceeds 50MB limit ({file_size} bytes)")

    try:
        with Image.open(p) as img:
            img.verify()  # Verify file integrity
        with Image.open(p) as img:
            return img.size  # (width, height)
    except Exception as e:
        raise FileValidationError(f"Image decoding failed or corrupted format: {str(e)}")


def validate_audio_file(file_path: str) -> float:
    """
    Validates audio file existence, extension, size, and probes duration.
    Returns duration_seconds on success.
    """
    p = Path(file_path).resolve()
    if not p.exists():
        raise FileValidationError(f"Audio file not found: {file_path}")

    if p.suffix.lower() not in ALLOWED_AUDIO_EXTENSIONS:
        raise FileValidationError(
            f"Invalid audio extension '{p.suffix}'. Allowed: {sorted(ALLOWED_AUDIO_EXTENSIONS)}"
        )

    file_size = p.stat().st_size
    if file_size == 0:
        raise FileValidationError("Audio file is empty (0 bytes)")
    if file_size > MAX_AUDIO_SIZE_BYTES:
        raise FileValidationError(f"Audio exceeds 100MB limit ({file_size} bytes)")

    try:
        probe = probe_media(str(p))
        if not probe.get("has_audio"):
            raise FileValidationError("File does not contain a valid audio stream")
        return probe.get("duration", 0.0)
    except Exception as e:
        raise FileValidationError(f"Audio probe failed: {str(e)}")
