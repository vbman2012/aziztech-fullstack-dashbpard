"""
Pydantic schemas for Two-Factor Authentication (2FA/TOTP).
"""

from pydantic import BaseModel, Field


class TOTPSetupResponse(BaseModel):
    """Response containing TOTP setup information."""

    secret: str = Field(..., description="TOTP secret key (base32 encoded)")
    provisioning_uri: str = Field(..., description="URI for QR code generation")
    qr_code: str = Field(..., description="Base64 encoded QR code image")
    message: str = Field(default="Scan the QR code with your authenticator app")


class TOTPVerifyRequest(BaseModel):
    """Request to verify TOTP code."""

    code: str = Field(
        ...,
        min_length=6,
        max_length=6,
        pattern=r"^\d{6}$",
        description="6-digit TOTP code from authenticator app",
    )


class TOTPEnableRequest(TOTPVerifyRequest):
    """Request to enable 2FA after verifying first code."""

    pass


class TOTPDisableRequest(BaseModel):
    """Request to disable 2FA."""

    password: str = Field(..., description="Current password for confirmation")
    code: str = Field(
        ...,
        min_length=6,
        max_length=6,
        pattern=r"^\d{6}$",
        description="Current TOTP code",
    )


class TOTPStatusResponse(BaseModel):
    """Response containing 2FA status."""

    enabled: bool = Field(..., description="Whether 2FA is enabled")
    message: str = Field(default="2FA status retrieved")


class LoginWithTOTPRequest(BaseModel):
    """Login request with TOTP code for 2FA users."""

    username: str = Field(..., description="Username or email")
    password: str = Field(..., description="User password")
    totp_code: str | None = Field(
        None,
        min_length=6,
        max_length=6,
        pattern=r"^\d{6}$",
        description="6-digit TOTP code (required if 2FA is enabled)",
    )


class TOTPRequiredResponse(BaseModel):
    """Response indicating 2FA verification is required."""

    requires_totp: bool = Field(default=True)
    message: str = Field(default="Two-factor authentication required")
    temp_token: str = Field(..., description="Temporary token for 2FA verification")


class TOTPLoginVerifyRequest(BaseModel):
    """Request to complete login with TOTP."""

    temp_token: str = Field(..., description="Temporary token from initial login")
    code: str = Field(
        ...,
        min_length=6,
        max_length=6,
        pattern=r"^\d{6}$",
        description="6-digit TOTP code",
    )
