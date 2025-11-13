"""
Tests for API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestHealthCheck:
    """Test health check endpoint."""

    def test_health_check_success(self):
        """Test health check returns 200 OK."""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
        assert "version" in response.json()


class TestDocumentProcessing:
    """Test document processing endpoints."""

    @pytest.fixture
    def api_key(self):
        """Fixture for API key."""
        return "your-secret-api-key-here"

    def test_process_document_missing_api_key(self):
        """Test document processing without API key."""
        response = client.post(
            "/api/v1/documents/process",
            files={"file": ("test.txt", b"test content")}
        )
        assert response.status_code == 401

    def test_process_document_invalid_api_key(self):
        """Test document processing with invalid API key."""
        response = client.post(
            "/api/v1/documents/process",
            files={"file": ("test.txt", b"test content")},
            headers={"X-API-Key": "invalid-key"}
        )
        assert response.status_code == 401

    def test_process_document_invalid_file_type(self, api_key):
        """Test document processing with invalid file type."""
        response = client.post(
            "/api/v1/documents/process",
            files={"file": ("test.txt", b"test content")},
            headers={"X-API-Key": api_key}
        )
        assert response.status_code == 400
        assert "not allowed" in response.json()["detail"].lower()

    def test_get_document_status_not_found(self, api_key):
        """Test getting status of non-existent document."""
        response = client.get(
            "/api/v1/documents/invalid-id/status",
            headers={"X-API-Key": api_key}
        )
        assert response.status_code == 404

    def test_download_image_not_found(self, api_key):
        """Test downloading non-existent image."""
        response = client.get(
            "/api/v1/documents/invalid-id/download/invalid-image-id",
            headers={"X-API-Key": api_key}
        )
        assert response.status_code == 404

