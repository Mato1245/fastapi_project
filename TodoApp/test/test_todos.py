from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from ..database import Base, engine, DATABASE_URL, sessionmaker
from fastapi import status
from ..routers.auth import get_db, get_current_user
from ..main import app

load_dotenv
SQLALCHEMY_DATABASE_URL = DATABASE_URL.set(database=os.getenv("DEV_DB_NAME"))

engine = create_engine(SQLALCHEMY_DATABASE_URL)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush = False, bind = engine )

Base.metadata.create_all(bind = engine)

#override db
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

#override current_user
def override_get_current_user():
    return {'username': 'codingwithAdrian', 'user_id': 1, 'user_role': 'admin'}

#override db and current_user dependencies
app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

# wrapping dependencies to Testclient
client = TestClient(app)

def test_read_all_authenticated():
    response = client.get("/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []