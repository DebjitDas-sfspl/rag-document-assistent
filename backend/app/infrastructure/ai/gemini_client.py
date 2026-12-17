
from google import genai

from app.infrastructure.settings import settings


def create_gemini_client() -> genai.Client:

    return genai.Client(
        api_key=settings.GEMINI_API_KEY
    )
