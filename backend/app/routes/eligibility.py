
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.auth import get_db, get_current_user
from app.models.scheme import Scheme
from app.models.user import User
from app.services.eligibility_engine import evaluate_eligibility

router = APIRouter(prefix="/eligibility", tags=["Smart Eligibility"])

STATUS_PRIORITY = {
    "criteria_matched": 1,
    "more_information_required": 2,
    "manual_review_required": 3,
    "criteria_not_matched": 4,
}


def check_citizen(user: User):
    if user.role != "citizen":
        raise HTTPException(
            status_code=403,
            detail="Citizen access required"
        )


@router.post("/check/{scheme_id}")
def check_eligibility(
    scheme_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    check_citizen(current_user)

    scheme = db.query(Scheme).filter(
        Scheme.id == scheme_id
    ).first()

    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")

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


@router.get("/recommendations")
def get_recommendations(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    check_citizen(current_user)

    schemes = db.query(Scheme).all()
    recommendations = []

    for scheme in schemes:
        result = evaluate_eligibility(
            scheme.eligibility,
            current_user
        )

        criteria = result["criteria"]

        matched = sum(
            1 for item in criteria
            if item["status"] == "matched"
        )

        evaluated = sum(
            1 for item in criteria
            if item["status"] in ["matched", "not_matched"]
        )

        score = round((matched / evaluated) * 100) if evaluated else 0

        recommendations.append({
            "scheme_id": scheme.id,
            "scheme_name": scheme.name,
            "description": scheme.description,
            "category": scheme.category,
            "level": scheme.level,
            "state": scheme.state,
            "benefits": scheme.benefits,
            "overall_status": result["overall_status"],
            "match_score": score,
            "criteria": criteria,
            "official_url": scheme.official_url,
            "source_name": scheme.source_name,
            "last_verified": scheme.last_verified
        })

    recommendations.sort(
        key=lambda item: (
            STATUS_PRIORITY.get(item["overall_status"], 5),
            -item["match_score"],
            item["scheme_name"].lower()
        )
    )

    return {
        "total_schemes_checked": len(schemes),
        "recommendations_returned": min(limit, len(recommendations)),
        "recommendations": recommendations[:limit],
        "disclaimer": (
            "Recommendations are preliminary guidance based on "
            "available scheme descriptions. They do not guarantee "
            "eligibility or government approval."
        )
    }
