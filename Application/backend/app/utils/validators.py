"""Custom validators."""
from app.models.member import CommunityRole, FunctionalRole


def validate_community_role(role: str) -> bool:
    """Validate community role."""
    try:
        CommunityRole(role)
        return True
    except ValueError:
        return False


def validate_functional_role(role: str) -> bool:
    """Validate functional role."""
    try:
        FunctionalRole(role)
        return True
    except ValueError:
        return False

