
from dataclasses import dataclass

from app.application.dtos.retrieved_chunk import (
    RetrievedChunk
)


@dataclass(frozen=True)
class AnswerResponse:

    answer: str
    sources: list[RetrievedChunk]
