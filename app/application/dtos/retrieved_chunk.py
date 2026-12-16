
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class RetrievedChunk:

    content: str
    document_id: UUID
    filename: str
    page_number: int | None = None
    relevance_score: float | None = None
