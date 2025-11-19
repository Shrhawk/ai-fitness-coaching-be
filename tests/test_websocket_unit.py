"""Unit tests for WebSocket components (without live connections)"""
import pytest
from uuid import uuid4
from unittest.mock import AsyncMock, MagicMock, patch

from app.api.v1.websocket import ConnectionManager, simulate_workout_progress
from app.schemas.schemas import WebSocketMessage


def test_connection_manager_initialization():
    """Test ConnectionManager initializes correctly"""
    manager = ConnectionManager()
    assert manager.active_connections == {}


@pytest.mark.asyncio
async def test_connection_manager_connect():
    """Test adding connection to manager"""
    manager = ConnectionManager()
    mock_websocket = AsyncMock()
    session_id = "test-session-123"
    
    await manager.connect(session_id, mock_websocket)
    
    assert session_id in manager.active_connections
    assert manager.active_connections[session_id] == mock_websocket
    mock_websocket.accept.assert_called_once()


def test_connection_manager_disconnect():
    """Test removing connection from manager"""
    manager = ConnectionManager()
    session_id = "test-session-456"
    manager.active_connections[session_id] = MagicMock()
    
    manager.disconnect(session_id)
    
    assert session_id not in manager.active_connections


@pytest.mark.asyncio
async def test_connection_manager_send_message():
    """Test sending message through manager"""
    manager = ConnectionManager()
    mock_websocket = AsyncMock()
    session_id = "test-session-789"
    manager.active_connections[session_id] = mock_websocket
    
    message = {"test": "data"}
    await manager.send_message(session_id, message)
    
    mock_websocket.send_json.assert_called_once_with(message)


@pytest.mark.asyncio
async def test_connection_manager_send_message_error_handling():
    """Test send_message handles errors gracefully"""
    manager = ConnectionManager()
    mock_websocket = AsyncMock()
    mock_websocket.send_json.side_effect = Exception("Connection error")
    session_id = "test-session-error"
    manager.active_connections[session_id] = mock_websocket
    
    # Should not raise, should handle error gracefully
    await manager.send_message(session_id, {"test": "data"})
    
    # Connection should be removed after error
    assert session_id not in manager.active_connections


@pytest.mark.asyncio
async def test_simulate_workout_progress():
    """Test workout progress simulation"""
    session_id = uuid4()
    mock_websocket = AsyncMock()
    
    # Track the calls
    call_count = 0
    
    async def mock_send_json(data):
        nonlocal call_count
        call_count += 1
        # Stop after first few to prevent long test
        if call_count >= 3:
            from fastapi import WebSocketDisconnect
            raise WebSocketDisconnect()
    
    mock_websocket.send_json = mock_send_json
    
    # Should not raise exception
    await simulate_workout_progress(session_id, mock_websocket)
    
    # Should have made some progress calls
    assert call_count >= 3


@pytest.mark.asyncio
async def test_websocket_message_schema():
    """Test WebSocket message schema validation"""
    session_id = uuid4()
    
    message = WebSocketMessage(
        session_id=session_id,
        status="in_progress",
        progress=50,
        message="Halfway there!"
    )
    
    assert message.session_id == session_id
    assert message.status == "in_progress"
    assert message.progress == 50
    assert message.message == "Halfway there!"


@pytest.mark.asyncio
async def test_websocket_message_without_optional_message():
    """Test WebSocket message without optional message field"""
    session_id = uuid4()
    
    message = WebSocketMessage(
        session_id=session_id,
        status="created",
        progress=0
    )
    
    assert message.message is None


def test_websocket_message_validation():
    """Test WebSocket message validates progress range"""
    session_id = uuid4()
    
    # Valid progress
    message = WebSocketMessage(
        session_id=session_id,
        status="in_progress",
        progress=100
    )
    assert message.progress == 100
    
    message = WebSocketMessage(
        session_id=session_id,
        status="created",
        progress=0
    )
    assert message.progress == 0

