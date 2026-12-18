
from abc import ABC, abstractmethod

from app.application.dtos.retrieved_chunk import (
    RetrievedChunk
)


class AnswerGenerator(ABC):

    @abstractmethod
    def generate(
        self,
        question: str,
        context: list[RetrievedChunk],
        conversation_history: str=""
    ) -> str:
        pass
