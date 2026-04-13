"""Event database models."""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Integer, Boolean, Enum as SQLEnum
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class EventStatus(str, enum.Enum):
    """Event status enum."""
    DRAFT = "draft"
    PUBLISHED = "published"
    CANCELLED = "cancelled"


class Event(Base):
    """Event model for community events."""
    __tablename__ = "events"
    
    id = Column(CHAR(36), primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    event_date = Column(DateTime(timezone=True), nullable=False)
    location = Column(String(255), nullable=True)
    featured_image_url = Column(String(500), nullable=True)
    is_featured = Column(Boolean, default=False, nullable=False)  # Flagship/Signature event
    category = Column(String(100), nullable=True)  # Workshop, Networking, Conference, Meetup
    theme = Column(String(100), nullable=True)  # Tech, Finance, Sustainability, etc.
    status = Column(String(20), default="draft", nullable=False)
    external_registration_url = Column(String(500), nullable=True)  # External registration link (e.g., Luma, Eventbrite)
    created_by = Column(CHAR(36), ForeignKey("members.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    images = relationship("EventImage", back_populates="event", cascade="all, delete-orphan")
    registrations = relationship("EventRegistration", back_populates="event", cascade="all, delete-orphan")


class EventImage(Base):
    """Event gallery image model."""
    __tablename__ = "event_images"
    
    id = Column(CHAR(36), primary_key=True, index=True)
    event_id = Column(CHAR(36), ForeignKey("events.id"), nullable=False)
    image_url = Column(String(500), nullable=False)
    caption = Column(String(500), nullable=True)
    display_order = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    event = relationship("Event", back_populates="images")

