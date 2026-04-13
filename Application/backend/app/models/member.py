"""Member database model."""
from sqlalchemy import Column, String, Boolean, DateTime, Enum as SQLEnum, Text, TypeDecorator
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.sql import func
from app.database import Base
import enum


def _enum_result_processor(enum_cls):
    """Build a result processor that accepts both enum value ('Student') and name ('STUDENT')."""
    def process(value):
        if value is None or value == '':
            return None
        s = value if isinstance(value, str) else str(value)
        s = s.strip()  # Remove whitespace
        if not s:  # Empty string after stripping
            return None
        try:
            return enum_cls(s)
        except ValueError:
            try:
                return enum_cls[s]
            except KeyError:
                raise LookupError(
                    f"'{s}' is not among the defined enum values. "
                    f"Possible values: {[e.value for e in enum_cls]}"
                ) from None
    return process


def _enum_bind_processor(enum_cls):
    """Always persist the enum value (e.g. 'Student'), not the name."""
    def process(value, dialect):
        if value is None or value == '':
            return None
        if isinstance(value, enum_cls):
            return value.value
        if isinstance(value, str):
            s = value.strip()
            if not s:  # Empty string after stripping
                return None
            try:
                return enum_cls(s).value
            except ValueError:
                try:
                    return enum_cls[s].value
                except KeyError:
                    return None  # Return None instead of raising error for invalid values
        return value
    return process


class CommunityRoleType(TypeDecorator):
    """Accepts both enum value ('Student') and name ('STUDENT') when loading from DB."""
    impl = String(100)
    cache_ok = True

    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(
            SQLEnum(
                CommunityRole,
                native_enum=True,
                values_callable=lambda x: [e.value for e in x],
            )
        )

    def result_processor(self, dialect, coltype):
        return _enum_result_processor(CommunityRole)

    def process_bind_param(self, value, dialect):
        return _enum_bind_processor(CommunityRole)(value, dialect)


class FunctionalRoleType(TypeDecorator):
    """Accepts both enum value ('Tech') and name ('TECH') when loading from DB."""
    impl = String(50)
    cache_ok = True

    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(
            SQLEnum(
                FunctionalRole,
                native_enum=True,
                values_callable=lambda x: [e.value for e in x],
            )
        )

    def result_processor(self, dialect, coltype):
        return _enum_result_processor(FunctionalRole)

    def process_bind_param(self, value, dialect):
        return _enum_bind_processor(FunctionalRole)(value, dialect)


class CommunityRole(str, enum.Enum):
    """Community role enum."""
    FOUNDER = "Founder"
    ENABLER = "Enabler"
    INVESTOR = "Investor"
    PROFESSIONAL = "Professional"
    LEARNER = "Learner"
    # Legacy roles for backward compatibility
    STARTUP_FOUNDER = "Startup Founder"
    INSTITUTION = "Institution"
    GOVERNMENT = "Government"
    ECOSYSTEM_ENABLER = "Ecosystem Enabler"
    ASPIRING_ENTREPRENEUR = "Aspiring Entrepreneur"
    STUDENT = "Student"


class FunctionalRole(str, enum.Enum):
    """Functional role enum."""
    TECH = "Tech"
    MARKETING = "Marketing"
    SALES = "Sales"
    OPERATIONS = "Operations"
    PRODUCT = "Product"
    STRATEGY = "Strategy"
    LEGAL = "Legal"
    FINANCE = "Finance"
    RESEARCH = "Research"
    OTHER = "Other"


class Member(Base):
    """Member model for CEDAT Free Members."""
    __tablename__ = "members"
    
    id = Column(CHAR(36), primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    linkedin_url = Column(String(500), nullable=False)
    # Custom types accept both DB enum value ('Student') and name ('STUDENT') when loading
    community_role = Column(CommunityRoleType(), nullable=False)
    functional_role = Column(FunctionalRoleType(), nullable=True)  # Made optional
    company_name = Column(String(255), nullable=True)  # Made optional
    designation = Column(String(255), nullable=True)  # Made optional
    phone = Column(String(20), nullable=True)  # Private field
    about_yourself = Column(Text, nullable=True)  # New field: 100-300 words
    about_company = Column(String(2000), nullable=True)  # Private field
    building_description = Column(Text, nullable=True)  # Changed to Text, 100-300 words
    experiences_interests_skills = Column(Text, nullable=True)  # 100–300 words
    startup_support_needs = Column(Text, nullable=True)  # 100–300 words
    terms_accepted = Column(Boolean, default=False, nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    profile_slug = Column(String(255), unique=True, index=True, nullable=False)
    profile_photo_url = Column(String(500), nullable=True)  # Profile photo URL
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

