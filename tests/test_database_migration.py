import pytest
from sqlalchemy import text
from app.core.orm import engine, SessionLocal, init_db

def test_database_initialization_and_session():
    init_db()
    with SessionLocal() as session:
        result = session.execute(text("SELECT 1")).scalar()
        assert result == 1
