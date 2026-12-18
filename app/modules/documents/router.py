from fastapi import APIRouter, Depends, Path, Response, status
from sqlalchemy.orm import Session

from app.modules.auth.models import UserModel
from app.modules.auth.router import get_current_user, get_db
from app.modules.organizations.service import require_organization_membership
from app.modules.documents.schema import DocumentDetail, DocumentUploadRequest, DocumentResponse, DocumentSearchRequest, DocumentSearchResponse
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
    response: Response,
    payload: DocumentSearchRequest,
    service: DocumentService = Depends(get_document_service),
    user: UserModel = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> DocumentSearchResponse:
    require_organization_membership(session, payload.organization_id, user.id)
    results = service.search_documents(payload)
    response.headers["Cache-Control"] = "no-store"
    return results


@router.get("/organizations/{organization_id}/{document_id}", response_model=DocumentDetail)
def read_document(
    response: Response,
    organization_id: int = Path(gt=0),
    document_id: int = Path(gt=0),
    service: DocumentService = Depends(get_document_service),
    user: UserModel = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> DocumentDetail:
    require_organization_membership(session, organization_id, user.id)
    document = service.read_document(organization_id, document_id)
    response.headers["Cache-Control"] = "no-store"
    return document
