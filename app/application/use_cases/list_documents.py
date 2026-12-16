
from app.domain.entities.document import Document

from app.application.ports.document_repository import (
    DocumentRepository
)


class ListDocumentsUseCase:

    def __init__(self, repository: DocumentRepository):
        self.repository = repository

    def execute(self) -> list[Document]:

        return self.repository.get_all()
