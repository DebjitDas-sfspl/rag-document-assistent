from app.adapters.ai.gemini_embedding_adapter import (
    GeminiEmbeddingAdapter
)
from app.adapters.ai.gemini_answer_generator import (
    GeminiAnswerGenerator
)
from app.adapters.persistence.chroma_vector_store import (
    ChromaVectorStore
)
from app.adapters.retrieval.vector_store_document_retriever import (
    VectorStoreDocumentRetriever
)

from app.application.use_cases.ask_question import (
    AskQuestionUseCase
)

from app.infrastructure.ai.gemini_client import (
    create_gemini_client
)

from fastapi import Request, Depends

from app.infrastructure.memory.conversation_memory_service import (
    ConversationMemoryService
)

from app.infrastructure.settings import settings


def get_ask_question_use_case() -> AskQuestionUseCase:

    client = create_gemini_client()

    embedding_generator = GeminiEmbeddingAdapter(client)

    vector_store = ChromaVectorStore(
        persist_directory=settings.CHROMA_PERSIST_DIRECTORY,
        collection_name=settings.CHROMA_COLLECTION_NAME
    )

    retriever = VectorStoreDocumentRetriever(
        embedding_generator=embedding_generator,
        vector_store=vector_store
    )

    answer_generator = GeminiAnswerGenerator(client)

    return AskQuestionUseCase(
        retriever=retriever,
        answer_generator=answer_generator
    )

def get_conversation_memory_service(
    request: Request,
    ask_question_use_case: AskQuestionUseCase = Depends(
        get_ask_question_use_case
    )
) -> ConversationMemoryService:

    return ConversationMemoryService(
        checkpointer=request.app.state.conversation_checkpointer,
        ask_question_use_case=ask_question_use_case
    )