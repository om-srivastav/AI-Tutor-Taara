"""
routers/youtube.py
-------------------
GET /api/youtube/search -> search kid-safe educational YouTube videos
"""

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas import YouTubeSearchResponse
from app.youtube_service import search_educational_videos, YouTubeServiceError

router = APIRouter(prefix="/api/youtube", tags=["YouTube Lectures"])


@router.get("/search", response_model=YouTubeSearchResponse)
def search_youtube_lectures(
    student_class: int = Query(..., ge=1, le=5, description="Class of the student, 1-5"),
    subject: str = Query(..., description="Subject, e.g. Mathematics, Science, English, Hindi"),
    chapter_topic: str = Query(..., min_length=2, description="Chapter or topic, e.g. 'Plant Life'"),
    max_results: int = Query(default=8, ge=1, le=25),
):
    """
    Searches YouTube for animated / kid-friendly educational videos matching
    the given class, subject, and chapter topic. Always applies safeSearch=strict.
    """
    try:
        result = search_educational_videos(
            student_class=student_class,
            subject=subject,
            chapter_topic=chapter_topic,
            max_results=max_results,
        )
        return result
    except YouTubeServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error while searching YouTube: {exc}",
        )
