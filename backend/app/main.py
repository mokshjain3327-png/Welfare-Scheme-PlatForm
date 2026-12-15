from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine, Base

# Models
from app.models.scheme import Scheme
from app.models.user import User
from app.models.application import Application
from app.models.status_history import ApplicationStatusHistory
from app.models.application_document import ApplicationDocument

# Routers
from app.routes.eligibility import router as eligibility_router
from app.routes.auth import router as auth_router
from app.routes.schemes import router as scheme_router
from app.routes.applications import router as application_router
from app.routes.officer import router as officer_router
from app.routes.profile import router as profile_router
from app.routes.documents import router as documents_router
from app.routes.assistant import router as assistant_router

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
app.include_router(profile_router)
app.include_router(documents_router)
app.include_router(assistant_router)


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