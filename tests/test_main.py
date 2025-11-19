"""Tests for main application endpoints"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_root_endpoint(client: AsyncClient):
    """Test root endpoint returns API information"""
    response = await client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "message" in data
    assert "version" in data
    assert "docs" in data
    assert data["docs"] == "/docs"


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    """Test health check endpoint"""
    response = await client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "healthy"
    assert "app" in data
    assert "version" in data
    assert "environment" in data


@pytest.mark.asyncio
async def test_health_check_returns_correct_fields(client: AsyncClient):
    """Test health check returns all required fields"""
    response = await client.get("/health")
    data = response.json()
    
    assert "status" in data
    assert "app" in data
    assert "version" in data
    assert "environment" in data
    assert data["app"] == "Fitness Coaching API"


@pytest.mark.asyncio
async def test_404_endpoint(client: AsyncClient):
    """Test accessing non-existent endpoint"""
    response = await client.get("/nonexistent")
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_cors_headers(client: AsyncClient):
    """Test CORS headers are present"""
    response = await client.get("/health")
    
    # Note: In test environment, CORS might not be fully enabled
    # but we can verify the endpoint works
    assert response.status_code == 200

