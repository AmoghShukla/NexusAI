from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.modules.auth.models import UserModel
from app.modules.auth.router import get_current_user, get_db
from app.modules.organizations.service import require_organization_membership
from app.modules.documents.schema import DocumentUploadRequest, DocumentResponse, DocumentSearchRequest, DocumentSearchResponse
from app.modules.documents.service import DocumentService

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])

def get_document_service(session: Session = Depends(get_db)) -> DocumentService:
    return DocumentService(session)

@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    payload: DocumentUploadRequest,
    service: DocumentService = Depends(get_document_service),
    user: UserModel = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> DocumentResponse:
    require_organization_membership(session, payload.organization_id, user.id)
    return service.ingest_document(payload)

@router.post("/search", response_model=DocumentSearchResponse, status_code=status.HTTP_200_OK)
async def search_documents(
    payload: DocumentSearchRequest,
    service: DocumentService = Depends(get_document_service),
    user: UserModel = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> DocumentSearchResponse:
    require_organization_membership(session, payload.organization_id, user.id)
    return service.search_documents(payload)
