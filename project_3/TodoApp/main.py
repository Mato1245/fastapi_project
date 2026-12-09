from fastapi import FastAPI
from .routers import admin, auth, todos, users
from .routers import users
from . import database, models

app = FastAPI()

models.Base.metadata.create_all(bind=database.engine)

#health check endpoint
@app.get("/health")
def health_check():
    return {'status': 'Healthy'}

app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(admin.router)        
app.include_router(users.router)