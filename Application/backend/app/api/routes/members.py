"""Member profile routes."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
import os
from app.database import get_db
from app.models.member import Member
from app.models.registration import EventRegistration
from app.schemas.member import MemberResponse, MemberUpdate
from app.api.deps import get_current_user
from app.utils.slug import generate_profile_slug
from app.utils.validators import validate_community_role, validate_functional_role
from app.core.upload import save_uploaded_image, delete_uploaded_file
from app.config import settings

router = APIRouter()


@router.get("/me", response_model=MemberResponse)
async def get_my_profile(
    current_user: Member = Depends(get_current_user)
):
    """Get current user's full profile (including private fields)."""
    # Convert enum values to strings and datetime to ISO string for response
    return MemberResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        linkedin_url=current_user.linkedin_url,
        community_role=current_user.community_role.value,
        functional_role=current_user.functional_role.value,
        company_name=current_user.company_name,
        designation=current_user.designation,
        phone=current_user.phone,
        about_company=current_user.about_company,
        building_description=current_user.building_description,
        experiences_interests_skills=getattr(current_user, 'experiences_interests_skills', None),
        startup_support_needs=getattr(current_user, 'startup_support_needs', None),
        is_admin=current_user.is_admin,
        profile_slug=current_user.profile_slug,
        profile_photo_url=getattr(current_user, 'profile_photo_url', None),
        created_at=current_user.created_at.isoformat() if current_user.created_at else ""
    )


@router.put("/me", response_model=MemberResponse)
async def update_my_profile(
    update_data: MemberUpdate,
    current_user: Member = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user's profile."""
    # Validate roles if provided
    if update_data.community_role and not validate_community_role(update_data.community_role):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid community role"
        )
    
    if update_data.functional_role and not validate_functional_role(update_data.functional_role):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid functional role"
        )
    
    # Update fields
    update_dict = update_data.model_dump(exclude_unset=True)
    
    # If full_name is updated, regenerate slug
    if "full_name" in update_dict:
        existing_slugs = db.query(Member.profile_slug).filter(Member.id != current_user.id).all()
        existing_slugs = [slug[0] for slug in existing_slugs]
        update_dict["profile_slug"] = generate_profile_slug(update_dict["full_name"], existing_slugs)
    
    for field, value in update_dict.items():
        setattr(current_user, field, value)
    
    db.commit()
    db.refresh(current_user)
    
    # Handle enum fields that might be None
    community_role_val = current_user.community_role.value if hasattr(current_user.community_role, 'value') else str(current_user.community_role)
    
    functional_role_val = None
    if current_user.functional_role:
        if hasattr(current_user.functional_role, 'value'):
            functional_role_val = current_user.functional_role.value
        else:
            functional_role_val = str(current_user.functional_role)
    
    # Return updated member with profile_photo_url
    return MemberResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        linkedin_url=current_user.linkedin_url,
        community_role=community_role_val,
        functional_role=functional_role_val,
        company_name=current_user.company_name,
        designation=current_user.designation,
        phone=current_user.phone,
        about_company=current_user.about_company,
        about_yourself=getattr(current_user, 'about_yourself', None),
        building_description=current_user.building_description,
        experiences_interests_skills=getattr(current_user, 'experiences_interests_skills', None),
        startup_support_needs=getattr(current_user, 'startup_support_needs', None),
        is_admin=current_user.is_admin,
        profile_slug=current_user.profile_slug,
        profile_photo_url=getattr(current_user, 'profile_photo_url', None),
        created_at=current_user.created_at.isoformat() if current_user.created_at else ""
    )


@router.get("/me/events")
async def get_my_registered_events(
    current_user: Member = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of events the current user has registered for."""
    registrations = db.query(EventRegistration).filter(
        EventRegistration.member_id == current_user.id
    ).all()
    
    events = []
    for reg in registrations:
        event_data = {
            "id": reg.event.id,
            "title": reg.event.title,
            "event_date": reg.event.event_date,
            "location": reg.event.location,
            "registration_id": reg.id,
            "qr_code": reg.qr_code,
            "qr_code_image_url": reg.qr_code_image_url,
            "attendance_status": reg.attendance_status,
            "checked_in_at": reg.checked_in_at
        }
        events.append(event_data)
    
    return {"items": events, "total": len(events)}


@router.post("/me/photo", response_model=MemberResponse, status_code=status.HTTP_200_OK)
async def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: Member = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload or update profile photo. Resizes to 400x400 square."""
    # Delete old photo if exists
    if current_user.profile_photo_url:
        from app.core.upload import delete_uploaded_file
        await delete_uploaded_file(current_user.profile_photo_url)
    
    # Upload new photo with resize to 400x400 square
    try:
        photo_url = await save_uploaded_image(file, "profiles", resize=(400, 400))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to upload photo: {str(e)}"
        )
    
    # Update member profile_photo_url
    current_user.profile_photo_url = photo_url
    db.commit()
    db.refresh(current_user)
    
    # Return updated member
    return MemberResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        linkedin_url=current_user.linkedin_url,
        community_role=current_user.community_role.value,
        functional_role=current_user.functional_role.value,
        company_name=current_user.company_name,
        designation=current_user.designation,
        phone=current_user.phone,
        about_company=current_user.about_company,
        building_description=current_user.building_description,
        experiences_interests_skills=getattr(current_user, 'experiences_interests_skills', None),
        startup_support_needs=getattr(current_user, 'startup_support_needs', None),
        is_admin=current_user.is_admin,
        profile_slug=current_user.profile_slug,
        profile_photo_url=current_user.profile_photo_url,
        created_at=current_user.created_at.isoformat() if current_user.created_at else ""
    )


@router.delete("/me/photo", response_model=MemberResponse, status_code=status.HTTP_200_OK)
async def delete_profile_photo(
    current_user: Member = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove profile photo."""
    if not current_user.profile_photo_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No profile photo to delete"
        )
    
    # Delete file from S3 or filesystem
    from app.core.upload import delete_uploaded_file
    await delete_uploaded_file(current_user.profile_photo_url)
    
    # Update member
    current_user.profile_photo_url = None
    db.commit()
    db.refresh(current_user)
    
    # Return updated member
    return MemberResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        linkedin_url=current_user.linkedin_url,
        community_role=current_user.community_role.value,
        functional_role=current_user.functional_role.value,
        company_name=current_user.company_name,
        designation=current_user.designation,
        phone=current_user.phone,
        about_company=current_user.about_company,
        building_description=current_user.building_description,
        experiences_interests_skills=getattr(current_user, 'experiences_interests_skills', None),
        startup_support_needs=getattr(current_user, 'startup_support_needs', None),
        is_admin=current_user.is_admin,
        profile_slug=current_user.profile_slug,
        profile_photo_url=current_user.profile_photo_url,
        created_at=current_user.created_at.isoformat() if current_user.created_at else ""
    )
