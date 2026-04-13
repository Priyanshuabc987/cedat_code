"""Public API routes (SEO-friendly, no authentication required)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.member import Member
from app.schemas.member import PublicMemberResponse
from app.models.hero import HeroImage
from app.schemas.hero import HeroImageResponse
from app.models.gallery import GalleryImage
from app.schemas.gallery import GalleryImageResponse
from app.models.content_setting import ContentSetting
from app.schemas.content_setting import EventsSubheadingResponse, EventsHeadingResponse

router = APIRouter()
EVENTS_SUBHEADING_KEY = "events_page_subheading"
EVENTS_SUBHEADING_DEFAULT = "Dynamic Ecosystem of Nexus Communities"
EVENTS_HEADING_KEY = "events_page_heading"
EVENTS_HEADING_DEFAULT = "Startup Ecosystem Meetups & Events"


@router.get("/member/{slug}", response_model=PublicMemberResponse)
async def get_public_member_profile(
    slug: str,
    db: Session = Depends(get_db)
):
    """Get public member profile by slug (SEO-friendly, no private data)."""
    member = db.query(Member).filter(Member.profile_slug == slug).first()
    
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member profile not found"
        )
    
    # Return only public fields (no email, phone, about_company, building_description)
    # Handle community_role (required field)
    if hasattr(member.community_role, 'value'):
        community_role_val = member.community_role.value
    else:
        community_role_val = str(member.community_role)
    
    # Handle functional_role (optional field)
    functional_role_val = None
    if member.functional_role:
        if hasattr(member.functional_role, 'value'):
            functional_role_val = member.functional_role.value
        else:
            functional_role_val = str(member.functional_role)

    return PublicMemberResponse(
        id=member.id,
        full_name=member.full_name,
        linkedin_url=member.linkedin_url,
        community_role=community_role_val,
        functional_role=functional_role_val,
        company_name=member.company_name,
        designation=member.designation,
        profile_slug=member.profile_slug,
        profile_photo_url=getattr(member, 'profile_photo_url', None),
        created_at=member.created_at.isoformat()
    )


@router.get("/hero-images", response_model=List[HeroImageResponse])
async def get_hero_images(
    db: Session = Depends(get_db),
):
    """Get homepage hero carousel images (public)."""
    images = (
        db.query(HeroImage)
        .order_by(HeroImage.display_order.asc(), HeroImage.created_at.asc())
        .all()
    )
    return [
        HeroImageResponse(
            id=img.id,
            image_url=img.image_url,
            display_order=img.display_order,
        )
        for img in images
    ]


@router.get("/gallery-images", response_model=List[GalleryImageResponse])
async def get_gallery_images(
    db: Session = Depends(get_db),
):
    """Get public gallery images."""
    images = (
        db.query(GalleryImage)
        .order_by(GalleryImage.display_order.asc(), GalleryImage.created_at.asc())
        .all()
    )
    return [
        GalleryImageResponse(
            id=img.id,
            image_url=img.image_url,
            display_order=img.display_order,
        )
        for img in images
    ]


@router.get("/content/events-subheading", response_model=EventsSubheadingResponse)
async def get_public_events_subheading(
    db: Session = Depends(get_db),
):
    """Get Events page subheading (public)."""
    setting = db.query(ContentSetting).filter(ContentSetting.key == EVENTS_SUBHEADING_KEY).first()
    return EventsSubheadingResponse(value=setting.value if setting else EVENTS_SUBHEADING_DEFAULT)


@router.get("/content/events-heading", response_model=EventsHeadingResponse)
async def get_public_events_heading(
    db: Session = Depends(get_db),
):
    """Get Events page heading (public)."""
    setting = db.query(ContentSetting).filter(ContentSetting.key == EVENTS_HEADING_KEY).first()
    return EventsHeadingResponse(value=setting.value if setting else EVENTS_HEADING_DEFAULT)

