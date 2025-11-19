"""Service layer for authentication and authorization"""
import logging
from datetime import datetime, timedelta
from typing import Optional
import jwt
from jwt.exceptions import InvalidTokenError

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class AuthService:
    """Service for authentication and token management"""
    
    def __init__(self):
        self.secret_key = settings.JWT_SECRET_KEY
        self.algorithm = settings.JWT_ALGORITHM
        self.expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        Create JWT access token.
        
        Args:
            data: Payload data to encode
            expires_delta: Optional custom expiration time
            
        Returns:
            Encoded JWT token
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.expire_minutes)
        
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        logger.info(f"Created access token for data: {data.get('sub', 'unknown')}")
        
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[dict]:
        """
        Verify and decode JWT token.
        
        Args:
            token: JWT token to verify
            
        Returns:
            Decoded payload or None if invalid
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except InvalidTokenError as e:
            logger.warning(f"Invalid token: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error verifying token: {str(e)}")
            return None
    
    def create_session_token(self, session_id: str, user_id: str) -> str:
        """
        Create a token for WebSocket session authentication.
        
        Args:
            session_id: Workout session ID
            user_id: User ID
            
        Returns:
            JWT token
        """
        data = {
            "sub": user_id,
            "session_id": session_id,
            "type": "websocket"
        }
        return self.create_access_token(data)
    
    def verify_websocket_token(self, token: str) -> Optional[dict]:
        """
        Verify WebSocket authentication token.
        
        Args:
            token: JWT token
            
        Returns:
            Decoded payload with session_id and user_id, or None if invalid
        """
        payload = self.verify_token(token)
        
        if payload and payload.get("type") == "websocket":
            return {
                "user_id": payload.get("sub"),
                "session_id": payload.get("session_id")
            }
        
        return None

