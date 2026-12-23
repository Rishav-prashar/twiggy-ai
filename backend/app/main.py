from app.database.connection import test_connection

from fastapi import FastAPI
from sqlalchemy import text
from app.database.connection import engine

# Creating our FastAPI application
app = FastAPI(
    title="Twiggy Commerce API",
    description="Backend API for Twiggy food ordering application",
    version="1.0.0"
)

# First API endpoint


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy!",
        "status": "success"
    }


@app.get("/test-db")
def test_db():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"message": "Database connected successfully!"}
    except Exception as e:
        return {"message": "Database connection failed", "error": str(e)}
