from importlib import metadata
from .import database, models
from .routers import admin, auth, todos, users
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi import Request, status, FastAPI
from fastapi.responses import RedirectResponse

app = FastAPI()

models.Base.metadata.create_all(bind=database.engine)

templates = Jinja2Templates(directory="TodoApp/templates")                      # folder where the HTML templates live

app.mount("/static", StaticFiles(directory = "TodoApp/static"), name = 'static') # serve CSS, JS and images from TodoApp/static at /static

@app.get("/")
def home(request: Request):
    return RedirectResponse(url="/todos/todo-page", status_code=status.HTTP_302_FOUND)  # render home.html and send it the todos data

#health check endpoint
@app.get("/health")
def health_check():
    return {'status': 'Healthy'}

app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(admin.router)        
app.include_router(users.router)