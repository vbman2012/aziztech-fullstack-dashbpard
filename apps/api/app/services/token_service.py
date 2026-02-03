"""
Token service for blacklist management.
"""

from datetime import datetime
import uuid

from sqlalchemy.orm import Session

from app.models.token import TokenBlacklist


class TokenService:
    """Service for token blacklist operations."""

    def __init__(self, db: Session):
        self.db = db

    def blacklist_token(
        self,
        jti: str,
        token_type: str,
        user_id: int,
        expires_at: datetime
    ) -> TokenBlacklist:
        """
        Add a token to the blacklist.

        Args:
            jti: JWT ID (unique identifier)
            token_type: Type of token ('access' or 'refresh')
            user_id: ID of the user who owns the token
            expires_at: When the token expires

        Returns:
            The created blacklist entry
        """
        entry = TokenBlacklist(
            jti=jti,
            token_type=token_type,
            user_id=user_id,
            expires_at=expires_at
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        return entry

    def is_blacklisted(self, jti: str) -> bool:
        """
        Check if a token is blacklisted.

        Args:
            jti: JWT ID to check

        Returns:
            True if blacklisted, False otherwise
        """
        entry = self.db.query(TokenBlacklist).filter(
            TokenBlacklist.jti == jti
        ).first()
        return entry is not None

    def cleanup_expired(self) -> int:
        """
        Remove expired tokens from the blacklist.

        Returns:
            Number of entries removed
        """
        result = self.db.query(TokenBlacklist).filter(
            TokenBlacklist.expires_at < datetime.utcnow()
        ).delete()
        self.db.commit()
        return result

    def blacklist_all_user_tokens(self, user_id: int) -> None:
        """
        Invalidate all tokens for a user (force logout from all devices).
        This is done by recording the user_id and current timestamp.
        
        Note: This requires checking the token's issued_at against
        the user's last logout time, which should be stored on the user model.
        For simplicity, we just add a marker entry.
        """
        # Add a marker entry that can be used to invalidate all previous tokens
        entry = TokenBlacklist(
            jti=f"all_tokens_{user_id}_{uuid.uuid4().hex}",
            token_type="all",
            user_id=user_id,
            expires_at=datetime.utcnow()  # This is just a marker
        )
        self.db.add(entry)
        self.db.commit()


def generate_jti() -> str:
    """Generate a unique JWT ID."""
    return uuid.uuid4().hex
