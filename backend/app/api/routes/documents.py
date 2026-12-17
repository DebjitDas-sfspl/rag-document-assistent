from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile
)

from app.api.dependencies.document_processing import (
    get_upload_document_use_case,
    get_process_document_use_case
)

from app.api.dependencies.document_repository import (
    get_document_repository
)

from app.api.schemas.document import DocumentUploadResponse

from app.application.ports.document_repository import (
    DocumentRepository
)

from app.application.use_cases.upload_document import (
    UploadDocumentUseCase
)

from app.application.use_cases.process_document import (
    ProcessDocumentUseCase
)


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"]
)


@router.post("/upload", response_model=DocumentUploadResponse)
def upload_document(
    file: UploadFile = File(...),
    upload_use_case: UploadDocumentUseCase = Depends(
        get_upload_document_use_case
    ),
    process_use_case: ProcessDocumentUseCase = Depends(
        get_process_document_use_case
    ),
    repository: DocumentRepository = Depends(
        get_document_repository
    )
):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    try:
        file_content = file.file.read()

        document = upload_use_case.execute(
            file_content=file_content,
            filename=file.filename or "uploaded.pdf",
            content_type=file.content_type
        )

        chunks_created = process_use_case.execute(
            document_id=document.id
        )

        processed_document = repository.get_by_id(document.id)

        return DocumentUploadResponse(
            id=processed_document.id,
            filename=processed_document.filename,
            file_size=processed_document.file_size.bytes,
            content_type=processed_document.content_type.value,
            status=processed_document.status.value,
            uploaded_at=processed_document.uploaded_at,
            chunks_created=chunks_created
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )