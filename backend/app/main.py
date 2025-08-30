import os
from fastapi import FastAPI, HTTPException, status, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

# Load environment variables
from dotenv import load_dotenv
load_dotenv()


#

# Create FastAPI application
app = FastAPI(
    title="AI Content Studio API",
    description="A simple SaaS platform for AI agents",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    # Disable automatic redirects for Cloudflare compatibility
    redirect_slashes=False
)

# Security headers middleware for Cloudflare compatibility
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response: Response = await call_next(request)
    
    # Prevent mixed content issues with Cloudflare Flexible SSL
    response.headers["X-Forwarded-Proto"] = "https"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    
    # Ensure no caching of API responses
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    
    return response

# Simple CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://localhost:3000",  # HTTPS support for local dev
        os.getenv("FRONTEND_URL", "http://localhost:3000")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoints
@app.get("/")
async def root():
    """Root endpoint - health check"""
    return {
        "message": "AI Content Studio API v2.0.0",
        "status": "healthy",
        "architecture": "clean",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "ready",
        "version": "2.0.0"
    }


# Include API routers (only add these when ready)
try:
    from .presentation.api.v1.users import router as users_router
    app.include_router(
        users_router,
        prefix="/api/v1",
        tags=["users"]
    )
    print("✅ Users API loaded")
except Exception as e:
    print(f"⚠️  Users API not loaded: {e}")

try:
    from .presentation.api.v1.tools import router as tools_router
    app.include_router(
        tools_router,
        prefix="/api/v1/tools",
        tags=["tools"]
    )
    print("✅ Tools API loaded")
except Exception as e:
    print(f"⚠️  Tools API not loaded: {e}")

try:
    from .presentation.api.v1.agents import router as agents_router
    app.include_router(
        agents_router,
        prefix="/api/v1/agents",
        tags=["agents"]
    )
    print("✅ Agents API loaded")
except Exception as e:
    print(f"⚠️  Agents API not loaded: {e}")

try:
    from .presentation.api.v1.chats import router as chats_router
    app.include_router(
        chats_router,
        prefix="/api/v1/agents",
        tags=["chats"]
    )
    print("✅ Chats API loaded")
except Exception as e:
    print(f"⚠️  Chats API not loaded: {e}")


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors"""
    print(f"Unhandled error: {exc}")
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Internal server error occurred"
    )


# Run the application
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    ) 