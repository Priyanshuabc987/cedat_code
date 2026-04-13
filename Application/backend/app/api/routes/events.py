"""Event management routes."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Request
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import Optional, List
import uuid
from app.database import get_db
from app.models.event import Event, EventImage, EventStatus
from app.models.member import Member
from app.models.registration import EventRegistration
from app.schemas.event import EventCreate, EventUpdate, EventResponse, EventListResponse, EventImageResponse, EventImageUpdate
from app.schemas.registration import RegistrationResponse
from app.api.deps import get_current_user, get_current_admin, security
from app.core.upload import save_uploaded_image
from app.core.security import decode_access_token
from app.models.registration import EventRegistration, AttendanceStatus
from app.core.calendar import generate_ics_file
from app.core.event_states import calculate_event_state, can_register_for_event, should_auto_delete_event
from app.config import settings
from datetime import datetime, timezone

router = APIRouter()


def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[Member]:
    """Optional user dependency - returns None if not authenticated."""
    # security is HTTPBearer(auto_error=False), so credentials will be None if no auth provided
    if credentials is None:
        return None
    
    try:
        token = credentials.credentials
        payload = decode_access_token(token)
        if payload is None:
            return None
        user_id: str = payload.get("sub")
        if user_id is None:
            return None
        user = db.query(Member).filter(Member.id == user_id).first()
        return user
    except Exception:
        return None


def _get_optional_user_with_db(credentials: Optional[HTTPAuthorizationCredentials], db: Session) -> Optional[Member]:
    """Resolve optional user using existing db session (avoids double get_db)."""
    if credentials is None:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
        if payload is None:
            return None
        user_id: str = payload.get("sub")
        if user_id is None:
            return None
        return db.query(Member).filter(Member.id == user_id).first()
    except Exception:
        return None


def cleanup_concluded_events(db: Session, hours_after_conclusion: int = 24) -> int:
    """Auto-delete events that have concluded and passed the grace period.
    
    Args:
        db: Database session
        hours_after_conclusion: Hours to wait after event concludes before deleting (default: 24)
    
    Returns:
        Number of events deleted
    
    Note: FIC events are excluded from auto-deletion (they're managed separately).
    """
    try:
        # Get all published events, excluding FIC events
        events = db.query(Event).filter(
            Event.status.in_(["published", "PUBLISHED"]),
            or_(Event.category.is_(None), func.lower(Event.category) != "fic")
        ).all()
        
        deleted_count = 0
        for event in events:
            if should_auto_delete_event(event, hours_after_conclusion):
                # Delete associated registrations first
                db.query(EventRegistration).filter(EventRegistration.event_id == event.id).delete()
                # Delete associated images
                db.query(EventImage).filter(EventImage.event_id == event.id).delete()
                # Delete the event
                db.delete(event)
                deleted_count += 1
        
        if deleted_count > 0:
            db.commit()
            print(f"Auto-deleted {deleted_count} concluded event(s)")
        
        return deleted_count
    except Exception as e:
        print(f"Error during event cleanup: {e}")
        db.rollback()
        return 0


@router.get("", response_model=EventListResponse)
async def list_events(
    status_filter: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
):
    """List events. Only published events are visible to non-admins. FIC events are excluded (they have their own /fic page)."""
    # Auto-cleanup concluded events (24 hours after event ends)
    cleanup_concluded_events(db, hours_after_conclusion=24)
    
    current_user = _get_optional_user_with_db(credentials, db)
    query = db.query(Event)

    # Exclude FIC events from main events list (FIC has dedicated /fic page)
    query = query.filter(or_(Event.category.is_(None), func.lower(Event.category) != "fic"))

    # Non-admins can only see published events
    if not current_user or not current_user.is_admin:
        query = query.filter(Event.status.in_(["published", "PUBLISHED"]))
    elif status_filter:
        query = query.filter(Event.status.in_([status_filter.lower(), status_filter.upper()]))

    # Get total count
    total = query.count()
    
    # Pagination - load images separately to avoid relationship loading issues
    offset = (page - 1) * page_size
    events = query.order_by(Event.event_date.desc()).offset(offset).limit(page_size).all()
    
    # Load images for all events in one query to avoid N+1
    event_ids = [event.id for event in events]
    if event_ids:
        images_map = {}
        images = db.query(EventImage).filter(EventImage.event_id.in_(event_ids)).all()
        for img in images:
            if img.event_id not in images_map:
                images_map[img.event_id] = []
            images_map[img.event_id].append(img)
        # Attach images to events
        for event in events:
            event.images = images_map.get(event.id, [])
    
    # Build response with registration counts
    event_responses = []
    for event in events:
        try:
            registration_count = db.query(func.count(EventRegistration.id)).filter(
                EventRegistration.event_id == event.id
            ).scalar() or 0
            
            # Calculate lifecycle state
            calculated_state = calculate_event_state(event)
            
            # Safely get images and deduplicate by image_url
            event_images = []
            seen_urls = set()
            try:
                images_attr = getattr(event, 'images', None)
                if images_attr:
                    # Sort and deduplicate images by image_url
                    for img in sorted(list(images_attr), key=lambda x: getattr(x, 'display_order', 0)):
                        img_url = getattr(img, 'image_url', None)
                        if img_url and img_url not in seen_urls:
                            seen_urls.add(img_url)
                            event_images.append(img)
            except Exception as e:
                print(f"Warning: Error loading images for event {event.id}: {e}")
                import traceback
                traceback.print_exc()
                event_images = []
            
            event_data = EventResponse(
                id=event.id,
                title=event.title,
                description=event.description,
                event_date=event.event_date,
                location=event.location,
                featured_image_url=event.featured_image_url,
                is_featured=getattr(event, 'is_featured', False),
                category=getattr(event, 'category', None),
                theme=getattr(event, 'theme', None),
                status=event.status,
                calculated_state=calculated_state,
                created_by=event.created_by,
                created_at=event.created_at,
                updated_at=event.updated_at,
                images=[EventImageResponse(
                    id=img.id,
                    image_url=img.image_url,
                    caption=img.caption,
                    display_order=getattr(img, 'display_order', 0)
                ) for img in event_images],
                registration_count=registration_count,
                external_registration_url=getattr(event, 'external_registration_url', None)
            )
            event_responses.append(event_data)
        except Exception as e:
            print(f"Error processing event {event.id}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    return EventListResponse(
        items=event_responses,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/fic-event", response_model=EventResponse)
async def get_fic_event(
    current_user: Optional[Member] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):
    """
    Get the single FIC event.

    Admins can see any FIC event; public users only see published ones.
    If multiple FIC events exist, the most recent by event_date is returned.
    """
    query = db.query(Event).filter(func.lower(Event.category) == "fic")

    # Non-admins should only see published FIC events
    if not current_user or not current_user.is_admin:
        query = query.filter(Event.status.in_(["published", "PUBLISHED"]))

    event = query.order_by(Event.event_date.desc()).first()

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FIC event not found"
        )

    # Load images for this event
    event.images = db.query(EventImage).filter(EventImage.event_id == event.id).all()

    registration_count = db.query(func.count(EventRegistration.id)).filter(
        EventRegistration.event_id == event.id
    ).scalar() or 0

    calculated_state = calculate_event_state(event)

    # Safely get images and deduplicate by image_url
    event_images: list = []
    seen_urls = set()
    try:
        images_attr = getattr(event, "images", None)
        if images_attr:
            for img in sorted(list(images_attr), key=lambda x: getattr(x, "display_order", 0)):
                img_url = getattr(img, "image_url", None)
                if img_url and img_url not in seen_urls:
                    seen_urls.add(img_url)
                    event_images.append(img)
    except Exception as e:
        print(f"Warning: Error loading images for FIC event {event.id}: {e}")
        import traceback
        traceback.print_exc()
        event_images = []

    return EventResponse(
        id=event.id,
        title=event.title,
        description=event.description,
        event_date=event.event_date,
        location=event.location,
        featured_image_url=event.featured_image_url,
        is_featured=getattr(event, "is_featured", False),
        category=getattr(event, "category", None),
        theme=getattr(event, "theme", None),
        status=event.status,
        calculated_state=calculated_state,
        created_by=event.created_by,
        created_at=event.created_at,
        updated_at=event.updated_at,
        images=[
            EventImageResponse(
                id=img.id,
                image_url=img.image_url,
                caption=img.caption,
                display_order=getattr(img, "display_order", 0),
            )
            for img in event_images
        ],
        registration_count=registration_count,
        external_registration_url=getattr(event, "external_registration_url", None),
    )


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: str,
    current_user: Optional[Member] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):
    """Get event details by ID."""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    # Load images separately
    if event:
        event.images = db.query(EventImage).filter(EventImage.event_id == event.id).all()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    # Non-admins can only see published events
    if (not current_user or not current_user.is_admin) and event.status not in ["published", "PUBLISHED"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    registration_count = db.query(func.count(EventRegistration.id)).filter(
        EventRegistration.event_id == event.id
    ).scalar() or 0
    
    # Calculate lifecycle state
    calculated_state = calculate_event_state(event)
    
    # Safely get images and deduplicate by image_url
    event_images = []
    seen_urls = set()
    try:
        images_attr = getattr(event, 'images', None)
        if images_attr:
            # Sort and deduplicate images by image_url
            for img in sorted(list(images_attr), key=lambda x: getattr(x, 'display_order', 0)):
                img_url = getattr(img, 'image_url', None)
                if img_url and img_url not in seen_urls:
                    seen_urls.add(img_url)
                    event_images.append(img)
    except Exception as e:
        print(f"Warning: Error loading images for event {event.id}: {e}")
        import traceback
        traceback.print_exc()
        event_images = []
    
    return EventResponse(
        id=event.id,
        title=event.title,
        description=event.description,
        event_date=event.event_date,
        location=event.location,
        featured_image_url=event.featured_image_url,
        is_featured=getattr(event, 'is_featured', False),
        category=getattr(event, 'category', None),
        theme=getattr(event, 'theme', None),
        status=event.status,
        calculated_state=calculated_state,
        created_by=event.created_by,
        created_at=event.created_at,
        updated_at=event.updated_at,
        images=[EventImageResponse(
            id=img.id,
            image_url=img.image_url,
            caption=img.caption,
            display_order=getattr(img, 'display_order', 0)
        ) for img in event_images],
        registration_count=registration_count,
        external_registration_url=getattr(event, 'external_registration_url', None)
    )


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(
    event_data: EventCreate,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create a new event (admin only)."""
    # Validate status
    status_val = (event_data.status or "draft").lower()
    if status_val not in ["draft", "published", "cancelled"]:
        status_val = "draft"
    
    event = Event(
        id=str(uuid.uuid4()),
        title=event_data.title,
        description=event_data.description,
        event_date=event_data.event_date,
        location=event_data.location,
        featured_image_url=event_data.featured_image_url,
        is_featured=getattr(event_data, 'is_featured', False),
        category=event_data.category,
        theme=event_data.theme,
        status=status_val,
        external_registration_url=getattr(event_data, 'external_registration_url', None),
        created_by=current_user.id
    )
    
    db.add(event)
    db.commit()
    db.refresh(event)
    
    # Calculate lifecycle state
    calculated_state = calculate_event_state(event)
    
    return EventResponse(
        id=event.id,
        title=event.title,
        description=event.description,
        event_date=event.event_date,
        location=event.location,
        featured_image_url=event.featured_image_url,
        is_featured=getattr(event, 'is_featured', False),
        category=getattr(event, 'category', None),
        theme=getattr(event, 'theme', None),
        status=event.status,
        calculated_state=calculated_state,
        created_by=event.created_by,
        created_at=event.created_at,
        updated_at=event.updated_at,
        images=[],
        registration_count=0,
        external_registration_url=getattr(event, 'external_registration_url', None)
    )


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: str,
    event_data: EventUpdate,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update an event (admin only)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    # Update fields
    update_dict = event_data.model_dump(exclude_unset=True)
    
    if "status" in update_dict:
        status_val = str(update_dict["status"]).lower()
        if status_val not in ["draft", "published", "cancelled"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid status"
            )
        update_dict["status"] = status_val
    
    for field, value in update_dict.items():
        setattr(event, field, value)
    
    db.commit()
    db.refresh(event)
    
    registration_count = db.query(func.count(EventRegistration.id)).filter(
        EventRegistration.event_id == event.id
    ).scalar()
    
    # Calculate lifecycle state
    calculated_state = calculate_event_state(event)
    
    return EventResponse(
        id=event.id,
        title=event.title,
        description=event.description,
        event_date=event.event_date,
        location=event.location,
        featured_image_url=event.featured_image_url,
        is_featured=getattr(event, 'is_featured', False),
        category=getattr(event, 'category', None),
        theme=getattr(event, 'theme', None),
        status=event.status,
        calculated_state=calculated_state,
        created_by=event.created_by,
        created_at=event.created_at,
        updated_at=event.updated_at,
        images=[EventImageResponse(
            id=img.id,
            image_url=img.image_url,
            caption=img.caption,
            display_order=getattr(img, 'display_order', 0)
        ) for img in sorted(getattr(event, 'images', []) or [], key=lambda x: getattr(x, 'display_order', 0))],
        registration_count=registration_count,
        external_registration_url=getattr(event, 'external_registration_url', None)
    )


@router.get("/{event_id}/calendar")
async def get_event_calendar(
    event_id: str,
    db: Session = Depends(get_db)
):
    """Get .ics calendar file for an event (public endpoint)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    # Generate .ics content
    try:
        ics_content = generate_ics_file(
            event_title=event.title,
            event_description=event.description or "",
            event_date=event.event_date,
            location=event.location,
            organizer_name="CEDAT",
            organizer_email="noreply@cedat.org"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate calendar file: {str(e)}"
        )
    
    # Return as .ics file
    from fastapi.responses import Response
    return Response(
        content=ics_content,
        media_type="text/calendar",
        headers={
            "Content-Disposition": f'attachment; filename="cedat-event-{event_id}.ics"'
        }
    )


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: str,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete an event (admin only)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    db.delete(event)
    db.commit()
    
    return None


@router.post("/{event_id}/images", response_model=EventImageResponse, status_code=status.HTTP_201_CREATED)
async def upload_event_image(
    event_id: str,
    file: UploadFile = File(...),
    caption: Optional[str] = None,
    display_order: int = 0,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Upload an image for an event gallery (admin only)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    # Save uploaded image
    image_url = await save_uploaded_image(file, "events")
    
    # Create event image record
    event_image = EventImage(
        id=str(uuid.uuid4()),
        event_id=event_id,
        image_url=image_url,
        caption=caption,
        display_order=display_order
    )
    
    db.add(event_image)
    db.commit()
    db.refresh(event_image)
    
    return EventImageResponse(
        id=event_image.id,
        image_url=event_image.image_url,
        caption=event_image.caption,
        display_order=event_image.display_order
    )


@router.patch("/{event_id}/images/{image_id}", response_model=EventImageResponse)
async def update_event_image(
    event_id: str,
    image_id: str,
    body: EventImageUpdate,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update an event image caption or display_order (admin only)."""
    event_image = db.query(EventImage).filter(
        EventImage.event_id == event_id,
        EventImage.id == image_id
    ).first()
    if not event_image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event image not found"
        )
    update_dict = body.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(event_image, field, value)
    db.commit()
    db.refresh(event_image)
    return EventImageResponse(
        id=event_image.id,
        image_url=event_image.image_url,
        caption=event_image.caption,
        display_order=event_image.display_order
    )


