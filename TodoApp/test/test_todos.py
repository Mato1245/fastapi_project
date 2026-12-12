import pytest
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from fastapi import status
from ..database import get_db, Base, engine, DATABASE_URL, sessionmaker
from ..routers.todos import get_db, get_current_user 
from ..main import app
from ..models import Todos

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
    return {'username': 'codingwithAdrian', 'id': 1, 'user_role': 'admin'}

#override db and current_user dependencies
app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

# wrapping dependencies to Testclient
client = TestClient(app)

@pytest.fixture
def test_todo():    # Create a sample todo for tests
    todo = Todos(
        title = "Learn to code!",
        description = "Need to learn everyday!",
        priority = 5,
        complete = False,
        owner_id = 1,
    )

    db = TestingSessionLocal()              # Save todo to the test database
    db.add(todo)                            # Stage the todo to be saved
    db.commit()                             # Save it to the database (database assigns the id)
    db.refresh(todo)                        # Reload the saved row so todo.id is available
    yield todo                              # Hand the todo to the test
    with engine.connect() as connection:    # Open a connection to the test database
        connection.execute(text("DELETE FROM todos;"))     # Delete every row in the todos table
        connection.commit()                                # Save the deletion


""" Test: logged-in user gets a list containing the fixture's todo"""
def test_read_all_authenticated(test_todo):
    response = client.get("/")                                              # Request all todos for the logged-in user
    assert response.status_code == status.HTTP_200_OK                       # request succeeded
    assert response.json() == [{'id': test_todo.id, 'complete': False,
                                'title': 'Learn to code!',
                                'description': 'Need to learn everyday!',
                                'priority': 5, 'owner_id': 1}]              # list: all todos


""" Test: logged-in user can fetch a single todo by its ID"""
def test_read_one_authenticated(test_todo):
    response = client.get(f"/todo/{test_todo.id}")                          # Request one todo by ID
    assert response.status_code == status.HTTP_200_OK                       # request succeeded
    assert response.json() == {'id': test_todo.id, 'complete': False,
                               'title': 'Learn to code!',
                               'description': 'Need to learn everyday!',
                               'priority': 5, 'owner_id': 1}                # dict: one todo


""" Test: requesting a todo ID that doesn't exist returns 404 with an error message"""
def test_read_one_auntheticated_not_found():
    response = client.get("/todo/999")
    assert response.status_code == 404
    assert response.json() == {'detail': 'Todo not found.'}


""" Test: creating a new todo"""
def test_create_todo(test_todo):
    request_data={
        'title' : 'New todo',
        'description' : 'New todo description',
        'priority' : 5,
        'complete' : False,
    }
    response = client.post("/todo", json = request_data)
    assert response.status_code == 201

    #confirm if the data is created
    db = TestingSessionLocal()
    model = (db.query(Todos)              # Find the newest todo with the title we just sent
             .filter(Todos.title == request_data["title"])
             .order_by(Todos.id.desc())
             .first()
    )
    assert model.title == request_data.get('title')
    assert model.description == request_data.get('description')
    assert model.priority == request_data.get('priority')
    assert model.complete == request_data.get('complete')
    db.close()


""" Test: updating todo"""
def test_update_todo(test_todo):
    request_data = {
        'title': 'Change the title of the todo already saved!',
        'description': 'Need to learn everyday!',
        'priority': 5,
        'complete': False,
    }

    response = client.put(f'/todo/{test_todo.id}', json=request_data)
    assert response.status_code == 204

    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == test_todo.id).first()
    assert model.title == 'Change the title of the todo already saved!'
    db.close()

""" Test: update_todo_not_found"""
def test_update_todo_not_found(test_todo):                      # fixture still creates a real todo
    request_data = {                                            # valid data, so only the id is wrong
        'title': 'Change the title of the todo already saved!',
        'description': 'Need to learn everyday!',
        'priority': 5,
        'complete': False,
    }

    response = client.put('/todo/999', json=request_data)       # id that doesn't exist
    assert response.status_code == 404                          # 404 = not found, which is what we want
    assert response.json() == {'detail': 'Todo not found.'}     # check the endpoint's error message


""" Test: delete todo that exists returns 204"""
def test_delete_todo(test_todo):
    response = client.delete(f'/todo/{test_todo.id}')                    # f-string inserts the real todo id
    assert response.status_code == 204                                   # 204 = deleted, no content returned

    db = TestingSessionLocal()                                           # open a test db session
    model = db.query(Todos).filter(Todos.id == test_todo.id).first()     # look for the deleted todo
    assert model is None                                                 # it should be gone   
    db.close()                                                                                                                  # close the session

"""Test: deleting a todo that doesn't exist returns 404."""
def test_delete_todo_not_found():
    response = client.delete("/todo/999")                     # ID that doesn't exist
    assert response.status_code == 404                        # Not found
    assert response.json() == {'detail': 'Todo not found.'}   # Error message from the route