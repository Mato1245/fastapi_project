from typing import Annotated
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Path
from starlette import status
from project_3.TodoApp.models import Todos
from project_3.TodoApp.database import SessionLocal
from .auth import get_current_user

router = APIRouter(
    prefix='/Admin', #divides application with a new title of Admin, so that all endpoints are under /Admin
    tags = ['Admin']
)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

@router.get("/todo", status_code = status.HTTP_200_OK)
async def read_all(user: user_dependency, db: db_dependency):
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code = 401, detail = 'Authorization Failed')
    return db.query(Todos).all()

@router.delete("/todo/{todo_id}", status_code = status.HTTP_204_NO_CONTENT)
async def delete_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(gt = 0)):
    if user is None or user.get('role') != 'admin': 
        raise HTTPException(status_code = 401, detail = 'Authorization Failed')
    todo_model = db.query(Todos).filter(Todos.id == todo_id).first()
    if todo_model is None:
        raise HTTPException(status_code = 404, detail = 'Todo not found')

    db.query(Todos).filter(Todos.id == todo_id).delete()  #starts a query and removes the matching row from the database
    db.commit() # saves the change permannemnently to the database otherwise the delete is undone when the session closees