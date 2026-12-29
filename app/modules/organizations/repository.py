from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.modules.organizations.models import OrganizationModel, OrganizationMemberModel
from app.modules.organizations.schema import OrganizationCreate

class OrganizationRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_slug(self, slug: str) -> OrganizationModel | None:
        return self.session.query(OrganizationModel).filter(OrganizationModel.slug == slug).first()

    def create(self, org_in: OrganizationCreate, owner_id: int) -> OrganizationModel:
        org = OrganizationModel(name=org_in.name, slug=org_in.slug, is_active=True)
        self.session.add(org)
        self.session.flush()
        self.session.add(OrganizationMemberModel(organization_id=org.id, user_id=owner_id, role="owner"))
        self.session.commit()
        self.session.refresh(org)
        return org

    def add_member(self, org_id: int, user_id: int, role: str = "member") -> OrganizationMemberModel:
        member = OrganizationMemberModel(organization_id=org_id, user_id=user_id, role=role)
        self.session.add(member)
        self.session.commit()
        self.session.refresh(member)
        return member
