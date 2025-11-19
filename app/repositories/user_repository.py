"""User repository for database operations"""
import logging
from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import User

logger = logging.getLogger(__name__)


class UserRepository:
    """Repository for User database operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            user_id: User UUID
            
        Returns:
            User object or None if not found
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email address.
        
        Args:
            email: User email address
            
        Returns:
            User object or None if not found
        """
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def create(self, email: str) -> User:
        """
        Create a new user.
        
        Args:
            email: User email address
            
        Returns:
            Created User object
        """
        user = User(email=email)
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        logger.info(f"Created new user with email: {email}")
        return user
    
    async def get_or_create(self, email: str) -> User:
        """
        Get existing user or create a new one if not exists.
        
        Args:
            email: User email address
            
        Returns:
            User object (existing or newly created)
        """
        user = await self.get_by_email(email)
        if user:
            logger.info(f"Found existing user with email: {email}")
            return user
        return await self.create(email)

