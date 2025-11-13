"""
API dependencies for FastAPI.
"""

from fastapi import Depends, HTTPException, status, Header
from typing import Optional
from app.core.security import verify_api_key
import logging

logger = logging.getLogger(__name__)


async def verify_api_key_header(x_api_key: Optional[str] = Header(None)) -> str:
    """
    Verify API key from request header.

    Args:
        x_api_key: API key from X-API-Key header

    Returns:
        Valid API key

    Raises:
        HTTPException: If API key is missing or invalid
    """
    if not x_api_key:
        logger.warning("Missing API key in request")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key"
        )

    if not verify_api_key(x_api_key):
        logger.warning(f"Invalid API key: {x_api_key[:10]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )

    return x_api_key

