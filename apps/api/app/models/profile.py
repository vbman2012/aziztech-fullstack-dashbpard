"""
User Profile and Attachments models.
Extended user information and file attachments.
"""

from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, relationship

from app.db.database import Base


class UserProfile(Base):
    """
    Extended user profile with personal and social information.

    Attributes:
        id: Primary key
        user_id: Foreign key to users table
        avatar_url: Profile picture URL
        bio: Short biography
        phone: Phone number
        address: Physical address
        city: City
        country: Country
        postal_code: Postal/ZIP code
        job_title: Job title/position
        company: Company/Organization name
        website: Personal website URL
        
        Social links:
        facebook_url: Facebook profile URL
        linkedin_url: LinkedIn profile URL
        twitter_url: Twitter/X profile URL
        github_url: GitHub profile URL
        instagram_url: Instagram profile URL
    """

    __tablename__ = "user_profiles"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    # Personal Information
    avatar_url: Mapped[str | None] = Column(String(500))
    bio: Mapped[str | None] = Column(Text)
    phone: Mapped[str | None] = Column(String(20))
    address: Mapped[str | None] = Column(String(255))
    city: Mapped[str | None] = Column(String(100))
    country: Mapped[str | None] = Column(String(100))
    postal_code: Mapped[str | None] = Column(String(20))

    # Professional Information
    job_title: Mapped[str | None] = Column(String(100))
    company: Mapped[str | None] = Column(String(100))
    website: Mapped[str | None] = Column(String(255))

    # Social Links
    facebook_url: Mapped[str | None] = Column(String(255))
    linkedin_url: Mapped[str | None] = Column(String(255))
    twitter_url: Mapped[str | None] = Column(String(255))
    github_url: Mapped[str | None] = Column(String(255))
    instagram_url: Mapped[str | None] = Column(String(255))

    # Timestamps
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="profile")
    attachments: Mapped[list["UserAttachment"]] = relationship(
        "UserAttachment", back_populates="profile", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<UserProfile user_id={self.user_id}>"


class UserAttachment(Base):
    """
    User file attachments (documents, certificates, etc.).

    Attributes:
        id: Primary key
        profile_id: Foreign key to user_profiles table
        filename: Original filename
        file_path: Storage path
        file_type: MIME type
        file_size: File size in bytes
        category: Attachment category (resume, certificate, document, etc.)
        description: File description
        is_public: Whether file is publicly accessible
    """

    __tablename__ = "user_attachments"

    id: Mapped[int] = Column(Integer, primary_key=True, index=True)
    profile_id: Mapped[int] = Column(
        Integer, ForeignKey("user_profiles.id", ondelete="CASCADE"), nullable=False
    )

    # File Information
    filename: Mapped[str] = Column(String(255), nullable=False)
    file_path: Mapped[str] = Column(String(500), nullable=False)
    file_type: Mapped[str] = Column(String(100), nullable=False)
    file_size: Mapped[int] = Column(Integer, nullable=False)  # Size in bytes

    # Metadata
    category: Mapped[str] = Column(String(50), default="document")
    description: Mapped[str | None] = Column(String(500))
    is_public: Mapped[bool] = Column(Boolean, default=False)

    # Timestamps
    uploaded_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    profile: Mapped[UserProfile] = relationship("UserProfile", back_populates="attachments")

    def __repr__(self) -> str:
        return f"<UserAttachment {self.filename}>"


# Import User to avoid circular imports
from app.models.user import User  # noqa: E402

# Add profile relationship to User model
User.profile = relationship(
    "UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
)
