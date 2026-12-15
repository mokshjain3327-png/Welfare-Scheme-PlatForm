from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import get_db, require_officer
from app.models.application import Application
from app.models.user import User
from app.schemas.application import ApplicationResponse

router = APIRouter(prefix="/officer", tags=["Officer"])


@router.get("/dashboard")
def officer_dashboard(
    db: Session = Depends(get_db),
    officer: User = Depends(require_officer),
):
    total = db.query(Application).count()

    pending = db.query(Application).filter(
        Application.status.in_(
            ["Submitted", "Under Review", "Documents Required"]
        )
    ).count()

    approved = db.query(Application).filter(
        Application.status == "Approved"
    ).count()

    rejected = db.query(Application).filter(
        Application.status == "Rejected"
    ).count()

    return {
        "total_applications": total,
        "pending_applications": pending,
        "approved_applications": approved,
        "rejected_applications": rejected,
    }


@router.get("/applications", response_model=list[ApplicationResponse])
def officer_applications(
    db: Session = Depends(get_db),
    officer: User = Depends(require_officer),
):
    return (
        db.query(Application)
        .order_by(Application.id.desc())
        .all()
    )