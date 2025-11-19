"""Tests for AI chat endpoint"""
import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
async def test_chat_endpoint_success(client: AsyncClient):
    """Test chat endpoint returns streaming response"""
    response = await client.post(
        "/api/v1/chat",
        json={"message": "I want to lose fat and gain muscle"}
    )
    
    # Assert response status
    assert response.status_code == 200
    
    # Assert content type is server-sent events
    assert "text/event-stream" in response.headers["content-type"]
    
    # Assert we got some response content
    content = response.text
    assert len(content) > 0
    assert "data:" in content  # SSE format


@pytest.mark.asyncio
async def test_chat_endpoint_empty_message(client: AsyncClient):
    """Test chat endpoint with empty message"""
    response = await client.post(
        "/api/v1/chat",
        json={"message": ""}
    )
    
    # Should return validation error
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_chat_endpoint_too_long_message(client: AsyncClient):
    """Test chat endpoint with message exceeding max length"""
    long_message = "x" * 2001  # Exceeds 2000 char limit
    
    response = await client.post(
        "/api/v1/chat",
        json={"message": long_message}
    )
    
    # Should return validation error
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_chat_endpoint_simulated_response(client: AsyncClient):
    """Test chat endpoint returns contextual simulated response"""
    # Test weight loss query
    response = await client.post(
        "/api/v1/chat",
        json={"message": "How can I lose weight?"}
    )
    
    assert response.status_code == 200
    content = response.text.lower()
    
    # Should contain relevant fitness advice
    # The response should include fitness-related terms
    assert any(word in content for word in ["fat", "cardio", "deficit", "protein", "workout"])


@pytest.mark.asyncio
async def test_chat_service_mock_openai(client: AsyncClient):
    """Test chat endpoint with mocked OpenAI client"""
    mock_response = "This is a mocked AI response about fitness."
    
    # Mock the ChatService stream method
    async def mock_stream(*args, **kwargs):
        for word in mock_response.split():
            yield f"data: {word}\n\n"
        yield "data: [DONE]\n\n"
    
    with patch("app.api.v1.chat.generate_chat_stream", side_effect=mock_stream):
        response = await client.post(
            "/api/v1/chat",
            json={"message": "Test message"}
        )
        
        assert response.status_code == 200
        content = response.text
        assert "mocked" in content.lower()


@pytest.mark.asyncio
async def test_chat_different_topics(client: AsyncClient):
    """Test chat responses are contextually different for different topics"""
    # Test muscle gain
    response1 = await client.post(
        "/api/v1/chat",
        json={"message": "I want to build muscle"}
    )
    content1 = response1.text.lower()
    
    # Test cardio
    response2 = await client.post(
        "/api/v1/chat",
        json={"message": "Tell me about cardio"}
    )
    content2 = response2.text.lower()
    
    # Both should succeed
    assert response1.status_code == 200
    assert response2.status_code == 200
    
    # Responses should be different
    assert content1 != content2
    
    # First should mention muscle-related terms
    assert any(word in content1 for word in ["muscle", "strength", "progressive"])
    
    # Second should mention cardio-related terms
    assert any(word in content2 for word in ["cardio", "endurance", "heart"])

