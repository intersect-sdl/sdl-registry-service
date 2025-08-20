"""
Test configuration module for the registry service.
Provides fixtures and utilities for testing registry functionality.
"""

import sys
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

# Add the service src directory to the path for imports
service_root = Path(__file__).parent.parent
src_path = service_root / "src"
sys.path.insert(0, str(src_path))
sys.path.insert(0, str(service_root))

# Create a minimal test app
test_app = FastAPI(
    title="Registry Service Test",
    description="Test instance of registry service",
    version="1.0.0-test",
)


@test_app.get("/")
async def test_root():
    return {
        "service": "registry-service",
        "version": "1.0.0-test",
        "description": "Test instance of registry service",
    }


@test_app.get("/health")
async def test_health():
    return {"status": "healthy"}


@test_app.get("/registry")
async def test_registry():
    return {"entries": [], "count": 0}


@pytest.fixture
def client():
    """Create a test client for the registry service."""
    with TestClient(test_app) as test_client:
        yield test_client


@pytest.fixture
def test_config():
    """Create a test configuration."""
    return {
        "debug": True,
        "log_level": "debug",
        "port": 8000,
        "hierarchy": {
            "organization": "test-org",
            "facility": "test-facility",
            "system": "test-system",
            "subsystem": "test-subsystem",
            "service": "test-registry-service",
        },
        "registry": {
            "base_url": "http://test.example.com/registry/",
            "enable_validation": True,
            "max_entries": 10000,
        },
    }


@pytest.fixture
def sample_registry_entry():
    """Sample registry entry for testing."""
    return {
        "id": "test-entry-1",
        "name": "Test Registry Entry",
        "description": "A test registry entry for unit testing",
        "type": "service",
        "endpoint": "http://test.example.com/service",
        "status": "active",
        "metadata": {
            "created": "2024-01-01T00:00:00Z",
            "updated": "2024-01-01T00:00:00Z",
        },
    }
