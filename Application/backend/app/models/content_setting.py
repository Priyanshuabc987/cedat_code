"""Content settings model for editable page copy."""

from sqlalchemy import Column, String, DateTime
from sqlalchemy.sql import func

from app.database import Base


class ContentSetting(Base):
    """Key/value store for admin-managed content copy."""

    __tablename__ = "content_settings"

    key = Column(String(100), primary_key=True, index=True)
    value = Column(String(1000), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
