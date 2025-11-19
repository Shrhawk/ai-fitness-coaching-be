"""SQLAlchemy database models"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Index, TypeDecorator, CHAR
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import relationship

from app.database import Base


class GUID(TypeDecorator):
    """Platform-independent GUID type.
    
    Uses PostgreSQL's UUID type, otherwise uses CHAR(36), storing as stringified hex values.
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PostgresUUID(as_uuid=True))
        else:
            return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return value
        else:
            if not isinstance(value, uuid.UUID):
                return str(uuid.UUID(value))
            else:
                return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        else:
            if not isinstance(value, uuid.UUID):
                value = uuid.UUID(value)
            return value


class User(Base):
    """
    User model representing application users.
    
    Attributes:
        id: Unique user identifier (UUID)
        email: User's email address (unique)
        created_at: Timestamp of user creation
    """
    __tablename__ = "users"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    workout_sessions = relationship("WorkoutSession", back_populates="user", cascade="all, delete-orphan")
    
    # Index on email for fast lookups during user creation/authentication
    # This is critical as we frequently query users by email when creating sessions
    __table_args__ = (
        Index('idx_users_email', 'email'),
    )
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"


class WorkoutSession(Base):
    """
    Workout session model representing user workout activities.
    
    Attributes:
        id: Unique session identifier (UUID)
        user_id: Foreign key to user
        status: Current session status (created, in_progress, completed)
        created_at: Timestamp of session creation
    """
    __tablename__ = "workout_sessions"
    
    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(50), default="created", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="workout_sessions")
    
    # Composite index on user_id and status for efficient queries when filtering sessions by user and status
    # This is important for dashboard views showing active/completed sessions per user
    # Also includes created_at for sorting recent sessions
    __table_args__ = (
        Index('idx_workout_sessions_user_status', 'user_id', 'status'),
        Index('idx_workout_sessions_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<WorkoutSession(id={self.id}, user_id={self.user_id}, status={self.status})>"

