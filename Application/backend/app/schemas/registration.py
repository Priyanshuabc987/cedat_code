"""Event registration schemas."""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class RegistrationResponse(BaseModel):
    """Event registration response."""
    id: str
    event_id: str
    member_id: str
    qr_code: Optional[str] = None
    qr_code_image_url: Optional[str] = None
    registration_date: datetime
    attendance_status: str
    checked_in_at: Optional[datetime] = None
    member_role: Optional[str] = None  # Community role at time of registration
    event_title: Optional[str] = None
    event_date: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class RegistrationListResponse(BaseModel):
    """Registration list response."""
    items: List[RegistrationResponse]
    total: int
    
    class Config:
        from_attributes = True


class CheckInRequest(BaseModel):
    """Check-in request."""
    qr_code: str

