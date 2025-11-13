"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class DocumentStatusEnum(str, Enum):
    """Document processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentProcessRequest(BaseModel):
    """Request model for document processing."""
    document_name: str = Field(..., description="Name of the document")
    document_id: Optional[str] = Field(None, description="Optional document ID. If not provided, a new one will be generated")

    class Config:
        json_schema_extra = {
            "example": {
                "document_name": "my_document.pdf",
                "document_id": "doc_123abc"
            }
        }


class ProcessedImage(BaseModel):
    """Processed image information."""
    image_id: str = Field(..., description="Unique image identifier")
    image_path: str = Field(..., description="Path to the processed image")
    dpi: int = Field(..., description="DPI of the image")
    format: str = Field(..., description="Image format (PNG)")
    size_kb: float = Field(..., description="Size in kilobytes")


class DocumentProcessResponse(BaseModel):
    """Response model for document processing."""
    document_id: str = Field(..., description="Unique document identifier")
    status: DocumentStatusEnum = Field(..., description="Processing status")
    message: str = Field(..., description="Status message")
    processed_images: Optional[List[ProcessedImage]] = Field(
        default=None,
        description="List of processed images"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "document_id": "doc_123",
                "status": "completed",
                "message": "Document processed successfully",
                "processed_images": [
                    {
                        "image_id": "img_1",
                        "image_path": "/path/to/image.png",
                        "dpi": 600,
                        "format": "PNG",
                        "size_kb": 125.5
                    }
                ]
            }
        }


class DocumentStatusResponse(BaseModel):
    """Response model for document status."""
    document_id: str = Field(..., description="Unique document identifier")
    status: DocumentStatusEnum = Field(..., description="Processing status")
    message: str = Field(..., description="Status message")
    progress: Optional[int] = Field(
        default=None,
        description="Progress percentage (0-100)"
    )


class HealthCheckResponse(BaseModel):
    """Health check response model."""
    status: str = Field(..., description="Application status")
    version: str = Field(..., description="Application version")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0"
            }
        }

