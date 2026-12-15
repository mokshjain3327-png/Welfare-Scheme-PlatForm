from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import SessionLocal
from app.models.scheme import Scheme
from app.schemas.scheme import SchemeCreate, SchemeResponse

router = APIRouter(prefix="/schemes", tags=["Schemes"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Add a scheme
@router.post("/", response_model=SchemeResponse)
def create_scheme(scheme: SchemeCreate, db: Session = Depends(get_db)):
    new_scheme = Scheme(**scheme.model_dump())

    db.add(new_scheme)
    db.commit()
    db.refresh(new_scheme)

    return new_scheme


# Get all schemes + Search + Filters

@router.get("/", response_model=list[SchemeResponse])
def get_schemes(
    search: str = None,
    category: str = None,
    state: str = None,
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    query = db.query(Scheme)

    if search:
        query = query.filter(
            or_(
                Scheme.name.ilike(f"%{search}%"),
                Scheme.description.ilike(f"%{search}%")
            )
        )

    if category:
        query = query.filter(Scheme.category.ilike(f"%{category}%"))

    if state:
        query = query.filter(
            or_(
                Scheme.state.ilike(state),
                Scheme.level == "Central"
            )
        )

    return (
        query.order_by(Scheme.id)
        .offset((page - 1) * limit)
        .limit(min(limit, 100))
        .all()
    )



# Get scheme by ID
@router.get("/{scheme_id}", response_model=SchemeResponse)
def get_scheme(scheme_id: int, db: Session = Depends(get_db)):
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id).first()

    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")

    return scheme