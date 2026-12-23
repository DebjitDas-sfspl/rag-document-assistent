from app.application.dtos.answer_response import AnswerResponse
from app.application.use_cases.ask_question import AskQuestionUseCase


class RagKnowledgeBaseAdapter:
    """
    Connects the LiveKit voice agent to the existing RAG use case.

    This adapter does not implement retrieval or answer generation.
    It delegates those responsibilities to the existing RAG application.
    """

    def __init__(self, ask_question_use_case: AskQuestionUseCase):
        self.ask_question_use_case = ask_question_use_case

    def answer(
        self,
        question: str,
        conversation_history: str = ""
    ) -> AnswerResponse:

        return self.ask_question_use_case.execute(
            question=question,
            conversation_history=conversation_history
        )
