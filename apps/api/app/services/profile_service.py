"""
Profile service for managing user profiles and attachments.
"""

import os
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.profile import UserAttachment, UserProfile
from app.schemas.profile import (
    UserAttachmentCreate,
    UserAttachmentUpdate,
    UserProfileCreate,
    UserProfileUpdate,
)


class ProfileService:
    """Service for user profile operations."""

    ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
    ALLOWED_ATTACHMENT_TYPES = {
        "image/jpeg",
        "image/png",
        "image/gif",
        "image/webp",
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/vnd.ms-excel",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "text/plain",
        "text/csv",
    }
    MAX_AVATAR_SIZE = 5 * 1024 * 1024  # 5MB
    MAX_ATTACHMENT_SIZE = 10 * 1024 * 1024  # 10MB

    def __init__(self, db: Session):
        self.db = db
        self.upload_dir = Path(settings.UPLOAD_DIR if hasattr(settings, "UPLOAD_DIR") else "uploads")
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def get_profile(self, user_id: int) -> UserProfile | None:
        """Get user profile by user ID."""
        return self.db.query(UserProfile).filter(UserProfile.user_id == user_id).first()

    def get_or_create_profile(self, user_id: int) -> UserProfile:
        """Get existing profile or create a new one."""
        profile = self.get_profile(user_id)
        if not profile:
            profile = UserProfile(user_id=user_id)
            self.db.add(profile)
            self.db.commit()
            self.db.refresh(profile)
        return profile

    def update_profile(self, user_id: int, profile_data: UserProfileUpdate) -> UserProfile:
        """Update user profile."""
        profile = self.get_or_create_profile(user_id)

        update_data = profile_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(profile, field, value)

        profile.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(profile)
        return profile

    async def upload_avatar(self, user_id: int, file: UploadFile) -> str:
        """Upload user avatar and return the URL."""
        # Validate file type
        if file.content_type not in self.ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed: {', '.join(self.ALLOWED_IMAGE_TYPES)}",
            )

        # Read file content
        content = await file.read()

        # Validate file size
        if len(content) > self.MAX_AVATAR_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Maximum size: {self.MAX_AVATAR_SIZE // (1024 * 1024)}MB",
            )

        # Generate unique filename
        ext = Path(file.filename).suffix if file.filename else ".jpg"
        filename = f"avatar_{user_id}_{uuid.uuid4().hex}{ext}"

        # Create avatars directory
        avatar_dir = self.upload_dir / "avatars"
        avatar_dir.mkdir(parents=True, exist_ok=True)

        # Save file
        file_path = avatar_dir / filename
        with open(file_path, "wb") as f:
            f.write(content)

        # Update profile with avatar URL
        avatar_url = f"/uploads/avatars/{filename}"
        profile = self.get_or_create_profile(user_id)

        # Delete old avatar if exists
        if profile.avatar_url:
            old_path = self.upload_dir / profile.avatar_url.lstrip("/uploads/")
            if old_path.exists():
                old_path.unlink()

        profile.avatar_url = avatar_url
        self.db.commit()

        return avatar_url

    def delete_avatar(self, user_id: int) -> None:
        """Delete user avatar."""
        profile = self.get_profile(user_id)
        if profile and profile.avatar_url:
            # Delete file
            file_path = self.upload_dir / profile.avatar_url.lstrip("/uploads/")
            if file_path.exists():
                file_path.unlink()

            profile.avatar_url = None
            self.db.commit()

    # =========================================================================
    # Attachment Methods
    # =========================================================================

    def get_attachments(self, user_id: int) -> list[UserAttachment]:
        """Get all attachments for a user."""
        profile = self.get_profile(user_id)
        if not profile:
            return []
        return profile.attachments

    def get_attachment(self, attachment_id: int, user_id: int) -> UserAttachment | None:
        """Get a specific attachment."""
        profile = self.get_profile(user_id)
        if not profile:
            return None
        return (
            self.db.query(UserAttachment)
            .filter(UserAttachment.id == attachment_id, UserAttachment.profile_id == profile.id)
            .first()
        )

    async def upload_attachment(
        self, user_id: int, file: UploadFile, metadata: UserAttachmentCreate
    ) -> UserAttachment:
        """Upload a new attachment."""
        # Validate file type
        if file.content_type not in self.ALLOWED_ATTACHMENT_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed types: PDF, Word, Excel, images, text files",
            )

        # Read file content
        content = await file.read()

        # Validate file size
        if len(content) > self.MAX_ATTACHMENT_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Maximum size: {self.MAX_ATTACHMENT_SIZE // (1024 * 1024)}MB",
            )

        # Get or create profile
        profile = self.get_or_create_profile(user_id)

        # Generate unique filename
        ext = Path(file.filename).suffix if file.filename else ""
        filename = f"{uuid.uuid4().hex}{ext}"

        # Create attachments directory
        attachment_dir = self.upload_dir / "attachments" / str(user_id)
        attachment_dir.mkdir(parents=True, exist_ok=True)

        # Save file
        file_path = attachment_dir / filename
        with open(file_path, "wb") as f:
            f.write(content)

        # Create attachment record
        attachment = UserAttachment(
            profile_id=profile.id,
            filename=file.filename or filename,
            file_path=f"/uploads/attachments/{user_id}/{filename}",
            file_type=file.content_type or "application/octet-stream",
            file_size=len(content),
            category=metadata.category,
            description=metadata.description,
            is_public=metadata.is_public,
        )
        self.db.add(attachment)
        self.db.commit()
        self.db.refresh(attachment)

        return attachment

    def update_attachment(
        self, attachment_id: int, user_id: int, data: UserAttachmentUpdate
    ) -> UserAttachment:
        """Update attachment metadata."""
        attachment = self.get_attachment(attachment_id, user_id)
        if not attachment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Attachment not found"
            )

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(attachment, field, value)

        self.db.commit()
        self.db.refresh(attachment)
        return attachment

    def delete_attachment(self, attachment_id: int, user_id: int) -> None:
        """Delete an attachment."""
        attachment = self.get_attachment(attachment_id, user_id)
        if not attachment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Attachment not found"
            )

        # Delete file
        file_path = self.upload_dir / attachment.file_path.lstrip("/uploads/")
        if file_path.exists():
            file_path.unlink()

        self.db.delete(attachment)
        self.db.commit()
