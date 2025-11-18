"""
FastAPI application entry point
Radio ISTIC Club Management API
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import logging
import os
from dotenv import load_dotenv

load_dotenv()

# Import database
from db.base import Base
from db.session import engine
from exceptions.handlers import NoDataFound, UniqueViolation, AuthenticationError, AuthorizationError

# Import routers
from endpoints import auth, members, events, chat, comments, club_life, media, sponsors

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)
logger.info("✓ Database tables created successfully")

# Initialize FastAPI application
app = FastAPI(
    title="Radio ISTIC API",
    description="Production-Ready Backend API for Radio ISTIC Club Management System",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory
os.makedirs("uploads/avatars", exist_ok=True)
os.makedirs("uploads/media", exist_ok=True)

# Mount static files
try:
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
except:
    logger.warning("Uploads directory mount failed - will be created on first upload")

# Include API routers
app.include_router(auth.router, prefix="/api")
app.include_router(members.router, prefix="/api")
app.include_router(events.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(comments.router, prefix="/api")
app.include_router(club_life.router, prefix="/api")
app.include_router(media.router, prefix="/api")
app.include_router(sponsors.router, prefix="/api")

# Global exception handlers
@app.exception_handler(NoDataFound)
async def no_data_found_handler(request: Request, exc: NoDataFound):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"success": False, "message": str(exc)}
    )

@app.exception_handler(UniqueViolation)
async def unique_violation_handler(request: Request, exc: UniqueViolation):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"success": False, "message": str(exc)}
    )

@app.exception_handler(AuthenticationError)
async def authentication_error_handler(request: Request, exc: AuthenticationError):
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"success": False, "message": str(exc)}
    )

@app.exception_handler(AuthorizationError)
async def authorization_error_handler(request: Request, exc: AuthorizationError):
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"success": False, "message": str(exc)}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        field = " -> ".join(str(loc) for loc in error["loc"])
        message = error["msg"]
        errors.append(f"{field}: {message}")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "message": "Validation error",
            "errors": errors
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "Internal server error",
            "detail": str(exc) if os.getenv("DEBUG") == "True" else "An error occurred"
        }
    )

# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """API root endpoint"""
    return {
        "message": "Radio ISTIC API",
        "version": "1.0.0",
        "documentation": "/docs",
        "status": "operational"
    }

# Health check endpoint
@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint for monitoring"""
    try:
        from db.session import engine
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        
        return {
            "status": "healthy",
            "database": "connected",
            "version": "1.0.0"
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(e)
            }
        )

# Test database endpoint
@app.get("/test-db", tags=["System"])
async def test_database():
    """Test database connection and query"""
    try:
        from db.session import get_db
        from models.user import User
        
        db = next(get_db())
        user_count = db.query(User).count()
        
        return {
            "status": "success",
            "database": "radioistic",
            "connection": "active",
            "total_users": user_count
        }
    except Exception as e:
        logger.error(f"Database test failed: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "error",
                "message": str(e)
            }
        )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("=" * 50)
    logger.info("Radio ISTIC API Starting...")
    logger.info("=" * 50)
    logger.info("Database: radioistic")
    logger.info("Environment: " + ("Development" if os.getenv("DEBUG") == "True" else "Production"))
    logger.info("=" * 50)

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("Radio ISTIC API Shutting Down...")

# Run application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=5000,
        reload=True,  # Auto-reload on code changes (disable in production)
        log_level="info"
    )
