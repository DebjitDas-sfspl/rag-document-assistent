
from app.application.dtos.answer_response import (
    AnswerResponse
)

from app.application.ports.document_retriever import (
    DocumentRetriever
)

from app.application.ports.answer_generator import (
    AnswerGenerator
)


class AskQuestionUseCase:

    def __init__(
        self,
        retriever: DocumentRetriever,
        answer_generator: AnswerGenerator
    ):
        self.retriever = retriever
        self.answer_generator = answer_generator

    def execute(self, question: str, conversation_history: str= "") -> AnswerResponse:

        if not question or not question.strip():
            raise ValueError("Question cannot be empty")

        retrieved_chunks = self.retriever.retrieve(
            query=question,
            top_k=4
        )

        if not retrieved_chunks:
            return AnswerResponse(
                answer="I couldn't find relevant information in the uploaded documents.",
                sources=[]
            )

        answer = self.answer_generator.generate(
            question=question,
            context=retrieved_chunks,
            conversation_history=conversation_history
        )

        return AnswerResponse(
            answer=answer,
            sources=retrieved_chunks
        )
