"""
Test registry service functionality.
"""

import pytest


def test_get_root(client):
    """Test GET request to root endpoint."""
    response = client.get("/")
    assert response.status_code == 200

    # Check for basic response structure
    data = response.json()
    assert "service" in data
    assert data["service"] == "registry-service"


def test_health_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200

    # Check for health response structure
    data = response.json()
    assert "status" in data


def test_registry_endpoint(client):
    """Test registry listing endpoint."""
    response = client.get("/registry")
    assert response.status_code == 200

    # Check for registry response structure
    data = response.json()
    assert "entries" in data
    assert "count" in data


@pytest.mark.unit
def test_service_info(client):
    """Test service information endpoint."""
    response = client.get("/")

    data = response.json()
    assert "version" in data
    assert "description" in data


@pytest.mark.integration
def test_registry_operations(client, sample_registry_entry):
    """Test registry operations (integration test)."""
    # This would test actual registry operations
    # For now, just verify the fixture works
    assert sample_registry_entry["type"] == "service"
    assert "endpoint" in sample_registry_entry


@pytest.mark.unit
def test_registry_entry_validation(sample_registry_entry):
    """Test registry entry validation."""
    # Test that required fields are present
    required_fields = ["id", "name", "type", "endpoint", "status"]
    for field in required_fields:
        assert field in sample_registry_entry

    # Test valid values
    assert sample_registry_entry["status"] in ["active", "inactive", "pending"]
    assert sample_registry_entry["type"] in ["service", "dataset", "workflow", "tool"]
