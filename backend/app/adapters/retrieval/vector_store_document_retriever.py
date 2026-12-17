
from app.application.ports.document_retriever import (
    DocumentRetriever
)
from app.application.ports.embedding_generator import (
    EmbeddingGenerator
)
from app.application.ports.vector_store import (
    VectorStore
)


class VectorStoreDocumentRetriever(DocumentRetriever):

    def __init__(
        self,
        embedding_generator: EmbeddingGenerator,
        vector_store: VectorStore
    ):
        self.embedding_generator = embedding_generator
        self.vector_store = vector_store

    def retrieve(
        self,
        query: str,
        top_k: int = 4
    ):

        if not query or not query.strip():
            raise ValueError("Query cannot be empty")

        query_embedding = self.embedding_generator.embed_query(
            query
        )

        return self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k
        )
