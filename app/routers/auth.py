from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
import logging
from app.database import get_db
from app.services.auth_service import AuthService
from app.schemas import Token, UserCreate, User

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/register", response_model=User)
def register(
    user: UserCreate, 
    db: Session = Depends(get_db)
):
    """Register a new user"""
    try:
        logger.info(f"Registration attempt for user: {user.username}")
        logger.info(f"User data: username={user.username}, email={user.email}, role={user.role}")
        
        auth_service = AuthService(db)
        result = auth_service.create_user(user)
        
        logger.info(f"Registration successful for user: {user.username}")
        return result
        
    except Exception as e:
        logger.error(f"Registration failed for user {user.username}: {str(e)}")
        logger.error(f"Exception type: {type(e).__name__}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
    """Login and get access token"""
    auth_service = AuthService(db)
    user = auth_service.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=30)
    access_token = auth_service.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/logout")
async def logout():
    """Logout (token invalidation would be handled client-side)"""
    return {"message": "Successfully logged out"}
