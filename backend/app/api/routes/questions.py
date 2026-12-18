from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies.question import (
    get_conversation_memory_service
)

from app.api.schemas.question import QuestionRequest

from app.api.schemas.answer import (
    AnswerResponseSchema,
    RetrievedChunkResponse
)

from app.infrastructure.memory.conversation_memory_service import (
    ConversationMemoryService
)


router = APIRouter(
    prefix="/api/v1/questions",
    tags=["Questions"]
)


@router.post("/", response_model=AnswerResponseSchema)
def ask_question(
    request: QuestionRequest,
    memory_service: ConversationMemoryService = Depends(
        get_conversation_memory_service
    )
):

    try:
        result = memory_service.ask(
            question=request.question,
            conversation_id=request.conversation_id
        )

        return AnswerResponseSchema(
            answer=result.answer,
            conversation_id=request.conversation_id,
            sources=[
                RetrievedChunkResponse(
                    content=source.content,
                    document_id=source.document_id,
                    filename=source.filename,
                    page_number=source.page_number,
                    relevance_score=source.relevance_score
                )
                for source in result.sources
            ]
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )