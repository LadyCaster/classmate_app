from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime
from enum import Enum


class MessageType(str, Enum):
    """WebSocket message types"""
    CHAT_MESSAGE = "chat_message"
    USER_JOINED = "user_joined"
    USER_LEFT = "user_left"
    TYPING = "typing"
    STOP_TYPING = "stop_typing"
    MESSAGE_READ = "message_read"
    ERROR = "error"
    PING = "ping"
    PONG = "pong"


class WebSocketMessage(BaseModel):
    """Base WebSocket message schema"""
    type: MessageType
    data: Optional[Any] = None
    timestamp: Optional[datetime] = None
    user_id: Optional[int] = None


class ChatMessageData(BaseModel):
    """Chat message data schema"""
    recipient_id: int
    content: str
    message_id: Optional[int] = None


class TypingData(BaseModel):
    """Typing indicator data schema"""
    recipient_id: int
    is_typing: bool


class UserStatusData(BaseModel):
    """User status data schema"""
    user_id: int
    username: Optional[str] = None


class MessageReadData(BaseModel):
    """Message read status data schema"""
    message_id: int
    read_by: int


class ErrorData(BaseModel):
    """Error message data schema"""
    error: str
    details: Optional[str] = None
