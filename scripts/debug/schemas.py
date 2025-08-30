from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from models import UserRole


class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: str
    phone_number: Optional[str] = None


class UserCreate(UserBase):
    password: str
    role: UserRole
    grade_level: Optional[str] = None  # For students
    class_name: Optional[str] = None   # For teachers


class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    is_active: Optional[bool] = None
    role: Optional[UserRole] = None
    grade_level: Optional[str] = None
    class_name: Optional[str] = None


class UserSummary(BaseModel):
    """Simplified user info for relationships"""
    id: int
    username: str
    full_name: str
    role: UserRole
    
    class Config:
        from_attributes = True


class User(UserBase):
    id: int
    role: UserRole
    is_active: bool
    grade_level: Optional[str] = None
    class_name: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Relationships (will be populated based on role)
    parents: Optional[List[UserSummary]] = []
    children: Optional[List[UserSummary]] = []
    teachers: Optional[List[UserSummary]] = []
    students: Optional[List[UserSummary]] = []

    class Config:
        from_attributes = True


# Class schemas
class ClassBase(BaseModel):
    name: str
    grade_level: str
    school_year: str


class ClassCreate(ClassBase):
    teacher_id: int


class ClassUpdate(BaseModel):
    name: Optional[str] = None
    grade_level: Optional[str] = None
    teacher_id: Optional[int] = None
    school_year: Optional[str] = None
    is_active: Optional[bool] = None


class Class(ClassBase):
    id: int
    teacher_id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    teacher: Optional[UserSummary] = None

    class Config:
        from_attributes = True


# Message schemas
class MessageBase(BaseModel):
    subject: str
    content: str


class MessageCreate(MessageBase):
    recipient_id: int


class MessageUpdate(BaseModel):
    is_read: Optional[bool] = None


class Message(MessageBase):
    id: int
    sender_id: int
    recipient_id: int
    is_read: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    sender: Optional[UserSummary] = None
    recipient: Optional[UserSummary] = None

    class Config:
        from_attributes = True


# Authentication schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class UserInDB(User):
    hashed_password: str


# Relationship management schemas
class StudentParentLink(BaseModel):
    student_id: int
    parent_id: int


class StudentTeacherLink(BaseModel):
    student_id: int
    teacher_id: int
