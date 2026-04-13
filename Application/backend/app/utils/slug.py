"""Profile slug generation utilities."""
import re
from typing import Optional


def generate_profile_slug(full_name: str, existing_slugs: Optional[list] = None) -> str:
    """Generate a unique profile slug from full name.
    
    Format: firstname-lastname
    If duplicate exists, append number: firstname-lastname-2
    """
    # Convert to lowercase and replace spaces with hyphens
    slug = full_name.lower().strip()
    slug = re.sub(r'[^\w\s-]', '', slug)  # Remove special characters
    slug = re.sub(r'[-\s]+', '-', slug)  # Replace spaces and multiple hyphens with single hyphen
    slug = slug.strip('-')  # Remove leading/trailing hyphens
    
    # Split into parts and take first and last
    parts = slug.split('-')
    if len(parts) >= 2:
        slug = f"{parts[0]}-{parts[-1]}"
    else:
        slug = parts[0] if parts else "member"
    
    # Ensure uniqueness
    if existing_slugs is None:
        existing_slugs = []
    
    base_slug = slug
    counter = 1
    while slug in existing_slugs:
        slug = f"{base_slug}-{counter}"
        counter += 1
    
    return slug

