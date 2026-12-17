
from abc import ABC, abstractmethod
from uuid import UUID


class DocumentProcessor(ABC):

    @abstractmethod
    def process(
        self,
        document_id: UUID,
        file_path: str
    ) -> int:
        pass

    @abstractmethod
    def delete_vectors(self, document_id: UUID) -> None:
        pass
