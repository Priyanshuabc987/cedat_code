"""Member schemas."""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class MemberUpdate(BaseModel):
    """Member profile update request."""
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    linkedin_url: Optional[str] = Field(None, min_length=1, max_length=500)
    community_role: Optional[str] = None
    functional_role: Optional[str] = None
    company_name: Optional[str] = Field(None, min_length=1, max_length=255)
    designation: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, min_length=1, max_length=20)
    about_company: Optional[str] = Field(None, max_length=2000)
    about_yourself: Optional[str] = Field(None, max_length=2000)
    building_description: Optional[str] = Field(None, max_length=2000)
    experiences_interests_skills: Optional[str] = Field(None, max_length=2000)
    startup_support_needs: Optional[str] = Field(None, max_length=2000)


class MemberResponse(BaseModel):
    """Full member profile response (private + public)."""
    id: str
    email: str
    full_name: str
    linkedin_url: str
    community_role: str
    functional_role: Optional[str] = None
    company_name: Optional[str] = None
    designation: Optional[str] = None
    phone: Optional[str] = None
    about_company: Optional[str] = None
    about_yourself: Optional[str] = None
    building_description: Optional[str] = None
    experiences_interests_skills: Optional[str] = None
    startup_support_needs: Optional[str] = None
    is_admin: bool
    profile_slug: str
    profile_photo_url: Optional[str] = None
    created_at: str

    class Config:
        from_attributes = True


class PublicMemberResponse(BaseModel):
    """Public member profile response (SEO-friendly, no private data)."""
    id: str
    full_name: str
    linkedin_url: str
    community_role: str
    functional_role: Optional[str] = None
    company_name: Optional[str] = None
    designation: Optional[str] = None
    profile_slug: str
    profile_photo_url: Optional[str] = None
    created_at: str  # Member since date

    class Config:
        from_attributes = True

