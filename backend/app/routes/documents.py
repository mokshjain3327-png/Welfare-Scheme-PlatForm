from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_db, get_current_user, require_officer
from app.models.application import Application
from app.models.application_document import ApplicationDocument
from app.models.scheme import Scheme
from app.models.user import User
from app.schemas.application_document import (
    DocumentReview,
    DocumentResponse,
)

router = APIRouter(prefix="/applications", tags=["Application Documents"])


def get_application_or_404(application_id: int, db: Session):
    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    return application


def check_access(application: Application, user: User):
    if user.role == "officer":
        return

    if application.user_id != user.id:
        raise HTTPException(status_code=403, detail="Access denied")


@router.post("/{application_id}/documents/initialize",
             response_model=list[DocumentResponse])
def initialize_checklist(
    application_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role != "citizen":
        raise HTTPException(status_code=403, detail="Citizen access required")

    application = get_application_or_404(application_id, db)
    check_access(application, user)

    existing = (
        db.query(ApplicationDocument)
        .filter(ApplicationDocument.application_id == application_id)
        .all()
    )

    if existing:
        return existing

    scheme = db.query(Scheme).filter(
        Scheme.id == application.scheme_id
    ).first()

    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")

    documents = scheme.documents or []

    for item in documents:
        if isinstance(item, dict):
            document_name = (
                item.get("name")
                or item.get("document")
                or item.get("title")
            )
        else:
            document_name = str(item).strip()

        if document_name:
            db.add(
                ApplicationDocument(
                    application_id=application_id,
                    document_name=document_name,
                    status="Pending",
                )
            )

    db.commit()

    return (
        db.query(ApplicationDocument)
        .filter(ApplicationDocument.application_id == application_id)
        .all()
    )


@router.get("/{application_id}/documents",
            response_model=list[DocumentResponse])
def get_checklist(
    application_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    application = get_application_or_404(application_id, db)
    check_access(application, user)

    return (
        db.query(ApplicationDocument)
        .filter(ApplicationDocument.application_id == application_id)
        .order_by(ApplicationDocument.id.asc())
        .all()
    )


@router.patch("/documents/{document_id}/submit",
              response_model=DocumentResponse)
def mark_document_provided(
    document_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role != "citizen":
        raise HTTPException(status_code=403, detail="Citizen access required")

    document = db.query(ApplicationDocument).filter(
        ApplicationDocument.id == document_id
    ).first()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    application = get_application_or_404(document.application_id, db)
    check_access(application, user)

    if document.status == "Verified":
        raise HTTPException(
            status_code=400,
            detail="This document is already verified"
        )

    document.status = "Provided"
    document.submitted_at = datetime.now(timezone.utc)
    document.remarks = None

    db.commit()
    db.refresh(document)

    return document


@router.patch("/documents/{document_id}/review",
              response_model=DocumentResponse)
def review_document(
    document_id: int,
    data: DocumentReview,
    db: Session = Depends(get_db),
    officer: User = Depends(require_officer),
):
    if data.status not in ["Verified", "Rejected"]:
        raise HTTPException(
            status_code=400,
            detail="Status must be Verified or Rejected"
        )

    document = db.query(ApplicationDocument).filter(
        ApplicationDocument.id == document_id
    ).first()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    document.status = data.status
    document.remarks = data.remarks

    db.commit()
    db.refresh(document)

    return document