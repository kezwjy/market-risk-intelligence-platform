"""
Placeholder test module.

Verifies that the application can be imported and the health check endpoint
responds correctly. Real unit tests for financial analytics are added in
Task 10.1 (Unit Testing).
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_health_check(client: TestClient) -> None:
    """GET /health should return 200 with status ok."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data


def test_openapi_schema_available(client: TestClient) -> None:
    """OpenAPI schema endpoint should be reachable."""
    response = client.get("/openapi.json")
    assert response.status_code == 200


def test_docs_available(client: TestClient) -> None:
    """Swagger UI should be reachable."""
    response = client.get("/docs")
    assert response.status_code == 200
