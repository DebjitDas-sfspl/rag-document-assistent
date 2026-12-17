
from app.infrastructure.database import Base, engine

# Import the model so SQLAlchemy knows about the documents table.
from app.adapters.persistence.document_model import DocumentModel


def create_tables() -> None:
    Base.metadata.create_all(bind=engine)
