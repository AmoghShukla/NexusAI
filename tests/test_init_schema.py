from sqlalchemy import create_engine, inspect, text

from app.core import init_schema
from app.modules.auth.models import UserModel


def test_init_schema_preserves_existing_users_and_creates_documents(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path / 'legacy.db'}"
    monkeypatch.setattr(init_schema.settings, "database_url", url)
    engine = create_engine(url)
    try:
        UserModel.__table__.create(engine)
        with engine.begin() as connection:
            connection.execute(
                UserModel.__table__.insert().values(
                    email="legacy@example.com", hashed_password="placeholder", is_active=True
                )
            )

        init_schema.main()
        init_schema.main()

        assert "documents" in inspect(engine).get_table_names()
        with engine.connect() as connection:
            assert connection.execute(text("SELECT email FROM users")).scalar_one() == "legacy@example.com"
    finally:
        engine.dispose()
