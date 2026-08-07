"""
youtube_service.py
-------------------
Wraps the YouTube Data API v3 `search.list` endpoint to find kid-safe,
educational lecture videos for primary school students.

Design notes:
- `safeSearch=strict` is always enforced -- non-negotiable for primary kids.
- The query string is auto-constructed to bias results toward animated /
  explainer content aimed at children rather than generic adult tutorials.
- `videoEmbeddable=true` ensures the returned videos can actually be
  embedded in the frontend player.
- All network errors are caught and re-raised as clear exceptions so the
  API layer (routers/youtube.py) can translate them into proper HTTP codes.
"""

from typing import List, Dict

import requests

from app.config import settings

YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"


class YouTubeServiceError(Exception):
    """Raised when the YouTube API call fails or returns an unexpected response."""
    pass


def _build_kid_friendly_query(student_class: int, subject: str, chapter_topic: str) -> str:
    """
    Builds a search query string biased toward child-friendly educational content.
    Example: "Class 3 Science Plant Life animated video for kids"
    """
    return f"Class {student_class} {subject} {chapter_topic} animated video for kids explanation"


def search_educational_videos(
    student_class: int,
    subject: str,
    chapter_topic: str,
    max_results: int = 8,
) -> Dict:
    """
    Calls the YouTube Data API v3 to search for educational videos suitable
    for the given class, subject, and chapter/topic.

    Returns a dict: {"query_used": str, "results": [ {...video...}, ... ]}
    Raises YouTubeServiceError on any failure (missing key, network error, bad response).
    """
    if not settings.YOUTUBE_API_KEY:
        raise YouTubeServiceError(
            "YOUTUBE_API_KEY is not configured. Set it in your .env file."
        )

    query = _build_kid_friendly_query(student_class, subject, chapter_topic)

    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": max(1, min(max_results, 25)),  # clamp to a sane range
        "safeSearch": "strict",          # mandatory for primary-school audience
        "videoEmbeddable": "true",       # only videos that can be embedded in our player
        "relevanceLanguage": "en",
        "key": settings.YOUTUBE_API_KEY,
    }

    try:
        response = requests.get(YOUTUBE_SEARCH_URL, params=params, timeout=10)
    except requests.RequestException as exc:
        raise YouTubeServiceError(f"Failed to reach YouTube API: {exc}") from exc

    if response.status_code != 200:
        raise YouTubeServiceError(
            f"YouTube API returned status {response.status_code}: {response.text[:300]}"
        )

    data = response.json()
    items = data.get("items", [])

    results: List[Dict] = []
    for item in items:
        video_id = item.get("id", {}).get("videoId")
        snippet = item.get("snippet", {})
        if not video_id:
            continue

        thumbnails = snippet.get("thumbnails", {})
        thumbnail_url = (
            thumbnails.get("high", {}).get("url")
            or thumbnails.get("medium", {}).get("url")
            or thumbnails.get("default", {}).get("url", "")
        )

        results.append(
            {
                "video_id": video_id,
                "title": snippet.get("title", ""),
                "thumbnail_url": thumbnail_url,
                "channel_title": snippet.get("channelTitle", ""),
                "embed_url": f"https://www.youtube.com/embed/{video_id}",
                "description": snippet.get("description", ""),
            }
        )

    return {"query_used": query, "results": results}
