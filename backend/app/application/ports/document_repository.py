
from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.document import Document


class DocumentRepository(ABC):

    @abstractmethod
    def save(self, document: Document) -> Document:
        pass

    @abstractmethod
    def get_by_id(self, document_id: UUID) -> Document | None:
        pass

    @abstractmethod
    def get_all(self) -> list[Document]:
        pass

    @abstractmethod
    def delete(self, document_id: UUID) -> bool:
        pass
