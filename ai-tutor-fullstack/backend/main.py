"""
main.py
-------
AI Tutor Web App - Backend Entry Point.

Run locally with:
    uvicorn main:app --reload

Swagger UI docs auto-generated at:  http://127.0.0.1:8000/docs
ReDoc docs auto-generated at:       http://127.0.0.1:8000/redoc
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.config import settings
from app.database import Base, engine
from app.routers import auth, mentors, doubts, youtube, resources, chatbot

# ---------------------------------------------------------------------------
# Create DB tables (for SQLite/dev; use Alembic migrations in production)
# ---------------------------------------------------------------------------
Base.metadata.create_all(bind=engine)

# ---------------------------------------------------------------------------
# FastAPI app instance
# ---------------------------------------------------------------------------
app = FastAPI(
    title="AI Tutor Backend API",
    description=(
        "Backend service for a Primary School (Class 1-5) AI Tutor Web App. "
        "Covers auth, mentor/doubt-solver system, YouTube lecture search, "
        "content/notes management, and a Gemini-powered AI tutor chatbot "
        "across Math, Science, English, and Hindi."
    ),
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Global exception handlers (consistent error JSON shape)
# ---------------------------------------------------------------------------

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": "Validation error", "errors": exc.errors()},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": f"An unexpected server error occurred: {exc}"},
    )


# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(auth.router)
app.include_router(mentors.router)
app.include_router(doubts.router)
app.include_router(youtube.router)
app.include_router(resources.router)
app.include_router(chatbot.router)


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "AI Tutor Backend", "version": "1.0.0"}
