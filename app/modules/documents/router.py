from fastapi import APIRouter, Depends, status
from app.modules.documents.schema import DocumentUploadRequest, DocumentResponse, DocumentSearchRequest, DocumentSearchResponse
from app.modules.documents.service import DocumentService

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])

def get_document_service() -> DocumentService:
    return DocumentService()

@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    payload: DocumentUploadRequest,
    service: DocumentService = Depends(get_document_service)
) -> DocumentResponse:
    return service.ingest_document(payload)

@router.post("/search", response_model=DocumentSearchResponse, status_code=status.HTTP_200_OK)
async def search_documents(
    payload: DocumentSearchRequest,
    service: DocumentService = Depends(get_document_service)
) -> DocumentSearchResponse:
    return service.search_documents(payload)
