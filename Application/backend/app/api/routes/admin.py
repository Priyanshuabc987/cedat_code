"""Admin dashboard routes."""
import json
from fastapi import APIRouter, Depends, HTTPException, status, Response, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import Optional, List
import csv
import io
import uuid
from app.database import get_db
from app.models.member import Member
from app.models.event import Event
from app.models.registration import EventRegistration, AttendanceStatus
from app.schemas.member import MemberResponse
from app.schemas.event import EventResponse, EventListResponse
from app.schemas.registration import RegistrationResponse, CheckInRequest
from app.api.deps import get_current_admin
from app.core.event_states import calculate_event_state, should_auto_delete_event
from app.core.qr_code import generate_qr_code
from app.core.email import send_registration_email
from app.models.event import EventStatus
from datetime import datetime, timezone
from app.core.upload import save_uploaded_image, delete_uploaded_file
from app.models.hero import HeroImage
from app.schemas.hero import HeroImageResponse
from app.models.gallery import GalleryImage
from app.schemas.gallery import GalleryImageResponse
from app.models.content_setting import ContentSetting
from app.schemas.content_setting import (
    EventsSubheadingResponse,
    EventsSubheadingUpdateRequest,
    EventsHeadingResponse,
    EventsHeadingUpdateRequest,
)

router = APIRouter()
EVENTS_SUBHEADING_KEY = "events_page_subheading"
EVENTS_SUBHEADING_DEFAULT = "Dynamic Ecosystem of Nexus Communities"
EVENTS_HEADING_KEY = "events_page_heading"
EVENTS_HEADING_DEFAULT = "Startup Ecosystem Meetups & Events"


def _member_to_response(m: Member) -> dict:
    """Build MemberResponse-like dict from Member."""
    return {
        "id": m.id,
        "email": m.email,
        "full_name": m.full_name,
        "linkedin_url": m.linkedin_url or "",
        "community_role": m.community_role.value if hasattr(m.community_role, "value") else str(m.community_role),
        "functional_role": m.functional_role.value if hasattr(m.functional_role, "value") else str(m.functional_role),
        "company_name": m.company_name or "",
        "designation": m.designation or "",
        "phone": m.phone,
        "about_company": m.about_company,
        "building_description": m.building_description,
        "experiences_interests_skills": m.experiences_interests_skills,
        "startup_support_needs": m.startup_support_needs,
        "is_admin": m.is_admin,
        "profile_slug": m.profile_slug or "",
        "profile_photo_url": m.profile_photo_url,
        "created_at": m.created_at.isoformat() if m.created_at else "",
    }


