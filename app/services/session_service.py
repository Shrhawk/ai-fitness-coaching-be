"""Service layer for workout session business logic"""
import logging
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.user_repository import UserRepository
from app.repositories.session_repository import SessionRepository
from app.models.models import WorkoutSession

logger = logging.getLogger(__name__)


class SessionService:
    """Service for workout session business logic"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)
        self.session_repo = SessionRepository(db)
    
    async def create_session(self, user_email: str) -> WorkoutSession:
        """
        Create a workout session for a user (create user if doesn't exist).
        
        Args:
            user_email: Email of the user
            
        Returns:
            Created WorkoutSession with user data loaded
        """
        logger.info(f"Creating session for user email: {user_email}")
        
        # Get or create user
        user = await self.user_repo.get_or_create(user_email)
        
        # Create workout session
        session = await self.session_repo.create(user.id, status="created")
        
        # Load user relationship
        await self.db.refresh(session, ["user"])
        
        logger.info(f"Successfully created session {session.id} for user {user.id}")
        return session
    
    async def get_session(self, session_id: UUID) -> Optional[WorkoutSession]:
        """
        Get workout session by ID.
        
        Args:
            session_id: Session UUID
            
        Returns:
            WorkoutSession or None if not found
        """
        return await self.session_repo.get_by_id(session_id, load_user=True)
    
    async def update_session_status(self, session_id: UUID, status: str) -> Optional[WorkoutSession]:
        """
        Update workout session status.
        
        Args:
            session_id: Session UUID
            status: New status
            
        Returns:
            Updated WorkoutSession or None if not found
        """
        return await self.session_repo.update_status(session_id, status)

