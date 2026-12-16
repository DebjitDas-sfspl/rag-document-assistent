
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4
from app.domain.value_objects.document_content_type import (DocumentContentType)
from app.domain.value_objects.file_size import FileSize

class DocumentStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Document:

    id: UUID
    filename: str
    file_path: str
    file_size: FileSize
    content_type: DocumentContentType
    status: DocumentStatus
    uploaded_at: datetime

    @classmethod
    def create(
        cls,
        filename: str,
        file_path: str,
        file_size: FileSize,
        content_type: DocumentContentType
    ):
        return cls(
            id=uuid4(),
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            content_type=content_type,
            status=DocumentStatus.PENDING,
            uploaded_at=datetime.now(timezone.utc)
        )

    def mark_as_processing(self):
        self.status = DocumentStatus.PROCESSING

    def mark_as_completed(self):
        self.status = DocumentStatus.COMPLETED

    def mark_as_failed(self):
        self.status = DocumentStatus.FAILED

    
    def __post_init__(self):
        if not self.filename or not self.filename.strip():
            raise ValueError("Filename cannot be empty")

        if not self.file_path or not self.file_path.strip():
            raise ValueError("File path cannot be empty")

        if not isinstance(self.file_size, FileSize):
            raise ValueError("File size must be a FileSize object")

        if not isinstance(self.content_type, DocumentContentType):
            raise ValueError(
                "Content type must be a DocumentContentType object"
            )
