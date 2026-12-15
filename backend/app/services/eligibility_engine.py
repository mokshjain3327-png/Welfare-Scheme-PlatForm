import re


def flatten_eligibility(value):
    """Convert dictionary/list/text eligibility data into searchable text."""
    if isinstance(value, dict):
        return " ".join(
            f"{key}: {flatten_eligibility(item)}"
            for key, item in value.items()
        )

    if isinstance(value, list):
        return " ".join(flatten_eligibility(item) for item in value)

    if value is None:
        return ""

    return str(value)


def extract_number(value):
    """Convert values such as 2 lakh or 50000 into numbers."""
    value = str(value).lower().replace(",", "").replace("₹", "").strip()

    match = re.search(r"(\d+(?:\.\d+)?)\s*(lakh|lakhs|lac|crore|crores)?", value)

    if not match:
        return None

    number = float(match.group(1))
    unit = match.group(2)

    if unit in ["lakh", "lakhs", "lac"]:
        number *= 100000
    elif unit in ["crore", "crores"]:
        number *= 10000000

    return number


def evaluate_eligibility(eligibility, profile):
    text = flatten_eligibility(eligibility).lower()
    results = []

    def add_result(name, status, explanation):
        results.append({
            "criterion": name,
            "status": status,
            "explanation": explanation
        })

    # AGE
    age = profile.age

    age_range = re.search(
        r"(?:age|aged)[^0-9]{0,25}(\d{1,3})\s*(?:to|-|–)\s*(\d{1,3})",
        text
    )

    if age_range:
        low, high = map(int, age_range.groups())

        if age is None:
            add_result("Age", "missing", f"Required age range: {low}-{high}.")
        elif low <= age <= high:
            add_result("Age", "matched", f"Your age ({age}) is within {low}-{high}.")
        else:
            add_result("Age", "not_matched", f"Required age range: {low}-{high}.")

    # INCOME
    income_match = re.search(
        r"(?:annual family income|annual income|family income|income)"
        r"[^.]{0,50}?(?:below|less than|not exceed|up to|maximum of|"
        r"should not exceed|at most)\s*(?:rs\.?|inr)?\s*"
        r"([\d,.]+)\s*(lakh|lakhs|lac|crore|crores)?",
        text
    )

    if income_match:
        limit = extract_number(" ".join(income_match.groups()))
        income = profile.annual_income

        if income is None:
            add_result("Annual income", "missing", "Enter your annual income.")
        elif limit is not None and income <= limit:
            add_result("Annual income", "matched", "Your income is within the stated limit.")
        elif limit is not None:
            add_result("Annual income", "not_matched", "Your income exceeds the stated limit.")

    # STATE
    state_match = re.search(
        r"(?:resident of|residents of|belongs to|domicile of)\s+"
        r"([a-z ]+?)(?:[.,;]|$)",
        text
    )

    if state_match:
        required_state = state_match.group(1).strip()
        user_state = (profile.state or "").strip().lower()

        if not user_state:
            add_result("State", "missing", f"Required residence: {required_state}.")
        elif required_state in user_state or user_state in required_state:
            add_result("State", "matched", "Your state matches the stated residence.")
        else:
            add_result("State", "not_matched", f"Required residence: {required_state}.")

    # GENDER
    if re.search(r"\b(female|women|woman|girl)\b", text):
        if profile.gender is None:
            add_result("Gender", "missing", "Enter your gender.")
        elif profile.gender.lower() in ["female", "woman"]:
            add_result("Gender", "matched", "The stated female criterion matches.")
        else:
            add_result("Gender", "not_matched", "The scheme description specifies female applicants.")

    elif re.search(r"\b(male|men|man|boy)\b", text):
        if profile.gender is None:
            add_result("Gender", "missing", "Enter your gender.")
        elif profile.gender.lower() in ["male", "man"]:
            add_result("Gender", "matched", "The stated male criterion matches.")
        else:
            add_result("Gender", "not_matched", "The scheme description specifies male applicants.")

    # CATEGORY
    category_match = re.search(r"\b(sc|st|obc|ews|general)\b", text)

    if category_match:
        required_category = category_match.group(1).upper()
        user_category = (profile.category or "").upper()

        if not user_category:
            add_result("Category", "missing", f"Enter your category ({required_category}).")
        elif user_category == required_category:
            add_result("Category", "matched", "Your category matches.")
        else:
            add_result("Category", "not_matched", f"Required category: {required_category}.")

    # If nothing was confidently recognized
    if not results:
        add_result(
            "Eligibility criteria",
            "manual_review",
            "The scheme criteria could not be reliably interpreted automatically."
        )

    # Overall result
    statuses = [item["status"] for item in results]

    if "not_matched" in statuses:
        overall = "criteria_not_matched"
    elif "missing" in statuses:
        overall = "more_information_required"
    elif "manual_review" in statuses:
        overall = "manual_review_required"
    else:
        overall = "criteria_matched"

    return {
        "overall_status": overall,
        "criteria": results,
        "disclaimer": (
            "This is preliminary eligibility guidance, not official "
            "confirmation or a guarantee of government scheme approval."
        )
    }