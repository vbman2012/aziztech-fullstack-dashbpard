"""
Pydantic schemas for user profile operations.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


# ============================================================================
# User Profile Schemas
# ============================================================================


class UserProfileBase(BaseModel):
    """Base profile schema with common fields."""

    bio: str | None = Field(None, max_length=1000, description="Short biography")
    phone: str | None = Field(None, max_length=20, description="Phone number")
    address: str | None = Field(None, max_length=255, description="Street address")
    city: str | None = Field(None, max_length=100, description="City")
    country: str | None = Field(None, max_length=100, description="Country")
    postal_code: str | None = Field(None, max_length=20, description="Postal/ZIP code")
    job_title: str | None = Field(None, max_length=100, description="Job title")
    company: str | None = Field(None, max_length=100, description="Company name")
    website: str | None = Field(None, max_length=255, description="Personal website")


class SocialLinksUpdate(BaseModel):
    """Schema for updating social links."""

    facebook_url: str | None = Field(None, max_length=255)
    linkedin_url: str | None = Field(None, max_length=255)
    twitter_url: str | None = Field(None, max_length=255)
    github_url: str | None = Field(None, max_length=255)
    instagram_url: str | None = Field(None, max_length=255)


class UserProfileCreate(UserProfileBase, SocialLinksUpdate):
    """Schema for creating a user profile."""

    pass


class UserProfileUpdate(UserProfileBase, SocialLinksUpdate):
    """Schema for updating a user profile."""

    avatar_url: str | None = Field(None, max_length=500)


class UserProfileResponse(UserProfileBase, SocialLinksUpdate):
    """Schema for profile in responses."""

    id: int
    user_id: int
    avatar_url: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# User Attachment Schemas
# ============================================================================


class UserAttachmentBase(BaseModel):
    """Base attachment schema."""

    category: str = Field(default="document", max_length=50, description="File category")
    description: str | None = Field(None, max_length=500, description="File description")
    is_public: bool = Field(default=False, description="Is file publicly accessible")


class UserAttachmentCreate(UserAttachmentBase):
    """Schema for creating an attachment (metadata only, file uploaded separately)."""

    pass


class UserAttachmentUpdate(BaseModel):
    """Schema for updating attachment metadata."""

    category: str | None = Field(None, max_length=50)
    description: str | None = Field(None, max_length=500)
    is_public: bool | None = None


class UserAttachmentResponse(UserAttachmentBase):
    """Schema for attachment in responses."""

    id: int
    profile_id: int
    filename: str
    file_path: str
    file_type: str
    file_size: int
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# Combined Response Schemas
# ============================================================================


class UserProfileWithAttachments(UserProfileResponse):
    """Profile response with attachments list."""

    attachments: list[UserAttachmentResponse] = []


class AvatarUploadResponse(BaseModel):
    """Response for avatar upload."""

    avatar_url: str
    message: str = "Avatar uploaded successfully"


class AttachmentUploadResponse(BaseModel):
    """Response for attachment upload."""

    attachment: UserAttachmentResponse
    message: str = "File uploaded successfully"
