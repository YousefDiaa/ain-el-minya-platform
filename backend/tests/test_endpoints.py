"""Tests for health, categories, and authorities endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_healthcheck_endpoint(client: AsyncClient):
    """Test GET /health returns 200 OK and expected app metadata."""
    resp = await client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["app"] == "Ain El Minya API"
    assert data["version"] == "1.0.0"


@pytest.mark.asyncio
async def test_categories_endpoint(client: AsyncClient):
    """Test GET /api/v1/categories returns list of seeded categories."""
    resp = await client.get("/api/v1/categories")
    assert resp.status_code == 200
    categories = resp.json()
    assert isinstance(categories, list)
    assert len(categories) >= 5

    keys = [c["key"] for c in categories]
    assert "water" in keys
    assert "garbage" in keys
    assert "road" in keys
    assert "lighting" in keys
    assert "other" in keys


@pytest.mark.asyncio
async def test_authorities_endpoint(client: AsyncClient):
    """Test GET /api/v1/authorities returns list of seeded authorities."""
    resp = await client.get("/api/v1/authorities")
    assert resp.status_code == 200
    authorities = resp.json()
    assert isinstance(authorities, list)
    assert len(authorities) >= 5

    categories = [a["category"] for a in authorities]
    assert "water" in categories
    assert "garbage" in categories
    assert "road" in categories
    assert "lighting" in categories


def test_lifespan_startup():
    """Verify ASGI lifespan startup and shutdown hooks execute cleanly without errors."""
    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as client:
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"


def test_openapi_documentation_redirects():
    """Verify root /docs, /redoc, /openapi.json redirect to /api/v1 versioned endpoints."""
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app, follow_redirects=False)

    docs_resp = client.get("/docs")
    assert docs_resp.status_code == 307
    assert docs_resp.headers["location"] == "/api/v1/docs"

    redoc_resp = client.get("/redoc")
    assert redoc_resp.status_code == 307
    assert redoc_resp.headers["location"] == "/api/v1/redoc"

    openapi_resp = client.get("/openapi.json")
    assert openapi_resp.status_code == 307
    assert openapi_resp.headers["location"] == "/api/v1/openapi.json"

    # With following redirects
    client_follow = TestClient(app, follow_redirects=True)
    assert client_follow.get("/docs").status_code == 200
    assert client_follow.get("/redoc").status_code == 200
    assert client_follow.get("/openapi.json").status_code == 200

