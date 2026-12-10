from fastapi import FastAPI
import database
import models
from routers import admin, auth, todos, users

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