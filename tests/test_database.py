import pytest
from sqlalchemy import text

from app.core.database import Database


@pytest.fixture
def database():
    db = Database("sqlite:///:memory:")
    with db.session() as session:
        session.execute(text("CREATE TABLE items (id INTEGER PRIMARY KEY)"))
    yield db
    db.dispose()


def test_transaction_commits(database):
    with database.session() as session:
        session.execute(text("INSERT INTO items VALUES (1)"))
    with database.session() as session:
        assert session.execute(text("SELECT COUNT(*) FROM items")).scalar_one() == 1


def test_transaction_rolls_back(database):
    with pytest.raises(RuntimeError):
        with database.session() as session:
            session.execute(text("INSERT INTO items VALUES (1)"))
            raise RuntimeError("abort")
    with database.session() as session:
        assert session.execute(text("SELECT COUNT(*) FROM items")).scalar_one() == 0
