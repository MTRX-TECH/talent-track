"""
MTRX Animation Studio - Application Configuration
All provider model names, endpoints, rate limits, and paths are strictly externalized.
"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    # App Settings
    ENVIRONMENT: str = "development"
    PORT: int = 8000
    HOST: str = "127.0.0.1"  # Bound strictly to localhost for security
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"
    
    # Database
    DATABASE_URL: str = f"sqlite:///{BASE_DIR}/studio.db"
    STORAGE_PATH: str = str(BASE_DIR.parent / "storage")

    # AI Model Configurations (Configurable to 2026 standards)
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL_STORY: str = "gemini-2.0-flash"  # e.g. gemini-2.5-flash / gemini-3.x-flash

    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    HF_API_TOKEN: Optional[str] = None

    # Image Engine
    DEFAULT_IMAGE_PROVIDER: str = "pollinations"
    POLLINATIONS_API_KEY: Optional[str] = None
    POLLINATIONS_RATE_LIMIT_SECONDS: int = 15  # Token bucket spacing for free tier

    # Voice Engine
    DEFAULT_VOICE_PROVIDER: str = "piper"
    PIPER_MODEL_PATH: Optional[str] = None
    TAMIL_VOICE: str = "ta-IN-PallaviNeural"
    ENGLISH_VOICE: str = "en-US-ChristopherNeural"

    # Publishing Spikes & Platforms
    YOUTUBE_CLIENT_ID: Optional[str] = None
    YOUTUBE_CLIENT_SECRET: Optional[str] = None
    YOUTUBE_REDIRECT_URI: str = "http://localhost:8000/api/publish/youtube/callback"

    INSTAGRAM_APP_ID: Optional[str] = None
    INSTAGRAM_APP_SECRET: Optional[str] = None
    INSTAGRAM_ACCESS_TOKEN: Optional[str] = None
    INSTAGRAM_BUSINESS_ACCOUNT_ID: Optional[str] = None

    # FFmpeg Binaries (Auto-detected Gyan Winget paths)
    FFMPEG_BINARY_PATH: str = r"C:\Users\maran\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
    FFPROBE_BINARY_PATH: str = r"C:\Users\maran\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffprobe.exe"

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
