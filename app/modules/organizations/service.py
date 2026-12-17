from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.organizations.repository import OrganizationRepository
from app.modules.organizations.schema import OrganizationCreate, OrganizationResponse
from app.modules.organizations.models import OrganizationMemberModel, OrganizationModel

class OrganizationService:
    def __init__(self, session: Session) -> None:
        self.repository = OrganizationRepository(session)

    def create_organization(self, org_in: OrganizationCreate, owner_id: int) -> OrganizationResponse:
        existing = self.repository.get_by_slug(org_in.slug)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Organization with this slug already exists"
            )
        try:
            org = self.repository.create(org_in, owner_id)
        except IntegrityError as exc:
            self.repository.session.rollback()
            if self.repository.get_by_slug(org_in.slug) is None:
                raise
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Organization with this slug already exists",
            ) from exc
        return OrganizationResponse.model_validate(org)


def require_organization_membership(session: Session, organization_id: int, user_id: int) -> None:
    membership = (
        session.query(OrganizationMemberModel.id)
        .join(OrganizationModel, OrganizationModel.id == OrganizationMemberModel.organization_id)
        .filter(
            OrganizationMemberModel.organization_id == organization_id,
            OrganizationMemberModel.user_id == user_id,
            OrganizationModel.is_active.is_(True),
        )
        .first()
    )
    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Organization access denied",
        )
