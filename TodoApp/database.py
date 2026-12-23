from sqlalchemy import create_engine, false, URL #import the function that creates connection to the database    
from sqlalchemy.orm import sessionmaker #imports the factory function that  generates sessions
from sqlalchemy.orm import declarative_base #imports the function that craetes databse mnodels that tables will inherit from
from dotenv import load_dotenv
import os

# creates db_url (postgresql://postgres:password@localhost:port/db_name)
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL") or URL.create(
    "postgresql+psycopg2",
    username = os.getenv("DB_USERNAME"),
    password = os.getenv("DB_PASSWORD") or None,
    host = os.getenv("DB_HOST"),
    port = int(os.getenv("DB_PORT")), 
    database = os.getenv("DB_NAME")
)

#picks the environment(fallsback to dev if APP_ENV is not set)
APP_ENV = os.getenv("APP_ENV", "dev")

DB_NAME = os.getenv("DEV_DB_NAME") if APP_ENV == "dev" else os.getenv("TEST_DB_NAME")
print(f"Running in {APP_ENV}: database -> {DB_NAME}")

if not os.getenv("DATABASE_URL"):     #local
    DATABASE_URL = DATABASE_URL.set(database=DB_NAME)       # pick the database from APP_ENV

engine = create_engine(DATABASE_URL)

# sessionmaker builds a configured template. Each time you call SessionLocal(), you get a new session with these settings. 
# bind=engine tells the sessions which database to use, through the engine you created from your URL.
# autocommit=False: changes are not saved until you call db.commit().
SessionLocal = sessionmaker(autocommit = False, autoflush = False, bind = engine)

def get_db():
    db =SessionLocal()
    try:
        yield db 
    finally:
        db.close()
        
# Base class for all models; each subclass becomes a database table
Base = declarative_base()