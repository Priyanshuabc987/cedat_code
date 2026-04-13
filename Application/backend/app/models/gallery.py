"""Gallery image database model."""

from sqlalchemy import Column, String, DateTime, Integer
from sqlalchemy.sql import func

from app.database import Base


class GalleryImage(Base):
    """Public gallery image model (admin-managed)."""

    __tablename__ = "gallery_images"

    id = Column(String(36), primary_key=True, index=True)
    image_url = Column(String(500), nullable=False)
    display_order = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
