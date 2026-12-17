
from google import genai
from google.genai import types

from app.application.ports.embedding_generator import (
    EmbeddingGenerator
)


class GeminiEmbeddingAdapter(EmbeddingGenerator):

    MODEL_NAME = "gemini-embedding-001"
    BATCH_SIZE = 250

    def __init__(self, client: genai.Client):
        self.client = client

    def embed_documents(
        self,
        texts: list[str]
    ) -> list[list[float]]:

        if not texts:
            return []

        embeddings = []

        for start in range(0, len(texts), self.BATCH_SIZE):

            batch = texts[start:start + self.BATCH_SIZE]

            response = self.client.models.embed_content(
                model=self.MODEL_NAME,
                contents=batch,
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_DOCUMENT"
                )
            )

            if not response.embeddings:
                raise RuntimeError(
                    "No document embeddings returned"
                )

            embeddings.extend(
                embedding.values
                for embedding in response.embeddings
            )

        return embeddings

    def embed_query(self, text: str) -> list[float]:

        response = self.client.models.embed_content(
            model=self.MODEL_NAME,
            contents=text,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_QUERY"
            )
        )

        if not response.embeddings:
            raise RuntimeError(
                "No query embedding returned"
            )

        return response.embeddings[0].values
