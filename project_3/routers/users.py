from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from project_3.TodoApp.database import SessionLocal
from fastapi import APIRouter, Depends, HTTPException, Path, status
from typing import Annotated
from .auth import get_current_user
from typing import Annotated
from passlib.context import CryptContext
from project_3.TodoApp.models import Users

router = APIRouter(prefix = '/users', tags = ['users']) #divides application with a new title of users, so that all endpoints are under /users

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
db_user_dependency = Annotated[dict, Depends(get_current_user)]
bcrypt_Context = CryptContext(schemes=['bcrypt'], deprecated='auto')

@router.get("/user", status_code = status.HTTP_200_OK)
async def get_user(user: db_user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code = 401, detail = 'Authentication Failed')
    return db.query(Users).filter(Users.id == user.get("user_id")).first()

#class:  user verification of base mdodel
class userverification(BaseModel):
    username:str 
    password:str = Field(min_length = 6)
    new_password:str = Field(min_length = 6)
 
@router.put("/password", status_code = status.HTTP_204_NO_CONTENT)
async def change_passsword(user: db_user_dependency, db: db_dependency, user_verification: userverification):
    if user is None:
        raise HTTPException(status_code = 401, detail = 'Authentication Failed')
    user_model = db.query(Users).filter(Users.id == user.get("user_id")).first()

    if not bcrypt_Context.verify(user_verification.password, user_model.hashed_password):
        raise HTTPException(status_code = 401, detail = 'Error on password change')
    user_model.hashed_password = bcrypt_Context.hash(user_verification.new_password)
    db.add(user_model)
    db.commit()

@router.put("/phone_number/{phone_number}", status_code = status.HTTP_204_NO_CONTENT)
async def change_phone_number(user: db_user_dependency, db: db_dependency, phone_number:str):

    if user is None:
        raise HTTPException(status_code = 401, detail = 'Authentication Failed')
    user_model = db.query(Users).filter(Users.id == user.get("user_id")).first()
    if user_model is None:
        raise HTTPException(status_code = 404, detail = "user not found")
    user_model.phone_number = phone_number
    db.add(user_model)
    db.commit()