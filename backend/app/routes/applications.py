
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.status_history import ApplicationStatusHistory
from app.database import SessionLocal
from app.models.application import Application
from app.models.scheme import Scheme
from app.schemas.application import (
    ApplicationCreate,
    ApplicationStatusUpdate,
    ApplicationResponse
)

router = APIRouter(prefix="/applications", tags=["Applications"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=ApplicationResponse)
def create_application(
    data: ApplicationCreate,
    db: Session = Depends(get_db)
):
    scheme = db.query(Scheme).filter(
        Scheme.id == data.scheme_id
    ).first()

    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")

    application = Application(**data.model_dump())
    db.add(application)
    db.commit()
    db.refresh(application)
    history = ApplicationStatusHistory(
    application_id=application.id,
    status="Submitted",
    remarks="Application created"
)

    db.add(history)
    db.commit()

    return application


@router.get("/", response_model=list[ApplicationResponse])
def get_applications(db: Session = Depends(get_db)):
    return db.query(Application).order_by(
        Application.id.desc()
    ).all()


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(
    application_id: int,
    db: Session = Depends(get_db)
):
    application = db.query(Application).filter(
        Application.id == application_id
    ).first()

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    return application



@router.patch("/{application_id}/status")
def update_application_status(
    application_id: int,
    data: ApplicationStatusUpdate,
    db: Session = Depends(get_db)
):
    application = db.query(Application).filter(
        Application.id == application_id
    ).first()

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    allowed_statuses = [
        "Submitted",
        "Under Review",
        "Documents Required",
        "Approved",
        "Rejected"
    ]

    if data.status not in allowed_statuses:
        raise HTTPException(status_code=400, detail="Invalid status")

    application.status = data.status
    application.remarks = data.remarks

    history = ApplicationStatusHistory(
        application_id=application.id,
        status=data.status,
        remarks=data.remarks
    )

    db.add(history)
    db.commit()
    db.refresh(application)

    return application


@router.get("/{application_id}/history")
def get_application_history(
    application_id: int,
    db: Session = Depends(get_db)
):
    application = db.query(Application).filter(
        Application.id == application_id
    ).first()

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    return db.query(ApplicationStatusHistory).filter(
        ApplicationStatusHistory.application_id == application_id
    ).order_by(ApplicationStatusHistory.changed_at).all()

