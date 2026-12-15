from fastapi import FastAPI
from sqlalchemy import text
from app.database import engine

app = FastAPI(
    title="Welfare Scheme Platform",
    version="1.0.0"
)

@app.get("/")
def home():
    return {"message": "Welfare Scheme API is running!"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/db-check")
def db_check():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {"database": "connected"}