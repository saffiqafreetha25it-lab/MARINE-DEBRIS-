import os
from pathlib import Path
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent

class Settings(BaseModel):
    PROJECT_NAME: str = "Marine Debris Detection API"
    VERSION: str = "1.0.0"
    API_PREFIX: str = ""

    # Model Configuration
    MODEL_PATH: Path = BASE_DIR / "models" / "marine_detector.pt"
    FALLBACK_MODEL_PATH: Path = BASE_DIR.parent / "ai model" / "marine_detector.pt"
    MODEL_CONFIDENCE_THRESHOLD: float = float(os.getenv("MODEL_CONFIDENCE_THRESHOLD", "0.15"))
    MODEL_IOU_THRESHOLD: float = float(os.getenv("MODEL_IOU_THRESHOLD", "0.45"))

    # Sonar Image Gatekeeper Validation Configuration
    SONAR_VALIDATION_THRESHOLD: float = float(os.getenv("SONAR_VALIDATION_THRESHOLD", "0.60"))

    # Shadow Validation Configuration
    SHADOW_VALIDATION_DEFAULT: bool = False
    SHADOW_SCORE_THRESHOLD: float = float(os.getenv("SHADOW_SCORE_THRESHOLD", "0.50"))
    SHADOW_WEIGHT_AI: float = float(os.getenv("SHADOW_WEIGHT_AI", "0.65"))
    SHADOW_WEIGHT_SHADOW: float = float(os.getenv("SHADOW_WEIGHT_SHADOW", "0.35"))

    # Upload & File Limits
    MAX_IMAGE_SIZE_MB: int = int(os.getenv("MAX_IMAGE_SIZE_MB", "25"))
    ALLOWED_IMAGE_EXTENSIONS: list[str] = [".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"]
    UPLOADS_DIR: Path = BACKEND_DIR / "uploads"

    # CORS Configuration
    CORS_ORIGINS: list[str] = [
        origin.strip() for origin in os.getenv("CORS_ORIGINS", "*").split(",")
    ]

settings = Settings()
os.makedirs(settings.UPLOADS_DIR, exist_ok=True)
