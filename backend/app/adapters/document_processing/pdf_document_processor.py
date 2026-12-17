
from uuid import UUID

from app.application.dtos.document_chunk import DocumentChunk
from app.application.ports.document_processor import DocumentProcessor
from app.application.ports.embedding_generator import EmbeddingGenerator
from app.application.ports.vector_store import VectorStore

from app.adapters.document_processing.pdf_text_extractor import (
    PDFTextExtractor
)
from app.adapters.document_processing.text_chunker import (
    TextChunker
)


class PDFDocumentProcessor(DocumentProcessor):

    def __init__(
        self,
        extractor: PDFTextExtractor,
        chunker: TextChunker,
        embedding_generator: EmbeddingGenerator,
        vector_store: VectorStore
    ):
        self.extractor = extractor
        self.chunker = chunker
        self.embedding_generator = embedding_generator
        self.vector_store = vector_store

    def process(
        self,
        document_id: UUID,
        file_path: str
    ) -> int:

        pages = self.extractor.extract(file_path)

        document_chunks = []
        chunk_index = 0

        for page_number, text in pages:

            chunks = self.chunker.split(text)

            for chunk_text in chunks:

                document_chunks.append(
                    DocumentChunk(
                        content=chunk_text,
                        document_id=document_id,
                        filename=file_path.split("/")[-1],
                        page_number=page_number,
                        chunk_index=chunk_index
                    )
                )

                chunk_index += 1

        if not document_chunks:
            return 0

        texts = [
            chunk.content
            for chunk in document_chunks
        ]

        embeddings = self.embedding_generator.embed_documents(texts)

        self.vector_store.add_chunks(
            chunks=document_chunks,
            embeddings=embeddings
        )

        return len(document_chunks)

    def delete_vectors(self, document_id: UUID) -> None:
        self.vector_store.delete_by_document_id(document_id)
