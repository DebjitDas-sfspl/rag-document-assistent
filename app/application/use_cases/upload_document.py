
from app.domain.entities.document import Document
from app.domain.value_objects.file_size import FileSize
from app.domain.value_objects.document_content_type import (
    DocumentContentType
)

from app.application.ports.document_repository import (
    DocumentRepository
)

from app.application.ports.document_storage import (
    DocumentStorage
)


class UploadDocumentUseCase:

    def __init__(
        self,
        repository: DocumentRepository,
        storage: DocumentStorage
    ):
        self.repository = repository
        self.storage = storage

    def execute(
        self,
        file_content: bytes,
        filename: str,
        content_type: str
    ) -> Document:

        file_size = FileSize(len(file_content))

        document_content_type = DocumentContentType(
            content_type
        )

        file_path = self.storage.save(
            file_content=file_content,
            filename=filename
        )

        document = Document.create(
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            content_type=document_content_type
        )

        return self.repository.save(document)
