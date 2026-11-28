import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Ensure instance directory exists immediately
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "excuseiq-super-secure-dev-key-2026")
    
    # Use clean posix path for SQLite URL
    db_env = os.getenv("DATABASE_URL")
    if db_env and not db_env.startswith("sqlite:///instance"):
        # Fix Render legacy postgres:// schema prefix for SQLAlchemy 2.0+
        if db_env.startswith("postgres://"):
            db_env = db_env.replace("postgres://", "postgresql://", 1)
        SQLALCHEMY_DATABASE_URI = db_env
    else:
        db_path = (INSTANCE_DIR / "excuseiq.db").as_posix()
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_path}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # LLM API configuration (optional - fallback to offline rule engine)
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    AI_MODEL = os.getenv("AI_MODEL", "gemini-2.5-flash")
    
    # Admin credentials
    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
    
    # App Settings
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