@router.delete("/{event_id}/images/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event_image(
    event_id: str,
    image_id: str,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete an event image (admin only)."""
    event_image = db.query(EventImage).filter(
        EventImage.event_id == event_id,
        EventImage.id == image_id
    ).first()
    if not event_image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event image not found"
        )
    db.delete(event_image)
    db.commit()
    return None


@router.post("/{event_id}/register", response_model=RegistrationResponse, status_code=status.HTTP_201_CREATED)
async def register_for_event(
    event_id: str,
    extra_metadata: dict | None = None,
    current_user: Member = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Register for an event. Requires authentication."""
    # Check if event exists
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    # Check if registration is allowed based on calculated state
    can_register, reason = can_register_for_event(event)
    if not can_register:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=reason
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
    import uuid as uuid_module
    registration_id = str(uuid_module.uuid4())
    
    # Get member role for storage (QR generated only after admin approval)
    if isinstance(current_user.community_role, str):
        member_role = current_user.community_role
    elif hasattr(current_user.community_role, 'value'):
        member_role = current_user.community_role.value
    else:
        member_role = str(current_user.community_role)
    
    # Build registration metadata based on role
    metadata: dict = {}
    if member_role == "Student":
        metadata["is_student_track"] = True
    elif member_role == "Investor":
        metadata["is_vip"] = True
        metadata["needs_vip_seating"] = True
    elif member_role in ["Institution", "Government"]:
        metadata["is_organizer_visible"] = True

    # Merge any extra metadata from callers (e.g. FIC-specific questions)
    if isinstance(extra_metadata, dict):
        metadata.update(extra_metadata)
    
    try:
        registration = EventRegistration(
            id=registration_id,
            event_id=event_id,
            member_id=current_user.id,
            qr_code=None,
            qr_code_image_url=None,
            attendance_status=AttendanceStatus.PENDING_APPROVAL,
            member_role=member_role,
            registration_metadata=metadata if metadata else None
        )
        
        db.add(registration)
        db.commit()
        db.refresh(registration)
    except Exception as e:
        db.rollback()
        print(f"Error creating registration: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create registration: {str(e)}"
        )
    
    # No QR or confirmation email until admin approves
    
    # Handle attendance_status enum
    if isinstance(registration.attendance_status, str):
        attendance_status_value = registration.attendance_status
    elif hasattr(registration.attendance_status, 'value'):
        attendance_status_value = registration.attendance_status.value
    else:
        attendance_status_value = str(registration.attendance_status)
    
    return RegistrationResponse(
        id=registration.id,
        event_id=registration.event_id,
        member_id=registration.member_id,
        qr_code=registration.qr_code,
        qr_code_image_url=registration.qr_code_image_url,
        registration_date=registration.registration_date,
        attendance_status=attendance_status_value,
        checked_in_at=registration.checked_in_at,
        event_title=event.title,
        event_date=event.event_date
    )

