"""API endpoints for AI chat functionality"""
import logging
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse

from app.schemas.schemas import ChatRequest
from app.services.chat_service import ChatService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])


async def generate_chat_stream(message: str):
    """
    Generator function for streaming chat responses.
    
    Args:
        message: User message
        
    Yields:
        Chunks of AI response
    """
    chat_service = ChatService()
    
    try:
        async for chunk in chat_service.stream_chat_response(message):
            # Stream as server-sent events format for better client compatibility
            yield f"data: {chunk}\n\n"
        
        # Send completion signal
        yield "data: [DONE]\n\n"
        
    except Exception as e:
        logger.error(f"Error in chat stream: {str(e)}", exc_info=True)
        yield f"data: Error: {str(e)}\n\n"


@router.post(
    "",
    summary="Chat with AI fitness coach",
    description="Stream responses from AI fitness coach. Supports both real OpenAI API and simulated responses.",
)
async def chat(request: ChatRequest):
    """
    Stream AI coach responses.
    
    Args:
        request: Chat request with user message
        
    Returns:
        Streaming response with AI-generated text
    """
    try:
        logger.info(f"Chat request received: {request.message[:50]}...")
        
        return StreamingResponse(
            generate_chat_stream(request.message),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",  # Disable nginx buffering
            }
        )
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat service error: {str(e)}"
        )

