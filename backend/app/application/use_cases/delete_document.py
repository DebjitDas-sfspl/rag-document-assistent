
from uuid import UUID

from app.domain.exceptions.document_exceptions import (
    DocumentNotFoundException
)

from app.application.ports.document_repository import (
    DocumentRepository
)

from app.application.ports.document_storage import (
    DocumentStorage
)

from app.application.ports.document_processor import (
    DocumentProcessor
)


class DeleteDocumentUseCase:

    def __init__(
        self,
        repository: DocumentRepository,
        storage: DocumentStorage,
        processor: DocumentProcessor
    ):
        self.repository = repository
        self.storage = storage
        self.processor = processor

    def execute(self, document_id: UUID) -> None:

        document = self.repository.get_by_id(document_id)

        if document is None:
            raise DocumentNotFoundException(
                f"Document with ID {document_id} not found"
            )

        self.processor.delete_vectors(document.id)

        self.repository.delete(document.id)

        self.storage.delete(document.file_path)
