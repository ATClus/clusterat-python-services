"""
File validation utilities.
"""

import os
from typing import Tuple
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'.pdf', '.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.gif'}
ALLOWED_MIME_TYPES = {
    'application/pdf',
    'image/png',
    'image/jpeg',
    'image/bmp',
    'image/tiff',
    'image/gif'
}


def validate_file_extension(filename: str) -> bool:
    """Validate if file extension is allowed."""
    _, ext = os.path.splitext(filename)
    return ext.lower() in ALLOWED_EXTENSIONS


def validate_file_size(file_size: int) -> bool:
    """Validate if file size is within limits."""
    return file_size <= settings.max_file_size


def validate_file(filename: str, file_size: int) -> Tuple[bool, str]:
    """
    Validate file name and size.

    Returns:
        Tuple[bool, str]: (is_valid, error_message)
    """
    if not validate_file_extension(filename):
        return False, f"File extension not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"

    if not validate_file_size(file_size):
        max_mb = settings.max_file_size / (1024 * 1024)
        return False, f"File size exceeds maximum limit of {max_mb}MB"

    return True, ""


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal attacks."""
    # Remove any path separators
    filename = os.path.basename(filename)
    # Remove any special characters except dots, dashes, and underscores
    safe_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-')
    filename = ''.join(c if c in safe_chars else '_' for c in filename)
    return filename

