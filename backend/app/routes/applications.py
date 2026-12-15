from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_db, get_current_user, require_officer
from app.models.application import Application
from app.models.scheme import Scheme
from app.models.status_history import ApplicationStatusHistory
from app.models.user import User
from app.schemas.application import (
    ApplicationCreate,
    ApplicationStatusUpdate,
    ApplicationResponse,
)

router = APIRouter(prefix="/applications", tags=["Applications"])

VALID_STATUSES = [
    "Submitted",
    "Under Review",
    "Documents Required",
    "Approved",
    "Rejected",
]


@router.post("/", response_model=ApplicationResponse)
def create_application(
    data: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "citizen":
        raise HTTPException(status_code=403, detail="Citizen access required")

    scheme = db.query(Scheme).filter(Scheme.id == data.scheme_id).first()

    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")

    application = Application(
        scheme_id=data.scheme_id,
        user_id=current_user.id,
        applicant_name=current_user.name,
        applicant_email=current_user.email,
        status="Submitted",
    )

    db.add(application)
    db.commit()
    db.refresh(application)

    history = ApplicationStatusHistory(
        application_id=application.id,
        status="Submitted",
        remarks="Application submitted.",
    )

    db.add(history)
    db.commit()

    return application


@router.get("/", response_model=list[ApplicationResponse])
def get_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role == "officer":
        raise HTTPException(
            status_code=403,
            detail="Use the officer applications endpoint.",
        )

    return (
        db.query(Application)
        .filter(Application.user_id == current_user.id)
        .order_by(Application.id.desc())
        .all()
    )


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    if current_user.role != "officer" and application.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    return application


@router.patch("/{application_id}/status", response_model=ApplicationResponse)
def update_application_status(
    application_id: int,
    data: ApplicationStatusUpdate,
    db: Session = Depends(get_db),
    officer: User = Depends(require_officer),
):
    if data.status not in VALID_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Choose from: {VALID_STATUSES}",
        )

    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    application.status = data.status
    application.remarks = data.remarks

    history = ApplicationStatusHistory(
        application_id=application.id,
        status=data.status,
        remarks=data.remarks,
    )

    db.add(history)
    db.commit()
    db.refresh(application)

    return application


@router.get("/{application_id}/history")
def get_application_history(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    if current_user.role != "officer" and application.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    history = (
        db.query(ApplicationStatusHistory)
        .filter(ApplicationStatusHistory.application_id == application_id)
        .order_by(ApplicationStatusHistory.changed_at.asc())
        .all()
    )

    return history