"""Authentication routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import uuid
from app.database import get_db
from app.models.member import Member
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from app.core.security import get_password_hash, verify_password, create_access_token
from app.utils.slug import generate_profile_slug
from app.utils.validators import validate_community_role, validate_functional_role
from app.api.deps import get_current_user

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    """Register a new CEDAT Free Member. Rate limited to 5 requests per minute."""
    # #region agent log
    print(f"[Auth] Register attempt for email: {request.email}")
    # #endregion
    # Validate terms acceptance
    if not request.terms_accepted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must accept the terms and conditions to register"
        )
    
    # Validate community role
    if not validate_community_role(request.community_role):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid community role"
        )
    
    # Validate functional role (optional)
    if request.functional_role and not validate_functional_role(request.functional_role):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid functional role"
        )
    
    # Check if email already exists
    existing_member = db.query(Member).filter(Member.email == request.email).first()
    if existing_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Generate unique profile slug
    existing_slugs = db.query(Member.profile_slug).all()
    existing_slugs = [slug[0] for slug in existing_slugs]
    profile_slug = generate_profile_slug(request.full_name, existing_slugs)
    
    # Create new member
    member = Member(
        id=str(uuid.uuid4()),
        email=request.email,
        password_hash=get_password_hash(request.password),
        full_name=request.full_name,
        linkedin_url=request.linkedin_url,
        community_role=request.community_role,
        functional_role=request.functional_role,  # Optional
        company_name=request.company_name,  # Optional
        designation=request.designation,  # Optional
        phone=request.phone,
        about_yourself=request.about_yourself,
        about_company=request.about_company,
        building_description=request.building_description,
        experiences_interests_skills=request.experiences_interests_skills,
        startup_support_needs=request.startup_support_needs,
        terms_accepted=request.terms_accepted,
        is_admin=False,
        profile_slug=profile_slug
    )
    
    db.add(member)
    db.commit()

    # Generate JWT token
    access_token = create_access_token(data={"sub": member.id})
    
    return TokenResponse(access_token=access_token, token_type="bearer")


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    """Login and get JWT token. Rate limited to 5 requests per minute."""
    # Rate limiting is handled by SlowAPIMiddleware in main.py
    # #region agent log
    print(f"[Auth] Login attempt for email: {request.email}")
    # #endregion
    # Find member by email
    member = db.query(Member).filter(Member.email == request.email).first()
    
    if not member:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # verify_password can raise if hash format is invalid (e.g. legacy bcrypt)
    try:
        if not member.password_hash or not verify_password(request.password, member.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Generate JWT token
    access_token = create_access_token(data={"sub": member.id})
    
    return TokenResponse(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: Member = Depends(get_current_user)
):
    """Get current user profile."""
    # #region agent log
    print(f"[Auth] Getting profile for user: {current_user.email}")
    # #endregion
    
    # Handle enum fields that might be None or empty
    community_role_val = current_user.community_role.value if hasattr(current_user.community_role, 'value') else str(current_user.community_role)
    
    functional_role_val = None
    if current_user.functional_role:
        if hasattr(current_user.functional_role, 'value'):
            functional_role_val = current_user.functional_role.value
        else:
            functional_role_val = str(current_user.functional_role)
    
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        linkedin_url=current_user.linkedin_url,
        community_role=community_role_val,
        functional_role=functional_role_val,
        company_name=current_user.company_name,
        designation=current_user.designation,
        phone=current_user.phone,
        about_yourself=getattr(current_user, 'about_yourself', None),
        about_company=current_user.about_company,
        building_description=current_user.building_description,
        experiences_interests_skills=current_user.experiences_interests_skills,
        startup_support_needs=current_user.startup_support_needs,
        is_admin=current_user.is_admin,
        profile_slug=current_user.profile_slug,
    )

