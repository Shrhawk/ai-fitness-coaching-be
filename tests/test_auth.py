"""Tests for authentication service"""
import pytest
from datetime import timedelta
from uuid import uuid4

from app.services.auth_service import AuthService


def test_create_access_token():
    """Test creating JWT access token"""
    auth_service = AuthService()
    
    data = {"sub": "test_user_123", "role": "user"}
    token = auth_service.create_access_token(data)
    
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0


def test_create_access_token_with_custom_expiry():
    """Test creating token with custom expiration"""
    auth_service = AuthService()
    
    data = {"sub": "test_user_456"}
    expires_delta = timedelta(minutes=60)
    token = auth_service.create_access_token(data, expires_delta)
    
    assert token is not None
    assert isinstance(token, str)


def test_verify_valid_token():
    """Test verifying a valid token"""
    auth_service = AuthService()
    
    data = {"sub": "test_user_789", "email": "test@example.com"}
    token = auth_service.create_access_token(data)
    
    payload = auth_service.verify_token(token)
    
    assert payload is not None
    assert payload["sub"] == "test_user_789"
    assert payload["email"] == "test@example.com"
    assert "exp" in payload


def test_verify_invalid_token():
    """Test verifying an invalid token"""
    auth_service = AuthService()
    
    invalid_token = "invalid.token.here"
    payload = auth_service.verify_token(invalid_token)
    
    assert payload is None


def test_verify_malformed_token():
    """Test verifying a malformed token"""
    auth_service = AuthService()
    
    malformed_token = "not-even-a-jwt"
    payload = auth_service.verify_token(malformed_token)
    
    assert payload is None


def test_create_session_token():
    """Test creating WebSocket session token"""
    auth_service = AuthService()
    
    session_id = str(uuid4())
    user_id = str(uuid4())
    
    token = auth_service.create_session_token(session_id, user_id)
    
    assert token is not None
    assert isinstance(token, str)


def test_verify_websocket_token_valid():
    """Test verifying valid WebSocket token"""
    auth_service = AuthService()
    
    session_id = str(uuid4())
    user_id = str(uuid4())
    
    token = auth_service.create_session_token(session_id, user_id)
    payload = auth_service.verify_websocket_token(token)
    
    assert payload is not None
    assert payload["session_id"] == session_id
    assert payload["user_id"] == user_id


def test_verify_websocket_token_invalid():
    """Test verifying invalid WebSocket token"""
    auth_service = AuthService()
    
    payload = auth_service.verify_websocket_token("invalid.token")
    
    assert payload is None


def test_verify_websocket_token_wrong_type():
    """Test verifying token with wrong type (not websocket)"""
    auth_service = AuthService()
    
    # Create a regular token, not a WebSocket token
    data = {"sub": "user_123", "type": "access"}
    token = auth_service.create_access_token(data)
    
    payload = auth_service.verify_websocket_token(token)
    
    assert payload is None


def test_token_contains_expiration():
    """Test that tokens contain expiration time"""
    auth_service = AuthService()
    
    data = {"sub": "test_user"}
    token = auth_service.create_access_token(data)
    payload = auth_service.verify_token(token)
    
    assert "exp" in payload
    assert payload["exp"] > 0