@router.get("/members/{member_id}")
async def get_member(
    member_id: str,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get a member by ID (admin only)."""
    member = db.query(Member).filter(Member.id == member_id).first()
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )
    return MemberResponse(**_member_to_response(member))


@router.get("/members")
async def list_members(
    community_role: Optional[str] = None,
    functional_role: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: Optional[str] = "created_at",
    order: Optional[str] = "desc",
    page: int = 1,
    page_size: int = 50,
    export_csv: bool = False,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """List all members with optional filters (admin only)."""
    query = db.query(Member)
    
    if community_role:
        query = query.filter(Member.community_role == community_role)
    if functional_role:
        query = query.filter(Member.functional_role == functional_role)
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Member.full_name.ilike(pattern),
                Member.email.ilike(pattern),
                Member.company_name.ilike(pattern),
            )
        )
    
    # Validate sort_by; default to created_at if invalid
    allowed_sort = {"created_at", "full_name", "email", "company_name"}
    sort_col = sort_by if sort_by in allowed_sort else "created_at"
    order_col = getattr(Member, sort_col, Member.created_at)
    if order and order.lower() == "asc":
        query = query.order_by(order_col.asc())
    else:
        query = query.order_by(order_col.desc())
    
    total = query.count()
    
    if export_csv:
        # Export all matching members to CSV (same filters and sort)
        members = query.all()
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            "ID", "Email", "Full Name", "LinkedIn URL", "Community Role",
            "Functional Role", "Company Name", "Designation", "Phone",
            "About Company", "Building Description", "Is Admin", "Profile Slug",
            "Created At"
        ])
        
        # Write data
        for member in members:
            writer.writerow([
                member.id, member.email, member.full_name, member.linkedin_url,
                member.community_role.value, member.functional_role.value,
                member.company_name, member.designation, member.phone or "",
                member.about_company or "", member.building_description or "",
                member.is_admin, member.profile_slug, member.created_at.isoformat()
            ])
        
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=members.csv"}
        )
    
    # Pagination
    offset = (page - 1) * page_size
    members = query.offset(offset).limit(page_size).all()
    
    return {
        "items": [MemberResponse(
            id=m.id,
            email=m.email,
            full_name=m.full_name,
            linkedin_url=m.linkedin_url,
            community_role=m.community_role.value,
            functional_role=m.functional_role.value,
            company_name=m.company_name,
            designation=m.designation,
            phone=m.phone,
            about_company=m.about_company,
            building_description=m.building_description,
            is_admin=m.is_admin,
            profile_slug=m.profile_slug,
            created_at=m.created_at.isoformat()
        ) for m in members],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/events")
async def list_admin_events(
    status_filter: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """List all events for admin (including drafts and unpublished)."""
    from app.models.event import EventStatus
    from app.schemas.event import EventResponse, EventListResponse
    from app.core.event_states import calculate_event_state
    
    query = db.query(Event)
    
    # Admin can filter by status
    if status_filter:
        try:
            query = query.filter(Event.status == EventStatus(status_filter))
        except ValueError:
            pass
    
    # Get total count
    total = query.count()
    
    # Pagination
    offset = (page - 1) * page_size
    events = query.order_by(Event.event_date.desc()).offset(offset).limit(page_size).all()
    
    # Build response
    event_responses = []
    for event in events:
        registration_count = db.query(func.count(EventRegistration.id)).filter(
            EventRegistration.event_id == event.id
        ).scalar()
        
        calculated_state = calculate_event_state(event)
        
        event_responses.append(EventResponse(
            id=event.id,
            title=event.title,
            description=event.description,
            event_date=event.event_date,
            location=event.location,
            featured_image_url=event.featured_image_url,
            is_featured=getattr(event, 'is_featured', False),
            category=getattr(event, 'category', None),
            theme=getattr(event, 'theme', None),
            status=event.status.value,
            calculated_state=calculated_state,
            created_by=event.created_by,
            created_at=event.created_at,
            updated_at=event.updated_at,
            images=[],
            registration_count=registration_count
        ))
    
    return EventListResponse(
        items=event_responses,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/events/{event_id}/registrations")
async def get_event_registrations(
    event_id: str,
    export_csv: bool = False,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all registrations for an event (admin only)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    registrations = db.query(EventRegistration).filter(
        EventRegistration.event_id == event_id
    ).order_by(EventRegistration.registration_date.desc()).all()
    
    if export_csv:
        # Export to CSV
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            "Registration ID", "Member Name", "Member Email", "Company Name",
            "QR Code", "Registration Date", "Attendance Status", "Checked In At"
        ])
        
        # Write data
        for reg in registrations:
            member = db.query(Member).filter(Member.id == reg.member_id).first()
            writer.writerow([
                reg.id, member.full_name if member else "", member.email if member else "",
                member.company_name if member else "", reg.qr_code or "",
                reg.registration_date.isoformat(),
                reg.attendance_status.value if hasattr(reg.attendance_status, "value") else str(reg.attendance_status),
                reg.checked_in_at.isoformat() if reg.checked_in_at else ""
            ])
        
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=event_{event_id}_registrations.csv"}
        )
    
    # Calculate statistics
    total_registered = len(registrations)
    total_attended = len([r for r in registrations if r.attendance_status == AttendanceStatus.ATTENDED])
    total_cancelled = len([r for r in registrations if r.attendance_status == AttendanceStatus.CANCELLED])
    total_pending = len([r for r in registrations if r.attendance_status == AttendanceStatus.PENDING_APPROVAL])
    
    registration_responses = []
    for reg in registrations:
        member = db.query(Member).filter(Member.id == reg.member_id).first()
        
        # Normalize registration metadata (can be stored as JSON or text)
        if reg.registration_metadata:
            if isinstance(reg.registration_metadata, dict):
                metadata = reg.registration_metadata
            elif isinstance(reg.registration_metadata, str):
                try:
                    metadata = json.loads(reg.registration_metadata)
                except json.JSONDecodeError:
                    metadata = {}
            else:
                metadata = {}
        else:
            metadata = {}

        member_payload = None
        if member:
            member_payload = {
                "full_name": member.full_name,
                "email": member.email,
                "company_name": member.company_name,
                "linkedin_url": member.linkedin_url,
                "phone": member.phone,
                "about_yourself": member.about_yourself,
                "building_description": member.building_description,
                "startup_support_needs": member.startup_support_needs,
                "experiences_interests_skills": member.experiences_interests_skills,
            }

        registration_responses.append({
            "id": reg.id,
            "event_id": reg.event_id,
            "member_id": reg.member_id,
            "qr_code": reg.qr_code,
            "qr_code_image_url": reg.qr_code_image_url,
            "registration_date": reg.registration_date.isoformat() if reg.registration_date else None,
            "attendance_status": reg.attendance_status.value,
            "checked_in_at": reg.checked_in_at.isoformat() if reg.checked_in_at else None,
            "event_title": event.title,
            "event_date": event.event_date.isoformat() if event.event_date else None,
            "member": member_payload,
            "registration_metadata": metadata,
        })
    
    return {
        "items": registration_responses,
        "total": total_registered,
        "statistics": {
            "total_registered": total_registered,
            "total_attended": total_attended,
            "total_cancelled": total_cancelled,
            "total_pending": total_pending,
            "attendance_rate": (total_attended / total_registered * 100) if total_registered > 0 else 0
        }
    }


@router.get("/registrations")
async def list_all_registrations(
    event_id: Optional[str] = None,
    member_id: Optional[str] = None,
    attendance_status: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: Optional[str] = "registration_date",
    order: Optional[str] = "desc",
    page: int = 1,
    page_size: int = 50,
    export_csv: bool = False,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """List all registrations across events (admin only)."""
    query = (
        db.query(EventRegistration)
        .join(Event, EventRegistration.event_id == Event.id)
        .join(Member, EventRegistration.member_id == Member.id)
    )

    if event_id:
        query = query.filter(EventRegistration.event_id == event_id)
    if member_id:
        query = query.filter(EventRegistration.member_id == member_id)
    if attendance_status and attendance_status in ("registered", "attended", "cancelled", "pending_approval"):
        query = query.filter(
            EventRegistration.attendance_status == AttendanceStatus(attendance_status)
        )
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Member.full_name.ilike(pattern),
                Member.email.ilike(pattern),
                Member.company_name.ilike(pattern),
            )
        )

    # Sort
    sort_map = {
        "registration_date": EventRegistration.registration_date,
        "event_title": Event.title,
        "attendance_status": EventRegistration.attendance_status,
        "member_name": Member.full_name,
    }
    order_col = sort_map.get(sort_by, EventRegistration.registration_date)
    if order and order.lower() == "asc":
        query = query.order_by(order_col.asc())
    else:
        query = query.order_by(order_col.desc())

    total = query.count()

    def _reg_to_csv_row(reg, event, member):
        return [
            reg.id,
            event.title if event else "",
            event.event_date.isoformat() if event and event.event_date else "",
            member.full_name if member else "",
            member.email if member else "",
            member.company_name if member else "",
            reg.qr_code or "",
            reg.registration_date.isoformat() if reg.registration_date else "",
            reg.attendance_status.value if hasattr(reg.attendance_status, "value") else str(reg.attendance_status),
            reg.checked_in_at.isoformat() if reg.checked_in_at else "",
        ]

    def _reg_to_item(reg, event, member):
        return {
            "id": reg.id,
            "event_id": reg.event_id,
            "event_title": event.title if event else None,
            "event_date": event.event_date.isoformat() if event and event.event_date else None,
            "member_id": reg.member_id,
            "member_name": member.full_name if member else None,
            "member_email": member.email if member else None,
            "member_company": member.company_name if member else None,
            "qr_code": reg.qr_code,
            "registration_date": reg.registration_date.isoformat() if reg.registration_date else None,
            "attendance_status": reg.attendance_status.value if hasattr(reg.attendance_status, "value") else str(reg.attendance_status),
            "checked_in_at": reg.checked_in_at.isoformat() if reg.checked_in_at else None,
        }

    if export_csv:
        rows = query.all()
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "Registration ID", "Event Title", "Event Date", "Member Name", "Member Email",
            "Company", "QR Code", "Registration Date", "Attendance Status", "Checked-in At",
        ])
        for reg in rows:
            event = db.query(Event).filter(Event.id == reg.event_id).first()
            member = db.query(Member).filter(Member.id == reg.member_id).first()
            writer.writerow(_reg_to_csv_row(reg, event, member))
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=cedat_registrations.csv"},
        )

    offset = (page - 1) * page_size
    rows = query.offset(offset).limit(page_size).all()
    items = []
    for reg in rows:
        event = db.query(Event).filter(Event.id == reg.event_id).first()
        member = db.query(Member).filter(Member.id == reg.member_id).first()
        items.append(_reg_to_item(reg, event, member))

    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/registrations/{registration_id}")
async def get_registration_details(
    registration_id: str,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get registration details by ID with full member profile (admin only)."""
    registration = db.query(EventRegistration).filter(
        EventRegistration.id == registration_id
    ).first()
    
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found"
        )
    
    event = db.query(Event).filter(Event.id == registration.event_id).first()
    member = db.query(Member).filter(Member.id == registration.member_id).first()
    
    ast = registration.attendance_status
    ast_val = ast.value if hasattr(ast, "value") else str(ast)
    return {
        "id": registration.id,
        "event_id": registration.event_id,
        "member_id": registration.member_id,
        "qr_code": registration.qr_code,
        "qr_code_image_url": registration.qr_code_image_url,
        "registration_date": registration.registration_date,
        "attendance_status": ast_val,
        "checked_in_at": registration.checked_in_at,
        "member_role": registration.member_role,
        "event_title": event.title if event else None,
        "event_date": event.event_date if event else None,
        "member": _member_to_response(member) if member else None,
    }


