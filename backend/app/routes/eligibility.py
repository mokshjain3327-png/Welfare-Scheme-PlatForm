
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.scheme import Scheme
from app.schemas.eligibility import EligibilityRequest

router = APIRouter(prefix="/eligibility", tags=["Eligibility"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/check/{scheme_id}")
def check_eligibility(
    scheme_id: int,
    profile: EligibilityRequest,
    db: Session = Depends(get_db)
):
    scheme = db.query(Scheme).filter(
        Scheme.id == scheme_id
    ).first()

    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")

    return {
        "scheme_id": scheme.id,
        "scheme_name": scheme.name,
        "status": "manual_review_required",
        "message": "Eligibility criteria need verification against the citizen profile.",
        "citizen_profile": profile.model_dump(exclude_none=True),
        "eligibility_criteria": scheme.eligibility,
        "required_documents": scheme.documents,
        "official_source": scheme.official_url or None
    }
