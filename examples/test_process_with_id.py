"""
Example client for testing the new process endpoint with optional document_id.
"""

import requests
import json
from pathlib import Path

# API configuration
API_BASE_URL = "http://localhost:8000/api/v1"
API_KEY = "your-api-key-here"  # Set your actual API key

# Headers with API key
HEADERS = {
    "X-API-Key": API_KEY
}


def process_document_with_custom_id(file_path: str, document_id: str = None):
    """
    Process a document with optional document_id.

    Args:
        file_path: Path to the document file (PDF or image)
        document_id: Optional document ID. If not provided, server will generate one.

    Returns:
        Response JSON with document_id and processing status
    """
    if not Path(file_path).exists():
        print(f"Error: File not found: {file_path}")
        return None

    # Prepare the request
    url = f"{API_BASE_URL}/documents/process"

    # Prepare files and params
    files = {"file": open(file_path, "rb")}
    params = {}

    if document_id:
        params["document_id"] = document_id
        print(f"🔧 Processing with document ID: {document_id}")
    else:
        print("🔧 Processing with auto-generated document ID")

    try:
        # Send request
        response = requests.post(
            url,
            files=files,
            params=params,
            headers=HEADERS
        )

        # Close file
        files["file"].close()

        # Check response
        if response.status_code == 202:
            result = response.json()
            print("✅ Document processed successfully!")
            print(f"   Document ID: {result['document_id']}")
            print(f"   Status: {result['status']}")
            print(f"   Message: {result['message']}")
            print(f"   Images: {len(result.get('processed_images', []))} image(s) generated")
            return result
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"   Details: {response.json()}")
            return None

    except Exception as e:
        print(f"❌ Request failed: {str(e)}")
        return None


def get_document_status(document_id: str):
    """
    Get the status of a processed document.

    Args:
        document_id: Document ID to check

    Returns:
        Response JSON with document status
    """
    url = f"{API_BASE_URL}/documents/{document_id}/status"

    try:
        response = requests.get(url, headers=HEADERS)

        if response.status_code == 200:
            result = response.json()
            print(f"📊 Document Status: {result['status']}")
            print(f"   Message: {result['message']}")
            return result
        else:
            print(f"❌ Error: {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ Request failed: {str(e)}")
        return None


if __name__ == "__main__":
    # Example 1: Process with auto-generated ID
    print("=" * 50)
    print("Example 1: Auto-generated Document ID")
    print("=" * 50)
    result1 = process_document_with_custom_id("documents/test01.png")

    if result1:
        auto_id = result1["document_id"]
        print("\n" + "=" * 50)
        print("Checking status...")
        print("=" * 50)
        get_document_status(auto_id)

    print("\n")

    # Example 2: Process with custom ID
    print("=" * 50)
    print("Example 2: Custom Document ID")
    print("=" * 50)
    custom_id = "my-custom-doc-001"
    result2 = process_document_with_custom_id("documents/test01.png", custom_id)

    if result2:
        print("\n" + "=" * 50)
        print("Checking status...")
        print("=" * 50)
        get_document_status(custom_id)

