"""Tests for service layer"""
import pytest
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.session_service import SessionService
from app.services.chat_service import ChatService


@pytest.mark.asyncio
async def test_session_service_create(db_session: AsyncSession):
    """Test creating session via service"""
    service = SessionService(db_session)
    
    email = "service_test@example.com"
    session = await service.create_session(email)
    
    assert session.id is not None
    assert session.user.email == email
    assert session.status == "created"


@pytest.mark.asyncio
async def test_session_service_get_session(db_session: AsyncSession):
    """Test getting session via service"""
    service = SessionService(db_session)
    
    # Create session
    email = "get_service@example.com"
    created_session = await service.create_session(email)
    await db_session.commit()
    
    # Get session
    session = await service.get_session(created_session.id)
    
    assert session is not None
    assert session.id == created_session.id
    assert session.user.email == email


@pytest.mark.asyncio
async def test_session_service_get_session_not_found(db_session: AsyncSession):
    """Test getting non-existent session"""
    service = SessionService(db_session)
    
    session = await service.get_session(uuid4())
    
    assert session is None


@pytest.mark.asyncio
async def test_session_service_update_status(db_session: AsyncSession):
    """Test updating session status via service"""
    service = SessionService(db_session)
    
    # Create session
    email = "update_service@example.com"
    session = await service.create_session(email)
    await db_session.commit()
    
    # Update status
    updated = await service.update_session_status(session.id, "completed")
    
    assert updated is not None
    assert updated.status == "completed"


@pytest.mark.asyncio
async def test_session_service_update_status_not_found(db_session: AsyncSession):
    """Test updating status of non-existent session"""
    service = SessionService(db_session)
    
    result = await service.update_session_status(uuid4(), "completed")
    
    assert result is None


@pytest.mark.asyncio
async def test_chat_service_initialization():
    """Test chat service initializes correctly"""
    service = ChatService()
    
    assert service is not None
    assert hasattr(service, 'openai_api_key')
    assert hasattr(service, 'model')


@pytest.mark.asyncio
async def test_chat_service_simulation_response():
    """Test chat service generates simulated responses"""
    service = ChatService()
    
    message = "Tell me about cardio"
    chunks = []
    
    async for chunk in service.stream_chat_response(message):
        chunks.append(chunk)
        if len(chunks) >= 5:  # Get first few chunks
            break
    
    assert len(chunks) > 0
    assert all(isinstance(chunk, str) for chunk in chunks)


@pytest.mark.asyncio
async def test_chat_service_different_topics():
    """Test chat service generates different responses for different topics"""
    service = ChatService()
    
    # Test weight loss response
    weight_loss_chunks = []
    async for chunk in service._simulate_streaming_response("lose weight"):
        weight_loss_chunks.append(chunk)
    
    weight_loss_text = "".join(weight_loss_chunks).lower()
    assert "fat" in weight_loss_text or "calorie" in weight_loss_text or "deficit" in weight_loss_text
    
    # Test muscle gain response
    muscle_chunks = []
    async for chunk in service._simulate_streaming_response("build muscle"):
        muscle_chunks.append(chunk)
    
    muscle_text = "".join(muscle_chunks).lower()
    assert "muscle" in muscle_text or "strength" in muscle_text or "protein" in muscle_text


@pytest.mark.asyncio
async def test_chat_service_contextual_response():
    """Test chat service provides contextual responses"""
    service = ChatService()
    
    # Test nutrition response
    response = service._generate_simulated_response("nutrition advice")
    
    assert len(response) > 0
    assert isinstance(response, str)
    response_lower = response.lower()
    assert any(word in response_lower for word in ["nutrition", "diet", "food", "eat", "meal"])


@pytest.mark.asyncio
async def test_chat_service_weight_loss_context():
    """Test weight loss specific response"""
    service = ChatService()
    
    response = service._generate_simulated_response("lose fat")
    
    assert "fat" in response.lower() or "weight" in response.lower()


@pytest.mark.asyncio
async def test_chat_service_muscle_gain_context():
    """Test muscle gain specific response"""
    service = ChatService()
    
    response = service._generate_simulated_response("gain muscle")
    
    assert "muscle" in response.lower()


@pytest.mark.asyncio
async def test_chat_service_cardio_context():
    """Test cardio specific response"""
    service = ChatService()
    
    response = service._generate_simulated_response("cardio exercise")
    
    assert "cardio" in response.lower()


@pytest.mark.asyncio
async def test_chat_service_diet_context():
    """Test diet specific response"""
    service = ChatService()
    
    response = service._generate_simulated_response("diet plan")
    
    assert "diet" in response.lower() or "nutrition" in response.lower()


@pytest.mark.asyncio
async def test_chat_service_generic_context():
    """Test generic fitness response"""
    service = ChatService()
    
    response = service._generate_simulated_response("random question")
    
    assert len(response) > 0
    assert "fitness" in response.lower() or "coach" in response.lower()

