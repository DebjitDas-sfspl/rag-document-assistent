from pathlib import Path

from fastapi import Depends

from app.adapters.ai.gemini_embedding_adapter import (
    GeminiEmbeddingAdapter
)
from app.adapters.document_processing.pdf_document_processor import (
    PDFDocumentProcessor
)
from app.adapters.document_processing.pdf_text_extractor import (
    PDFTextExtractor
)
from app.adapters.document_processing.text_chunker import (
    TextChunker
)
from app.adapters.persistence.chroma_vector_store import (
    ChromaVectorStore
)
from app.adapters.storage.local_document_storage import (
    LocalDocumentStorage
)

from app.api.dependencies.document_repository import (
    get_document_repository
)

from app.application.ports.document_repository import (
    DocumentRepository
)
from app.application.use_cases.upload_document import (
    UploadDocumentUseCase
)
from app.application.use_cases.process_document import (
    ProcessDocumentUseCase
)

from app.infrastructure.ai.gemini_client import (
    create_gemini_client
)
from app.infrastructure.settings import settings


def get_document_storage() -> LocalDocumentStorage:
    return LocalDocumentStorage(
        storage_directory=Path(settings.UPLOAD_DIRECTORY)
    )


def get_document_processor() -> PDFDocumentProcessor:
    client = create_gemini_client()

    embedding_generator = GeminiEmbeddingAdapter(client)

    vector_store = ChromaVectorStore(
        persist_directory=settings.CHROMA_PERSIST_DIRECTORY,
        collection_name=settings.CHROMA_COLLECTION_NAME
    )

    return PDFDocumentProcessor(
        extractor=PDFTextExtractor(),
        chunker=TextChunker(),
        embedding_generator=embedding_generator,
        vector_store=vector_store
    )


def get_upload_document_use_case(
    repository: DocumentRepository = Depends(get_document_repository)
) -> UploadDocumentUseCase:

    storage = get_document_storage()

    return UploadDocumentUseCase(
        repository=repository,
        storage=storage
    )


def get_process_document_use_case(
    repository: DocumentRepository = Depends(get_document_repository)
) -> ProcessDocumentUseCase:

    processor = get_document_processor()

    return ProcessDocumentUseCase(
        repository=repository,
        processor=processor
    )