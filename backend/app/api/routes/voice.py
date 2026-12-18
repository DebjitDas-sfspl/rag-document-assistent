import base64

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)

from app.api.dependencies.voice import (
    get_ask_voice_question_use_case
)

from app.api.schemas.voice import (
    VoiceQuestionResponseSchema
)

from app.api.schemas.answer import (
    RetrievedChunkResponse
)

from app.application.use_cases.ask_voice_question import (
    AskVoiceQuestionUseCase
)


router = APIRouter(
    prefix="/api/v1/voice",
    tags=["Voice"]
)


@router.post("/ask", response_model=VoiceQuestionResponseSchema)
async def ask_voice_question(
    audio: UploadFile = File(...),
    language_code: str = Form("en-IN"),
    use_case: AskVoiceQuestionUseCase = Depends(
        get_ask_voice_question_use_case
    )
):

    try:
        audio_bytes = await audio.read()

        if not audio_bytes:
            raise HTTPException(
                status_code=400,
                detail="Audio file cannot be empty"
            )

        result = use_case.execute(
            audio=audio_bytes,
            filename=audio.filename or "recording.wav",
            language_code=language_code
        )

        return VoiceQuestionResponseSchema(
            transcript=result["transcript"],
            answer=result["answer"],
            audio_base64=base64.b64encode(
                result["audio"]
            ).decode("utf-8"),
            sources=[
                RetrievedChunkResponse(
                    content=source.content,
                    document_id=source.document_id,
                    filename=source.filename,
                    page_number=source.page_number,
                    relevance_score=source.relevance_score
                )
                for source in result["sources"]
            ]
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )