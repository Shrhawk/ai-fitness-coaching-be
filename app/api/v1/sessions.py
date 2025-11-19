"""API endpoints for workout sessions"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.schemas import CreateSessionRequest, SessionResponse
from app.services.session_service import SessionService
from app.services.auth_service import AuthService
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

router = APIRouter(prefix="/api/v1/sessions", tags=["sessions"])


@router.post(
    "",
    response_model=SessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new workout session",
    description="Creates a new workout session for a user. If the user doesn't exist, creates a new user first.",
)
async def create_session(
    request: CreateSessionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new workout session.
    
    Args:
        request: Request containing user_email
        db: Database session
        
    Returns:
        Created session with user information
    """
    try:
        logger.info(f"Received request to create session for email: {request.user_email}")
        
        service = SessionService(db)
        session = await service.create_session(request.user_email)
        
        auth_service = AuthService()
        token = auth_service.create_session_token(str(session.id), str(session.user.id))
        session.websocket_token = token
        
        logger.info(f"Successfully created session {session.id}")
        return session
        
    except Exception as e:
        logger.error(f"Error creating session: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create session: {str(e)}"
        )

