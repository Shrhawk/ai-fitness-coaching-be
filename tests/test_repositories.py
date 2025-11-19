"""Tests for repository layer"""
import pytest
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.user_repository import UserRepository
from app.repositories.session_repository import SessionRepository
from app.models import User, WorkoutSession


@pytest.mark.asyncio
async def test_user_repository_create(db_session: AsyncSession):
    """Test creating a user via repository"""
    repo = UserRepository(db_session)
    
    email = "repo_test@example.com"
    user = await repo.create(email)
    
    assert user.id is not None
    assert user.email == email
    assert user.created_at is not None


@pytest.mark.asyncio
async def test_user_repository_get_by_id(db_session: AsyncSession):
    """Test getting user by ID"""
    repo = UserRepository(db_session)
    
    # Create user
    email = "get_by_id@example.com"
    created_user = await repo.create(email)
    await db_session.commit()
    
    # Get by ID
    user = await repo.get_by_id(created_user.id)
    
    assert user is not None
    assert user.id == created_user.id
    assert user.email == email


@pytest.mark.asyncio
async def test_user_repository_get_by_id_not_found(db_session: AsyncSession):
    """Test getting user by non-existent ID"""
    repo = UserRepository(db_session)
    
    user = await repo.get_by_id(uuid4())
    
    assert user is None


@pytest.mark.asyncio
async def test_user_repository_get_by_email(db_session: AsyncSession):
    """Test getting user by email"""
    repo = UserRepository(db_session)
    
    email = "get_by_email@example.com"
    created_user = await repo.create(email)
    await db_session.commit()
    
    user = await repo.get_by_email(email)
    
    assert user is not None
    assert user.email == email
    assert user.id == created_user.id


@pytest.mark.asyncio
async def test_user_repository_get_by_email_not_found(db_session: AsyncSession):
    """Test getting user by non-existent email"""
    repo = UserRepository(db_session)
    
    user = await repo.get_by_email("nonexistent@example.com")
    
    assert user is None


@pytest.mark.asyncio
async def test_user_repository_get_or_create_new(db_session: AsyncSession):
    """Test get_or_create creates new user"""
    repo = UserRepository(db_session)
    
    email = "new_user@example.com"
    user = await repo.get_or_create(email)
    
    assert user.id is not None
    assert user.email == email


@pytest.mark.asyncio
async def test_user_repository_get_or_create_existing(db_session: AsyncSession):
    """Test get_or_create returns existing user"""
    repo = UserRepository(db_session)
    
    email = "existing@example.com"
    
    # Create first time
    user1 = await repo.get_or_create(email)
    await db_session.commit()
    user1_id = user1.id
    
    # Get existing
    user2 = await repo.get_or_create(email)
    
    assert user2.id == user1_id
    assert user2.email == email


@pytest.mark.asyncio
async def test_session_repository_create(db_session: AsyncSession):
    """Test creating workout session via repository"""
    # Create user first
    user_repo = UserRepository(db_session)
    user = await user_repo.create("session_test@example.com")
    await db_session.commit()
    
    # Create session
    session_repo = SessionRepository(db_session)
    session = await session_repo.create(user.id)
    
    assert session.id is not None
    assert session.user_id == user.id
    assert session.status == "created"


@pytest.mark.asyncio
async def test_session_repository_create_with_status(db_session: AsyncSession):
    """Test creating workout session with custom status"""
    user_repo = UserRepository(db_session)
    user = await user_repo.create("status_test@example.com")
    await db_session.commit()
    
    session_repo = SessionRepository(db_session)
    session = await session_repo.create(user.id, status="in_progress")
    
    assert session.status == "in_progress"


@pytest.mark.asyncio
async def test_session_repository_get_by_id(db_session: AsyncSession):
    """Test getting session by ID"""
    user_repo = UserRepository(db_session)
    user = await user_repo.create("get_session@example.com")
    await db_session.commit()
    
    session_repo = SessionRepository(db_session)
    created_session = await session_repo.create(user.id)
    await db_session.commit()
    
    session = await session_repo.get_by_id(created_session.id)
    
    assert session is not None
    assert session.id == created_session.id


@pytest.mark.asyncio
async def test_session_repository_get_by_id_with_user(db_session: AsyncSession):
    """Test getting session by ID with user loaded"""
    user_repo = UserRepository(db_session)
    user = await user_repo.create("load_user@example.com")
    await db_session.commit()
    
    session_repo = SessionRepository(db_session)
    created_session = await session_repo.create(user.id)
    await db_session.commit()
    
    session = await session_repo.get_by_id(created_session.id, load_user=True)
    
    assert session is not None
    assert session.user is not None
    assert session.user.email == "load_user@example.com"


@pytest.mark.asyncio
async def test_session_repository_get_by_id_not_found(db_session: AsyncSession):
    """Test getting session by non-existent ID"""
    session_repo = SessionRepository(db_session)
    
    session = await session_repo.get_by_id(uuid4())
    
    assert session is None


@pytest.mark.asyncio
async def test_session_repository_update_status(db_session: AsyncSession):
    """Test updating session status"""
    user_repo = UserRepository(db_session)
    user = await user_repo.create("update_status@example.com")
    await db_session.commit()
    
    session_repo = SessionRepository(db_session)
    session = await session_repo.create(user.id, status="created")
    await db_session.commit()
    
    updated_session = await session_repo.update_status(session.id, "completed")
    
    assert updated_session is not None
    assert updated_session.status == "completed"


@pytest.mark.asyncio
async def test_session_repository_update_status_not_found(db_session: AsyncSession):
    """Test updating status of non-existent session"""
    session_repo = SessionRepository(db_session)
    
    result = await session_repo.update_status(uuid4(), "completed")
    
    assert result is None

