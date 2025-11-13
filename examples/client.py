"""
Example client for testing the Document Processor API.
"""

import requests
import json
from pathlib import Path
from typing import Dict, Optional


class DocumentProcessorClient:
    """Client for Document Processor API."""

    def __init__(self, base_url: str, api_key: str):
        """
        Initialize the client.

        Args:
            base_url: Base URL of the API (e.g., http://localhost:8000)
            api_key: API key for authentication
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.headers = {'X-API-Key': api_key}

    def health_check(self) -> Dict:
        """Check if the service is healthy."""
        response = requests.get(
            f'{self.base_url}/api/v1/health'
        )
        response.raise_for_status()
        return response.json()

    def process_document(self, file_path: str) -> Dict:
        """
        Process a document.

        Args:
            file_path: Path to the document file (PDF or image)

        Returns:
            Response containing document_id and processed images
        """
        with open(file_path, 'rb') as f:
            files = {'file': (Path(file_path).name, f)}
            response = requests.post(
                f'{self.base_url}/api/v1/documents/process',
                files=files,
                headers=self.headers
            )

        response.raise_for_status()
        return response.json()

    def get_status(self, document_id: str) -> Dict:
        """
        Get the status of a document.

        Args:
            document_id: Document identifier

        Returns:
            Status information
        """
        response = requests.get(
            f'{self.base_url}/api/v1/documents/{document_id}/status',
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()

    def download_image(self, document_id: str, image_id: str, output_path: str) -> None:
        """
        Download a processed image.

        Args:
            document_id: Document identifier
            image_id: Image identifier
            output_path: Path where to save the image
        """
        response = requests.get(
            f'{self.base_url}/api/v1/documents/{document_id}/download/{image_id}',
            headers=self.headers
        )
        response.raise_for_status()

        with open(output_path, 'wb') as f:
            f.write(response.content)

        print(f'Image saved to: {output_path}')


def main():
    """Example usage of the client."""
    # Configuration
    BASE_URL = 'http://localhost:8000'
    API_KEY = 'your-secret-api-key-here'

    # Create client
    client = DocumentProcessorClient(BASE_URL, API_KEY)

    # Example 1: Health check
    print('1. Health Check')
    print('-' * 50)
    try:
        health = client.health_check()
        print(f'Status: {health["status"]}')
        print(f'Version: {health["version"]}')
    except requests.exceptions.RequestException as e:
        print(f'Error: {e}')
    print()

    # Example 2: Process a document
    print('2. Process Document')
    print('-' * 50)
    try:
        # Replace with your actual document path
        document_path = 'test_document.pdf'

        if Path(document_path).exists():
            result = client.process_document(document_path)
            document_id = result['document_id']
            print(f'Document ID: {document_id}')
            print(f'Status: {result["status"]}')
            print(f'Message: {result["message"]}')
            print(f'Images processed: {len(result.get("processed_images", []))}')

            # Example 3: Download images
            print()
            print('3. Download Processed Images')
            print('-' * 50)
            for image in result.get('processed_images', []):
                output_file = f'downloaded_{image["image_id"]}.png'
                client.download_image(document_id, image['image_id'], output_file)
        else:
            print(f'Document not found: {document_path}')

    except requests.exceptions.RequestException as e:
        print(f'Error: {e}')
    except FileNotFoundError as e:
        print(f'File not found: {e}')


if __name__ == '__main__':
    main()

