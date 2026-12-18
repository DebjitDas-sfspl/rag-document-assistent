from uuid import UUID

from pydantic import BaseModel


class RetrievedChunkResponse(BaseModel):
    content: str
    document_id: UUID
    filename: str
    page_number: int | None = None
    relevance_score: float | None = None


class AnswerResponseSchema(BaseModel):
    answer: str
    conversation_id: str
    sources: list[RetrievedChunkResponse]
    