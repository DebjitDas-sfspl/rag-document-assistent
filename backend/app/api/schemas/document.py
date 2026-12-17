from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    id: UUID
    filename: str
    file_size: int
    content_type: str
    status: str
    uploaded_at: datetime
    chunks_created: int