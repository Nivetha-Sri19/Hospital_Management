from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.orm import Session

from database import get_db
from services.websocket_manager import manager
from services.auth import decode_token

router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...)
):
    """WebSocket connection for real-time notifications"""
    # Validate token
    token_data = decode_token(token)
    if not token_data:
        await websocket.close(code=4001, reason="Invalid token")
        return
    
    # Get user from database
    from models import User
    db = next(get_db())
    try:
        user = db.query(User).filter(User.email == token_data.email).first()
        if not user:
            await websocket.close(code=4001, reason="User not found")
            return
        
        await manager.connect(websocket, user.id, user.role.value)
        
        try:
            while True:
                # Keep connection alive and handle incoming messages
                data = await websocket.receive_json()
                
                # Handle ping/pong for connection keep-alive
                if data.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
                
        except WebSocketDisconnect:
            manager.disconnect(websocket, user.id, user.role.value)
    finally:
        db.close()
