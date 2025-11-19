"""Tests for OpenAI integration in chat service"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import openai

from app.services.chat_service import ChatService


@pytest.mark.asyncio
async def test_chat_service_with_api_key():
    """Test ChatService initializes with API key"""
    with patch('app.services.chat_service.settings') as mock_settings:
        mock_settings.OPENAI_API_KEY = "test-api-key"
        mock_settings.OPENAI_MODEL = "gpt-4"
        
        with patch('app.services.chat_service.openai') as mock_openai:
            mock_openai.api_key = None
            service = ChatService()
            
            assert service.use_real_api == True
            assert service.openai_api_key == "test-api-key"


@pytest.mark.asyncio
async def test_chat_service_without_api_key():
    """Test ChatService initializes without API key (simulation mode)"""
    with patch('app.services.chat_service.settings') as mock_settings:
        mock_settings.OPENAI_API_KEY = None
        
        service = ChatService()
        
        assert service.use_real_api == False


@pytest.mark.asyncio
async def test_stream_openai_response_success():
    """Test streaming response from OpenAI API"""
    service = ChatService()
    service.use_real_api = True
    service.openai_api_key = "test-key"
    
    # Mock OpenAI response
    mock_chunk = MagicMock()
    mock_chunk.choices = [MagicMock()]
    mock_chunk.choices[0].delta.content = "test"
    
    mock_stream = AsyncMock()
    mock_stream.__aiter__.return_value = [mock_chunk]
    
    with patch('app.services.chat_service.openai.AsyncOpenAI') as mock_client_class:
        mock_client = AsyncMock()
        mock_client.chat.completions.create = AsyncMock(return_value=mock_stream)
        mock_client_class.return_value = mock_client
        
        chunks = []
        async for chunk in service._stream_openai_response("test message"):
            chunks.append(chunk)
        
        assert len(chunks) > 0


@pytest.mark.asyncio
async def test_stream_openai_response_timeout():
    """Test OpenAI API timeout handling"""
    service = ChatService()
    service.use_real_api = True
    service.openai_api_key = "test-key"
    
    with patch('app.services.chat_service.openai.AsyncOpenAI') as mock_client_class:
        mock_client = AsyncMock()
        mock_client.chat.completions.create.side_effect = openai.APITimeoutError(request=MagicMock())
        mock_client_class.return_value = mock_client
        
        chunks = []
        async for chunk in service._stream_openai_response("test"):
            chunks.append(chunk)
        
        # Should yield error message
        assert any("timeout" in chunk.lower() or "error" in chunk.lower() for chunk in chunks)


@pytest.mark.asyncio
async def test_stream_openai_response_api_error():
    """Test OpenAI API error handling"""
    service = ChatService()
    service.use_real_api = True
    service.openai_api_key = "test-key"
    
    with patch('app.services.chat_service.openai.AsyncOpenAI') as mock_client_class:
        mock_client = AsyncMock()
        # APIError requires message, request, and body parameters
        mock_request = MagicMock()
        mock_client.chat.completions.create.side_effect = openai.APIError(
            message="API Error",
            request=mock_request,
            body=None
        )
        mock_client_class.return_value = mock_client
        
        chunks = []
        async for chunk in service._stream_openai_response("test"):
            chunks.append(chunk)
        
        # Should yield error message
        assert any("error" in chunk.lower() for chunk in chunks)


@pytest.mark.asyncio
async def test_stream_openai_response_generic_error():
    """Test generic error handling in OpenAI streaming"""
    service = ChatService()
    service.use_real_api = True
    service.openai_api_key = "test-key"
    
    with patch('app.services.chat_service.openai.AsyncOpenAI') as mock_client_class:
        mock_client = AsyncMock()
        mock_client.chat.completions.create.side_effect = Exception("Unknown error")
        mock_client_class.return_value = mock_client
        
        chunks = []
        async for chunk in service._stream_openai_response("test"):
            chunks.append(chunk)
        
        # Should yield error message
        assert len(chunks) > 0


@pytest.mark.asyncio
async def test_simulate_streaming_with_delay():
    """Test simulated streaming includes delays"""
    import time
    
    service = ChatService()
    
    start_time = time.time()
    chunk_count = 0
    
    async for chunk in service._simulate_streaming_response("test"):
        chunk_count += 1
        if chunk_count >= 3:
            break
    
    elapsed = time.time() - start_time
    
    # Should have some delay (at least 0.05s per chunk * 3)
    assert elapsed >= 0.1
    assert chunk_count == 3


def test_generate_simulated_response_all_topics():
    """Test simulated response generation for various topics"""
    service = ChatService()
    
    topics = [
        ("lose weight", ["fat", "calorie", "deficit"]),
        ("build muscle", ["muscle", "strength", "protein"]),
        ("cardio", ["cardio", "endurance"]),
        ("diet", ["diet", "nutrition"]),
        ("random topic", ["fitness", "coach"])
    ]
    
    for topic, expected_words in topics:
        response = service._generate_simulated_response(topic)
        assert len(response) > 0
        assert any(word in response.lower() for word in expected_words)


@pytest.mark.asyncio
async def test_chat_service_stream_uses_correct_mode():
    """Test chat service uses correct streaming mode based on API key"""
    # Test without API key
    with patch('app.services.chat_service.settings') as mock_settings:
        mock_settings.OPENAI_API_KEY = None
        
        service = ChatService()
        chunks = []
        async for chunk in service.stream_chat_response("test"):
            chunks.append(chunk)
            if len(chunks) >= 3:
                break
        
        assert len(chunks) > 0
        assert service.use_real_api == False


@pytest.mark.asyncio
async def test_chat_service_error_in_stream():
    """Test error handling in main stream method"""
    service = ChatService()
    
    with patch.object(service, '_simulate_streaming_response', side_effect=Exception("Stream error")):
        chunks = []
        async for chunk in service.stream_chat_response("test"):
            chunks.append(chunk)
        
        # Should yield error message
        assert any("error" in chunk.lower() for chunk in chunks)

