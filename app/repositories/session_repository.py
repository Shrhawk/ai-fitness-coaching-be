"""Workout session repository for database operations"""
import logging
from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.models import WorkoutSession

logger = logging.getLogger(__name__)


class SessionRepository:
    """Repository for WorkoutSession database operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_by_id(self, session_id: UUID, load_user: bool = False) -> Optional[WorkoutSession]:
        """
        Get workout session by ID.
        
        Args:
            session_id: Session UUID
            load_user: Whether to load related user data
            
        Returns:
            WorkoutSession object or None if not found
        """
        query = select(WorkoutSession).where(WorkoutSession.id == session_id)
        
        if load_user:
            query = query.options(selectinload(WorkoutSession.user))
        
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def create(self, user_id: UUID, status: str = "created") -> WorkoutSession:
        """
        Create a new workout session.
        
        Args:
            user_id: User UUID
            status: Initial session status
            
        Returns:
            Created WorkoutSession object
        """
        session = WorkoutSession(user_id=user_id, status=status)
        self.db.add(session)
        await self.db.flush()
        await self.db.refresh(session)
        logger.info(f"Created new workout session for user {user_id}")
        return session
    
    async def update_status(self, session_id: UUID, status: str) -> Optional[WorkoutSession]:
        """
        Update workout session status.
        
        Args:
            session_id: Session UUID
            status: New status
            
        Returns:
            Updated WorkoutSession object or None if not found
        """
        session = await self.get_by_id(session_id)
        if session:
            session.status = status
            await self.db.flush()
            await self.db.refresh(session)
            logger.info(f"Updated session {session_id} status to {status}")
        return session

