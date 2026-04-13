"""Event schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class EventImageResponse(BaseModel):
    """Event image response."""
    id: str
    image_url: str
    caption: Optional[str] = None
    display_order: int
    
    class Config:
        from_attributes = True


class EventImageUpdate(BaseModel):
    """Event image update (PATCH body)."""
    caption: Optional[str] = None
    display_order: Optional[int] = None


class EventCreate(BaseModel):
    """Event creation request."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    event_date: datetime
    location: Optional[str] = Field(None, max_length=255)
    featured_image_url: Optional[str] = None
    is_featured: bool = False
    category: Optional[str] = Field(None, max_length=100)  # Workshop, Networking, Conference, Meetup
    theme: Optional[str] = Field(None, max_length=100)  # Tech, Finance, Sustainability, etc.
    status: str = "draft"
    external_registration_url: Optional[str] = Field(None, max_length=500)  # External registration link


class EventUpdate(BaseModel):
    """Event update request."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    event_date: Optional[datetime] = None
    location: Optional[str] = Field(None, max_length=255)
    featured_image_url: Optional[str] = None
    is_featured: Optional[bool] = None
    category: Optional[str] = Field(None, max_length=100)
    theme: Optional[str] = Field(None, max_length=100)
    status: Optional[str] = None
    external_registration_url: Optional[str] = Field(None, max_length=500)  # External registration link


class EventResponse(BaseModel):
    """Event response."""
    id: str
    title: str
    description: Optional[str] = None
    event_date: datetime
    location: Optional[str] = None
    featured_image_url: Optional[str] = None
    is_featured: bool = False
    category: Optional[str] = None
    theme: Optional[str] = None
    status: str
    calculated_state: Optional[str] = None  # Lifecycle state (registration_open, registration_closed, ongoing, concluded, etc.)
    created_by: str
    created_at: datetime
    updated_at: datetime
    images: List[EventImageResponse] = []
    registration_count: Optional[int] = None
    external_registration_url: Optional[str] = None  # External registration link
    
    class Config:
        from_attributes = True


class EventListResponse(BaseModel):
    """Event list response with pagination."""
    items: List[EventResponse]
    total: int
    page: int
    page_size: int

