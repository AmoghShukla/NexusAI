from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.modules.auth.models import UserModel
from app.modules.auth.schema import UserCreate

class AuthRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_email(self, email: str) -> UserModel | None:
        return self.session.query(UserModel).filter(UserModel.email == email).first()

    def create(self, user_in: UserCreate, hashed_password: str) -> UserModel:
        user = UserModel(email=user_in.email, hashed_password=hashed_password, is_active=True)
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user
