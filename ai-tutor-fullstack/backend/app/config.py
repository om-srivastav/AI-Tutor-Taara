"""
config.py
---------
Centralized application configuration.
Loads values from environment variables / .env file using pydantic-settings.
Import `settings` anywhere in the app instead of calling os.getenv() directly.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Database ---
    DATABASE_URL: str = "sqlite:///./tutor_app.db"

    # --- JWT Auth ---
    JWT_SECRET: str = "insecure-dev-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    # --- YouTube Data API v3 ---
    YOUTUBE_API_KEY: str = ""

    # --- Gemini AI Tutor Chatbot ---
    GEMINI_API_KEY: str = ""

    # --- CORS ---
    ALLOWED_ORIGINS: str = "*"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origins_list(self) -> list[str]:
        if self.ALLOWED_ORIGINS.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]


# Singleton settings instance used across the app
settings = Settings()
