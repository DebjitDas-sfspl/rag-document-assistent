from pydantic import BaseModel

from app.api.schemas.answer import (
    RetrievedChunkResponse
)


class VoiceQuestionResponseSchema(BaseModel):

    transcript: str
    answer: str
    audio_base64: str
    sources: list[RetrievedChunkResponse]