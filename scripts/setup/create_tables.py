#!/usr/bin/env python3

from app.database import engine
from app.models.user import Base
from app.models.class_model import Base as ClassBase
from app.models.message import Base as MessageBase

def create_tables():
    """Create all database tables"""
    print("Creating database tables...")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("Database tables created successfully!")

if __name__ == "__main__":
    create_tables()
