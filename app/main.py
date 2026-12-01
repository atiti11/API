# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from piccolo.engine import engine_finder
from app.core.config import settings
from app.routers.v1 import forms, communications


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handle application startup and shutdown events
    - Startup: Initialize database connection pool
    - Shutdown: Close database connection pool
    """
    # Startup
    engine = engine_finder()
    await engine.start_connection_pool()
    print("✅ Database connection pool started")

    yield

    # Shutdown
    await engine.close_connection_pool()
    print("🔌 Database connection pool closed")


# Initialize FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Email Communication API for form submissions",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Configure this for production with specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(forms.router, prefix=settings.API_V1_STR, tags=["Forms"])
app.include_router(
    communications.router, prefix=settings.API_V1_STR, tags=["Communications"]
)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "message": "Email Communication API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "send_form": f"{settings.API_V1_STR}/send-form",
            "send_email": f"{settings.API_V1_STR}/send-email",
        },
    }


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        from app.db.models import APIKey

        # Try to count records (doesn't matter what table)
        await APIKey.count()

        return {
            "status": "healthy",
            "database": "connected",
            "message": "All systems operational",
        }
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Set to False in production
    )
