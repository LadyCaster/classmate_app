from fastapi import (
    APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
)
from fastapi import status
from sqlalchemy.orm import Session
from typing import List
import json
import logging
from datetime import datetime

from app.database import get_db
from app.models.message import Message
from app.models.user import User
from app.schemas.message import (
    MessageCreate, MessageUpdate, Message as MessageSchema
)
from app.schemas.websocket import (
    WebSocketMessage, MessageType, ChatMessageData, TypingData,
    UserStatusData, MessageReadData, ErrorData
)
from app.services.websocket_manager import manager
from app.services.auth_service import get_current_user

router = APIRouter()
logger = logging.getLogger(__name__)


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    """WebSocket endpoint for real-time messaging"""
    await manager.connect(websocket, user_id)
    
    # Notify other users that this user joined
    join_message = WebSocketMessage(
        type=MessageType.USER_JOINED,
        data=UserStatusData(user_id=user_id),
        timestamp=datetime.utcnow(),
        user_id=user_id
    )
    await manager.broadcast_to_all(join_message.dict())
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            
            try:
                # Parse incoming message
                message_data = json.loads(data)
                ws_message = WebSocketMessage(**message_data)
                
                # Handle different message types
                if ws_message.type == MessageType.CHAT_MESSAGE:
                    await handle_chat_message(ws_message, user_id)
                elif ws_message.type == MessageType.TYPING:
                    await handle_typing_indicator(ws_message, user_id)
                elif ws_message.type == MessageType.MESSAGE_READ:
                    await handle_message_read(ws_message, user_id)
                elif ws_message.type == MessageType.PING:
                    # Respond with pong
                    pong_message = WebSocketMessage(
                        type=MessageType.PONG,
                        timestamp=datetime.utcnow(),
                        user_id=user_id
                    )
                    await manager.send_personal_message(
                        pong_message.dict(), user_id
                    )
                
            except json.JSONDecodeError:
                error_message = WebSocketMessage(
                    type=MessageType.ERROR,
                    data=ErrorData(error="Invalid JSON format"),
                    timestamp=datetime.utcnow()
                )
                await manager.send_personal_message(
                    error_message.dict(), user_id
                )
            except Exception as e:
                logger.error(f"Error processing WebSocket message: {e}")
                error_message = WebSocketMessage(
                    type=MessageType.ERROR,
                    data=ErrorData(
                        error="Message processing failed", details=str(e)
                    ),
                    timestamp=datetime.utcnow()
                )
                await manager.send_personal_message(
                    error_message.dict(), user_id
                )
                
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
        
        # Notify other users that this user left
        leave_message = WebSocketMessage(
            type=MessageType.USER_LEFT,
            data=UserStatusData(user_id=user_id),
            timestamp=datetime.utcnow(),
            user_id=user_id
        )
        await manager.broadcast_to_all(leave_message.dict())


async def handle_chat_message(ws_message: WebSocketMessage, sender_id: int):
    """Handle incoming chat messages"""
    try:
        chat_data = ChatMessageData(**ws_message.data)
        
        # Save message to database
        db = next(get_db())
        db_message = Message(
            sender_id=sender_id,
            recipient_id=chat_data.recipient_id,
            subject="Chat Message",  # Default subject for chat messages
            content=chat_data.content
        )
        db.add(db_message)
        db.commit()
        db.refresh(db_message)
        
        # Create response message with database ID
        response_data = ChatMessageData(
            recipient_id=chat_data.recipient_id,
            content=chat_data.content,
            message_id=db_message.id
        )
        
        response_message = WebSocketMessage(
            type=MessageType.CHAT_MESSAGE,
            data=response_data.dict(),
            timestamp=db_message.created_at,
            user_id=sender_id
        )
        
        # Send to both sender and recipient
        await manager.send_message_to_users(
            response_message.dict(),
            [sender_id, chat_data.recipient_id]
        )
        
    except Exception as e:
        logger.error(f"Error handling chat message: {e}")
        error_message = WebSocketMessage(
            type=MessageType.ERROR,
            data=ErrorData(
                error="Failed to send message", details=str(e)
            ),
            timestamp=datetime.utcnow()
        )
        await manager.send_personal_message(error_message.dict(), sender_id)


