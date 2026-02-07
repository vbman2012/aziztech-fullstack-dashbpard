"""
Service for Two-Factor Authentication (2FA/TOTP) operations.
"""

import base64
import io
from datetime import datetime

import pyotp
import qrcode
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.user import User


class TOTPService:
    """Service for TOTP-based two-factor authentication."""

    def __init__(self, db: Session):
        self.db = db

    def generate_secret(self) -> str:
        """Generate a new TOTP secret."""
        return pyotp.random_base32()

    def get_totp(self, secret: str) -> pyotp.TOTP:
        """Get TOTP instance for a secret."""
        return pyotp.TOTP(secret)

    def verify_code(self, secret: str, code: str) -> bool:
        """
        Verify a TOTP code against a secret.
        Allows for 1 time step window (30 seconds) tolerance.
        """
        totp = self.get_totp(secret)
        return totp.verify(code, valid_window=1)

    def generate_provisioning_uri(self, user: User, secret: str) -> str:
        """Generate the provisioning URI for authenticator apps."""
        totp = self.get_totp(secret)
        return totp.provisioning_uri(
            name=user.email,
            issuer_name=settings.PROJECT_NAME,
        )

    def generate_qr_code(self, provisioning_uri: str) -> str:
        """Generate a base64-encoded QR code image."""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(provisioning_uri)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)

        return base64.b64encode(buffer.getvalue()).decode()

    def setup_totp(self, user: User) -> tuple[str, str, str]:
        """
        Set up TOTP for a user.
        Returns (secret, provisioning_uri, qr_code_base64).
        """
        secret = self.generate_secret()
        provisioning_uri = self.generate_provisioning_uri(user, secret)
        qr_code = self.generate_qr_code(provisioning_uri)

        # Store the secret (not yet enabled)
        user.totp_secret = secret
        self.db.commit()

        return secret, provisioning_uri, qr_code

    def enable_totp(self, user: User, code: str) -> bool:
        """
        Enable TOTP after verifying the first code.
        Returns True if successful.
        """
        if not user.totp_secret:
            return False

        if not self.verify_code(user.totp_secret, code):
            return False

        user.totp_enabled = True
        user.updated_at = datetime.utcnow()
        self.db.commit()

        return True

    def disable_totp(self, user: User) -> None:
        """Disable TOTP for a user."""
        user.totp_secret = None
        user.totp_enabled = False
        user.updated_at = datetime.utcnow()
        self.db.commit()

    def is_totp_enabled(self, user: User) -> bool:
        """Check if TOTP is enabled for a user."""
        return user.totp_enabled and user.totp_secret is not None

    def verify_user_totp(self, user: User, code: str) -> bool:
        """Verify TOTP code for a user during login."""
        if not self.is_totp_enabled(user):
            return True  # No 2FA required

        if not user.totp_secret:
            return False

        return self.verify_code(user.totp_secret, code)
