#!/usr/bin/env python3
"""
Script to create a teacher user (teachers have admin privileges)
"""
import sys
from sqlalchemy.orm import Session
import database
import models
import auth

def create_teacher_user():
    """Create a teacher user"""
    db = database.SessionLocal()
    try:
        # Check if teacher already exists
        teacher = auth.get_user_by_username(db, "teacher")
        if teacher:
            print("Teacher user already exists")
            return
        
        # Create teacher user
        teacher_user = models.User(
            username="teacher",
            email="teacher@classmate.app",
            full_name="Main Teacher",
            hashed_password=auth.get_password_hash("teacher123"),
            role=models.UserRole.TEACHER,
            class_name="1A",
            phone_number="+1234567890"
        )
        
        db.add(teacher_user)
        db.commit()
        db.refresh(teacher_user)
        
        print("Teacher user created successfully!")
        print(f"Username: {teacher_user.username}")
        print(f"Email: {teacher_user.email}")
        print(f"Full Name: {teacher_user.full_name}")
        print(f"Role: {teacher_user.role.value}")
        print(f"Class: {teacher_user.class_name}")
        print("Note: Teachers have admin privileges in the system")
        
    except Exception as e:
        print(f"Error creating teacher user: {e}")
        db.rollback()
    finally:
        db.close()

def create_sample_users():
    """Create sample parent and student users for testing"""
    db = database.SessionLocal()
    try:
        # Create a parent user
        parent = auth.get_user_by_username(db, "parent1")
        if not parent:
            parent_user = models.User(
                username="parent1",
                email="parent1@example.com",
                full_name="John Parent",
                hashed_password=auth.get_password_hash("parent123"),
                role=models.UserRole.PARENT,
                phone_number="+1234567891"
            )
            db.add(parent_user)
            print("Sample parent user created: parent1/parent123")
        
        # Create a student user
        student = auth.get_user_by_username(db, "student1")
        if not student:
            student_user = models.User(
                username="student1",
                email="student1@example.com",
                full_name="Alice Student",
                hashed_password=auth.get_password_hash("student123"),
                role=models.UserRole.STUDENT,
                grade_level="1st"
            )
            db.add(student_user)
            print("Sample student user created: student1/student123")
        
        db.commit()
        
    except Exception as e:
        print(f"Error creating sample users: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_teacher_user()
    create_sample_users()
