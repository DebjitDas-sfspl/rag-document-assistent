
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):


    GEMINI_API_KEY: str
    SARVAM_API_KEY: str

    DATABASE_URL: str = f"sqlite:///{PROJECT_ROOT / 'backend' / 'documents.db'}"

    CONVERSATION_DB_PATH: str = str(
        PROJECT_ROOT / "backend" / "conversation_memory.db"
    )

    CHROMA_PERSIST_DIRECTORY: str = str(
        PROJECT_ROOT / "backend" / "chroma_db"
    )

    CHROMA_COLLECTION_NAME: str = "documents"

    UPLOAD_DIRECTORY: str = str(
        PROJECT_ROOT / "backend" / "uploads"
    )

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    

settings = Settings()
