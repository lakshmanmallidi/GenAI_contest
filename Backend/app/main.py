"""Main FastAPI application."""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time

from app.config import get_settings
from app.database import init_db, close_db
from app.routes import auth_router, tasks_router, leaderboard_router, admin_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print("🚀 Starting GenAI Workshop Contest Backend...")
    await init_db()
    print("✅ Database initialized")
    print("ℹ️  Using polling-based leaderboard (App Runner compatible)")
    yield
    # Shutdown
    print("👋 Shutting down...")
    await close_db()
    print("✅ Database connections closed")


app = FastAPI(
    title="GenAI Workshop Contest API",
    description="""
    API for the GenAI Workshop Contest Platform.
    
    ## Tasks
    
    - **Task 1: RAG Evaluation** - Answer 20 questions using your RAG system
    - **Task 2: MCP Tools** - Connect to MCP server and use the tools
    - **Task 3: Token Hunt** - Find hidden tokens in the knowledge base
    
    ## Authentication
    
    Register your team and use the team code to login.
    Include the JWT token in the Authorization header as `Bearer <token>`.
    
    ## Leaderboard
    
    The leaderboard uses polling instead of WebSocket for AWS App Runner compatibility.
    Poll `/api/leaderboard/live` every 3 seconds for real-time updates.
    """,
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True if settings.cors_origins != "*" else False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time to response headers."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.debug else "An unexpected error occurred"
        }
    )


# Include routers
app.include_router(auth_router, prefix="/api")
app.include_router(tasks_router, prefix="/api")
app.include_router(leaderboard_router, prefix="/api")
app.include_router(admin_router, prefix="/api")


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "GenAI Workshop Contest API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "auth": "/api/auth",
            "tasks": "/api/tasks",
            "leaderboard": "/api/leaderboard",
            "admin": "/api/admin"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": time.time()}


# Run with: uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
