from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class MessageBase(BaseModel):
    recipient_id: int
    subject: str
    content: str


class MessageCreate(MessageBase):
    pass


class MessageUpdate(BaseModel):
    subject: Optional[str] = None
    content: Optional[str] = None
    is_read: Optional[bool] = None


class Message(MessageBase):
    id: int
    sender_id: int
    is_read: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
