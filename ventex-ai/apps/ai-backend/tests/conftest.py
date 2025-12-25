"""
PyTest configuration for application tests.

Provides common fixtures and testing utilities.
"""

import pytest
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture(scope="session")
def project_root():
    """Return project root directory."""
    return PROJECT_ROOT


@pytest.fixture(autouse=True)
def reset_mocks():
    """Reset mocks after each test."""
    yield
    # Cleanup after test


@pytest.fixture
def mock_config(monkeypatch):
    """Mock configuration settings."""
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("AGENT_BASE_URL", "http://localhost:8000")
    monkeypatch.setenv("TRELLIS_BASE_URL", "http://localhost:8001")
