"""
FastAPI application entry point
Works for:
- Local development (uvicorn)
- AWS Lambda (container image + Mangum)
"""

import logging
import uuid
import os
from fastapi import FastAPI, Request, status
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.api.routes import auth, members, events, registrations, admin, public
from app.database import Base, engine
from app.core.migrations import run_migrations

# -------------------------------------------------
# Environment detection
# -------------------------------------------------
IS_LAMBDA = bool(os.environ.get("AWS_LAMBDA_FUNCTION_NAME"))

# -------------------------------------------------
# Logging
# -------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)

# -------------------------------------------------
# FastAPI app
# -------------------------------------------------
app = FastAPI(
    title="CEDAT Startup Ecosystem Platform API",
    description="Backend API for CEDAT community events and member management",
    version="1.0.0",
)

# -------------------------------------------------
# Rate Limiting (Lambda-safe: avoid get_remote_address failures in proxy env)
# -------------------------------------------------
def _rate_limit_key(request: Request) -> str:
    try:
        return get_remote_address(request) or "unknown"
    except Exception:
        return request.headers.get("x-forwarded-for", "").split(",")[0].strip() or "lambda"
limiter = Limiter(key_func=_rate_limit_key, default_limits=["1000/hour"])
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

from slowapi.middleware import SlowAPIMiddleware
app.add_middleware(SlowAPIMiddleware)


def _cors_allow_origin(origin: str | None) -> str | None:
    """Hardcoded CORS: allow ALL http/https origins (any frontend port/host/domain)."""
    if not origin or not origin.strip():
        return None
    origin = origin.strip()
    # Allow any http or https origin (localhost, 127.0.0.1, Amplify, custom domains, any port)
    if origin.startswith("http://") or origin.startswith("https://"):
        return origin
    return None


def _cors_headers(request: Request) -> dict:
    """Return CORS headers for error responses so deployed frontend can read 5xx/4xx."""
    origin = request.headers.get("origin") if request else None
    allow = _cors_allow_origin(origin)
    if not allow:
        return {}
    return {
        "Access-Control-Allow-Origin": allow,
        "Access-Control-Allow-Credentials": "true",
        "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type, Authorization, Accept, X-Requested-With, Origin",
    }


# -------------------------------------------------
# Middlewares
# -------------------------------------------------
@app.middleware("http")
async def ensure_cors_headers(request: Request, call_next):
    """Ensure CORS headers on every response (including 5xx) so browser doesn't block."""
    origin = request.headers.get("origin")
    allow = _cors_allow_origin(origin)
    if request.method == "OPTIONS" and allow:
        return JSONResponse(
            content={},
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": allow,
                "Access-Control-Allow-Credentials": "true",
                "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type, Authorization, Accept, X-Requested-With, Origin",
                "Access-Control-Max-Age": "86400",
            },
        )
    response = await call_next(request)
    if allow:
        response.headers.setdefault("Access-Control-Allow-Origin", allow)
        response.headers.setdefault("Access-Control-Allow-Credentials", "true")
        response.headers.setdefault("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS")
        response.headers.setdefault("Access-Control-Allow-Headers", "Content-Type, Authorization, Accept, X-Requested-With, Origin")
    return response


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = getattr(request.state, "request_id", "unknown")
    logger.info(f"[{request_id}] {request.method} {request.url.path}")
    try:
        response = await call_next(request)
        logger.info(f"[{request_id}] Response {response.status_code}")
        return response
    except Exception as exc:
        logger.error(f"[{request_id}] Error {exc}", exc_info=True)
        raise


@app.middleware("http")
async def validate_request_size(request: Request, call_next):
    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > 50 * 1024 * 1024:
                return JSONResponse(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    content={"detail": "Request too large (max 50MB)."},
                )
        except ValueError:
            pass
    return await call_next(request)

