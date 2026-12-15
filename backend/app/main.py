from fastapi import FastAPI
from sqlalchemy import text
from app.routes.eligibility import router as eligibility_router
from app.database import engine, Base
from app.models.scheme import Scheme
from app.models.user import User
from app.routes.auth import router as auth_router
from app.routes.schemes import router as scheme_router
from app.models.application import Application
from app.routes.applications import router as application_router
from app.models.status_history import ApplicationStatusHistory
from app.routes.officer import router as officer_router
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Welfare Scheme Platform",
    version="1.0.0"
)

app.include_router(scheme_router)
app.include_router(eligibility_router)
app.include_router(application_router)
app.include_router(officer_router)
app.include_router(auth_router)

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