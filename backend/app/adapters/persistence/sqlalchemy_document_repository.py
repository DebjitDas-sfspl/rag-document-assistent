
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.application.ports.document_repository import DocumentRepository
from app.adapters.persistence.document_model import DocumentModel

from app.domain.entities.document import Document, DocumentStatus
from app.domain.value_objects.file_size import FileSize
from app.domain.value_objects.document_content_type import DocumentContentType


class SQLAlchemyDocumentRepository(DocumentRepository):

    def __init__(self, session: Session):
        self.session = session

    def _to_domain(self, model: DocumentModel) -> Document:
        return Document(
            id=UUID(model.id),
            filename=model.filename,
            file_path=model.file_path,
            file_size=FileSize(model.file_size),
            content_type=DocumentContentType(model.content_type),
            status=DocumentStatus(model.status),
            uploaded_at=model.uploaded_at
        )

    def save(self, document: Document) -> Document:

        model = self.session.get(
            DocumentModel,
            str(document.id)
        )

        if model is None:
            model = DocumentModel(id=str(document.id))
            self.session.add(model)

        model.filename = document.filename
        model.file_path = document.file_path
        model.file_size = document.file_size.bytes
        model.content_type = document.content_type.value
        model.status = document.status.value
        model.uploaded_at = document.uploaded_at

        try:
            self.session.commit()
            self.session.refresh(model)
        except Exception:
            self.session.rollback()
            raise

        return self._to_domain(model)

    def get_by_id(self, document_id: UUID) -> Document | None:

        model = self.session.get(
            DocumentModel,
            str(document_id)
        )

        if model is None:
            return None

        return self._to_domain(model)

    def get_all(self) -> list[Document]:

        statement = select(DocumentModel).order_by(
            DocumentModel.uploaded_at.desc()
        )

        models = self.session.scalars(statement).all()

        return [
            self._to_domain(model)
            for model in models
        ]

    def delete(self, document_id: UUID) -> bool:

        model = self.session.get(
            DocumentModel,
            str(document_id)
        )

        if model is None:
            return False

        try:
            self.session.delete(model)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

        return True
