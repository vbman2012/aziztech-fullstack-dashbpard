"""
Router for Two-Factor Authentication (2FA/TOTP) management.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.dependencies import CurrentUser, get_db
from app.schemas.totp import (
    TOTPDisableRequest,
    TOTPEnableRequest,
    TOTPSetupResponse,
    TOTPStatusResponse,
    TOTPVerifyRequest,
)
from app.schemas.user import Message
from app.services.totp_service import TOTPService

router = APIRouter(prefix="/auth/2fa", tags=["two-factor-authentication"])


def get_totp_service(db: Session = Depends(get_db)) -> TOTPService:
    """Dependency for TOTP service."""
    return TOTPService(db)


@router.get("/status", response_model=TOTPStatusResponse)
def get_2fa_status(current_user: CurrentUser):
    """
    Get current 2FA status for the authenticated user.
    """
    return TOTPStatusResponse(
        enabled=current_user.totp_enabled,
        message="2FA is enabled" if current_user.totp_enabled else "2FA is not enabled",
    )


@router.post("/setup", response_model=TOTPSetupResponse)
def setup_2fa(
    current_user: CurrentUser,
    totp_service: TOTPService = Depends(get_totp_service),
):
    """
    Generate a new TOTP secret and QR code for 2FA setup.

    Returns the secret, provisioning URI, and QR code to scan with an authenticator app.
    The user must verify with a code before 2FA is fully enabled.
    """
    if current_user.totp_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2FA is already enabled. Disable it first to set up again.",
        )

    secret, provisioning_uri, qr_code = totp_service.setup_totp(current_user)

    return TOTPSetupResponse(
        secret=secret,
        provisioning_uri=provisioning_uri,
        qr_code=qr_code,
        message="Scan the QR code with your authenticator app, then verify with a code",
    )


@router.post("/enable", response_model=Message)
def enable_2fa(
    request: TOTPEnableRequest,
    current_user: CurrentUser,
    totp_service: TOTPService = Depends(get_totp_service),
):
    """
    Enable 2FA by verifying the first TOTP code.

    Must call /setup first to generate a secret.
    """
    if current_user.totp_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2FA is already enabled",
        )

    if not current_user.totp_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No 2FA setup in progress. Call /setup first.",
        )

    if not totp_service.enable_totp(current_user, request.code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code. Please try again.",
        )

    return Message(message="Two-factor authentication has been enabled successfully")


@router.post("/verify", response_model=Message)
def verify_2fa_code(
    request: TOTPVerifyRequest,
    current_user: CurrentUser,
    totp_service: TOTPService = Depends(get_totp_service),
):
    """
    Verify a TOTP code (for testing purposes).
    """
    if not current_user.totp_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2FA is not enabled for this account",
        )

    if not totp_service.verify_user_totp(current_user, request.code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code",
        )

    return Message(message="Code verified successfully")


@router.post("/disable", response_model=Message)
def disable_2fa(
    request: TOTPDisableRequest,
    current_user: CurrentUser,
    totp_service: TOTPService = Depends(get_totp_service),
):
    """
    Disable 2FA for the authenticated user.

    Requires current password and a valid TOTP code for security.
    """
    if not current_user.totp_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2FA is not enabled for this account",
        )

    # Verify password
    if not verify_password(request.password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password",
        )

    # Verify TOTP code
    if not totp_service.verify_user_totp(current_user, request.code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code",
        )

    totp_service.disable_totp(current_user)

    return Message(message="Two-factor authentication has been disabled")
