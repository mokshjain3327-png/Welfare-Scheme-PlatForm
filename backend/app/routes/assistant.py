from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.auth import get_db, get_current_user
from app.models.scheme import Scheme
from app.models.user import User
from app.schemas.assistant import AssistantRequest
from app.services.assistant_service import generate_answer

router = APIRouter(prefix="/assistant", tags=["AI Scheme Assistant"])


STOP_WORDS = {
    "the", "is", "are", "what", "which", "how", "can",
    "i", "me", "my", "for", "of", "to", "a", "an",
    "and", "in", "on", "tell", "about", "please",
    "मुझे", "क्या", "कैसे", "है", "के", "की", "को"
}


@router.post("/ask")
def ask_assistant(
    data: AssistantRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "citizen":
        raise HTTPException(
            status_code=403,
            detail="Citizen access required"
        )

    words = [
        word.strip(".,?!")
        for word in data.question.lower().split()
        if len(word.strip(".,?!")) > 2
        and word.strip(".,?!") not in STOP_WORDS
    ]

    filters = []

    for word in words[:8]:
        pattern = f"%{word}%"

        filters.append(
            or_(
                Scheme.name.ilike(pattern),
                Scheme.description.ilike(pattern),
                Scheme.benefits.ilike(pattern),
                Scheme.category.ilike(pattern)
            )
        )

    query = db.query(Scheme)

    if filters:
        query = query.filter(or_(*filters))

    schemes = query.limit(8).all()

    # If no keyword match, don't give unrelated scheme data.
    if not schemes:
        return {
            "answer": (
                "I couldn't find a matching scheme in the available "
                "database. Try using the scheme name or a few keywords."
            ),
            "schemes_used": [],
            "language": data.language
        }

    try:
        answer = generate_answer(
            question=data.question,
            schemes=schemes,
            language=data.language or "auto"
        )

        return {
            "answer": answer,
            "schemes_used": [
                {
                    "id": scheme.id,
                    "name": scheme.name,
                    "official_url": scheme.official_url,
                    "source": scheme.source_name
                }
                for scheme in schemes
            ],
            "language": data.language
        }

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI service is temporarily unavailable."
        )