async def handle_typing_indicator(ws_message: WebSocketMessage, user_id: int):
    """Handle typing indicators"""
    try:
        typing_data = TypingData(**ws_message.data)
        
        # Forward typing indicator to recipient
        typing_message = WebSocketMessage(
            type=(MessageType.TYPING if typing_data.is_typing 
                  else MessageType.STOP_TYPING),
            data=typing_data.dict(),
            timestamp=datetime.utcnow(),
            user_id=user_id
        )
        
        await manager.send_personal_message(
            typing_message.dict(),
            typing_data.recipient_id
        )
        
    except Exception as e:
        logger.error(f"Error handling typing indicator: {e}")


async def handle_message_read(ws_message: WebSocketMessage, user_id: int):
    """Handle message read status updates"""
    try:
        read_data = MessageReadData(**ws_message.data)
        
        # Update message read status in database
        db = next(get_db())
        message = db.query(Message).filter(
            Message.id == read_data.message_id
        ).first()
        if message and message.recipient_id == user_id:
            message.is_read = True
            db.commit()
            
            # Notify sender that message was read
            read_message = WebSocketMessage(
                type=MessageType.MESSAGE_READ,
                data=read_data.dict(),
                timestamp=datetime.utcnow(),
                user_id=user_id
            )
            
            await manager.send_personal_message(
                read_message.dict(),
                message.sender_id
            )
        
    except Exception as e:
        logger.error(f"Error handling message read: {e}")


# REST API endpoints for messages
@router.post("/", response_model=MessageSchema)
async def create_message(
    message: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new message"""
    db_message = Message(
        sender_id=current_user.id,
        recipient_id=message.recipient_id,
        subject=message.subject,
        content=message.content
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    
    # Send real-time notification if recipient is online
    if manager.is_user_connected(message.recipient_id):
        chat_data = ChatMessageData(
            recipient_id=message.recipient_id,
            content=message.content,
            message_id=db_message.id
        )
        
        ws_message = WebSocketMessage(
            type=MessageType.CHAT_MESSAGE,
            data=chat_data.dict(),
            timestamp=db_message.created_at,
            user_id=current_user.id
        )
        
        await manager.send_personal_message(
            ws_message.dict(),
            message.recipient_id
        )
    
    return db_message


@router.get("/", response_model=List[MessageSchema])
async def get_messages(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get messages for current user"""
    messages = db.query(Message).filter(
        (Message.sender_id == current_user.id) |
        (Message.recipient_id == current_user.id)
    ).offset(skip).limit(limit).all()
    
    return messages


@router.get("/conversations/{user_id}", response_model=List[MessageSchema])
async def get_conversation(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get conversation between current user and specified user"""
    messages = db.query(Message).filter(
        ((Message.sender_id == current_user.id) & 
         (Message.recipient_id == user_id)) |
        ((Message.sender_id == user_id) & 
         (Message.recipient_id == current_user.id))
    ).order_by(
        Message.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return messages


@router.put("/{message_id}", response_model=MessageSchema)
async def update_message(
    message_id: int,
    message_update: MessageUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a message"""
    message = db.query(Message).filter(Message.id == message_id).first()
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    if message.sender_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this message"
        )
    
    # Update message fields
    for field, value in message_update.dict(exclude_unset=True).items():
        setattr(message, field, value)
    
    db.commit()
    db.refresh(message)
    
    return message


@router.delete("/{message_id}")
async def delete_message(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a message"""
    message = db.query(Message).filter(Message.id == message_id).first()
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    if message.sender_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this message"
        )
    
    db.delete(message)
    db.commit()
    
    return {"message": "Message deleted successfully"}


@router.get("/online-users")
async def get_online_users(current_user: User = Depends(get_current_user)):
    """Get list of currently online users"""
    online_user_ids = manager.get_connected_users()
    return {"online_users": online_user_ids}
