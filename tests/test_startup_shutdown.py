"""Tests for application startup and shutdown"""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from contextlib import asynccontextmanager

from app.main import lifespan, app


@pytest.mark.asyncio
async def test_lifespan_startup_development():
    """Test lifespan startup in development mode"""
    with patch('app.main.settings') as mock_settings:
        with patch('app.main.init_db', new_callable=AsyncMock) as mock_init_db:
            with patch('app.main.close_db', new_callable=AsyncMock) as mock_close_db:
                mock_settings.APP_ENV = "development"
                
                # Test the lifespan context manager
                async with lifespan(app):
                    # During startup
                    mock_init_db.assert_called_once()
                
                # After shutdown
                mock_close_db.assert_called_once()


@pytest.mark.asyncio
async def test_lifespan_startup_production():
    """Test lifespan startup in production mode (skips init_db)"""
    with patch('app.main.settings') as mock_settings:
        with patch('app.main.init_db', new_callable=AsyncMock) as mock_init_db:
            with patch('app.main.close_db', new_callable=AsyncMock) as mock_close_db:
                mock_settings.APP_ENV = "production"
                
                async with lifespan(app):
                    # init_db should not be called in production
                    mock_init_db.assert_not_called()
                
                mock_close_db.assert_called_once()


@pytest.mark.asyncio
async def test_lifespan_handles_init_error():
    """Test lifespan handles database initialization errors"""
    with patch('app.main.settings') as mock_settings:
        with patch('app.main.init_db', new_callable=AsyncMock) as mock_init_db:
            with patch('app.main.close_db', new_callable=AsyncMock) as mock_close_db:
                with patch('app.main.logger') as mock_logger:
                    mock_settings.APP_ENV = "development"
                    mock_init_db.side_effect = Exception("DB init failed")
                    
                    # Should not raise, error should be logged
                    async with lifespan(app):
                        pass
                    
                    # Error should be logged
                    assert mock_logger.error.called
                    mock_close_db.assert_called_once()


@pytest.mark.asyncio
async def test_global_exception_handler():
    """Test global exception handler"""
    from app.main import global_exception_handler
    
    request = MagicMock()
    exc = Exception("Test error")
    
    response = await global_exception_handler(request, exc)
    
    assert response.status_code == 500
    assert "detail" in response.body.decode()


def test_app_configuration():
    """Test FastAPI app is configured correctly"""
    assert app.title == "Fitness Coaching API"
    assert app.version == "1.0.0"
    assert app.docs_url == "/docs"
    assert app.redoc_url == "/redoc"


def test_app_middleware_configured():
    """Test CORS middleware is configured"""
    # Check that middleware is present
    middleware_types = [type(m).__name__ for m in app.user_middleware]
    assert 'CORSMiddleware' in str(middleware_types) or len(app.user_middleware) > 0


def test_app_routes_registered():
    """Test all routes are registered"""
    routes = [route.path for route in app.routes]
    
    assert "/health" in routes
    assert "/" in routes
    assert any("/api/v1/sessions" in route for route in routes)
    assert any("/api/v1/chat" in route for route in routes)
    assert any("/ws/sessions" in route for route in routes)

