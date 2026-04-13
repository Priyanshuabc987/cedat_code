"""Authentication schemas."""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class RegisterRequest(BaseModel):
    """Member registration request."""
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2, max_length=255)
    phone: str = Field(..., min_length=1, max_length=20)
    linkedin_url: str = Field(..., min_length=1, max_length=500)
    community_role: str
    about_yourself: str = Field(..., min_length=100, max_length=2000)
    building_description: str = Field(..., min_length=100, max_length=2000)
    startup_support_needs: str = Field(..., min_length=100, max_length=2000)
    experiences_interests_skills: str = Field(..., min_length=100, max_length=2000)
    # Optional fields for backward compatibility
    functional_role: Optional[str] = None
    company_name: Optional[str] = Field(None, max_length=255)
    designation: Optional[str] = Field(None, max_length=255)
    about_company: Optional[str] = Field(None, max_length=2000)
    terms_accepted: bool = Field(..., description="Must be True to register")


class LoginRequest(BaseModel):
    """Login request."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """User profile response."""
    id: str
    email: str
    full_name: str
    linkedin_url: str
    community_role: str
    phone: Optional[str] = None
    about_yourself: Optional[str] = None
    building_description: Optional[str] = None
    experiences_interests_skills: Optional[str] = None
    startup_support_needs: Optional[str] = None
    # Optional fields for backward compatibility
    functional_role: Optional[str] = None
    company_name: Optional[str] = None
    designation: Optional[str] = None
    about_company: Optional[str] = None
    is_admin: bool
    profile_slug: str
    
    class Config:
        from_attributes = True

