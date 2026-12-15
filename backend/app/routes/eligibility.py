import re
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_db, get_current_user
from app.models.scheme import Scheme
from app.models.user import User
from app.schemas.eligibility import EligibilityRequest

router = APIRouter(prefix="/eligibility", tags=["Eligibility"])


def eligibility_to_text(value):
    """Convert stored eligibility data into searchable text."""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)

    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, (dict, list)):
                return json.dumps(parsed, ensure_ascii=False)
        except (ValueError, TypeError):
            pass

        return value

    return ""


def add_check(checks, name, required, supplied, condition):
    if supplied is None or supplied == "":
        status = "missing"
        explanation = f"Please provide your {name}."
    elif condition(supplied):
        status = "matched"
        explanation = f"Your {name} matches the extracted requirement."
    else:
        status = "not_matched"
        explanation = f"Your {name} does not match the extracted requirement."

    checks.append({
        "criterion": name,
        "requirement": required,
        "provided_value": supplied,
        "status": status,
        "explanation": explanation
    })


def extract_age_rules(text):
    minimum = None
    maximum = None

    patterns = [
        r"age.{0,25}?between\s+(\d{1,3})\s+(?:and|to|-)\s+(\d{1,3})",
        r"between\s+(\d{1,3})\s+(?:and|to|-)\s+(\d{1,3})\s+years",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            minimum = int(match.group(1))
            maximum = int(match.group(2))
            return minimum, maximum

    match = re.search(
        r"(?:minimum|min\.?)\s+age.{0,15}?(\d{1,3})",
        text,
        re.IGNORECASE
    )

    if match:
        minimum = int(match.group(1))

    match = re.search(
        r"(?:maximum|max\.?)\s+age.{0,15}?(\d{1,3})",
        text,
        re.IGNORECASE
    )

    if match:
        maximum = int(match.group(1))

    match = re.search(
        r"at least\s+(\d{1,3})\s+years",
        text,
        re.IGNORECASE
    )

    if match:
        minimum = int(match.group(1))

    match = re.search(
        r"up to\s+(\d{1,3})\s+years",
        text,
        re.IGNORECASE
    )

    if match:
        maximum = int(match.group(1))

    return minimum, maximum


def extract_income_limit(text):
    pattern = (
        r"(?:income|earnings).{0,70}?"
        r"(?:below|less than|not exceed|does not exceed|"
        r"should not exceed|up to|maximum of)"
        r"\s*(?:rs\.?|inr|₹)?\s*"
        r"([\d,]+(?:\.\d+)?)\s*"
        r"(lakh|lakhs|lac|lacs|crore|crores)?"
    )

    match = re.search(pattern, text, re.IGNORECASE)

    if not match:
        return None

    amount = float(match.group(1).replace(",", ""))
    unit = (match.group(2) or "").lower()

    if unit in ["lakh", "lakhs", "lac", "lacs"]:
        amount *= 100000
    elif unit in ["crore", "crores"]:
        amount *= 10000000

    return amount


def extract_gender(text):
    lower = text.lower()

    if re.search(r"\b(women|woman|female|girl)\b", lower):
        return "female"

    if re.search(r"\b(men|man|male|boy)\b", lower):
        return "male"

    return None


def extract_category(text):
    lower = text.lower()

    categories = {
        "SC": ["scheduled caste", "sc category", "sc candidates"],
        "ST": ["scheduled tribe", "st category", "st candidates"],
        "OBC": ["other backward classes", "obc category", "obc candidates"],
        "EWS": ["economically weaker section", "ews category"],
        "General": ["general category"],
    }

    for category, phrases in categories.items():
        if any(phrase in lower for phrase in phrases):
            return category

    return None


def extract_state(text):
    patterns = [
        r"(?:resident|domicile|residing)\s+of\s+(?:the\s+)?(?:state\s+of\s+)?([A-Za-z ]{3,35}?)(?:,|\.|;|$)",
        r"residents\s+of\s+(?:the\s+)?([A-Za-z ]{3,35}?)(?:,|\.|;|$)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1).strip().lower()

    return None


@router.post("/check/{scheme_id}")
def check_eligibility(
    scheme_id: int,
    data: EligibilityRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    scheme = db.query(Scheme).filter(
        Scheme.id == scheme_id
    ).first()

    if not scheme:
        raise HTTPException(
            status_code=404,
            detail="Scheme not found"
        )

    text = eligibility_to_text(scheme.eligibility)

    if not text.strip():
        return {
            "scheme_id": scheme.id,
            "scheme_name": scheme.name,
            "result": "manual_review_required",
            "message": "Eligibility information is unavailable. Please check the official scheme guidelines.",
            "checks": [],
            "manual_review_required": True,
            "official_url": scheme.official_url,
            "documents": scheme.documents
        }

    checks = []

    # AGE
    min_age, max_age = extract_age_rules(text)

    if min_age is not None or max_age is not None:
        requirement = {
            "minimum": min_age,
            "maximum": max_age
        }

        add_check(
            checks,
            "age",
            requirement,
            data.age,
            lambda value: (
                (min_age is None or value >= min_age)
                and (max_age is None or value <= max_age)
            )
        )

    # ANNUAL INCOME
    income_limit = extract_income_limit(text)

    if income_limit is not None:
        add_check(
            checks,
            "annual_income",
            f"Maximum income: ₹{income_limit:,.0f}",
            data.annual_income,
            lambda value: value <= income_limit
        )

    # GENDER
    required_gender = extract_gender(text)

    if required_gender:
        add_check(
            checks,
            "gender",
            required_gender,
            data.gender,
            lambda value: value.strip().lower() == required_gender
        )

    # CATEGORY
    required_category = extract_category(text)

    if required_category:
        add_check(
            checks,
            "category",
            required_category,
            data.category,
            lambda value: value.strip().upper() == required_category.upper()
        )

    # STATE
    required_state = extract_state(text)

    if required_state:
        add_check(
            checks,
            "state",
            required_state,
            data.state,
            lambda value: value.strip().lower() == required_state
        )

    # OCCUPATION
    occupation_keywords = [
        "farmer", "farmers",
        "student", "students",
        "fisherman", "fishermen",
        "artisan", "artisans",
        "worker", "workers",
        "widow", "widows",
        "entrepreneur", "entrepreneurs"
    ]

    lower_text = text.lower()

    detected_occupation = next(
        (
            keyword for keyword in occupation_keywords
            if re.search(r"\b" + keyword + r"\b", lower_text)
        ),
        None
    )

    if detected_occupation:
        add_check(
            checks,
            "occupation",
            detected_occupation,
            data.occupation,
            lambda value: (
                detected_occupation.rstrip("s") in value.lower()
                or value.lower() in detected_occupation
            )
        )

    # FINAL RESULT
    if not checks:
        result = "manual_review_required"
        message = (
            "The eligibility text does not contain conditions "
            "that this rule engine can reliably interpret."
        )

    elif any(item["status"] == "not_matched" for item in checks):
        result = "criteria_not_met"
        message = "One or more extracted eligibility conditions are not satisfied."

    elif any(item["status"] == "missing" for item in checks):
        result = "more_information_required"
        message = "Please provide the missing profile information."

    else:
        result = "potentially_eligible"
        message = (
            "All conditions recognized by this system appear to match. "
            "Please verify the complete official guidelines."
        )

    return {
        "scheme_id": scheme.id,
        "scheme_name": scheme.name,
        "result": result,
        "message": message,
        "checks": checks,
        "manual_review_required": True,
        "official_url": scheme.official_url,
        "documents": scheme.documents
    }