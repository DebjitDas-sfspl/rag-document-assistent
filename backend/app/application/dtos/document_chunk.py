
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class DocumentChunk:

    content: str
    document_id: UUID
    filename: str
    page_number: int
    chunk_index: int
