from .user import (
    User, UserCreate, UserUpdate, UserWithRelations,
    StudentParentLink, StudentTeacherLink
)
from .class_schema import Class, ClassCreate, ClassUpdate
from .message import Message, MessageCreate, MessageUpdate
from .auth import Token, TokenData

__all__ = [
    "User",
    "UserCreate", 
    "UserUpdate",
    "UserWithRelations",
    "StudentParentLink",
    "StudentTeacherLink",
    "Class",
    "ClassCreate",
    "ClassUpdate", 
    "Message",
    "MessageCreate",
    "MessageUpdate",
    "Token",
    "TokenData"
]
