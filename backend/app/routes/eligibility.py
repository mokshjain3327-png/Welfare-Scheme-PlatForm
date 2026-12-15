from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_db, get_current_user
from app.models.scheme import Scheme
from app.models.user import User
from app.services.eligibility_engine import evaluate_eligibility

router = APIRouter(prefix="/eligibility", tags=["Smart Eligibility"])


@router.post("/check/{scheme_id}")
def check_eligibility(
    scheme_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "citizen":
        raise HTTPException(
            status_code=403,
            detail="Citizen access required"
        )

    scheme = db.query(Scheme).filter(
        Scheme.id == scheme_id
    ).first()

    if not scheme:
        raise HTTPException(
            status_code=404,
            detail="Scheme not found"
        )

    result = evaluate_eligibility(
        scheme.eligibility,
        current_user
    )

    return {
        "scheme_id": scheme.id,
        "scheme_name": scheme.name,
        **result,
        "official_url": scheme.official_url,
        "source_name": scheme.source_name,
        "last_verified": scheme.last_verified
    }