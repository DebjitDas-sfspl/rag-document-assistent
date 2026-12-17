from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies.question import (
    get_ask_question_use_case
)

from app.api.schemas.question import QuestionRequest

from app.api.schemas.answer import (
    AnswerResponseSchema,
    RetrievedChunkResponse
)

from app.application.use_cases.ask_question import (
    AskQuestionUseCase
)


router = APIRouter(
    prefix="/api/v1/questions",
    tags=["Questions"]
)


@router.post("/", response_model=AnswerResponseSchema)
def ask_question(
    request: QuestionRequest,
    use_case: AskQuestionUseCase = Depends(
        get_ask_question_use_case
    )
):
    try:
        result = use_case.execute(request.question)

        return AnswerResponseSchema(
            answer=result.answer,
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
        