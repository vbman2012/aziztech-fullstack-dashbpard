"""
Authentication router for login, registration, and token management.
"""

from datetime import datetime, timedelta
from typing import Union

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError

from app.core.security import create_access_token, create_refresh_token, decode_token
from app.dependencies import CurrentUser, get_user_service, get_token_service, get_db
from app.schemas.user import (
    LoginRequest,
    LogoutRequest,
    Message,
    PasswordChangeRequest,
    RefreshTokenRequest,
    Token,
    UserCreate,
    UserResponse,
)
from app.schemas.totp import TOTPRequiredResponse, TOTPLoginVerifyRequest
from app.services.user_service import UserService
from app.services.token_service import TokenService
from app.services.totp_service import TOTPService
from sqlalchemy.orm import Session

router = APIRouter(prefix="/auth", tags=["authentication"])
security = HTTPBearer()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, user_service: UserService = Depends(get_user_service)):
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


@router.post("/login", response_model=Union[Token, TOTPRequiredResponse])
def login(
    login_data: LoginRequest,
    user_service: UserService = Depends(get_user_service),
    db: Session = Depends(get_db),
):
    """
    Login with username/email and password.

    Returns JWT access and refresh tokens if 2FA is not enabled.
    Returns a temporary token if 2FA is enabled (requires /login/verify-2fa).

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

    # Check if 2FA is enabled
    if user.totp_enabled and user.totp_secret:
        # Create a temporary token for 2FA verification (short-lived)
        temp_token, _, _ = create_access_token(
            subject=user.id,
            expires_delta=timedelta(minutes=5),
            additional_claims={"type": "2fa_pending", "requires_2fa": True},
        )
        return TOTPRequiredResponse(
            requires_totp=True,
            message="Two-factor authentication required",
            temp_token=temp_token,
        )

    # Create tokens (now returns tuples with JTI and expiry)
    access_token, _, _ = create_access_token(subject=user.id)
    refresh_token, _, _ = create_refresh_token(subject=user.id)

    return Token(access_token=access_token, refresh_token=refresh_token, token_type="bearer")


@router.post("/login/verify-2fa", response_model=Token)
def verify_2fa_login(
    request: TOTPLoginVerifyRequest,
    user_service: UserService = Depends(get_user_service),
    db: Session = Depends(get_db),
):
    """
    Complete login by verifying 2FA code.

    - **temp_token**: Temporary token from /login response
    - **code**: 6-digit TOTP code from authenticator app
    """
    try:
        payload = decode_token(request.temp_token)

        # Verify this is a 2FA pending token
        if payload.get("type") != "2fa_pending":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
            )

        user_id = int(payload.get("sub"))
        user = user_service.get_by_id(user_id)

        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
            )

        # Verify TOTP code
        totp_service = TOTPService(db)
        if not totp_service.verify_user_totp(user, request.code):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid verification code",
            )

        # Create full tokens
        access_token, _, _ = create_access_token(subject=user.id)
        refresh_token, _, _ = create_refresh_token(subject=user.id)

        return Token(access_token=access_token, refresh_token=refresh_token, token_type="bearer")

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )


@router.post("/refresh", response_model=Token)
def refresh_access_token(
    refresh_data: RefreshTokenRequest,
    user_service: UserService = Depends(get_user_service),
    token_service: TokenService = Depends(get_token_service),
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
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type"
            )

        # Check if token is blacklisted
        old_jti = payload.get("jti")
        if old_jti and token_service.is_blacklisted(old_jti):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has been revoked"
            )

        user_id = int(payload.get("sub"))

        # Verify user exists and is active
        user = user_service.get_by_id(user_id)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive"
            )

        # Blacklist old refresh token
        if old_jti:
            exp = payload.get("exp")
            expires_at = datetime.utcfromtimestamp(exp) if exp else datetime.utcnow()
            token_service.blacklist_token(
                jti=old_jti,
                token_type="refresh",
                user_id=user_id,
                expires_at=expires_at
            )

        # Create new tokens
        access_token, _, _ = create_access_token(subject=user.id)
        refresh_token, _, _ = create_refresh_token(subject=user.id)

        return Token(access_token=access_token, refresh_token=refresh_token, token_type="bearer")

    except JWTError as err:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        ) from err


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: CurrentUser):
    """
    Get current authenticated user information.

    Requires valid JWT token in Authorization header.
    """
    return current_user


@router.post("/logout", response_model=Message)
def logout(
    current_user: CurrentUser,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    token_service: TokenService = Depends(get_token_service),
    logout_data: LogoutRequest | None = None,
):
    """
    Logout current user.

    Blacklists the current access token and optionally the refresh token.
    
    - **refresh_token**: Optional refresh token to blacklist
    """
    try:
        # Blacklist access token
        access_payload = decode_token(credentials.credentials)
        access_jti = access_payload.get("jti")
        if access_jti:
            exp = access_payload.get("exp")
            expires_at = datetime.utcfromtimestamp(exp) if exp else datetime.utcnow()
            token_service.blacklist_token(
                jti=access_jti,
                token_type="access",
                user_id=current_user.id,
                expires_at=expires_at
            )

        # Blacklist refresh token if provided
        if logout_data and logout_data.refresh_token:
            try:
                refresh_payload = decode_token(logout_data.refresh_token)
                refresh_jti = refresh_payload.get("jti")
                if refresh_jti:
                    exp = refresh_payload.get("exp")
                    expires_at = datetime.utcfromtimestamp(exp) if exp else datetime.utcnow()
                    token_service.blacklist_token(
                        jti=refresh_jti,
                        token_type="refresh",
                        user_id=current_user.id,
                        expires_at=expires_at
                    )
            except JWTError:
                pass  # Invalid refresh token, ignore

    except JWTError:
        pass  # Token already invalid, ignore

    return Message(message="Successfully logged out")


@router.post("/change-password", response_model=Message)
def change_password(
    password_data: PasswordChangeRequest,
    current_user: CurrentUser,
    user_service: UserService = Depends(get_user_service),
):
    """
    Change the current user's password.

    Requires the current password for verification.

    - **current_password**: Current password for verification
    - **new_password**: New password (minimum 8 characters)
    """
    # Verify current password
    authenticated_user = user_service.authenticate(
        current_user.username, password_data.current_password
    )

    if not authenticated_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )

    # Update password
    from app.schemas.user import UserUpdate
    user_service.update(current_user.id, UserUpdate(password=password_data.new_password))

    return Message(message="Password changed successfully")
