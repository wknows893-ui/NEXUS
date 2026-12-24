import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine,text
from sqlalchemy.orm import sessionmaker
import redis

from app.main import app
from app.core.base import Base
from app.core.database import get_db
from app.core.redis_client import redis_client as app_redis

TEST_DB_URL = "postgresql+psycopg://g.deewakarrao@localhost:5432/test_nexus"

test_engine = create_engine(TEST_DB_URL)
test_session = sessionmaker(bind = test_engine)

@pytest.fixture(scope="session",autouse=True)
def create_tables():
    with test_engine.connect() as conn :
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
    Base.metadata.create_all(test_engine)
    yield 
    Base.metadata.drop_all(test_engine)

@pytest.fixture(autouse=True)
def reset_rate_limit():
    try:
        # Delete all rate limit login keys
        keys = app_redis.keys("rate_limit:login:*")
        if keys:
            app_redis.delete(*keys)
    except Exception:
        pass
    yield

@pytest.fixture()
def db_session():
    connection = test_engine.connect()
    transaction = connection.begin()
    session = test_session(bind = connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client :
        yield test_client

    app.dependency_overrides.clear()