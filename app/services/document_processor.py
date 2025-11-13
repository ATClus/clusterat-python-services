"""
Document processing service for converting PDFs and images to PNG format.
"""

import os
import uuid
from typing import List, Tuple
from PIL import Image, ImageEnhance
import logging
import numpy as np

try:
    from pdf2image import convert_from_path
except ImportError:
    convert_from_path = None

try:
    import cv2
except ImportError:
    cv2 = None

from app.core.config import settings
from app.services.file_handler import FileHandler

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process documents (PDFs and images) to PNG format with OCR optimization."""

    def __init__(self):
        self.file_handler = FileHandler()
        self.dpi_target = settings.dpi_target
        self.dpi_minimum = settings.dpi_minimum
        self.output_format = settings.output_format
        self.color_mode = settings.color_mode

    async def process_pdf(self, file_path: str, document_id: str, original_filename: str) -> Tuple[bool, List[str], str]:
        """
        Convert PDF to PNG images.

        Args:
            file_path: Path to PDF file
            document_id: Document identifier
            original_filename: Original filename without extension

        Returns:
            Tuple[success, list_of_image_paths, error_message]
        """
        try:
            if convert_from_path is None:
                return False, [], "pdf2image not installed"

            # Get base filename without extension
            base_name = os.path.splitext(original_filename)[0]

            # Create output directory in documents_processed
            output_dir = settings.get_processed_path()
            os.makedirs(output_dir, exist_ok=True)

            # Convert PDF to images with target DPI
            logger.info(f"Converting PDF: {file_path} with DPI {self.dpi_target}")
            images = convert_from_path(
                file_path,
                dpi=self.dpi_target,
                fmt='png'
            )

            if not images:
                return False, [], "No pages found in PDF"

            image_paths = []

            for page_num, image in enumerate(images, 1):
                # Convert to monochromaticcolor mode
                image = self._optimize_image(image)

                # Save as PNG with original filename base
                output_path = os.path.join(
                    output_dir,
                    f"{base_name}_page_{page_num:04d}.png"
                )
                image.save(output_path, format='PNG', dpi=(self.dpi_target, self.dpi_target))
                image_paths.append(output_path)

                logger.info(f"Saved: {output_path}")

            return True, image_paths, ""

        except Exception as e:
            error_msg = f"Error processing PDF: {str(e)}"
            logger.error(error_msg)
            return False, [], error_msg

    async def process_image(self, file_path: str, document_id: str, original_filename: str) -> Tuple[bool, List[str], str]:
        """
        Process image file to PNG format.

        Args:
            file_path: Path to image file
            document_id: Document identifier
            original_filename: Original filename without extension

        Returns:
            Tuple[success, list_of_image_paths, error_message]
        """
        try:
            # Get base filename without extension
            base_name = os.path.splitext(original_filename)[0]

            # Create output directory in documents_processed
            output_dir = settings.get_processed_path()
            os.makedirs(output_dir, exist_ok=True)

            logger.info(f"Processing image: {file_path}")

            # Open and optimize image
            with Image.open(file_path) as img:
                # Preserve original DPI if available, otherwise use target DPI
                original_dpi = img.info.get('dpi', (self.dpi_target, self.dpi_target))
                if not original_dpi or original_dpi == (0, 0):
                    original_dpi = (self.dpi_target, self.dpi_target)

                img = self._optimize_image(img)

                # Save as PNG with original filename base
                output_path = os.path.join(output_dir, f"{base_name}.png")
                img.save(output_path, format='PNG', dpi=original_dpi)

                logger.info(f"Saved: {output_path}")

            return True, [output_path], ""

        except Exception as e:
            error_msg = f"Error processing image: {str(e)}"
            logger.error(error_msg)
            return False, [], error_msg

    def _optimize_image(self, image: Image.Image) -> Image.Image:
        """
        Optimize image for Tesseract OCR processing with quality enhancement.
        Converts to grayscale with quality improvements to reduce graininess.

        Args:
            image: PIL Image object

        Returns:
            Optimized PIL Image object (grayscale)
        """
        try:
            # Convert to RGB first if necessary (for processing)
            if image.mode != 'RGB':
                image = image.convert('RGB')

            # Resize if image is too small (improves quality for small images)
            if image.width < 1000 or image.height < 1000:
                scale_factor = max(1000 / image.width, 1000 / image.height)
                new_size = (
                    int(image.width * scale_factor),
                    int(image.height * scale_factor)
                )
                image = image.resize(new_size, Image.Resampling.LANCZOS)

            # Apply sharpening to improve clarity before grayscale conversion
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(1.5)  # 50% increase in sharpness

            # Apply contrast enhancement for better definition
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.3)  # 30% increase in contrast

            # Reduce noise while preserving edges using bilateral filter if OpenCV available
            if cv2 is not None:
                image_np = np.array(image)
                image_np = cv2.bilateralFilter(image_np, 9, 75, 75)
                image = Image.fromarray(image_np)

            # Apply adaptive histogram equalization for better local contrast
            if cv2 is not None:
                image_np = np.array(image)
                image_gray = cv2.cvtColor(image_np, cv2.COLOR_RGB2GRAY)
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                image_gray = clahe.apply(image_gray)
                image = Image.fromarray(image_gray)
            else:
                # Fallback to simple grayscale conversion
                image = image.convert('L')

            logger.debug("Image optimized for Tesseract OCR with enhanced grayscale processing")
            return image

        except Exception as e:
            logger.error(f"Error optimizing image: {str(e)}")
            raise

    async def process_document(self, file_path: str, filename: str, document_id: str = None) -> Tuple[bool, List[str], str]:
        """
        Process any document (PDF or image).

        Args:
            file_path: Path to document file
            filename: Original filename
            document_id: Optional document identifier. If not provided, a new UUID will be generated

        Returns:
            Tuple[success, list_of_image_paths, error_message]
        """
        # Use provided document_id or generate a new one
        if not document_id:
            document_id = str(uuid.uuid4())

        try:
            _, ext = os.path.splitext(filename.lower())

            if ext == '.pdf':
                return await self.process_pdf(file_path, document_id, filename)
            else:
                return await self.process_image(file_path, document_id, filename)

        except Exception as e:
            error_msg = f"Error processing document: {str(e)}"
            logger.error(error_msg)
            return False, [], error_msg

