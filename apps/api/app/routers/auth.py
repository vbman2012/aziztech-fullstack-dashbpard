"""
Authentication router for login, registration, and token management.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.user_service import UserService
from app.schemas.user import (
    Token,
    LoginRequest,
    RefreshTokenRequest,
    UserCreate,
    UserResponse,
    Message
)
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.dependencies import get_user_service, CurrentUser
from jose import JWTError


router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    user_in: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    """
    Register a new user.
    
    - **email**: Valid email address
    - **username**: Unique username (3-50 characters)
    - **password**: Password (minimum 8 characters)
    - **full_name**: Optional full name
    - **role_ids**: Optional list of role IDs to assign
    """
    user = user_service.create(user_in)
    return user


@router.post("/login", response_model=Token)
def login(
    login_data: LoginRequest,
    user_service: UserService = Depends(get_user_service)
):
    """
    Login with username/email and password.
    
    Returns JWT access and refresh tokens.
    
    - **username**: Username or email
    - **password**: User password
    """
    user = user_service.authenticate(login_data.username, login_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create tokens
    access_token = create_access_token(subject=user.id)
    refresh_token = create_refresh_token(subject=user.id)
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer"
    )


@router.post("/refresh", response_model=Token)
def refresh_access_token(
    refresh_data: RefreshTokenRequest,
    user_service: UserService = Depends(get_user_service)
):
    """
    Refresh access token using refresh token.
    
    - **refresh_token**: Valid refresh token
    """
    try:
        payload = decode_token(refresh_data.refresh_token)
        
        # Verify token type
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )
        
        user_id = int(payload.get("sub"))
        
        # Verify user exists and is active
        user = user_service.get_by_id(user_id)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Create new tokens
        access_token = create_access_token(subject=user.id)
        refresh_token = create_refresh_token(subject=user.id)
        
        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer"
        )
        
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: CurrentUser):
    """
    Get current authenticated user information.
    
    Requires valid JWT token in Authorization header.
    """
    return current_user


@router.post("/logout", response_model=Message)
def logout(current_user: CurrentUser):
    """
    Logout current user.
    
    Note: With JWT, actual logout happens on the client side by removing tokens.
    This endpoint is mainly for logging/audit purposes.
    """
    # In a production system, you might want to:
    # - Add token to a blacklist
    # - Log the logout event
    # - Revoke refresh tokens
    
    return Message(message="Successfully logged out")
