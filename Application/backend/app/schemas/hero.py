"""Pydantic schemas for hero image management."""

from pydantic import BaseModel


class HeroImageResponse(BaseModel):
    id: str
    image_url: str
    display_order: int

