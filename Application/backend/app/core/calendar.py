"""Calendar integration - .ics file generation for events."""
from datetime import datetime
from typing import Optional


def generate_ics_file(
    event_title: str,
    event_description: str,
    event_date: datetime,
    location: Optional[str] = None,
    organizer_name: str = "CEDAT",
    organizer_email: str = "noreply@cedat.org"
) -> str:
    """Generate .ics (iCalendar) file content for an event.
    
    Args:
        event_title: Event title
        event_description: Event description
        event_date: Event date and time
        location: Event location (optional)
        organizer_name: Organizer name
        organizer_email: Organizer email
    
    Returns:
        .ics file content as string
    """
    # Format dates for iCalendar (RFC 5545)
    dtstart = event_date.strftime("%Y%m%dT%H%M%S")
    dtstamp = datetime.now().strftime("%Y%m%dT%H%M%S")
    
    # End time (assume 2 hours duration if not specified)
    from datetime import timedelta
    end_date = event_date + timedelta(hours=2)
    dtend = end_date.strftime("%Y%m%dT%H%M%S")
    
    # Generate unique ID
    import uuid
    uid = f"{uuid.uuid4()}@cedat.org"
    
    # Escape special characters in description
    description = event_description.replace("\n", "\\n").replace(",", "\\,")
    location_str = location.replace(",", "\\,") if location else "TBD"
    
    # Build .ics content
    ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//CEDAT//Event Calendar//EN
CALSCALE:GREGORIAN
METHOD:PUBLISH
BEGIN:VEVENT
UID:{uid}
DTSTAMP:{dtstamp}
DTSTART:{dtstart}
DTEND:{dtend}
SUMMARY:{event_title}
DESCRIPTION:{description}
LOCATION:{location_str}
ORGANIZER;CN={organizer_name}:MAILTO:{organizer_email}
STATUS:CONFIRMED
SEQUENCE:0
END:VEVENT
END:VCALENDAR
"""
    
    return ics_content

