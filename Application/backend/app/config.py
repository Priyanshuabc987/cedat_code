"""Application configuration from environment variables."""
import os
from typing import Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load .env file manually in Lambda (before Settings initialization)
import logging
_logger = logging.getLogger(__name__)

IS_LAMBDA = bool(os.environ.get("AWS_LAMBDA_FUNCTION_NAME"))
if IS_LAMBDA:
    # In Lambda, .env file should be in /var/task/backend/.env or /var/task/.env
    env_paths = [
        "/var/task/backend/.env",  # If backend folder is in Lambda package
        "/var/task/.env",           # If .env is in root of Lambda package
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"),  # Relative path
        "/var/task/app/.env",       # If app folder structure
    ]
    env_loaded = False
    for env_path in env_paths:
        if os.path.exists(env_path):
            try:
                from dotenv import load_dotenv
                load_dotenv(env_path, override=False)  # Don't override existing env vars
                _logger.info(f"Loaded .env file from: {env_path}")
                env_loaded = True
                break
            except ImportError:
                _logger.warning("python-dotenv not installed, cannot load .env file")
                break
            except Exception as e:
                _logger.warning(f"Error loading .env from {env_path}: {e}")
    
    if not env_loaded:
        _logger.warning("No .env file found in Lambda. Using environment variables or defaults.")
        # Log what DATABASE_URL is set to (mask password)
        db_url = os.environ.get("DATABASE_URL", "NOT SET")
        if db_url != "NOT SET" and "@" in db_url:
            masked = db_url.split("@")[0].split(":")[-1] + "@" + db_url.split("@")[1] if "@" in db_url else db_url
            _logger.info(f"DATABASE_URL from env: {masked[:50]}...")
        else:
            _logger.warning(f"DATABASE_URL not set in Lambda environment variables!")


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=(
            os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"),  # backend/.env
            os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"),  # backend/app/.env
            ".env",
        ),
        env_file_encoding="utf-8",
        case_sensitive=False,  # Allow case-insensitive environment variables (database_url matches DATABASE_URL)
        extra="ignore",  # Ignore extra fields from .env that don't match any field
    )
    
    # Database: set in .env as DATABASE_URL (this default used only if .env is missing)
    # MySQL: if password contains @, encode it as %40 (e.g. Ditto@9497 -> Ditto%409497)
    DATABASE_URL: str = "mysql+pymysql://root:Nature123@127.0.0.1:3306/cedat"
    
    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def strip_database_url(cls, v: str) -> str:
        """Strip whitespace and remove 'DATABASE_URL=' prefix if present (common Lambda env var mistake)."""
        if isinstance(v, str):
            v = v.strip()
            # Remove 'DATABASE_URL=' prefix if someone accidentally included it in the value
            if v.startswith("DATABASE_URL="):
                v = v[13:].strip()  # Remove 'DATABASE_URL=' (13 chars)
            return v
        return v
    
    # JWT
    SECRET_KEY: str = "your-super-secret-jwt-key-change-this-in-production-123456789"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
    
    # File Upload (local: backend/uploads; container: /app/uploads)
    # Override with UPLOAD_DIR in .env (e.g. /app/uploads in Docker).
    UPLOAD_DIR: str = os.path.normpath(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads")
    )
    
    # AWS S3 Configuration (loaded from .env)
    AWS_S3_BUCKET: Optional[str] = None
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    AWS_CLOUDFRONT_URL: Optional[str] = None
    USE_S3: bool = False
    
    # Email
    # Note: .env uses lowercase (smtp_host), but case_sensitive=False handles it
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    FROM_EMAIL: str = "noreply@cedat.org"
    
    # Frontend
    FRONTEND_URL: str = "http://localhost:5000"
    
    # CORS (comma-separated string, will be split). Backend also allows localhost/127.0.0.1 and any http(s) origin.
    CORS_ORIGINS_STR: str = "http://localhost:3000,http://localhost:4173,http://127.0.0.1:3000,http://127.0.0.1:4173"
    
    @property
    def CORS_ORIGINS(self) -> list[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.CORS_ORIGINS_STR.split(",")]


settings = Settings()

