from pydantic import BaseModel
import os

class Settings(BaseModel):
    ENV: str = os.getenv("ENV", "dev")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./snapbeast.db")

    # Storage
    STORAGE_BACKEND: str = os.getenv("STORAGE_BACKEND", "local")  # local|s3
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    EXPORT_DIR: str = os.getenv("EXPORT_DIR", "./exports")

    # AI keys (stubs; wire to your provider)
    OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")

    # Free tier limits (set to unlimited by default)
    FREE_MAX_GENERATIONS_PER_DAY: int = int(os.getenv("FREE_MAX_GENERATIONS_PER_DAY", "999999"))
    
    # Image quality tiers (Image Edit API supports: low, medium, high, auto)
    FREE_IMAGE_QUALITY: str = os.getenv("FREE_IMAGE_QUALITY", "medium")
    PREMIUM_IMAGE_QUALITY: str = os.getenv("PREMIUM_IMAGE_QUALITY", "high")
    FREE_OUTPUT_SIZE: int = 512  # Free tier: resize to 512x512 after API call
    PREMIUM_OUTPUT_SIZE: int = 1024  # Premium tier: keep full 1024x1024

    # Payments / Merch (optional)
    STRIPE_SECRET_KEY: str | None = os.getenv("STRIPE_SECRET_KEY")
    STRIPE_WEBHOOK_SECRET: str | None = os.getenv("STRIPE_WEBHOOK_SECRET")
    PRINTFUL_API_KEY: str | None = os.getenv("PRINTFUL_API_KEY")
    PRINTIFY_API_KEY: str | None = os.getenv("PRINTIFY_API_KEY")

settings = Settings()
