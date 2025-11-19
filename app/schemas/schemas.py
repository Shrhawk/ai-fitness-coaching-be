"""Pydantic schemas for data validation and serialization"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field


class UserResponse(BaseModel):
    """User response schema"""
    id: UUID
    email: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class CreateSessionRequest(BaseModel):
    """Request schema for creating a workout session"""
    user_email: EmailStr = Field(..., description="Email of the user")


class SessionResponse(BaseModel):
    """Response schema for workout session"""
    id: UUID
    user_id: UUID
    status: str
    created_at: datetime
    user: UserResponse
    websocket_token: Optional[str] = Field(
        None, 
        description="JWT token for WebSocket authentication"
    )
    websocket_url: Optional[str] = Field(
        None,
        description="Complete WebSocket URL with token for easy connection"
    )
    token_expires_in: Optional[int] = Field(
        None,
        description="Token expiration time in minutes"
    )
    
    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    """Request schema for chat endpoint"""
    message: str = Field(..., min_length=1, max_length=2000, description="User message to AI coach")


class ChatChunk(BaseModel):
    """Schema for streaming chat chunks"""
    content: str
    done: bool = False


class WebSocketMessage(BaseModel):
    """WebSocket message schema for session progress updates"""
    session_id: UUID
    status: str
    progress: int = Field(..., ge=0, le=100)
    message: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response schema"""
    detail: str
    error_code: Optional[str] = None

