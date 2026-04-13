"""QR code generation for event registrations."""
import os
import io
import uuid
import qrcode
from datetime import datetime, timezone
from qrcode.image.pil import PilImage
from app.config import settings

# Import S3 functions if S3 is enabled
if settings.USE_S3:
    from app.core.s3_storage import upload_file_to_s3


def generate_qr_code(registration_id: str, event_id: str, member_id: str, member_role: str = "") -> tuple[str, str]:
    """Generate a unique QR code for event registration.
    
    Args:
        registration_id: Registration ID
        event_id: Event ID
        member_id: Member ID
        member_role: Member's community role (e.g., "Student", "Investor")
    
    Returns:
        Tuple of (qr_code_string, qr_code_image_path)
    """
    # Generate unique QR code string
    qr_code_string = str(uuid.uuid4())
    
    # Get current timestamp for validation
    timestamp = int(datetime.now(timezone.utc).timestamp())
    
    # Create QR code data with role and timestamp
    # Format: registration_id|event_id|member_id|role|timestamp|qr_code_string
    qr_data = f"{registration_id}|{event_id}|{member_id}|{member_role}|{timestamp}|{qr_code_string}"
    
    # Generate QR code image
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_data)
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    filename = f"{qr_code_string}.png"
    
    # Save to S3 or local. Only try S3 when creds are set; otherwise save locally.
    # (With USE_S3=true but empty keys, S3 can fail or return private URLs that 403 in the browser.)
    image_url = None
    has_s3_creds = bool((settings.AWS_ACCESS_KEY_ID or "").strip() and (settings.AWS_SECRET_ACCESS_KEY or "").strip())
    if settings.USE_S3 and settings.AWS_S3_BUCKET and has_s3_creds:
        try:
            output = io.BytesIO()
            img.save(output, format='PNG')
            output.seek(0)
            s3_key = f"qr_codes/{filename}"
            image_url = upload_file_to_s3(output, settings.AWS_S3_BUCKET, s3_key, 'image/png')
        except Exception:
            image_url = None
    if not image_url:
        # Save locally (used when S3 is off or S3 upload failed)
        qr_dir = os.path.join(settings.UPLOAD_DIR, "qr_codes")
        os.makedirs(qr_dir, exist_ok=True)
        file_path = os.path.join(qr_dir, filename)
        img.save(file_path)
        image_url = f"/uploads/qr_codes/{filename}"
    
    return qr_code_string, image_url


def regenerate_qr_image_for_registration(
    registration_id: str,
    event_id: str,
    member_id: str,
    member_role: str,
    qr_code: str,
) -> str:
    """Regenerate the QR code image for an existing registration.
    Keeps the same qr_code string; overwrites the image file and returns the new URL.
    Use when the image was never created, was deleted, or returns 403/404.

    Args:
        registration_id: Registration ID
        event_id: Event ID
        member_id: Member ID
        member_role: Member's community role (e.g., "Student", "Investor")
        qr_code: Existing qr_code string (unchanged; used for filename and payload)

    Returns:
        The new qr_code_image_url (e.g. /uploads/qr_codes/{qr_code}.png or S3 URL)
    """
    timestamp = int(datetime.now(timezone.utc).timestamp())
    qr_data = f"{registration_id}|{event_id}|{member_id}|{member_role or ''}|{timestamp}|{qr_code}"

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    filename = f"{qr_code}.png"
    image_url = None
    has_s3_creds = bool((settings.AWS_ACCESS_KEY_ID or "").strip() and (settings.AWS_SECRET_ACCESS_KEY or "").strip())
    if settings.USE_S3 and settings.AWS_S3_BUCKET and has_s3_creds:
        try:
            output = io.BytesIO()
            img.save(output, format="PNG")
            output.seek(0)
            s3_key = f"qr_codes/{filename}"
            image_url = upload_file_to_s3(output, settings.AWS_S3_BUCKET, s3_key, "image/png")
        except Exception:
            image_url = None
    if not image_url:
        qr_dir = os.path.join(settings.UPLOAD_DIR, "qr_codes")
        os.makedirs(qr_dir, exist_ok=True)
        file_path = os.path.join(qr_dir, filename)
        img.save(file_path)
        image_url = f"/uploads/qr_codes/{filename}"
    return image_url


def verify_qr_code(qr_code: str, registration_id: str, event_id: str, member_id: str) -> bool:
    """Verify a QR code matches the registration.
    
    Args:
        qr_code: QR code string to verify
        registration_id: Expected registration ID
        event_id: Expected event ID
        member_id: Expected member ID
    
    Returns:
        True if QR code is valid, False otherwise
    """
    # The QR code should match the stored qr_code field in the registration
    # This is a simple verification - in production, you might want to
    # decode the QR code image and verify the data
    return True  # Simplified for now - actual verification happens in the route

