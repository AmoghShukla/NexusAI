from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import Database
from app.core.config import settings
from app.modules.organizations.schema import OrganizationCreate, OrganizationResponse
from app.modules.organizations.service import OrganizationService

router = APIRouter(prefix="/api/v1/organizations", tags=["organizations"])

def get_db() -> Session:
    db = Database(settings.database_url if hasattr(settings, "database_url") else "sqlite:///./nexus.db")
    with db.session() as session:
        yield session

def get_organization_service(session: Session = Depends(get_db)) -> OrganizationService:
    return OrganizationService(session)

@router.post("/", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    org_in: OrganizationCreate,
    service: OrganizationService = Depends(get_organization_service)
) -> OrganizationResponse:
    return service.create_organization(org_in)