@router.post("/registrations/{registration_id}/approve", response_model=RegistrationResponse)
async def approve_registration(
    registration_id: str,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Approve a pending registration: generate QR, set REGISTERED, send confirmation email (admin only)."""
    registration = db.query(EventRegistration).filter(
        EventRegistration.id == registration_id
    ).first()

    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found"
        )

    if registration.attendance_status != AttendanceStatus.PENDING_APPROVAL:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registration is not pending approval"
        )

    member_role = registration.member_role or ""
    qr_code, qr_code_image_url = generate_qr_code(
        registration.id,
        registration.event_id,
        registration.member_id,
        member_role
    )
    registration.qr_code = qr_code
    registration.qr_code_image_url = qr_code_image_url
    registration.attendance_status = AttendanceStatus.REGISTERED
    db.commit()
    db.refresh(registration)

    event = db.query(Event).filter(Event.id == registration.event_id).first()
    member = db.query(Member).filter(Member.id == registration.member_id).first()

    try:
        send_registration_email(
            to_email=member.email if member else "",
            member_name=member.full_name if member else "",
            event_title=event.title if event else "",
            event_date=event.event_date.strftime("%B %d, %Y at %I:%M %p") if event and event.event_date else "",
            qr_code_image_path=qr_code_image_url
        )
    except Exception as e:
        print(f"Warning: Failed to send approval email: {e}")

    ast = registration.attendance_status
    ast_val = ast.value if hasattr(ast, "value") else str(ast)
    return RegistrationResponse(
        id=registration.id,
        event_id=registration.event_id,
        member_id=registration.member_id,
        qr_code=registration.qr_code,
        qr_code_image_url=registration.qr_code_image_url,
        registration_date=registration.registration_date,
        attendance_status=ast_val,
        checked_in_at=registration.checked_in_at,
        member_role=registration.member_role,
        event_title=event.title if event else None,
        event_date=event.event_date if event else None
    )


@router.post("/registrations/{registration_id}/checkin")
async def check_in_registration(
    registration_id: str,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Mark a registration as attended (admin only)."""
    registration = db.query(EventRegistration).filter(
        EventRegistration.id == registration_id
    ).first()
    
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registration not found"
        )

    if registration.attendance_status == AttendanceStatus.PENDING_APPROVAL:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registration must be approved before check-in"
        )
    
    # Update attendance status and QR scan tracking
    registration.attendance_status = AttendanceStatus.ATTENDED
    now = datetime.now(timezone.utc)
    registration.checked_in_at = now
    
    # Track QR scan
    if not registration.qr_scanned_at:
        registration.qr_scanned_at = now
    registration.scan_count = (registration.scan_count or 0) + 1
    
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
        attendance_status=registration.attendance_status.value,
        checked_in_at=registration.checked_in_at,
        event_title=event.title if event else None,
        event_date=event.event_date if event else None
    )


