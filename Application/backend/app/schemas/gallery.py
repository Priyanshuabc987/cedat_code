"""Pydantic schemas for gallery image management."""

from pydantic import BaseModel


class GalleryImageResponse(BaseModel):
    id: str
    image_url: str
    display_order: int
