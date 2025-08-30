#!/usr/bin/env python3
"""
Live Chat Setup and Management Script

This script provides utilities for setting up and managing the live chat system:
- Initialize chat-related database tables
- Create test users for chat testing
- Verify WebSocket functionality
- Clean up chat data

Usage:
    python scripts/setup/chat_setup.py [command]
    
Commands:
    init        - Initialize chat system (create tables, test users)
    test-users  - Create test users for chat testing
    verify      - Verify chat system is working
    cleanup     - Clean up chat data (messages, connections)
    reset       - Reset entire chat system
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import get_database_url, Base
from app.models.user import User
from app.models.message import Message
from app.services.auth_service import AuthService
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ChatSetupManager:
    """Manager for chat system setup and maintenance."""
    
    def __init__(self):
        self.database_url = get_database_url()
        self.engine = create_engine(self.database_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.auth_service = AuthService()
    
    def create_tables(self):
        """Create all database tables."""
        try:
            logger.info("Creating database tables...")
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            return False
    
    def create_test_users(self):
        """Create test users for chat testing."""
        test_users = [
            {
                "username": "alice",
                "email": "alice@test.com",
                "password": "password123",
                "full_name": "Alice Johnson"
            },
            {
                "username": "bob",
                "email": "bob@test.com",
                "password": "password123",
                "full_name": "Bob Smith"
            },
            {
                "username": "charlie",
                "email": "charlie@test.com",
                "password": "password123",
                "full_name": "Charlie Brown"
            },
            {
                "username": "diana",
                "email": "diana@test.com",
                "password": "password123",
                "full_name": "Diana Prince"
            }
        ]
        
        db = self.SessionLocal()
        created_users = []
        
        try:
            for user_data in test_users:
                # Check if user already exists
                existing_user = db.query(User).filter(
                    (User.username == user_data["username"]) | 
                    (User.email == user_data["email"])
                ).first()
                
                if existing_user:
                    logger.info(f"User {user_data['username']} already exists")
                    created_users.append(existing_user)
                    continue
                
                # Create new user
                hashed_password = self.auth_service.get_password_hash(user_data["password"])
                user = User(
                    username=user_data["username"],
                    email=user_data["email"],
                    hashed_password=hashed_password,
                    full_name=user_data["full_name"],
                    is_active=True
                )
                
                db.add(user)
                db.commit()
                db.refresh(user)
                
                created_users.append(user)
                logger.info(f"Created test user: {user.username} (ID: {user.id})")
            
            logger.info(f"Test users setup complete. Created/verified {len(created_users)} users")
            
            # Print user information for testing
            print("\nTest Users for Chat Testing:")
            print("=" * 50)
            for user in created_users:
                print(f"ID: {user.id:2d} | Username: {user.username:10s} | Email: {user.email}")
            print("=" * 50)
            print("Default password for all test users: password123")
            print()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to create test users: {e}")
            db.rollback()
            return False
        finally:
            db.close()
    
    def verify_chat_system(self):
        """Verify that the chat system is properly set up."""
        logger.info("Verifying chat system setup...")
        
        # Check database connection
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("✓ Database connection successful")
        except Exception as e:
            logger.error(f"✗ Database connection failed: {e}")
            return False
        
        # Check if required tables exist
        required_tables = ['users', 'messages']
        try:
            with self.engine.connect() as conn:
                for table in required_tables:
                    result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    count = result.scalar()
                    logger.info(f"✓ Table '{table}' exists with {count} records")
        except Exception as e:
            logger.error(f"✗ Table verification failed: {e}")
            return False
        
        # Check if test users exist
        db = self.SessionLocal()
        try:
            user_count = db.query(User).count()
            if user_count >= 2:
                logger.info(f"✓ Found {user_count} users (minimum 2 needed for chat testing)")
            else:
                logger.warning(f"⚠ Only {user_count} users found. Consider creating test users.")
        except Exception as e:
            logger.error(f"✗ User verification failed: {e}")
            return False
        finally:
            db.close()
        
        # Check WebSocket endpoint (basic check)
        try:
            import requests
            response = requests.get("http://localhost:8000/docs", timeout=5)
            if response.status_code == 200:
                logger.info("✓ FastAPI server is running")
            else:
                logger.warning("⚠ FastAPI server responded with non-200 status")
        except requests.exceptions.RequestException:
            logger.warning("⚠ Could not connect to FastAPI server (http://localhost:8000)")
            logger.info("  Make sure to start the server with: python -m uvicorn app.main:app --reload")
        except ImportError:
            logger.info("  Install 'requests' to verify server status: pip install requests")
        
        logger.info("Chat system verification complete")
        return True
    
    def cleanup_chat_data(self):
        """Clean up chat data (messages only, keep users)."""
        logger.info("Cleaning up chat data...")
        
        db = self.SessionLocal()
        try:
            # Delete all messages
            message_count = db.query(Message).count()
            db.query(Message).delete()
            db.commit()
            
            logger.info(f"Deleted {message_count} messages")
            return True
            
        except Exception as e:
            logger.error(f"Failed to cleanup chat data: {e}")
            db.rollback()
            return False
        finally:
            db.close()
    
    def reset_chat_system(self):
        """Reset the entire chat system (destructive operation)."""
        logger.warning("⚠ DESTRUCTIVE OPERATION: This will delete all chat data!")
        
        response = input("Are you sure you want to reset the chat system? (yes/no): ")
        if response.lower() != 'yes':
            logger.info("Reset cancelled")
            return False
        
        db = self.SessionLocal()
        try:
            # Delete all messages
            message_count = db.query(Message).count()
            db.query(Message).delete()
            
            # Delete test users (keep admin and other important users)
            test_usernames = ['alice', 'bob', 'charlie', 'diana']
            deleted_users = 0
            for username in test_usernames:
                user = db.query(User).filter(User.username == username).first()
                if user:
                    db.delete(user)
                    deleted_users += 1
            
            db.commit()
            
            logger.info(f"Reset complete: Deleted {message_count} messages and {deleted_users} test users")
            return True
            
        except Exception as e:
            logger.error(f"Failed to reset chat system: {e}")
            db.rollback()
            return False
        finally:
            db.close()
    
    def initialize_chat_system(self):
        """Initialize the complete chat system."""
        logger.info("Initializing chat system...")
        
        success = True
        
        # Create tables
        if not self.create_tables():
            success = False
        
        # Create test users
        if not self.create_test_users():
            success = False
        
        # Verify setup
        if not self.verify_chat_system():
            success = False
        
        if success:
            logger.info("✓ Chat system initialization complete!")
            print("\nNext steps:")
            print("1. Start the server: python -m uvicorn app.main:app --reload")
            print("2. Test WebSocket chat: python scripts/tests/test_websocket_chat.py")
            print("3. Open chat client: open scripts/debug/chat_client.html")
        else:
            logger.error("✗ Chat system initialization failed")
        
        return success


def print_usage():
    """Print usage information."""
    print(__doc__)


def main():
    """Main function to handle command line arguments."""
    if len(sys.argv) < 2:
        print_usage()
        return
    
    command = sys.argv[1].lower()
    manager = ChatSetupManager()
    
    try:
        if command == 'init':
            manager.initialize_chat_system()
        elif command == 'test-users':
            manager.create_test_users()
        elif command == 'verify':
            manager.verify_chat_system()
        elif command == 'cleanup':
            manager.cleanup_chat_data()
        elif command == 'reset':
            manager.reset_chat_system()
        else:
            print(f"Unknown command: {command}")
            print_usage()
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
