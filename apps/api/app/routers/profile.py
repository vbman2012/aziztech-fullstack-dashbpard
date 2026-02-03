"""
Profile router for user profile and attachment management.
"""

from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.dependencies import CurrentUser, get_db
from app.schemas.profile import (
    AttachmentUploadResponse,
    AvatarUploadResponse,
    UserAttachmentCreate,
    UserAttachmentResponse,
    UserAttachmentUpdate,
    UserProfileResponse,
    UserProfileUpdate,
    UserProfileWithAttachments,
)
from app.schemas.user import Message
from app.services.profile_service import ProfileService

router = APIRouter(prefix="/profile", tags=["profile"])


def get_profile_service(db: Session = Depends(get_db)) -> ProfileService:
    """Dependency for profile service."""
    return ProfileService(db)


# ============================================================================
# Profile Endpoints
# ============================================================================


@router.get("/me", response_model=UserProfileWithAttachments)
def get_my_profile(
    current_user: CurrentUser,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """
    Get current user's profile with attachments.

    Returns the user's extended profile information including
    personal details, social links, and uploaded attachments.
    """
    profile = profile_service.get_or_create_profile(current_user.id)
    return profile


@router.patch("/me", response_model=UserProfileResponse)
def update_my_profile(
    profile_data: UserProfileUpdate,
    current_user: CurrentUser,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """
    Update current user's profile.

    Update personal information, professional details, and social links.
    """
    profile = profile_service.update_profile(current_user.id, profile_data)
    return profile


# ============================================================================
# Avatar Endpoints
# ============================================================================


@router.post("/me/avatar", response_model=AvatarUploadResponse)
async def upload_avatar(
    current_user: CurrentUser,
    file: UploadFile = File(..., description="Avatar image file"),
    profile_service: ProfileService = Depends(get_profile_service),
):
    """
    Upload or update profile avatar.

    Accepts: JPEG, PNG, GIF, WebP
    Maximum size: 5MB
    """
    avatar_url = await profile_service.upload_avatar(current_user.id, file)
    return AvatarUploadResponse(avatar_url=avatar_url)


@router.delete("/me/avatar", response_model=Message)
def delete_avatar(
    current_user: CurrentUser,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """Delete current user's avatar."""
    profile_service.delete_avatar(current_user.id)
    return Message(message="Avatar deleted successfully")


# ============================================================================
# Attachment Endpoints
# ============================================================================


@router.get("/me/attachments", response_model=list[UserAttachmentResponse])
def get_my_attachments(
    current_user: CurrentUser,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """
    Get all attachments for current user.

    Returns list of uploaded files with metadata.
    """
    return profile_service.get_attachments(current_user.id)


@router.post("/me/attachments", response_model=AttachmentUploadResponse)
async def upload_attachment(
    current_user: CurrentUser,
    file: UploadFile = File(..., description="File to upload"),
    category: str = Form(default="document", description="File category"),
    description: str | None = Form(default=None, description="File description"),
    is_public: bool = Form(default=False, description="Is file publicly accessible"),
    profile_service: ProfileService = Depends(get_profile_service),
):
    """
    Upload a new attachment.

    Accepts: PDF, Word, Excel, images, text files
    Maximum size: 10MB

    Categories: resume, certificate, document, image, other
    """
    metadata = UserAttachmentCreate(
        category=category,
        description=description,
        is_public=is_public,
    )
    attachment = await profile_service.upload_attachment(current_user.id, file, metadata)
    return AttachmentUploadResponse(attachment=attachment)


@router.get("/me/attachments/{attachment_id}", response_model=UserAttachmentResponse)
def get_attachment(
    attachment_id: int,
    current_user: CurrentUser,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """Get a specific attachment by ID."""
    attachment = profile_service.get_attachment(attachment_id, current_user.id)
    if not attachment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attachment not found")
    return attachment


@router.patch("/me/attachments/{attachment_id}", response_model=UserAttachmentResponse)
def update_attachment(
    attachment_id: int,
    data: UserAttachmentUpdate,
    current_user: CurrentUser,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """Update attachment metadata."""
    return profile_service.update_attachment(attachment_id, current_user.id, data)


@router.delete("/me/attachments/{attachment_id}", response_model=Message)
def delete_attachment(
    attachment_id: int,
    current_user: CurrentUser,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """Delete an attachment."""
    profile_service.delete_attachment(attachment_id, current_user.id)
    return Message(message="Attachment deleted successfully")


@router.get("/me/attachments/{attachment_id}/download")
def download_attachment(
    attachment_id: int,
    current_user: CurrentUser,
    profile_service: ProfileService = Depends(get_profile_service),
):
    """Download an attachment file."""
    attachment = profile_service.get_attachment(attachment_id, current_user.id)
    if not attachment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attachment not found",
        )

    # Remove /uploads/ prefix from the stored path
    relative_path = attachment.file_path
    if relative_path.startswith("/uploads/"):
        relative_path = relative_path[9:]  # Remove "/uploads/" prefix

    file_path = Path(profile_service.upload_dir) / relative_path
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on disk",
        )

    return FileResponse(
        path=file_path,
        filename=attachment.filename,
        media_type=attachment.file_type,
    )
