
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.auth import require_officer
from app.database import SessionLocal
from app.models.application import Application

router = APIRouter(prefix="/officer", tags=["Officer Dashboard"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db),
    officer=Depends(require_officer)
):

    total = db.query(func.count(Application.id)).scalar()

    pending = db.query(func.count(Application.id)).filter(
        Application.status.in_([
            "Submitted",
            "Under Review",
            "Documents Required"
        ])
    ).scalar()

    approved = db.query(func.count(Application.id)).filter(
        Application.status == "Approved"
    ).scalar()

    rejected = db.query(func.count(Application.id)).filter(
        Application.status == "Rejected"
    ).scalar()

    return {
        "total_applications": total,
        "pending_applications": pending,
        "approved_applications": approved,
        "rejected_applications": rejected
    }

@router.get("/applications")
def application_queue(
    db: Session = Depends(get_db),
    officer=Depends(require_officer)
):

    applications = db.query(Application).order_by(
        Application.created_at.desc()
    ).all()

    return applications