@router.post("/registrations/verify-qr")
async def verify_qr_code(
    request: CheckInRequest,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Verify a QR code and return registration details (admin only)."""
    registration = db.query(EventRegistration).filter(
        EventRegistration.qr_code == request.qr_code
    ).first()
    
    if not registration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid QR code"
        )
    
    event = db.query(Event).filter(Event.id == registration.event_id).first()
    member = db.query(Member).filter(Member.id == registration.member_id).first()
    
    # Track QR scan (increment scan count, set first scan time)
    now = datetime.now(timezone.utc)
    if not registration.qr_scanned_at:
        registration.qr_scanned_at = now
    registration.scan_count = (registration.scan_count or 0) + 1
    db.commit()
    
    return {
        "valid": True,
        "registration": RegistrationResponse(
            id=registration.id,
            event_id=registration.event_id,
            member_id=registration.member_id,
            qr_code=registration.qr_code,
            qr_code_image_url=registration.qr_code_image_url,
            registration_date=registration.registration_date,
            attendance_status=registration.attendance_status.value,
            checked_in_at=registration.checked_in_at,
            event_title=event.title if event else None,
            event_date=event.event_date if event else None
        ),
        "member": {
            "name": member.full_name if member else None,
            "email": member.email if member else None,
            "company": member.company_name if member else None,
            "role": registration.member_role or (member.community_role.value if member and hasattr(member.community_role, 'value') else None)
        },
        "qr_scan_info": {
            "scanned_at": registration.qr_scanned_at.isoformat() if registration.qr_scanned_at else None,
            "scan_count": registration.scan_count or 0
        }
    }


@router.get("/events/{event_id}/analytics")
async def get_event_analytics(
    event_id: str,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get registration analytics for an event (admin only)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    registrations = db.query(EventRegistration).filter(
        EventRegistration.event_id == event_id
    ).all()
    
    # Role breakdown
    role_counts = {}
    student_count = 0
    investor_count = 0
    institution_count = 0
    
    for reg in registrations:
        role = reg.member_role
        if role:
            role_counts[role] = role_counts.get(role, 0) + 1
            if role == "Student":
                student_count += 1
            elif role == "Investor":
                investor_count += 1
            elif role in ["Institution", "Government"]:
                institution_count += 1
    
    # Metadata analysis
    student_track_count = 0
    vip_count = 0
    organizer_visible_count = 0
    
    for reg in registrations:
        if reg.registration_metadata:
            metadata = reg.registration_metadata if isinstance(reg.registration_metadata, dict) else json.loads(reg.registration_metadata) if isinstance(reg.registration_metadata, str) else {}
            if metadata.get("is_student_track"):
                student_track_count += 1
            if metadata.get("is_vip"):
                vip_count += 1
            if metadata.get("is_organizer_visible"):
                organizer_visible_count += 1
    
    return {
        "event_id": event_id,
        "event_title": event.title,
        "total_registered": len(registrations),
        "role_breakdown": role_counts,
        "student_count": student_count,
        "investor_count": investor_count,
        "institution_count": institution_count,
        "student_track_count": student_track_count,
        "vip_count": vip_count,
        "organizer_visible_count": organizer_visible_count,
        "attendance_stats": {
            "attended": len([r for r in registrations if r.attendance_status == AttendanceStatus.ATTENDED]),
            "registered": len([r for r in registrations if r.attendance_status == AttendanceStatus.REGISTERED]),
            "cancelled": len([r for r in registrations if r.attendance_status == AttendanceStatus.CANCELLED])
        }
    }


@router.get("/events/{event_id}/attendance-summary")
async def get_attendance_summary(
    event_id: str,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get QR attendance summary for an event (admin only)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    registrations = db.query(EventRegistration).filter(
        EventRegistration.event_id == event_id
    ).all()
    
    total_registered = len(registrations)
    checked_in = len([r for r in registrations if r.checked_in_at])
    no_shows = total_registered - checked_in
    
    # QR scan statistics
    scanned_count = len([r for r in registrations if r.qr_scanned_at])
    total_scans = sum([r.scan_count or 0 for r in registrations])
    
    # Role breakdown
    role_breakdown = {}
    for reg in registrations:
        role = reg.member_role or "Unknown"
        role_breakdown[role] = role_breakdown.get(role, 0) + 1
    
    return {
        "event_id": event_id,
        "event_title": event.title,
        "total_registered": total_registered,
        "checked_in_count": checked_in,
        "no_shows": no_shows,
        "qr_scanned_count": scanned_count,
        "total_qr_scans": total_scans,
        "role_breakdown": role_breakdown
    }


@router.get("/stats")
async def get_admin_stats(
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get platform statistics (admin only)."""
    total_members = db.query(func.count(Member.id)).scalar()
    total_events = db.query(func.count(Event.id)).scalar()
    total_registrations = db.query(func.count(EventRegistration.id)).scalar()
    
    # Published events
    published_events = db.query(func.count(Event.id)).filter(
        Event.status == "published"
    ).scalar()
    
    # Attended registrations
    attended_registrations = db.query(func.count(EventRegistration.id)).filter(
        EventRegistration.attendance_status == AttendanceStatus.ATTENDED
    ).scalar()
    
    return {
        "total_members": total_members,
        "total_events": total_events,
        "published_events": published_events,
        "total_registrations": total_registrations,
        "attended_registrations": attended_registrations,
        "attendance_rate": (attended_registrations / total_registrations * 100) if total_registrations > 0 else 0
    }


@router.post("/hero-images", response_model=List[HeroImageResponse], status_code=status.HTTP_201_CREATED)
async def upload_hero_images(
    files: List[UploadFile] = File(...),
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Upload hero images for the homepage hero carousel (admin only)."""
    if not files or len(files) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one image file must be provided",
        )

    max_order = db.query(func.max(HeroImage.display_order)).scalar()
    next_order = (max_order or 0) + 1

    created: List[HeroImageResponse] = []
    # Create DB records first; upload is handled inside save_uploaded_image
    for idx, file in enumerate(files):
        image_url = await save_uploaded_image(file, "hero")

        hero_image = HeroImage(
            id=str(uuid.uuid4()),
            image_url=image_url,
            display_order=next_order + idx,
        )
        db.add(hero_image)
        db.flush()  # Ensure PK is available for refresh

        created.append(
            HeroImageResponse(
                id=hero_image.id,
                image_url=hero_image.image_url,
                display_order=hero_image.display_order,
            )
        )

    db.commit()
    return created


@router.delete("/hero-images/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_hero_image(
    image_id: str,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Delete a hero image (admin only). Also deletes the object from S3 if applicable."""
    hero_image = db.query(HeroImage).filter(HeroImage.id == image_id).first()
    if not hero_image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hero image not found",
        )

    # Best-effort storage delete; even if it fails, we still delete the DB record.
    try:
        await delete_uploaded_file(hero_image.image_url)
    except Exception:
        pass

    db.delete(hero_image)
    db.commit()
    return None


@router.post("/gallery-images", response_model=List[GalleryImageResponse], status_code=status.HTTP_201_CREATED)
async def upload_gallery_images(
    files: List[UploadFile] = File(...),
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Upload public gallery images (admin only)."""
    if not files or len(files) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one image file must be provided",
        )

    max_order = db.query(func.max(GalleryImage.display_order)).scalar()
    next_order = (max_order or 0) + 1

    created: List[GalleryImageResponse] = []
    for idx, file in enumerate(files):
        image_url = await save_uploaded_image(file, "gallery")
        gallery_image = GalleryImage(
            id=str(uuid.uuid4()),
            image_url=image_url,
            display_order=next_order + idx,
        )
        db.add(gallery_image)
        db.flush()

        created.append(
            GalleryImageResponse(
                id=gallery_image.id,
                image_url=gallery_image.image_url,
                display_order=gallery_image.display_order,
            )
        )

    db.commit()
    return created


@router.delete("/gallery-images/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_gallery_image(
    image_id: str,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Delete a gallery image (admin only). Also removes object from storage if applicable."""
    gallery_image = db.query(GalleryImage).filter(GalleryImage.id == image_id).first()
    if not gallery_image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Gallery image not found",
        )

    try:
        await delete_uploaded_file(gallery_image.image_url)
    except Exception:
        pass

    db.delete(gallery_image)
    db.commit()
    return None


@router.post("/cleanup-events")
async def cleanup_concluded_events(
    hours_after: int = 24,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Manually trigger cleanup of concluded events (admin only).
    
    Args:
        hours_after: Hours after event conclusion to wait before deleting (default: 24)
    
    Returns:
        Number of events deleted
    """
    from app.models.event import EventImage
    
    # Get all published events, excluding FIC events
    events = db.query(Event).filter(
        Event.status.in_(["published", "PUBLISHED"]),
        or_(Event.category.is_(None), func.lower(Event.category) != "fic")
    ).all()
    
    deleted_events = []
    for event in events:
        if should_auto_delete_event(event, hours_after):
            # Store event info before deletion
            deleted_events.append({
                "id": str(event.id),
                "title": event.title,
                "event_date": str(event.event_date)
            })
            # Delete associated registrations first
            db.query(EventRegistration).filter(EventRegistration.event_id == event.id).delete()
            # Delete associated images
            db.query(EventImage).filter(EventImage.event_id == event.id).delete()
            # Delete the event
            db.delete(event)
    
    if deleted_events:
        db.commit()
    
    return {
        "deleted_count": len(deleted_events),
        "deleted_events": deleted_events,
        "message": f"Successfully deleted {len(deleted_events)} concluded event(s)"
    }


@router.get("/content/events-subheading", response_model=EventsSubheadingResponse)
async def get_events_subheading(
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Get Events page subheading (admin only)."""
    setting = db.query(ContentSetting).filter(ContentSetting.key == EVENTS_SUBHEADING_KEY).first()
    return EventsSubheadingResponse(value=setting.value if setting else EVENTS_SUBHEADING_DEFAULT)


@router.put("/content/events-subheading", response_model=EventsSubheadingResponse)
async def update_events_subheading(
    body: EventsSubheadingUpdateRequest,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Update Events page subheading (admin only)."""
    value = body.value.strip()
    if not value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subheading cannot be empty",
        )

    setting = db.query(ContentSetting).filter(ContentSetting.key == EVENTS_SUBHEADING_KEY).first()
    if setting:
        setting.value = value
    else:
        setting = ContentSetting(key=EVENTS_SUBHEADING_KEY, value=value)
        db.add(setting)

    db.commit()
    db.refresh(setting)
    return EventsSubheadingResponse(value=setting.value)


@router.get("/content/events-heading", response_model=EventsHeadingResponse)
async def get_events_heading(
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Get Events page heading (admin only)."""
    setting = db.query(ContentSetting).filter(ContentSetting.key == EVENTS_HEADING_KEY).first()
    return EventsHeadingResponse(value=setting.value if setting else EVENTS_HEADING_DEFAULT)


@router.put("/content/events-heading", response_model=EventsHeadingResponse)
async def update_events_heading(
    body: EventsHeadingUpdateRequest,
    current_user: Member = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Update Events page heading (admin only)."""
    value = body.value.strip()
    if not value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Heading cannot be empty",
        )

    setting = db.query(ContentSetting).filter(ContentSetting.key == EVENTS_HEADING_KEY).first()
    if setting:
        setting.value = value
    else:
        setting = ContentSetting(key=EVENTS_HEADING_KEY, value=value)
        db.add(setting)

    db.commit()
    db.refresh(setting)
    return EventsHeadingResponse(value=setting.value)

