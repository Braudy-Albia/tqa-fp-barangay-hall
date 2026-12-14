"""Create a fresh database with fake demo data.

Run from the app folder:  python seed.py
Passwords come from app/.env (copy .env.example to .env first). They are never committed.
"""
import os
import sys
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

from db import connect, init_schema, load_env
from logic import compute_fee, format_reference

# All names are made up. No real person's data is used.
USERS = [
    ("resident1", "Liza Mae Dumaguit", "resident", "DEMO_RESIDENT_PASSWORD"),
    ("resident2", "Ramon Tabelin", "resident", "DEMO_RESIDENT_PASSWORD"),
    ("secretary", "Carmela Bunao", "secretary", "DEMO_SECRETARY_PASSWORD"),
]

# owner, document type, full name, purok, purpose, contact, status, days ago
REQUESTS = [
    ("resident1", "Barangay Clearance", "Liza Mae Dumaguit", "Purok 1", "Employment requirement", "09171234501", "Released", 12),
    ("resident1", "Certificate of Residency", "Liza Mae Dumaguit", "Purok 1", "Bank account opening", "09171234501", "Ready for release", 6),
    ("resident1", "Certificate of Indigency", "Liza Mae Dumaguit", "Purok 1", "Medical assistance", "09171234501", "Pending", 1),
    ("resident2", "Barangay Clearance", "Ramon Tabelin", "Purok 3", "Business permit renewal", "09181234502", "Processing", 4),
    ("resident2", "Certificate of Indigency", "Ramon Tabelin", "Purok 3", "Scholarship application", "09181234502", "Pending", 2),
    ("resident2", "Certificate of Residency", "Ramon Tabelin", "Purok 3", "School enrollment", "09181234502", "Released", 15),
    ("resident1", "Barangay Clearance", "Jomar Pacquiao Demo", "Purok 2", "Job application abroad", "09191234503", "Pending", 0),
    ("resident2", "Certificate of Residency", "Analyn Sayson", "Purok 4", "Voter registration", "09201234504", "Processing", 3),
    ("resident1", "Certificate of Indigency", "Teodoro Alcoseba", "Purok 5", "Burial assistance", "09211234505", "Ready for release", 5),
    ("resident2", "Barangay Clearance", "Kristine Ompad", "Purok 2", "Loan application", "09221234506", "Pending", 1),
    ("resident1", "Certificate of Residency", "Noel Cabahug", "Purok 6", "Postal ID application", "09231234507", "Released", 20),
    ("resident2", "Certificate of Indigency", "Mylene Ababon", "Purok 4", "Hospital bill discount", "09241234508", "Pending", 0),
]


def main():
    load_env()
    missing = [key for key in ("DEMO_RESIDENT_PASSWORD", "DEMO_SECRETARY_PASSWORD") if not os.environ.get(key)]
    if missing:
        sys.exit("Missing " + ", ".join(missing) + ". Copy .env.example to .env and set the demo passwords.")

    conn = connect()
    init_schema(conn)
    user_ids = {}
    for username, full_name, role, password_key in USERS:
        cur = conn.execute(
            "INSERT INTO users (username, full_name, password_hash, role) VALUES (?, ?, ?, ?)",
            (username, full_name, generate_password_hash(os.environ[password_key]), role),
        )
        user_ids[username] = cur.lastrowid

    today = date.today()
    for number, (owner, doc_type, name, purok, purpose, contact, status, days_ago) in enumerate(REQUESTS, start=1):
        submitted = today - timedelta(days=days_ago)
        released = status == "Released"
        conn.execute(
            """INSERT INTO requests (reference_no, user_id, document_type, full_name, purok, purpose,
               contact_number, fee, status, submitted_on, release_date, claimant_name)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                format_reference(submitted.year, number), user_ids[owner], doc_type, name, purok, purpose,
                contact, compute_fee(doc_type), status, submitted.isoformat(),
                (submitted + timedelta(days=2)).isoformat() if released else None,
                name if released else None,
            ),
        )
    conn.commit()
    conn.close()
    print(f"Database ready: {len(USERS)} users and {len(REQUESTS)} fake requests.")


if __name__ == "__main__":
    main()
