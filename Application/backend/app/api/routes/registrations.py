"""Event registration routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
import uuid
from app.database import get_db
from app.models.event import Event, EventStatus
from app.models.member import Member
from app.models.registration import EventRegistration, AttendanceStatus
from app.schemas.registration import RegistrationResponse, RegistrationListResponse
from app.api.deps import get_current_user
from app.core.qr_code import generate_qr_code, regenerate_qr_image_for_registration
from app.core.email import send_registration_email
from app.config import settings
from datetime import datetime

router = APIRouter()


@router.post("/events/{event_id}/register", response_model=RegistrationResponse, status_code=status.HTTP_201_CREATED)
async def register_for_event(
    event_id: str,
    current_user: Member = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Register for an event. Requires authentication."""
    # Check if event exists and is published
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    if event.status != EventStatus.PUBLISHED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Event is not available for registration"
        )
    
    # Check if already registered
    existing_registration = db.query(EventRegistration).filter(
        EventRegistration.event_id == event_id,
        EventRegistration.member_id == current_user.id
    ).first()
    
    if existing_registration:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already registered for this event"
        )
    
    # Create registration
    registration_id = str(uuid.uuid4())
    
    # Get member role for QR code and storage
    member_role = current_user.community_role.value if hasattr(current_user.community_role, 'value') else str(current_user.community_role)
    
    # Generate QR code with role information
    qr_code, qr_code_image_url = generate_qr_code(registration_id, event_id, current_user.id, member_role)
    
    # Build registration metadata based on role
    metadata = {}
    if member_role == "Student":
        metadata["is_student_track"] = True
    elif member_role == "Investor":
        metadata["is_vip"] = True
        metadata["needs_vip_seating"] = True
    elif member_role in ["Institution", "Government"]:
        metadata["is_organizer_visible"] = True
    
    registration = EventRegistration(
        id=registration_id,
        event_id=event_id,
        member_id=current_user.id,
        qr_code=qr_code,
        qr_code_image_url=qr_code_image_url,
        attendance_status=AttendanceStatus.REGISTERED,
        member_role=member_role,
        registration_metadata=metadata if metadata else None
    )
    
    db.add(registration)
    db.commit()
    db.refresh(registration)
    
    # Send confirmation email with QR code
    # Pass URL directly - email function will handle S3 or local paths
    send_registration_email(
        to_email=current_user.email,
        member_name=current_user.full_name,
        event_title=event.title,
        event_date=event.event_date.strftime("%B %d, %Y at %I:%M %p"),
        qr_code_image_path=qr_code_image_url if qr_code_image_url else None
    )
    
    return RegistrationResponse(
        id=registration.id,
        event_id=registration.event_id,
        member_id=registration.member_id,
        qr_code=registration.qr_code,
        qr_code_image_url=registration.qr_code_image_url,
        registration_date=registration.registration_date,
        attendance_status=registration.attendance_status.value if hasattr(registration.attendance_status, 'value') else str(registration.attendance_status),
        checked_in_at=registration.checked_in_at,
        member_role=registration.member_role,
        event_title=event.title,
        event_date=event.event_date
    )


@router.get("/me", response_model=RegistrationListResponse)
async def get_my_registrations(
    current_user: Member = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's event registrations."""
    registrations = db.query(EventRegistration).filter(
        EventRegistration.member_id == current_user.id
    ).order_by(EventRegistration.registration_date.desc()).all()
    
    registration_responses = []
    for reg in registrations:
        event = db.query(Event).filter(Event.id == reg.event_id).first()
        registration_responses.append(RegistrationResponse(
            id=reg.id,
            event_id=reg.event_id,
            member_id=reg.member_id,
            qr_code=reg.qr_code,
            qr_code_image_url=reg.qr_code_image_url,
            registration_date=reg.registration_date,
            attendance_status=reg.attendance_status.value,
            checked_in_at=reg.checked_in_at,
            member_role=reg.member_role,
            event_title=event.title if event else None,
            event_date=event.event_date if event else None
        ))
    
    return RegistrationListResponse(
        items=registration_responses,
        total=len(registration_responses)
    )


@router.post("/{registration_id}/regenerate-qr", response_model=RegistrationResponse)
async def regenerate_qr(
    registration_id: str,
    current_user: Member = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Regenerate the QR code image for a registration. Use when the image is missing or fails to load (e.g. 403/404)."""
    registration = db.query(EventRegistration).filter(
        EventRegistration.id == registration_id,
        EventRegistration.member_id == current_user.id
    ).first()

    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found"
        )

    if not registration.qr_code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registration must be approved before regenerating QR"
        )

    member_role = registration.member_role or ""
    new_url = regenerate_qr_image_for_registration(
        registration_id=registration.id,
        event_id=registration.event_id,
        member_id=registration.member_id,
        member_role=member_role,
        qr_code=registration.qr_code,
    )
    registration.qr_code_image_url = new_url
    db.commit()
    db.refresh(registration)

    event = db.query(Event).filter(Event.id == registration.event_id).first()
    return RegistrationResponse(
        id=registration.id,
        event_id=registration.event_id,
        member_id=registration.member_id,
        qr_code=registration.qr_code,
        qr_code_image_url=registration.qr_code_image_url,
        registration_date=registration.registration_date,
        attendance_status=registration.attendance_status.value if hasattr(registration.attendance_status, "value") else str(registration.attendance_status),
        checked_in_at=registration.checked_in_at,
        member_role=registration.member_role,
        event_title=event.title if event else None,
        event_date=event.event_date if event else None,
    )


@router.get("/{registration_id}/qr")
async def download_qr_code(
    registration_id: str,
    current_user: Member = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Download QR code image for a registration."""
    registration = db.query(EventRegistration).filter(
        EventRegistration.id == registration_id,
        EventRegistration.member_id == current_user.id
    ).first()
    
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found"
        )
    
    if not registration.qr_code_image_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="QR code image not found"
        )
    
    # Handle S3 URLs or local file paths
    if registration.qr_code_image_url.startswith('http://') or registration.qr_code_image_url.startswith('https://'):
        # S3 URL - redirect to the URL
        from fastapi.responses import RedirectResponse
        return RedirectResponse(url=registration.qr_code_image_url)
    else:
        # Local file path
        qr_image_path = os.path.join(settings.UPLOAD_DIR, registration.qr_code_image_url.replace("/uploads/", ""))
        
        if not os.path.exists(qr_image_path):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="QR code image file not found"
            )
        
        return FileResponse(
            qr_image_path,
            media_type="image/png",
            filename=f"qr_code_{registration.qr_code}.png"
        )


@router.delete("/{registration_id}", status_code=status.HTTP_200_OK)
async def unregister_from_event(
    registration_id: str,
    current_user: Member = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel/unregister from an event. Requires authentication."""
    # Find the registration
    registration = db.query(EventRegistration).filter(
        EventRegistration.id == registration_id,
        EventRegistration.member_id == current_user.id
    ).first()
    
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found"
        )
    
    # Get the event to check if unregistering is allowed
    event = db.query(Event).filter(Event.id == registration.event_id).first()
    
    if not event:
        # Event doesn't exist, allow deletion anyway
        db.delete(registration)
        db.commit()
        return {"message": "Registration cancelled successfully"}
    
    # Check if event has already started or concluded
    from app.core.event_states import calculate_event_state
    event_state = calculate_event_state(event)
    
    # Don't allow unregistering if event is ongoing or concluded
    if event_state in ["ongoing", "concluded"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot unregister from an event that has already started or concluded"
        )
    
    # Delete the registration
    db.delete(registration)
    db.commit()
    
    return {"message": "Successfully unregistered from event"}

