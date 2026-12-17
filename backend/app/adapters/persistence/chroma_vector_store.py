
from uuid import UUID

import chromadb

from app.application.dtos.document_chunk import DocumentChunk
from app.application.dtos.retrieved_chunk import RetrievedChunk
from app.application.ports.vector_store import VectorStore


class ChromaVectorStore(VectorStore):

    def __init__(
        self,
        persist_directory: str,
        collection_name: str = "documents"
    ):
        self.client = chromadb.PersistentClient(
            path=persist_directory
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name
        )

    def add_chunks(
        self,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]]
    ) -> None:

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks and embeddings must match"
            )

        if not chunks:
            return

        self.collection.upsert(
            ids=[
                f"{chunk.document_id}_{chunk.chunk_index}"
                for chunk in chunks
            ],
            documents=[
                chunk.content
                for chunk in chunks
            ],
            embeddings=embeddings,
            metadatas=[
                {
                    "document_id": str(chunk.document_id),
                    "filename": chunk.filename,
                    "page_number": chunk.page_number,
                    "chunk_index": chunk.chunk_index
                }
                for chunk in chunks
            ]
        )

    def search(
        self,
        query_embedding: list[float],
        top_k: int
    ) -> list[RetrievedChunk]:

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        if self.collection.count() == 0:
            return []

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        retrieved_chunks = []

        for content, metadata in zip(
            results["documents"][0],
            results["metadatas"][0]
        ):
            retrieved_chunks.append(
                RetrievedChunk(
                    content=content,
                    document_id=UUID(metadata["document_id"]),
                    filename=metadata["filename"],
                    page_number=metadata["page_number"]
                )
            )

        return retrieved_chunks


    def delete_by_document_id(
        self,
        document_id: UUID
    ) -> None:

        self.collection.delete(
            where={
                "document_id": str(document_id)
            }
        )
