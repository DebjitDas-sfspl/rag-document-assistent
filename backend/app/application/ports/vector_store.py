
from abc import ABC, abstractmethod
from uuid import UUID

from app.application.dtos.document_chunk import DocumentChunk
from app.application.dtos.retrieved_chunk import RetrievedChunk


class VectorStore(ABC):

    @abstractmethod
    def add_chunks(
        self,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]]
    ) -> None:
        pass

    @abstractmethod
    def search(
        self,
        query_embedding: list[float],
        top_k: int
    ) -> list[RetrievedChunk]:
        pass

    @abstractmethod
    def delete_by_document_id(
        self,
        document_id: UUID
    ) -> None:
        pass
