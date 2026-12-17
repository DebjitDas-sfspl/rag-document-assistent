
from fastapi import Depends
from sqlalchemy.orm import Session

from app.api.dependencies.database import get_db_session
from app.application.ports.document_repository import DocumentRepository
from app.adapters.persistence.sqlalchemy_document_repository import (
    SQLAlchemyDocumentRepository
)


def get_document_repository(
    session: Session = Depends(get_db_session)
) -> DocumentRepository:

    return SQLAlchemyDocumentRepository(session)

