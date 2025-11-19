"""Tests for workout session endpoints"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User, WorkoutSession


@pytest.mark.asyncio
async def test_create_session_new_user(client: AsyncClient, test_user_email: str):
    """
    Test creating a workout session for a new user.
    Should create both user and session.
    """
    # Create session request
    response = await client.post(
        "/api/v1/sessions",
        json={"user_email": test_user_email}
    )
    
    # Assert response
    assert response.status_code == 201
    data = response.json()
    
    # Verify response structure
    assert "id" in data
    assert "user_id" in data
    assert "status" in data
    assert "created_at" in data
    assert "user" in data
    
    # Verify session data
    assert data["status"] == "created"
    
    # Verify user data
    assert data["user"]["email"] == test_user_email
    assert data["user"]["id"] == data["user_id"]


@pytest.mark.asyncio
async def test_create_session_existing_user(
    client: AsyncClient,
    db_session: AsyncSession,
    test_user_email: str
):
    """
    Test creating a workout session for an existing user.
    Should reuse existing user and create new session.
    """
    # Create first session (creates user)
    response1 = await client.post(
        "/api/v1/sessions",
        json={"user_email": test_user_email}
    )
    assert response1.status_code == 201
    user_id_1 = response1.json()["user_id"]
    session_id_1 = response1.json()["id"]
    
    # Create second session (reuses user)
    response2 = await client.post(
        "/api/v1/sessions",
        json={"user_email": test_user_email}
    )
    assert response2.status_code == 201
    data2 = response2.json()
    
    # Assert same user, different session
    assert data2["user_id"] == user_id_1
    assert data2["id"] != session_id_1
    assert data2["status"] == "created"


@pytest.mark.asyncio
async def test_create_session_invalid_email(client: AsyncClient):
    """Test creating session with invalid email format"""
    response = await client.post(
        "/api/v1/sessions",
        json={"user_email": "invalid-email"}
    )
    
    # Should return validation error
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_multiple_sessions_different_users(
    client: AsyncClient,
    test_user_email: str,
    test_user_email_2: str
):
    """Test creating sessions for multiple different users"""
    # Create session for first user
    response1 = await client.post(
        "/api/v1/sessions",
        json={"user_email": test_user_email}
    )
    assert response1.status_code == 201
    user_id_1 = response1.json()["user_id"]
    
    # Create session for second user
    response2 = await client.post(
        "/api/v1/sessions",
        json={"user_email": test_user_email_2}
    )
    assert response2.status_code == 201
    user_id_2 = response2.json()["user_id"]
    
    # Assert different users
    assert user_id_1 != user_id_2

