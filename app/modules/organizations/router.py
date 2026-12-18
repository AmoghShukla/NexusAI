from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.modules.auth.models import UserModel
from app.modules.auth.router import get_current_user, get_db
from app.modules.organizations.schema import OrganizationCreate, OrganizationResponse
from app.modules.organizations.service import OrganizationService

router = APIRouter(prefix="/api/v1/organizations", tags=["organizations"])

def get_organization_service(session: Session = Depends(get_db)) -> OrganizationService:
    return OrganizationService(session)

@router.post("/", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    org_in: OrganizationCreate,
    service: OrganizationService = Depends(get_organization_service),
    user: UserModel = Depends(get_current_user),
) -> OrganizationResponse:
    return service.create_organization(org_in, user.id)
