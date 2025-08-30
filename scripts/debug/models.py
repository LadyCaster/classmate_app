from sqlalchemy import Column, Integer, String, DateTime, Boolean, Enum, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum


class UserRole(enum.Enum):
    TEACHER = "teacher"
    PARENT = "parent"
    STUDENT = "student"


# Association table for many-to-many relationship between students and parents
student_parent_association = Table(
    'student_parent',
    Base.metadata,
    Column('student_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('parent_id', Integer, ForeignKey('users.id'), primary_key=True)
)

# Association table for many-to-many relationship between students and teachers (classes)
student_teacher_association = Table(
    'student_teacher',
    Base.metadata,
    Column('student_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('teacher_id', Integer, ForeignKey('users.id'), primary_key=True)
)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Additional fields for different roles
    grade_level = Column(String, nullable=True)  # For students: "1st", "2nd", etc.
    class_name = Column(String, nullable=True)   # For teachers: "Class 1A", "Class 2B", etc.
    phone_number = Column(String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    # For students: their parents
    parents = relationship(
        "User",
        secondary=student_parent_association,
        primaryjoin=id == student_parent_association.c.student_id,
        secondaryjoin=id == student_parent_association.c.parent_id,
        back_populates="children"
    )
    
    # For parents: their children
    children = relationship(
        "User",
        secondary=student_parent_association,
        primaryjoin=id == student_parent_association.c.parent_id,
        secondaryjoin=id == student_parent_association.c.student_id,
        back_populates="parents"
    )
    
    # For students: their teachers
    teachers = relationship(
        "User",
        secondary=student_teacher_association,
        primaryjoin=id == student_teacher_association.c.student_id,
        secondaryjoin=id == student_teacher_association.c.teacher_id,
        back_populates="students"
    )
    
    # For teachers: their students
    students = relationship(
        "User",
        secondary=student_teacher_association,
        primaryjoin=id == student_teacher_association.c.teacher_id,
        secondaryjoin=id == student_teacher_association.c.student_id,
        back_populates="teachers"
    )


class Class(Base):
    __tablename__ = "classes"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)  # e.g., "1A", "2B"
    grade_level = Column(String, nullable=False)  # e.g., "1st", "2nd"
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    school_year = Column(String, nullable=False)  # e.g., "2024-2025"
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationship to teacher
    teacher = relationship("User", foreign_keys=[teacher_id])


class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    recipient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    subject = Column(String, nullable=False)
    content = Column(String, nullable=False)
    is_read = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    sender = relationship("User", foreign_keys=[sender_id])
    recipient = relationship("User", foreign_keys=[recipient_id])
