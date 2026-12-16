from datetime import timedelta, datetime, timezone
from enum import auto
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from starlette import status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt, JWTError
from dotenv import load_dotenv
import os
from ..models import Users
from ..database import SessionLocal, get_db
from fastapi.templating import Jinja2Templates

router = APIRouter(
    prefix='/auth', #divides application with a new title of Auth, so that all endpoints are under /Auth
    tags = ['auth']
)

load_dotenv()
SECRET_KEY = os.environ['SECRET_KEY']
ALGORITHM = os.getenv('ALGORITHM')

bcrypt_Context = CryptContext(schemes=['bcrypt'], deprecated='auto')
oauth2_bearer = OAuth2PasswordBearer(tokenUrl = 'Auth/token')

class CreateUserRequest(BaseModel):
    username: str
    email:str
    first_name:str
    last_name:str
    password:str
    role:str
    phone_number:str

class token(BaseModel):
    access_token:str
    token_type:str

db_dependency = Annotated[Session, Depends(get_db)]

templates = Jinja2Templates(directory="TodoApp/templates")

### Pages ###
@router.get("/login-page")
def render_login_page(request: Request):
    return templates.TemplateResponse(request, "login.html")

@router.get("/register-page")
def render_register_page(request: Request):
    return templates.TemplateResponse(request, "register.html")
### Endpoints ###

def authenticate_user(username: str, password: str, db):
    user = db.query(Users).filter(Users.user_name == username).first()
    if not user:
        return False
    if not bcrypt_Context.verify(password, user.hashed_password):
        return False
    return user

def create_access_token(username:str, user_id:int, role:str, expires_delta:timedelta):
    encode = {'sub': username, 'id' : user_id, 'role': role}        #builds the payload with the users identity
    expire = datetime.now(timezone.utc) + expires_delta             #works out the expiry time
    encode.update({'exp': expire})                                  #adds the standard exp command to the payload
    return jwt.encode(encode, SECRET_KEY, algorithm = ALGORITHM)    #signs the payload with the secret key and returns the token

async def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms = [ALGORITHM])
        username: str = payload.get('sub')
        user_id: int = payload.get('id')
        role: str = payload.get('role')
        if username is None or user_id is None:
            raise HTTPException(status_code = status.HTTP_401_UNAUTHORIZED, detail = 'Could not validate user.')
        return {'username': username, 'user_id': user_id, 'role': role}
    except JWTError:
        raise HTTPException(status_code = status.HTTP_401_UNAUTHORIZED, detail = 'Could not validate user.')

@router.post("/", status_code=status.HTTP_201_CREATED) 
async def create_user(db: db_dependency, create_user_request: CreateUserRequest):
    create_user_model = Users( 
        email = create_user_request.email,
        user_name = create_user_request.username,
        first_name = create_user_request.first_name,
        last_name = create_user_request.last_name,
        hashed_password = bcrypt_Context.hash(create_user_request.password),
        is_active = True,
        role = create_user_request.role,
        phone_number = create_user_request.phone_number
    )

    db.add(create_user_model)
    db.commit()

@router.post("/token", response_model = token)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code = status.HTTP_401_UNAUTHORIZED, detail = 'Could not validate user.')
    token = create_access_token(user.user_name, user.id, user.role, timedelta(minutes = 20))
    return {'access_token': token, 'token_type' : 'bearer'}