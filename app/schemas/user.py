from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List, Union
from datetime import datetime
from app.models.user import UserRole


class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: str
    role: UserRole
    grade_level: Optional[str] = None
    class_name: Optional[str] = None
    phone_number: Optional[str] = None

    @validator('role', pre=True)
    def convert_role_case(cls, v):
        """Convert role to uppercase to match database enum"""
        if isinstance(v, str):
            return v.upper()
        return v


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    grade_level: Optional[str] = None
    class_name: Optional[str] = None
    phone_number: Optional[str] = None
    is_active: Optional[bool] = None


class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserWithRelations(User):
    parents: List[User] = []
    children: List[User] = []
    teachers: List[User] = []
    students: List[User] = []

    class Config:
        from_attributes = True


# Relationship schemas
class StudentParentLink(BaseModel):
    student_id: int
    parent_id: int


class StudentTeacherLink(BaseModel):
    student_id: int
    teacher_id: int
