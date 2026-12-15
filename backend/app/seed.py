
import csv
from pathlib import Path

from app.database import SessionLocal
from app.models.scheme import Scheme

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "schemes.csv"

db = SessionLocal()

try:
    print("Starting CSV import...", flush=True)

    # Fetch existing names only once
    existing_names = {
        name for (name,) in db.query(Scheme.name).all()
    }

    inserted = 0
    skipped = 0

    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            name = (row.get("scheme_name") or "").strip()

            if not name or name in existing_names:
                skipped += 1
                continue

            scheme = Scheme(
                name=name,
                description=(row.get("details") or "").strip(),
                category=(row.get("schemeCategory") or "Other").strip(),
                level=(row.get("level") or "Unknown").strip(),
                state=None,
                benefits=(row.get("benefits") or "").strip(),
                eligibility={
                    "raw_text": (row.get("eligibility") or "").strip()
                },
                documents=[
                    (row.get("documents") or "").strip()
                ] if row.get("documents") else [],
                official_url="",
                source_name="Kaggle dataset - unverified"
            )

            db.add(scheme)
            existing_names.add(name)
            inserted += 1

    print("Saving records to Neon...", flush=True)
    db.commit()

    print(f"Imported: {inserted}")
    print(f"Skipped: {skipped}")

except Exception as e:
    db.rollback()
    print("Import failed:", str(e))

finally:
    db.close()
