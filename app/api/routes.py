"""
API routes for document processing.
"""

import uuid
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status, Form
from fastapi.responses import FileResponse
import logging

from app.core.config import settings
from app.models.schemas import (
    DocumentProcessResponse,
    DocumentStatusResponse,
    DocumentStatusEnum,
    ProcessedImage,
    HealthCheckResponse
)
from app.api.dependencies import verify_api_key_header
from app.services.document_processor import DocumentProcessor
from app.services.file_handler import FileHandler
from app.utils.validators import validate_file, sanitize_filename
import os

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["documents"]
)

# In-memory store for document status (in production, use database)
document_store = {}

# Initialize services
file_handler = FileHandler()
processor = DocumentProcessor()



@router.post(
    "/documents/process",
    response_model=DocumentProcessResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Process a document with optional ID",
    description="Upload and process a PDF or image document. Optionally provide a document_id; if not provided, a new one will be generated."
)
async def process_document_with_id(
    file: UploadFile = File(...),
    document_id: Optional[str] = Form(None),
    api_key: str = Depends(verify_api_key_header)
) -> DocumentProcessResponse:
    """
    Process a document (PDF or image) and convert to PNG format.

    - **file**: Document file (PDF or image)
    - **document_id**: Optional document ID (query param or form data). If not provided, a new UUID will be generated
    - **api_key**: API key for authentication

    Returns document ID and processing status
    """
    # Use provided document_id or generate a new one
    if not document_id:
        document_id = str(uuid.uuid4())
        logger.info(f"Generated new document ID: {document_id}")
    else:
        logger.info(f"Using provided document ID: {document_id}")

    logger.info(f"Received document_id parameter: {document_id}")

    try:
        # Validate file
        content = await file.read()
        is_valid, error_msg = validate_file(file.filename, len(content))

        if not is_valid:
            logger.warning(f"Invalid file: {error_msg}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )

        # Sanitize filename
        safe_filename = sanitize_filename(file.filename)

        # Save file
        file_path = await file_handler.save_file(content, safe_filename, document_id)

        # Process document
        success, image_paths, error = await processor.process_document(
            file_path,
            safe_filename,
            document_id
        )

        if success:
            # Build response with processed images
            processed_images = []
            for img_path in image_paths:
                try:
                    file_size = file_handler.get_file_size(img_path)
                    processed_images.append(
                        ProcessedImage(
                            image_id=str(uuid.uuid4()),
                            image_path=img_path,
                            dpi=settings.dpi_target,
                            format="PNG",
                            size_kb=file_size / 1024
                        )
                    )
                except Exception as e:
                    logger.error(f"Error getting image info: {str(e)}")

            # Store document info
            document_store[document_id] = {
                "status": DocumentStatusEnum.COMPLETED,
                "message": f"Successfully processed {len(image_paths)} page(s)",
                "processed_images": processed_images
            }

            logger.info(f"Document {document_id} processed successfully")

            return DocumentProcessResponse(
                document_id=document_id,
                status=DocumentStatusEnum.COMPLETED,
                message=f"Successfully processed {len(image_paths)} page(s)",
                processed_images=processed_images
            )
        else:
            # Store error info
            document_store[document_id] = {
                "status": DocumentStatusEnum.FAILED,
                "message": error,
                "processed_images": None
            }

            logger.error(f"Document {document_id} processing failed: {error}")

            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=error
            )

    except HTTPException:
        raise
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg)

        document_store[document_id] = {
            "status": DocumentStatusEnum.FAILED,
            "message": error_msg,
            "processed_images": None
        }

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_msg
        )


@router.get(
    "/documents/{document_id}/status",
    response_model=DocumentStatusResponse,
    summary="Get document status",
    description="Check the processing status of a document"
)
async def get_document_status(
    document_id: str,
    api_key: str = Depends(verify_api_key_header)
) -> DocumentStatusResponse:
    """
    Get the processing status of a document.

    - **document_id**: Document identifier
    - **api_key**: API key for authentication
    """
    if document_id not in document_store:
        logger.warning(f"Document not found: {document_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    doc_info = document_store[document_id]

    return DocumentStatusResponse(
        document_id=document_id,
        status=doc_info["status"],
        message=doc_info["message"]
    )


@router.get(
    "/documents/{document_id}/download/{image_id}",
    summary="Download processed image",
    description="Download a processed image file"
)
async def download_image(
    document_id: str,
    image_id: str,
    api_key: str = Depends(verify_api_key_header)
):
    """
    Download a processed image.

    - **document_id**: Document identifier
    - **image_id**: Image identifier
    - **api_key**: API key for authentication
    """
    if document_id not in document_store:
        logger.warning(f"Document not found: {document_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    doc_info = document_store[document_id]
    processed_images = doc_info.get("processed_images")

    if not processed_images:
        logger.warning(f"No images for document: {document_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No processed images found"
        )

    # Find image by ID
    image_path = None
    for img in processed_images:
        if img.image_id == image_id:
            image_path = img.image_path
            break

    if not image_path or not os.path.exists(image_path):
        logger.warning(f"Image not found: {image_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Image not found"
        )

    logger.info(f"Downloading image: {image_path}")

    return FileResponse(
        path=image_path,
        filename=os.path.basename(image_path),
        media_type="image/png"
    )


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    summary="Health check",
    description="Check if the application is running"
)
async def health_check() -> HealthCheckResponse:
    """Health check endpoint."""
    return HealthCheckResponse(
        status="healthy",
        version=settings.app_version
    )

