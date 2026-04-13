"""File upload handling with S3 support."""
import os
import io
import uuid
import logging
from fastapi import UploadFile, HTTPException, status
from PIL import Image, UnidentifiedImageError
from app.config import settings
from typing import Optional

logger = logging.getLogger(__name__)

# Import S3 functions if S3 is enabled
if settings.USE_S3:
    from app.core.s3_storage import upload_file_to_s3, delete_file_from_s3, get_s3_key_from_url


ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB


def validate_image_file(file: UploadFile) -> bool:
    """Validate that uploaded file is an image."""
    if not file.filename:
        return False
    
    ext = os.path.splitext(file.filename.lower())[1]
    return ext in ALLOWED_IMAGE_EXTENSIONS


async def save_uploaded_image(
    file: UploadFile,
    subdirectory: str,
    resize: Optional[tuple] = None
) -> str:
    """Save uploaded image file and return relative URL path.
    
    Args:
        file: Uploaded file
        subdirectory: Subdirectory within uploads (e.g., 'events', 'qr_codes')
        resize: Optional tuple (width, height) to resize image
    
    Returns:
        Relative URL path to the saved file
    
    Raises:
        HTTPException: If file validation, processing, or saving fails
    """
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No filename provided"
            )
        
        if not validate_image_file(file):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Only image files are allowed."
            )
        
        # Read file content
        try:
            contents = await file.read()
        except Exception as e:
            logger.error(f"Error reading file: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Error reading uploaded file"
            )
        
        # Check file size
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File size exceeds maximum allowed size (50MB)"
            )
        
        # Validate image can be opened
        try:
            test_image = Image.open(io.BytesIO(contents))
            test_image.verify()
        except UnidentifiedImageError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image file. File cannot be identified as an image."
            )
        except Exception as e:
            logger.warning(f"Image validation warning: {str(e)}")
            # Continue - some images may still be valid
        
        # Generate unique filename
        ext = os.path.splitext(file.filename.lower())[1]
        filename = f"{uuid.uuid4()}{ext}"
        
        # Process image if resize is requested
        if resize:
            try:
                # Reopen image (verify() closes it)
                image = Image.open(io.BytesIO(contents))
                image.thumbnail(resize, Image.Resampling.LANCZOS)
                # Save to BytesIO instead of file
                output = io.BytesIO()
                image.save(output, format='PNG' if ext == '.png' else 'JPEG', optimize=True, quality=85)
                output.seek(0)
                contents = output.read()
                # Update extension if needed
                if ext != '.png' and ext != '.jpg' and ext != '.jpeg':
                    ext = '.jpg'
                    filename = f"{uuid.uuid4()}{ext}"
            except Exception as e:
                logger.error(f"Error processing image: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Error processing image: {str(e)}"
                )
        
        # Upload to S3 or save locally.
        # In Lambda, credentials should come from the execution role, so we only
        # require USE_S3=true and a bucket name.
        use_s3 = settings.USE_S3 and bool(settings.AWS_S3_BUCKET)
        if use_s3:
            # Upload to S3
            try:
                s3_key = f"{subdirectory}/{filename}"
                file_obj = io.BytesIO(contents)
                
                # Determine content type
                content_type_map = {
                    '.jpg': 'image/jpeg',
                    '.jpeg': 'image/jpeg',
                    '.png': 'image/png',
                    '.gif': 'image/gif',
                    '.webp': 'image/webp'
                }
                content_type = content_type_map.get(ext, 'application/octet-stream')
                
                # Upload to S3
                url = upload_file_to_s3(file_obj, settings.AWS_S3_BUCKET, s3_key, content_type)
                logger.info(f"Successfully uploaded to S3: {s3_key}")
                return url
            except Exception as e:
                logger.error(f"Error uploading to S3: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Error uploading file to S3: {str(e)}"
                )
        else:
            if settings.USE_S3 and (not settings.AWS_ACCESS_KEY_ID or not settings.AWS_SECRET_ACCESS_KEY):
                logger.warning(
                    "USE_S3=true but AWS_ACCESS_KEY_ID or AWS_SECRET_ACCESS_KEY is empty; saving to local uploads."
                )
            # Save locally (legacy mode)
            upload_dir = os.path.join(settings.UPLOAD_DIR, subdirectory)
            try:
                os.makedirs(upload_dir, exist_ok=True)
            except OSError as e:
                logger.error(f"Error creating upload directory: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Error creating upload directory"
                )
            
            if not os.path.isdir(upload_dir):
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Upload directory is not a valid directory"
                )
            
            file_path = os.path.join(upload_dir, filename)
            try:
                with open(file_path, "wb") as f:
                    f.write(contents)
            except IOError as e:
                logger.error(f"Error saving file: {str(e)}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Error saving uploaded file"
                )
            
            if not os.path.exists(file_path):
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="File was not saved successfully"
                )
            
            return f"/uploads/{subdirectory}/{filename}"
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in save_uploaded_image: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while processing the upload"
        )


async def delete_uploaded_file(file_path: str) -> bool:
    """Delete an uploaded file from S3 or local filesystem.
    
    Args:
        file_path: Path to the file to delete (URL for S3, path for local)
    
    Returns:
        True if file was deleted successfully, False otherwise
    """
    try:
        if settings.USE_S3 and settings.AWS_S3_BUCKET:
            # Delete from S3
            s3_key = get_s3_key_from_url(file_path)
            if s3_key:
                return delete_file_from_s3(settings.AWS_S3_BUCKET, s3_key)
            else:
                logger.warning(f"Could not extract S3 key from URL: {file_path}")
                return False
        else:
            # Delete from local filesystem (legacy mode)
            # Remove /uploads prefix if present
            if file_path.startswith("/uploads/"):
                file_path = file_path[9:]  # Remove "/uploads/"
            
            # Validate path to prevent directory traversal
            if ".." in file_path or file_path.startswith("/"):
                logger.warning(f"Invalid file path attempted: {file_path}")
                return False
            
            full_path = os.path.join(settings.UPLOAD_DIR, file_path)
            
            # Validate that path is within upload directory
            upload_dir_abs = os.path.abspath(settings.UPLOAD_DIR)
            full_path_abs = os.path.abspath(full_path)
            
            if not full_path_abs.startswith(upload_dir_abs):
                logger.warning(f"Path traversal attempt detected: {file_path}")
                return False
            
            if os.path.exists(full_path):
                try:
                    os.remove(full_path)
                    logger.info(f"Successfully deleted file: {full_path}")
                    return True
                except OSError as e:
                    logger.error(f"Error deleting file {full_path}: {str(e)}")
                    return False
            else:
                logger.warning(f"File not found for deletion: {full_path}")
                return False
    except Exception as e:
        logger.error(f"Unexpected error deleting file: {str(e)}", exc_info=True)
        return False

