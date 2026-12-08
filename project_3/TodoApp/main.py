from fastapi import FastAPI
from project_3.routers import admin, auth, todos, users
from project_3.TodoApp import database, models

app = FastAPI()

models.Base.metadata.create_all(bind=database.engine)

app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(admin.router)        
app.include_router(users.router)