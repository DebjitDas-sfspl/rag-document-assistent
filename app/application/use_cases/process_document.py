
from uuid import UUID

from app.domain.entities.document import Document
from app.domain.exceptions.document_exceptions import (
    DocumentNotFoundException
)

from app.application.ports.document_repository import (
    DocumentRepository
)

from app.application.ports.document_processor import (
    DocumentProcessor
)


class ProcessDocumentUseCase:

    def __init__(
        self,
        repository: DocumentRepository,
        processor: DocumentProcessor
    ):
        self.repository = repository
        self.processor = processor

    def execute(self, document_id: UUID) -> int:

        document = self.repository.get_by_id(document_id)

        if document is None:
            raise DocumentNotFoundException(
                f"Document with ID {document_id} not found"
            )

        document.mark_as_processing()
        self.repository.save(document)

        try:
            chunk_count = self.processor.process(
                document_id=document.id,
                file_path=document.file_path
            )

            document.mark_as_completed()
            self.repository.save(document)

            return chunk_count

        except Exception:
            document.mark_as_failed()
            self.repository.save(document)
            raise
