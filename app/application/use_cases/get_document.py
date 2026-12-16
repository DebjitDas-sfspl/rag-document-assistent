
from uuid import UUID

from app.domain.entities.document import Document
from app.domain.exceptions.document_exceptions import (
    DocumentNotFoundException
)

from app.application.ports.document_repository import (
    DocumentRepository
)


class GetDocumentUseCase:

    def __init__(self, repository: DocumentRepository):
        self.repository = repository

    def execute(self, document_id: UUID) -> Document:

        document = self.repository.get_by_id(document_id)

        if document is None:
            raise DocumentNotFoundException(
                f"Document with ID {document_id} not found"
            )

        return document
