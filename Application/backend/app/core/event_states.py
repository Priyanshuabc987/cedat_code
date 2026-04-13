"""Event state calculation logic."""
from datetime import datetime, timezone, timedelta
from app.models.event import Event, EventStatus


# India Standard Time offset (UTC+5:30)
IST_OFFSET = timedelta(hours=5, minutes=30)
IST = timezone(IST_OFFSET)


class EventLifecycleState(str):
    """Event lifecycle states (calculated, not stored)."""
    REGISTRATION_OPEN = "registration_open"
    REGISTRATION_CLOSED = "registration_closed"
    ONGOING = "ongoing"
    CONCLUDED = "concluded"
    DRAFT = "draft"
    CANCELLED = "cancelled"


def calculate_event_state(event: Event, event_duration_hours: int = 4) -> str:
    """Calculate the current lifecycle state of an event.
    
    Args:
        event: Event model instance
        event_duration_hours: Assumed duration of event in hours (default: 4)
    
    Returns:
        Current lifecycle state string
    
    State logic:
        - REGISTRATION_OPEN: Event hasn't started yet (event_date is in the future)
        - ONGOING: Event has started but not yet concluded (within event_duration_hours after start)
        - CONCLUDED: Event has ended (more than event_duration_hours after start)
    """
    # Get current time in IST (since events are in India)
    now = datetime.now(IST)
    
    # CANCELLED takes precedence
    if event.status == EventStatus.CANCELLED:
        return EventLifecycleState.CANCELLED
    
    # DRAFT is manual admin control
    if event.status == EventStatus.DRAFT:
        return EventLifecycleState.DRAFT
    
    # For PUBLISHED events, calculate based on event_date
    if event.status == EventStatus.PUBLISHED:
        event_date = getattr(event, "event_date", None)
        if event_date is None:
            return EventLifecycleState.REGISTRATION_OPEN
        
        # Ensure event_date is timezone-aware (assume IST if naive)
        if event_date.tzinfo is None:
            # Event times are entered in IST, so assume IST for naive datetimes
            event_date = event_date.replace(tzinfo=IST)
        else:
            # If timezone-aware, convert to IST for comparison
            event_date = event_date.astimezone(IST)
        
        # Calculate time difference (positive = future, negative = past)
        time_diff = (event_date - now).total_seconds()
        
        # Event hasn't started yet - registration is open
        if time_diff > 0:
            return EventLifecycleState.REGISTRATION_OPEN
        
        # Event has started (time_diff <= 0)
        # Check if it's still ongoing (within event_duration_hours after start)
        event_duration_seconds = event_duration_hours * 3600
        
        if time_diff <= 0 and abs(time_diff) <= event_duration_seconds:
            # Event started but within duration - ongoing
            return EventLifecycleState.ONGOING
        
        # Event has concluded (more than event_duration_hours after start)
        if abs(time_diff) > event_duration_seconds:
            return EventLifecycleState.CONCLUDED
    
    # Default fallback
    return EventLifecycleState.REGISTRATION_OPEN


def can_register_for_event(event: Event) -> tuple[bool, str]:
    """Check if registration is allowed for an event.
    
    Args:
        event: Event model instance
    
    Returns:
        Tuple of (can_register: bool, reason: str)
    """
    state = calculate_event_state(event)
    
    if state == EventLifecycleState.CANCELLED:
        return False, "This event has been cancelled"
    
    if state == EventLifecycleState.DRAFT:
        return False, "This event is not yet published"
    
    if state == EventLifecycleState.REGISTRATION_CLOSED:
        return False, "Registration for this event has closed"
    
    if state == EventLifecycleState.ONGOING:
        return False, "This event is currently ongoing"
    
    if state == EventLifecycleState.CONCLUDED:
        return False, "This event has concluded"
    
    if state == EventLifecycleState.REGISTRATION_OPEN:
        return True, "Registration is open"
    
    return False, "Registration is not available"


def should_auto_delete_event(event: Event, hours_after_conclusion: int = 24) -> bool:
    """Check if an event should be auto-deleted.
    
    Events are eligible for auto-deletion when:
    - Event has concluded (ended)
    - AND more than hours_after_conclusion hours have passed since event ended
    
    Args:
        event: Event model instance
        hours_after_conclusion: Hours to wait after event concludes before deleting (default: 24)
    
    Returns:
        True if event should be deleted, False otherwise
    """
    # Don't delete draft events (admin may still be working on them)
    if event.status == EventStatus.DRAFT:
        return False
    
    # Get current time in IST
    now = datetime.now(IST)
    
    event_date = getattr(event, "event_date", None)
    if event_date is None:
        return False
    
    # Ensure event_date is timezone-aware (assume IST if naive)
    if event_date.tzinfo is None:
        event_date = event_date.replace(tzinfo=IST)
    else:
        event_date = event_date.astimezone(IST)
    
    # Calculate when the event ended (event_date + 4 hours default duration)
    event_end_time = event_date + timedelta(hours=4)
    
    # Calculate deletion threshold (event end + grace period)
    deletion_threshold = event_end_time + timedelta(hours=hours_after_conclusion)
    
    # Event should be deleted if current time is past the deletion threshold
    return now > deletion_threshold

