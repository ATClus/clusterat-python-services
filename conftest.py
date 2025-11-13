"""
Configuration for pytest.
"""

import pytest
import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))


@pytest.fixture
def api_key():
    """Fixture for valid API key."""
    return "your-secret-api-key-here"


@pytest.fixture
def invalid_api_key():
    """Fixture for invalid API key."""
    return "invalid-key"

