import pytest
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os
from fastapi.testclient import TestClient
from ..database import get_db, Base, engine, DATABASE_URL, sessionmaker
from ..routers.todos import get_db, get_current_user 
from ..main import app
from ..models import Todos, Users
from ..routers.auth import bcrypt_Context

load_dotenv()
SQLALCHEMY_DATABASE_URL = DATABASE_URL.set(database=os.getenv("TEST_DB_NAME"))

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
    return {'user_name': 'codingwithAdrian', 'user_id': 1, 'role': 'admin'}

client = TestClient(app)

@pytest.fixture
def test_todo(test_user):                               # create a sample todo for tests
    todo = Todos(
        title='Learn to code!',
        description='Need to learn everyday!',
        priority=5,
        complete=False,
        owner_id=1,
    )

    db = TestingSessionLocal()                     # open a test db session
    db.add(todo)                                   # stage the todo
    db.commit()                                    # save it to the test db
    db.refresh(todo)                               # load the id the db assigned

    yield todo                                     # give it to the test; test runs here

    with engine.connect() as connection:           # cleanup after the test
        connection.execute(text('DELETE FROM todos;'))
        connection.commit()
    db.close()                                     # close the session


#user
@pytest.fixture
def test_user(): 
    user = Users(
        id=1,                                                # id to matches the override's user_id
        user_name='codignwithroby',
        email='codignwithrobytest@email.com',
        first_name='Eric',
        last_name='Roby',
        hashed_password=bcrypt_Context.hash('testpassword'),
        role='admin',
        phone_number='(111)-111-111',
    )

    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    db.refresh(user)                                         # load saved values
    yield user
    with engine.connect() as connection:
        connection.execute(text('DELETE FROM todos;'))       # todos first, since they reference users
        connection.execute(text('DELETE FROM users;'))
        connection.commit()
    db.close()                                               # close the session