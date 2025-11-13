"""
Tests for services.
"""

import pytest
import os
import tempfile
from PIL import Image
from app.services.file_handler import FileHandler
from app.utils.validators import validate_file, sanitize_filename


class TestFileHandler:
    """Test FileHandler service."""

    @pytest.mark.asyncio
    async def test_save_file(self):
        """Test saving a file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Setup
            content = b"test content"
            filename = "test.txt"
            document_id = "test-doc-id"

            # Mock the settings
            import app.services.file_handler as fh_module
            original_temp_path = fh_module.settings.temp_path
            fh_module.settings.temp_path = tmpdir

            try:
                # Test
                file_path = await FileHandler.save_file(content, filename, document_id)

                # Verify
                assert os.path.exists(file_path)
                with open(file_path, 'rb') as f:
                    assert f.read() == content
            finally:
                fh_module.settings.temp_path = original_temp_path

    def test_get_file_size(self):
        """Test getting file size."""
        with tempfile.NamedTemporaryFile() as tmp:
            tmp.write(b"test content")
            tmp.flush()

            size = FileHandler.get_file_size(tmp.name)
            assert size == len(b"test content")


class TestValidators:
    """Test validation utilities."""

    def test_validate_file_extension_valid(self):
        """Test validation with valid file extensions."""
        assert validate_file_extension("document.pdf") is True
        assert validate_file_extension("image.png") is True
        assert validate_file_extension("image.jpg") is True

    def test_validate_file_extension_invalid(self):
        """Test validation with invalid file extensions."""
        assert validate_file_extension("document.txt") is False
        assert validate_file_extension("script.exe") is False

    def test_sanitize_filename(self):
        """Test filename sanitization."""
        # Test path traversal prevention
        assert "../" not in sanitize_filename("../../../etc/passwd")

        # Test special character removal
        sanitized = sanitize_filename("test@#$%.pdf")
        assert all(c.isalnum() or c in '._-' for c in sanitized)

        # Test normal filename
        assert sanitize_filename("normal-file_123.pdf") == "normal-file_123.pdf"


def validate_file_extension(filename: str) -> bool:
    """Helper function to validate file extension."""
    from app.utils.validators import validate_file_extension as vfe
    return vfe(filename)

