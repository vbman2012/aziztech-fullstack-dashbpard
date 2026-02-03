"""
Token blacklist model for logout functionality.
"""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Index

from app.db.database import Base


class TokenBlacklist(Base):
    """
    Blacklisted tokens for logout functionality.
    
    When a user logs out, their refresh token is added here.
    Access tokens are short-lived, so we only blacklist refresh tokens.
    """

    __tablename__ = "token_blacklist"

    id: int = Column(Integer, primary_key=True, index=True)
    jti: str = Column(String(255), unique=True, nullable=False, index=True)  # JWT ID
    token_type: str = Column(String(20), nullable=False)  # 'access' or 'refresh'
    user_id: int = Column(Integer, nullable=False)
    blacklisted_at: datetime = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at: datetime = Column(DateTime, nullable=False)  # When the token would have expired

    # Index for cleanup of expired tokens
    __table_args__ = (
        Index('ix_token_blacklist_expires_at', 'expires_at'),
    )

    def __repr__(self) -> str:
        return f"<TokenBlacklist {self.jti}>"
