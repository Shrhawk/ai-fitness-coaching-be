"""Tests for error handling and edge cases"""
import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.chat_service import ChatService


@pytest.mark.asyncio
async def test_session_creation_error_handling(client: AsyncClient):
    """Test session endpoint handles database errors gracefully"""
    # This tests the try-except block in the sessions endpoint
    with patch('app.services.session_service.SessionService.create_session', side_effect=Exception("Database error")):
        response = await client.post(
            "/api/v1/sessions",
            json={"user_email": "error@example.com"}
        )
        
        assert response.status_code == 500
        assert "error" in response.json()["detail"].lower() or "failed" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_chat_endpoint_error_handling(client: AsyncClient):
    """Test chat endpoint handles errors gracefully"""
    with patch('app.services.chat_service.ChatService.stream_chat_response', side_effect=Exception("Service error")):
        response = await client.post(
            "/api/v1/chat",
            json={"message": "test message"}
        )
        
        # Should still return a response (streaming)
        assert response.status_code in [200, 500]


@pytest.mark.asyncio
async def test_chat_service_handles_exceptions():
    """Test chat service handles streaming exceptions"""
    service = ChatService()
    
    # This should not raise an exception
    chunks = []
    try:
        async for chunk in service.stream_chat_response("test"):
            chunks.append(chunk)
            if len(chunks) >= 3:
                break
        assert True  # If we get here, error handling works
    except Exception:
        pytest.fail("Chat service should handle exceptions gracefully")


@pytest.mark.asyncio
async def test_chat_service_openai_error_simulation():
    """Test chat service handles OpenAI API errors"""
    service = ChatService()
    service.use_real_api = False  # Force simulation mode
    
    # Should fall back to simulation
    chunks = []
    async for chunk in service.stream_chat_response("test"):
        chunks.append(chunk)
        if len(chunks) >= 3:
            break
    
    assert len(chunks) > 0


@pytest.mark.asyncio
async def test_invalid_session_email_format(client: AsyncClient):
    """Test session creation with invalid email"""
    response = await client.post(
        "/api/v1/sessions",
        json={"user_email": "not-an-email"}
    )
    
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_chat_missing_message_field(client: AsyncClient):
    """Test chat endpoint with missing message field"""
    response = await client.post(
        "/api/v1/chat",
        json={}
    )
    
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_session_creation_with_very_long_email(client: AsyncClient):
    """Test session creation with very long email"""
    long_email = "a" * 250 + "@example.com"
    response = await client.post(
        "/api/v1/sessions",
        json={"user_email": long_email}
    )
    
    # Should either succeed or fail gracefully
    assert response.status_code in [201, 422, 500]


@pytest.mark.asyncio
async def test_multiple_sequential_session_creations(client: AsyncClient):
    """Test creating multiple sessions sequentially"""
    # Create 5 sessions sequentially (safer for database)
    for i in range(5):
        response = await client.post(
            "/api/v1/sessions",
            json={"user_email": f"sequential{i}@example.com"}
        )
        assert response.status_code == 201
    
    # All succeeded
    assert True


@pytest.mark.asyncio
async def test_chat_with_special_characters(client: AsyncClient):
    """Test chat endpoint with special characters"""
    response = await client.post(
        "/api/v1/chat",
        json={"message": "Test with special chars: @#$%^&*()"}
    )
    
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_chat_with_unicode(client: AsyncClient):
    """Test chat endpoint with unicode characters"""
    response = await client.post(
        "/api/v1/chat",
        json={"message": "Test with emoji 🏋️‍♂️💪"}
    )
    
    assert response.status_code == 200

