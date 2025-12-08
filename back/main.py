from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time
import logging

"""
backend/
├── app/
│   ├── main.py                 # FastAPI app initialization
│   ├── api/
│   │   ├── endpoints/
│   │   │   ├── compile.py      # Compilation endpoints
│   │   │   ├── ai.py           # LLM generation endpoints
│   │   │   └── templates.py    # Template CRUD (optional)
│   ├── services/
│   │   ├── compiler.py         # Typst/LaTeX compilation logic
│   │   ├── ai_service.py       # LLM integration
│   │   └── cache.py            # Caching layer
│   ├── models/
│   │   └── schemas.py          # Pydantic models
│   └── core/
│       ├── config.py           # Configuration
│       └── security.py         # Sandboxing, rate limiting
├── requirements.txt
└── Dockerfile                  # For sandboxed compilation
"""

# Import routers
from app.api.endpoints import compile, ai

# Import config and setup logging
from app.core.config import settings, setup_logging

# Setup logging
setup_logging(log_level=settings.LOG_LEVEL, log_file=settings.LOG_FILE)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    logger.info("Starting up Resume Builder API...")
    # Initialize services here (cache, temp directories, etc.)
    yield
    logger.info("Shutting down Resume Builder API...")
    # Cleanup here


app = FastAPI(
    title="Resume Builder API",
    description="Backend API for Typst/LaTeX resume compilation and AI generation",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration - adjust origins for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React dev server
        "http://localhost:5173",  # Vite dev server
        # Add your production frontend URL here
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "detail": str(exc)
        }
    )


# Include routers
app.include_router(compile.router, prefix="/api/compile", tags=["Compilation"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI Optimization"])


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Resume Builder API",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "services": {
            "api": "operational",
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
