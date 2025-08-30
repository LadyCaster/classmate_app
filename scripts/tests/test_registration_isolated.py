import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import sessionmaker
from app.database import engine
from app.services.auth_service import AuthService
from app.schemas.user import UserCreate
from app.models.user import UserRole
import time

# Create a session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_user_creation():
    print("Testing isolated user creation...")
    
    db = SessionLocal()
    try:
        # Create test user data
        user_data = UserCreate(
            username="isolated_test_user",
            email="isolated@example.com",
            full_name="Isolated Test User",
            password="testpassword123",
            role=UserRole.STUDENT,
            grade_level="10",
            class_name="10A"
        )
        
        print(f"Creating user: {user_data.username}")
        
        # Test each step
        auth_service = AuthService(db)
        
        print("Step 1: Checking for existing user...")
        start_time = time.time()
        from app.models.user import User
        existing_user = db.query(User).filter(
            (User.username == user_data.username) | 
            (User.email == user_data.email)
        ).first()
        print(f"Step 1 completed in {time.time() - start_time:.3f}s")
        
        print("Step 2: Hashing password...")
        start_time = time.time()
        hashed_password = auth_service.get_password_hash(user_data.password)
        print(f"Step 2 completed in {time.time() - start_time:.3f}s")
        
        print("Step 3: Creating user object...")
        start_time = time.time()
        db_user = User(
            username=user_data.username,
            email=user_data.email,
            full_name=user_data.full_name,
            hashed_password=hashed_password,
            role=user_data.role,
            is_active=True
        )
        print(f"Step 3 completed in {time.time() - start_time:.3f}s")
        
        print("Step 4: Adding to database...")
        start_time = time.time()
        db.add(db_user)
        print(f"Step 4 completed in {time.time() - start_time:.3f}s")
        
        print("Step 5: Committing...")
        start_time = time.time()
        db.commit()
        print(f"Step 5 completed in {time.time() - start_time:.3f}s")
        
        print("Step 6: Refreshing...")
        start_time = time.time()
        db.refresh(db_user)
        print(f"Step 6 completed in {time.time() - start_time:.3f}s")
        
        print(f"✓ User created successfully: {db_user.id}")
        return db_user
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        print(f"Error type: {type(e).__name__}")
        db.rollback()
        import traceback
        traceback.print_exc()
        return None
    finally:
        db.close()

if __name__ == "__main__":
    test_user_creation()
