"""
File handling service for managing document files.
"""

import os
import aiofiles
import shutil
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class FileHandler:
    """Handle file operations asynchronously."""

    @staticmethod
    async def save_file(content: bytes, filename: str, document_id: str) -> str:
        """
        Save uploaded file to uploads directory.

        Args:
            content: File content as bytes
            filename: Original filename
            document_id: Document identifier

        Returns:
            Path to saved file
        """
        try:
            # Create uploads directory in project root
            upload_dir = settings.get_upload_path()
            os.makedirs(upload_dir, exist_ok=True)

            file_path = os.path.join(upload_dir, filename)

            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(content)

            logger.info(f"File saved: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Error saving file: {str(e)}")
            raise

    @staticmethod
    async def delete_file(file_path: str) -> bool:
        """
        Delete a file asynchronously.

        Args:
            file_path: Path to file to delete

        Returns:
            True if successful, False otherwise
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"File deleted: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting file: {str(e)}")
            return False

    @staticmethod
    async def cleanup_directory(directory: str) -> bool:
        """
        Delete entire directory and its contents.

        Args:
            directory: Path to directory to delete

        Returns:
            True if successful, False otherwise
        """
        try:
            if os.path.exists(directory):
                shutil.rmtree(directory)
                logger.info(f"Directory deleted: {directory}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error cleaning up directory: {str(e)}")
            return False

    @staticmethod
    def get_file_size(file_path: str) -> int:
        """
        Get file size in bytes.

        Args:
            file_path: Path to file

        Returns:
            File size in bytes
        """
        try:
            return os.path.getsize(file_path)
        except Exception as e:
            logger.error(f"Error getting file size: {str(e)}")
            return 0

    @staticmethod
    def ensure_directories_exist():
        """Ensure required directories exist."""
        try:
            os.makedirs(settings.get_upload_path(), exist_ok=True)
            os.makedirs(settings.get_processed_path(), exist_ok=True)
            logger.info("Directories created/verified")
        except Exception as e:
            logger.error(f"Error creating directories: {str(e)}")
            raise

