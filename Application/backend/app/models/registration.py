"""Event registration database model."""
from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Enum as SQLEnum, JSON as SQLJSON, TypeDecorator
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class AttendanceStatus(str, enum.Enum):
    """Attendance status enum."""
    REGISTERED = "registered"
    ATTENDED = "attended"
    CANCELLED = "cancelled"
    PENDING_APPROVAL = "pending_approval"


def _attendance_result_processor(value):
    """Accept both enum value ('registered') and name ('REGISTERED') when loading from DB."""
    if value is None:
        return None
    s = value if isinstance(value, str) else str(value)
    try:
        return AttendanceStatus(s)
    except ValueError:
        try:
            return AttendanceStatus[s]
        except KeyError:
            raise LookupError(
                f"'{s}' is not among the defined enum values. "
                f"Possible values: {[e.value for e in AttendanceStatus]}"
            ) from None


def _attendance_bind_processor(value, dialect):
    """Always persist the enum value (e.g. 'registered'), not the name."""
    if value is None:
        return None
    if isinstance(value, AttendanceStatus):
        return value.value
    if isinstance(value, str):
        try:
            return AttendanceStatus(value).value
        except ValueError:
            return AttendanceStatus[value].value
    return value


class AttendanceStatusType(TypeDecorator):
    """Accepts both enum value ('registered') and name ('REGISTERED') when loading from DB."""
    impl = String(50)
    cache_ok = True

    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(
            SQLEnum(
                AttendanceStatus,
                native_enum=True,
                values_callable=lambda x: [e.value for e in x],
            )
        )

    def result_processor(self, dialect, coltype):
        return _attendance_result_processor

    def process_bind_param(self, value, dialect):
        return _attendance_bind_processor(value, dialect)


class EventRegistration(Base):
    """Event registration model."""
    __tablename__ = "event_registrations"
    
    id = Column(CHAR(36), primary_key=True, index=True)
    event_id = Column(CHAR(36), ForeignKey("events.id"), nullable=False)
    member_id = Column(CHAR(36), ForeignKey("members.id"), nullable=False)
    qr_code = Column(String(255), unique=True, index=True, nullable=True)
    qr_code_image_url = Column(String(500), nullable=True)
    registration_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    attendance_status = Column(AttendanceStatusType(), default=AttendanceStatus.REGISTERED, nullable=False)
    checked_in_at = Column(DateTime(timezone=True), nullable=True)
    
    # QR Code Enhancements
    member_role = Column(String(255), nullable=True)  # Community role at time of registration
    registration_metadata = Column(SQLJSON, nullable=True)  # Internal metadata (is_student_track, is_vip, etc.) - renamed from 'metadata' (SQLAlchemy reserved)
    qr_scanned_at = Column(DateTime(timezone=True), nullable=True)  # First QR scan timestamp
    scan_count = Column(Integer, default=0, nullable=False)  # Number of QR scans
    
    # Event Memory
    event_badge = Column(String(100), nullable=True)  # Badge assigned by admin (Participant, Speaker, VIP)
    
    # Relationships
    event = relationship("Event", back_populates="registrations")
    member = relationship("Member")

