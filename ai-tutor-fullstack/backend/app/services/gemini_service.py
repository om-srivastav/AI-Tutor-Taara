"""
services/gemini_service.py
---------------------------
Thin, reusable service layer around Google's Gemini API.

Design notes:
- Reads GEMINI_API_KEY from environment via app.config.settings (never hardcoded).
- Uses the current unified `google-genai` SDK (NOT the deprecated
  `google-generativeai` package) targeting the "gemini-2.5-flash" model.
- Enforces a hard request timeout so a hung upstream call can't hang the
  FastAPI worker indefinitely.
- All failure modes (missing key, timeout, network error, empty/blocked
  response) are normalized into GeminiServiceError so the router layer can
  translate them into consistent HTTP status codes, mirroring the existing
  youtube_service.py pattern already used in this codebase.
- System instruction keeps answers scoped to a Class 1-5 tutoring context,
  consistent with the rest of the app's child-safety posture (kid-safe
  YouTube search, simple language, etc.).
"""

from google import genai
from google.genai import types
from google.genai.errors import APIError, ClientError, ServerError

from app.config import settings

GEMINI_MODEL = "gemini-2.5-flash"
REQUEST_TIMEOUT_MS = 20_000  # 20s hard timeout on the Gemini call

SYSTEM_INSTRUCTION = (
    "You are Tara, a friendly AI tutor for primary school students (Class 1-5) "
    "studying Mathematics, Science, English, or Hindi. Explain concepts in "
    "simple, age-appropriate language with short sentences. Be encouraging. "
    "Avoid complex jargon unless you explain it immediately in simple terms."
)


class GeminiServiceError(Exception):
    """Raised when the Gemini API call fails or returns an unusable response."""
    pass


_client: genai.Client | None = None


def _get_client() -> genai.Client:
    """
    Lazily builds a singleton genai.Client. Raises GeminiServiceError if the
    API key is missing, mirroring youtube_service's missing-key handling.
    """
    global _client
    if not settings.GEMINI_API_KEY:
        raise GeminiServiceError(
            "GEMINI_API_KEY is not configured. Set it in your .env file."
        )
    if _client is None:
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


def ask_gemini(message: str) -> str:
    """
    Sends a single user message to Gemini 2.5 Flash and returns the plain
    text response.

    Raises:
        GeminiServiceError: on missing config, timeout, network/API failure,
                             or an empty/blocked response.
    """
    if not message or not message.strip():
        raise GeminiServiceError("Message must not be empty.")

    client = _get_client()

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=message,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS),
            ),
        )
    except ClientError as exc:
        # 4xx from Gemini: bad request, invalid key, quota, etc.
        raise GeminiServiceError(f"Gemini rejected the request: {exc}") from exc
    except ServerError as exc:
        # 5xx from Gemini: transient upstream failure.
        raise GeminiServiceError(f"Gemini service is currently unavailable: {exc}") from exc
    except APIError as exc:
        raise GeminiServiceError(f"Gemini API error: {exc}") from exc
    except Exception as exc:
        # Covers timeouts and any transport-level failure not caught above.
        raise GeminiServiceError(f"Failed to reach Gemini API: {exc}") from exc

    text = getattr(response, "text", None)
    if not text:
        raise GeminiServiceError("Gemini returned an empty or blocked response.")

    return text.strip()
