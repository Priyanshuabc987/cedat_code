"""S3 storage service for file uploads."""
import io
import boto3
import logging
from typing import Optional, BinaryIO
from botocore.exceptions import ClientError
from app.config import settings

logger = logging.getLogger(__name__)

# Initialize S3 client (reuse across calls)
_s3_client = None

def get_s3_client():
    """Get or create S3 client.

    Credentials are resolved by boto3 from the default provider chain
    (Lambda execution role, EC2 role, env vars, shared config, etc.).
    We only pin the region from settings.
    """
    global _s3_client
    if _s3_client is None:
        _s3_client = boto3.client(
            "s3",
            region_name=settings.AWS_REGION or "us-east-1",
        )
    return _s3_client


def upload_file_to_s3(file_obj: BinaryIO, bucket: str, key: str, content_type: Optional[str] = None) -> str:
    """Upload a file to S3 and return the public URL.
    
    Args:
        file_obj: File-like object to upload
        bucket: S3 bucket name
        key: S3 object key (path)
        content_type: Optional content type (e.g., 'image/png')
    
    Returns:
        Public URL of the uploaded file
    """
    try:
        s3 = get_s3_client()
        
        # Upload file
        extra_args = {}
        if content_type:
            extra_args['ContentType'] = content_type
        
        s3.upload_fileobj(file_obj, bucket, key, ExtraArgs=extra_args)
        
        # Generate public URL
        # For public buckets: https://{bucket}.s3.{region}.amazonaws.com/{key}
        # For private buckets with CloudFront: use CloudFront URL
        region = settings.AWS_REGION or 'us-east-1'
        cloudfront_url = settings.AWS_CLOUDFRONT_URL
        if cloudfront_url:
            # Remove trailing slash if present
            base_url = cloudfront_url.rstrip('/')
            return f"{base_url}/{key}"
        else:
            # Use S3 public URL
            return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"
            
    except ClientError as e:
        logger.error(f"Error uploading to S3: {str(e)}")
        raise Exception(f"Failed to upload file to S3: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error uploading to S3: {str(e)}")
        raise Exception(f"Unexpected error uploading file: {str(e)}")


def delete_file_from_s3(bucket: str, key: str) -> bool:
    """Delete a file from S3.
    
    Args:
        bucket: S3 bucket name
        key: S3 object key (path)
    
    Returns:
        True if deleted successfully, False otherwise
    """
    try:
        s3 = get_s3_client()
        s3.delete_object(Bucket=bucket, Key=key)
        logger.info(f"Successfully deleted S3 object: {bucket}/{key}")
        return True
    except ClientError as e:
        logger.error(f"Error deleting from S3: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error deleting from S3: {str(e)}")
        return False


def get_s3_key_from_url(url: str) -> Optional[str]:
    """Extract S3 key from a URL.
    
    Args:
        url: Full URL (S3 or CloudFront)
    
    Returns:
        S3 key or None if URL format is not recognized
    """
    # Handle CloudFront URLs
    cloudfront_url = settings.AWS_CLOUDFRONT_URL or ''
    if cloudfront_url and url.startswith(cloudfront_url):
        return url.replace(cloudfront_url.rstrip('/') + '/', '')
    
    # Handle S3 URLs: https://bucket.s3.region.amazonaws.com/key
    if '.s3.' in url and '.amazonaws.com' in url:
        # Extract key from URL
        parts = url.split('.amazonaws.com/')
        if len(parts) == 2:
            return parts[1]
    
    # Handle legacy /uploads/ URLs (for migration)
    if url.startswith('/uploads/'):
        return url.replace('/uploads/', '')
    
    return None
