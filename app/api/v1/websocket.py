"""WebSocket endpoints for real-time session updates"""
import logging
import asyncio
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status

from app.services.auth_service import AuthService
from app.schemas.schemas import WebSocketMessage

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websocket"])


class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}
    
    async def connect(self, session_id: str, websocket: WebSocket):
        """Accept and store WebSocket connection"""
        await websocket.accept()
        self.active_connections[session_id] = websocket
        logger.info(f"WebSocket connected for session {session_id}")
    
    def disconnect(self, session_id: str):
        """Remove WebSocket connection"""
        if session_id in self.active_connections:
            del self.active_connections[session_id]
            logger.info(f"WebSocket disconnected for session {session_id}")
    
    async def send_message(self, session_id: str, message: dict):
        """Send message to specific session"""
        if session_id in self.active_connections:
            try:
                await self.active_connections[session_id].send_json(message)
            except Exception as e:
                logger.error(f"Error sending message to session {session_id}: {str(e)}")
                self.disconnect(session_id)


manager = ConnectionManager()


async def simulate_workout_progress(session_id: UUID, websocket: WebSocket):
    """
    Simulate workout session progress updates.
    
    Args:
        session_id: Workout session ID
        websocket: WebSocket connection
    """
    progress_stages = [
        (0, "created", "Session created, preparing workout..."),
        (10, "in_progress", "Warming up..."),
        (25, "in_progress", "Starting main workout..."),
        (40, "in_progress", "Quarter way through!"),
        (55, "in_progress", "Halfway there! Keep going!"),
        (70, "in_progress", "Great progress! Push through!"),
        (85, "in_progress", "Almost done! Final push!"),
        (95, "in_progress", "Cooling down..."),
        (100, "completed", "Workout completed! Great job!"),
    ]
    
    for progress, status_val, message in progress_stages:
        try:
            # Create progress message
            progress_msg = WebSocketMessage(
                session_id=session_id,
                status=status_val,
                progress=progress,
                message=message
            )
            
            # Send update
            await websocket.send_json(progress_msg.model_dump())
            logger.info(f"Sent progress update: {progress}% for session {session_id}")
            
            # Wait before next update (simulate time passing)
            await asyncio.sleep(2)
            
        except WebSocketDisconnect:
            logger.info(f"Client disconnected during progress simulation for session {session_id}")
            break
        except Exception as e:
            logger.error(f"Error in progress simulation: {str(e)}")
            break


@router.websocket("/ws/sessions/{session_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    session_id: UUID,
    token: Optional[str] = Query(None, description="JWT authentication token")
):
    """
    WebSocket endpoint for real-time workout session progress.
    
    Args:
        websocket: WebSocket connection
        session_id: Workout session UUID
        token: JWT authentication token (query parameter)
        
    Authentication:
        Send a JWT token as a query parameter: ?token=<jwt_token>
        Token should contain session_id and user_id claims.
        For demo purposes, you can create a token via the /auth/token endpoint
        or the system will accept connections without strict validation in development.
    """
    # Authenticate WebSocket connection
    auth_service = AuthService()
    
    # Verify token if provided
    if token:
        payload = auth_service.verify_websocket_token(token)
        if not payload:
            logger.warning(f"Invalid token for WebSocket connection to session {session_id}")
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        # Verify session_id matches token
        token_session_id = payload.get("session_id")
        if token_session_id != str(session_id):
            logger.warning(f"Session ID mismatch: token has {token_session_id}, requested {session_id}")
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        logger.info(f"WebSocket authenticated for user {payload.get('user_id')}, session {session_id}")
    else:
        # For development/demo: allow connections without token
        # In production, this should be strictly enforced
        logger.warning(f"WebSocket connection without token for session {session_id} (development mode)")
    
    # Accept connection
    session_id_str = str(session_id)
    await manager.connect(session_id_str, websocket)
    
    try:
        # Send initial connection confirmation
        await websocket.send_json({
            "session_id": str(session_id),
            "status": "connected",
            "progress": 0,
            "message": "Connected to workout session"
        })
        
        # Start simulating progress updates
        await simulate_workout_progress(session_id, websocket)
        
        # Keep connection alive and listen for client messages
        while True:
            try:
                # Receive any messages from client (optional)
                data = await websocket.receive_text()
                logger.info(f"Received message from client: {data}")
                
                # Echo back or handle client messages if needed
                await websocket.send_json({
                    "session_id": str(session_id),
                    "status": "acknowledged",
                    "progress": 100,
                    "message": f"Received: {data}"
                })
            except WebSocketDisconnect:
                break
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for session {session_id}")
    except Exception as e:
        logger.error(f"WebSocket error for session {session_id}: {str(e)}", exc_info=True)
    finally:
        manager.disconnect(session_id_str)

