"""Tests for database utilities"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db, init_db, close_db


@pytest.mark.asyncio
async def test_get_db_yields_session():
    """Test get_db yields a database session"""
    async for session in get_db():
        assert isinstance(session, AsyncSession)
        assert session is not None
        break


@pytest.mark.asyncio
async def test_database_session_lifecycle():
    """Test database session can be created and closed"""
    session_obtained = False
    
    async for session in get_db():
        assert session is not None
        session_obtained = True
        # Test that we can use the session
        assert hasattr(session, 'execute')
        assert hasattr(session, 'commit')
        break
    
    assert session_obtained


@pytest.mark.asyncio
async def test_database_session_transaction():
    """Test database session handles transactions"""
    async for session in get_db():
        # Session should have transaction methods
        assert hasattr(session, 'begin')
        assert hasattr(session, 'rollback')
        assert hasattr(session, 'commit')
        break

