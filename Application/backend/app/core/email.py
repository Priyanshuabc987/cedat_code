"""Email service for sending registration confirmations."""
import os
import io
import smtplib
import logging
import requests
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from smtplib import SMTPException, SMTPAuthenticationError, SMTPConnectError
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)

# Import S3 functions if S3 is enabled
if settings.USE_S3:
    from app.core.s3_storage import get_s3_client


def send_registration_email(
    to_email: str,
    member_name: str,
    event_title: str,
    event_date: str,
    qr_code_image_path: Optional[str] = None
) -> bool:
    """Send registration confirmation email with QR code.
    
    Args:
        to_email: Recipient email address
        member_name: Member's full name
        event_title: Event title
        event_date: Event date string
        qr_code_image_path: Optional path to QR code image file
    
    Returns:
        True if email sent successfully, False otherwise
    """
    # Check if email is configured
    if not settings.SMTP_HOST or not settings.SMTP_USER:
        logger.info(f"Email not configured. Skipping email to {to_email} for event: {event_title}")
        return False
    
    # Validate email address
    if not to_email or "@" not in to_email:
        logger.warning(f"Invalid email address: {to_email}")
        return False
    
    try:
        # Create message
        msg = MIMEMultipart('related')
        msg['From'] = settings.FROM_EMAIL
        msg['To'] = to_email
        msg['Subject'] = f"Registration Confirmation: {event_title}"
        
        # Create HTML email body
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #4F46E5; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 20px; background-color: #f9fafb; }}
                .qr-code {{ text-align: center; margin: 20px 0; }}
                .footer {{ text-align: center; padding: 20px; color: #666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>CEDAT Event Registration Confirmed</h1>
                </div>
                <div class="content">
                    <p>Dear {member_name},</p>
                    <p>Your registration for <strong>{event_title}</strong> has been confirmed.</p>
                    <p><strong>Event Date:</strong> {event_date}</p>
                    <p>Please find your QR code below. You'll need this to check in at the event.</p>
                    {f'<div class="qr-code"><img src="cid:qr_code" alt="QR Code" style="max-width: 300px;"></div>' if qr_code_image_path else ''}
                    <p>We look forward to seeing you at the event!</p>
                    <p>Best regards,<br>The CEDAT Team</p>
                </div>
                <div class="footer">
                    <p>This is an automated message. Please do not reply to this email.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Attach HTML body
        msg.attach(MIMEText(html_body, 'html'))
        
        # Attach QR code image if provided
        if qr_code_image_path:
            try:
                img_data = None
                
                # Check if it's an S3 URL or local file path
                if qr_code_image_path.startswith('http://') or qr_code_image_path.startswith('https://'):
                    # S3 URL - download the image
                    if settings.USE_S3:
                        # Extract S3 key from URL
                        from app.core.s3_storage import get_s3_key_from_url
                        s3_key = get_s3_key_from_url(qr_code_image_path)
                        if s3_key and settings.AWS_S3_BUCKET:
                            # Download from S3
                            s3 = get_s3_client()
                            obj = s3.get_object(Bucket=settings.AWS_S3_BUCKET, Key=s3_key)
                            img_data = obj['Body'].read()
                        else:
                            # Fallback: download via HTTP
                            response = requests.get(qr_code_image_path, timeout=10)
                            if response.status_code == 200:
                                img_data = response.content
                    else:
                        # Download via HTTP
                        response = requests.get(qr_code_image_path, timeout=10)
                        if response.status_code == 200:
                            img_data = response.content
                elif os.path.exists(qr_code_image_path):
                    # Local file path
                    with open(qr_code_image_path, 'rb') as f:
                        img_data = f.read()
                
                if img_data:
                    img = MIMEImage(img_data)
                    img.add_header('Content-ID', '<qr_code>')
                    img.add_header('Content-Disposition', 'inline', filename='qr_code.png')
                    msg.attach(img)
                else:
                    logger.warning(f"QR code image could not be loaded from: {qr_code_image_path}")
            except Exception as e:
                logger.warning(f"Error attaching QR code image: {str(e)}. Continuing without image.")
        
        # Send email with retry logic
        max_retries = 3
        for attempt in range(max_retries):
            try:
                with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
                    server.starttls()
                    if settings.SMTP_USER and settings.SMTP_PASSWORD:
                        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                    server.send_message(msg)
                
                logger.info(f"Successfully sent registration email to {to_email} for event: {event_title}")
                return True
                
            except SMTPConnectError as e:
                logger.error(f"SMTP connection error (attempt {attempt + 1}/{max_retries}): {str(e)}")
                if attempt == max_retries - 1:
                    logger.error(f"Failed to connect to SMTP server after {max_retries} attempts")
                    return False
                # Wait before retry (exponential backoff)
                import time
                time.sleep(2 ** attempt)
                
            except SMTPAuthenticationError as e:
                logger.error(f"SMTP authentication error: {str(e)}")
                return False
                
            except SMTPException as e:
                logger.error(f"SMTP error (attempt {attempt + 1}/{max_retries}): {str(e)}")
                if attempt == max_retries - 1:
                    logger.error(f"Failed to send email after {max_retries} attempts")
                    return False
                # Wait before retry
                import time
                time.sleep(2 ** attempt)
                
            except Exception as e:
                logger.error(f"Unexpected error sending email: {str(e)}", exc_info=True)
                return False
        
        return False
    
    except Exception as e:
        logger.error(f"Error preparing email: {str(e)}", exc_info=True)
        return False

