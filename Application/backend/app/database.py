"""Database connection and session management."""
import logging
from contextlib import contextmanager
from sqlalchemy import create_engine, event, text
from sqlalchemy.exc import SQLAlchemyError, DisconnectionError
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from fastapi import HTTPException

from app.config import settings

logger = logging.getLogger(__name__)

# Create engine (works with both MySQL and SQLite)
# Configure connection args based on database type
connect_args = {}
if "sqlite" in settings.DATABASE_URL:
    connect_args = {"check_same_thread": False}
elif "mysql" in settings.DATABASE_URL or "pymysql" in settings.DATABASE_URL:
    # MySQL-specific connection arguments
    connect_args = {
        "charset": "utf8mb4",
        "connect_timeout": 10
    }

# Strip DATABASE_URL to handle any whitespace from env vars (Lambda sometimes adds spaces)
database_url = settings.DATABASE_URL.strip() if settings.DATABASE_URL else settings.DATABASE_URL

# Log database URL (mask password for security)
if database_url and "@" in database_url:
    masked_url = database_url.split("@")[0].split(":")[-1] + "@" + database_url.split("@")[1] if "@" in database_url else database_url
    logger.info(f"Connecting to database: {masked_url[:60]}...")
else:
    logger.warning(f"Database URL is empty or invalid: {database_url}")

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_recycle=3600,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    echo=False,  # Set to True for SQL query logging
    connect_args=connect_args
)

# Add connection event listeners for better error handling
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    """Set SQLite pragmas for better performance and reliability."""
    if "sqlite" in settings.DATABASE_URL:
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db():
    """Dependency to get database session with proper error handling."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except HTTPException:
        db.rollback()
        raise  # Auth errors (401, 403) etc. – don’t log as DB error
    except SQLAlchemyError as e:
        logger.error(f"Database error: {str(e)}", exc_info=True)
        db.rollback()
        raise
    except Exception as e:
        logger.error(f"Unexpected error in database session: {str(e)}", exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()


@contextmanager
def get_db_context():
    """Context manager for database sessions with automatic rollback on error."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as e:
        logger.error(f"Database context error: {str(e)}", exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()


def check_database_connection() -> bool:
    """Check if database connection is healthy."""
    try:
        db = SessionLocal()
        try:
            db.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database connection check failed: {str(e)}")
            return False
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Failed to create database session: {str(e)}")
        return False

