import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_FILE = os.getenv("DATABASE_FILE", "taskmanager.db")
LOG_FILE = os.getenv("LOG_FILE", "app.log")
