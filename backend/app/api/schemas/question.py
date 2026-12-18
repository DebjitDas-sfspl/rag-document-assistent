from pydantic import BaseModel, Field
from uuid import uuid4


class QuestionRequest(BaseModel):
    question: str = Field(
        min_length=1,
        description="Question to ask about uploaded documents"
    )

    conversation_id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique ID for the conversation"
    )