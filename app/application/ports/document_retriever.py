
from abc import ABC, abstractmethod

from app.application.dtos.retrieved_chunk import (
    RetrievedChunk
)


class DocumentRetriever(ABC):

    @abstractmethod
    def retrieve(
        self,
        query: str,
        top_k: int = 4
    ) -> list[RetrievedChunk]:
        pass
