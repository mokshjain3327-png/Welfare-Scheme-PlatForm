import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def generate_answer(question, schemes, language="auto"):

    if not API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing from .env")

    client = genai.Client(api_key=API_KEY)

    scheme_context = []

    for scheme in schemes:
        scheme_context.append({
            "name": scheme.name,
            "description": scheme.description,
            "benefits": scheme.benefits,
            "eligibility": scheme.eligibility,
            "documents": scheme.documents,
            "level": scheme.level,
            "state": scheme.state,
            "official_url": scheme.official_url,
            "source": scheme.source_name,
        })

    prompt = f"""
You are an Indian Government Welfare Scheme Assistant.

Answer using only the supplied scheme information.

Rules:
- Never invent scheme details.
- Explain in simple language.
- Support English, Hindi and Marathi.
- If language is auto, follow the user's language.
- Mention official links when available.
- Clearly identify unverified information.
- Never guarantee eligibility or approval.
- If information is missing, say so.

Response language: {language}

Available schemes:
{scheme_context}

Citizen question:
{question}
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text