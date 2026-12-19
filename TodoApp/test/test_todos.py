from fastapi import status
from ..database import get_db                     # same place the routers import it from
from ..routers.auth import get_current_user       # same place the routers import it from
from ..main import app
from ..models import Todos
from .utils import *                              # shared engine, session, overrides, client, test_todo

#override db and current_user dependencies
app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


""" Test: logged-in user gets a list containing the fixture's todo"""
def test_read_all_authenticated(test_todo):
    response = client.get("/todos/todos")                                              # Request all todos for the logged-in user
    assert response.status_code == status.HTTP_200_OK                                  # request succeeded
    assert response.json() == [{'id': test_todo.id, 'complete': False,
                                'title': 'Learn to code!',
                                'description': 'Need to learn everyday!',
                                'priority': 5, 'owner_id': 1}]                          # list: all todos


""" Test: logged-in user can fetch a single todo by its ID"""
def test_read_one_authenticated(test_todo):
    response = client.get(f"/todos/todo/{test_todo.id}")                          # Request one todo by ID
    assert response.status_code == status.HTTP_200_OK                             # request succeeded
    assert response.json() == {'id': test_todo.id, 'complete': False,
                               'title': 'Learn to code!',
                               'description': 'Need to learn everyday!',
                               'priority': 5, 'owner_id': 1}                      # dict: one todo


""" Test: requesting a todo ID that doesn't exist returns 404 with an error message"""
def test_read_one_auntheticated_not_found():
    response = client.get("/todos/todo/999")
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
    response = client.post("/todos/todo", json = request_data)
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

    response = client.put(f'/todos/todo/{test_todo.id}', json=request_data)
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

    response = client.put('/todos/todo/999', json=request_data)       # id that doesn't exist
    assert response.status_code == 404                                # 404 = not found, which is what we want
    assert response.json() == {'detail': 'Todo not found.'}           # check the endpoint's error message


""" Test: delete todo that exists returns 204"""
def test_delete_todo(test_todo):
    response = client.delete(f'/todos/todo/{test_todo.id}')              # f-string inserts the real todo id
    assert response.status_code == 204                                   # 204 = deleted, no content returned

    db = TestingSessionLocal()                                           # open a test db session
    model = db.query(Todos).filter(Todos.id == test_todo.id).first()     # look for the deleted todo
    assert model is None                                                 # it should be gone   
    db.close()                                                           # close the session

"""Test: deleting a todo that doesn't exist returns 404."""
def test_delete_todo_not_found():
    response = client.delete("/todos/todo/999")                     # ID that doesn't exist
    assert response.status_code == 404                              # Not found
    assert response.json() == {'detail': 'Todo not found.'}         # Error message from the route