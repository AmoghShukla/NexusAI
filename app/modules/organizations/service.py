from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.modules.organizations.repository import OrganizationRepository
from app.modules.organizations.schema import OrganizationCreate, OrganizationResponse
from app.modules.organizations.models import OrganizationModel

class OrganizationService:
    def __init__(self, session: Session) -> None:
        self.repository = OrganizationRepository(session)

    def create_organization(self, org_in: OrganizationCreate) -> OrganizationResponse:
        existing = self.repository.get_by_slug(org_in.slug)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Organization with this slug already exists"
            )
        org = self.repository.create(org_in)
        return OrganizationResponse.model_validate(org)
