"""Schemas for admin-managed content settings."""

from pydantic import BaseModel, Field


class EventsSubheadingResponse(BaseModel):
    value: str


class EventsSubheadingUpdateRequest(BaseModel):
    value: str = Field(min_length=1, max_length=300)


class EventsHeadingResponse(BaseModel):
    value: str


class EventsHeadingUpdateRequest(BaseModel):
    value: str = Field(min_length=1, max_length=300)