# -------------------------------------------------
# Exception Handlers
# -------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(f"[{request_id}] Unhandled exception: {exc}", exc_info=True)
    detail = "Internal server error" if IS_LAMBDA else f"Error: {str(exc)}"
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": detail, "request_id": request_id},
        headers=_cors_headers(request),
    )


@app.exception_handler(SQLAlchemyError)
async def db_exception_handler(request: Request, exc: SQLAlchemyError):
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(f"[{request_id}] Database error: {exc}", exc_info=True)
    # Include error message in dev for debugging (avoid exposing in production)
    err_msg = str(exc) if exc else "unknown"
    detail = "Database error" if IS_LAMBDA else f"Database error: {err_msg}"
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": detail, "request_id": request_id},
        headers=_cors_headers(request),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    request_id = getattr(request.state, "request_id", "unknown")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "request_id": request_id},
        headers=_cors_headers(request),
    )

# -------------------------------------------------
# CORS: Hardcoded to allow ALL http/https origins (any port/host/domain).
# No environment variables needed - works for localhost, Amplify, custom domains, any port.
# CORSMiddleware not used - custom middleware handles all CORS.
# -------------------------------------------------

# -------------------------------------------------
# Static uploads (Lambda-safe)
# -------------------------------------------------
if IS_LAMBDA:
    UPLOAD_DIR = "/tmp/uploads"
else:
    UPLOAD_DIR = os.path.abspath(settings.UPLOAD_DIR)

os.makedirs(os.path.join(UPLOAD_DIR, "events"), exist_ok=True)
os.makedirs(os.path.join(UPLOAD_DIR, "qr_codes"), exist_ok=True)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
logger.info("Uploads directory: %s", UPLOAD_DIR)

# -------------------------------------------------
# Startup logic
# -------------------------------------------------
@app.on_event("startup")
async def startup_event():
    logger.info("Starting CEDAT Backend API")

    # Always ensure tables exist. run_migrations() is kept non-lambda to avoid
    # heavy schema changes on every cold start.
    try:
        Base.metadata.create_all(bind=engine)
        if not IS_LAMBDA:
            run_migrations()
        logger.info("Database initialized")
    except Exception as exc:
        logger.error(f"Startup DB error: {exc}", exc_info=True)

    logger.info("Startup completed")

# -------------------------------------------------
# Routers
# -------------------------------------------------
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(members.router, prefix="/api/members", tags=["Members"])
app.include_router(events.router, prefix="/api/events", tags=["Events"])
app.include_router(registrations.router, prefix="/api/registrations", tags=["Registrations"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(public.router, prefix="/api/public", tags=["Public"])

# -------------------------------------------------
# Routes
# -------------------------------------------------
@app.get("/")
async def root():
    return {"message": "CEDAT Startup Ecosystem Platform API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/health/db")
async def health_db():
    """Diagnostic: which DB we use and if a simple query works."""
    from app.config import settings
    from app.database import SessionLocal
    from app.models.event import Event
    from sqlalchemy import text

    url = settings.DATABASE_URL
    # Redact password, show host
    try:
        if "@" in url:
            host_part = url.split("@")[1].split("/")[0]
        else:
            host_part = "unknown"
    except Exception:
        host_part = "parse_error"

    result = {"database_host": host_part, "using_aws_rds": "rds.amazonaws.com" in url}
    try:
        db = SessionLocal()
        try:
            db.execute(text("SELECT 1"))
            result["connection"] = "ok"
            result["event_count"] = db.query(Event).count()
        except Exception as e:
            result["connection"] = "error"
            result["error"] = str(e)
        finally:
            db.close()
    except Exception as e:
        result["connection"] = "error"
        result["error"] = str(e)

    return result


# -------------------------------------------------
# AWS Lambda handler (REQUIRED)
# -------------------------------------------------
from mangum import Mangum
handler = Mangum(app, lifespan="off")

# -------------------------------------------------
# Local development entrypoint
# -------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
