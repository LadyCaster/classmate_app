from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, Table, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class UserRole(enum.Enum):
    TEACHER = "TEACHER"
    PARENT = "PARENT"
    STUDENT = "STUDENT"


# Association tables for many-to-many relationships
student_parent_association = Table(
    'student_parent',
    Base.metadata,
    Column('student_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('parent_id', Integer, ForeignKey('users.id'), primary_key=True)
)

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
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Additional fields for school context
    grade_level = Column(String, nullable=True)  # For students
    class_name = Column(String, nullable=True)   # For teachers and students
    phone_number = Column(String, nullable=True)
    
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
    
    # Messages sent and received
    sent_messages = relationship(
        "Message", 
        foreign_keys="Message.sender_id", 
        back_populates="sender"
    )
    received_messages = relationship(
        "Message", 
        foreign_keys="Message.recipient_id", 
        back_populates="recipient"
    )
    
    # Classes taught (for teachers)
    taught_classes = relationship("Class", back_populates="teacher")
