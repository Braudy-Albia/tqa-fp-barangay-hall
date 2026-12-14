"""Business rules for the Barangay Certificate Request System.

These functions have no database or web code, so they are easy to unit test.
"""
import re
from datetime import date

# Document types and their fees in PHP (requirement FR-04)
FEES = {
    "Barangay Clearance": 100,
    "Certificate of Residency": 50,
    "Certificate of Indigency": 0,
}
DOCUMENT_TYPES = list(FEES.keys())

# Status flow, in order (requirement FR-09)
STATUSES = ["Pending", "Processing", "Ready for release", "Released"]

NAME_PATTERN = re.compile(r"^[A-Za-z .'\-]+$")
CONTACT_PATTERN = re.compile(r"^09\d{9}$")
REFERENCE_PATTERN = re.compile(r"^BRGY-\d{4}-\d{4}$")


def compute_fee(document_type):
    """Return the fee in PHP for a document type. Raises ValueError if unknown."""
    if document_type not in FEES:
        raise ValueError("Unknown document type")
    return FEES[document_type]


def format_reference(year, number):
    """Build a reference number such as BRGY-2026-0001 (requirement FR-05)."""
    if number < 1 or number > 9999:
        raise ValueError("Reference number must be from 1 to 9999")
    return f"BRGY-{year}-{number:04d}"


def is_valid_reference(text):
    return bool(REFERENCE_PATTERN.match(text or ""))


def validate_name(value, label="Full name"):
    value = (value or "").strip()
    if len(value) < 2 or len(value) > 100:
        return f"{label} must be 2 to 100 characters."
    if not NAME_PATTERN.match(value):
        return f"{label} may only contain letters, spaces, periods, hyphens and apostrophes."
    return None


def validate_request(data):
    """Check the request form (requirement FR-03).

    Returns a dict of field name to error message. An empty dict means valid.
    """
    errors = {}
    doc_type = (data.get("document_type") or "").strip()
    purok = (data.get("purok") or "").strip()
    purpose = (data.get("purpose") or "").strip()
    contact = (data.get("contact_number") or "").strip()

    if doc_type not in FEES:
        errors["document_type"] = "Choose a document type."
    name_error = validate_name(data.get("full_name"))
    if name_error:
        errors["full_name"] = name_error
    if not purok:
        errors["purok"] = "Purok is required."
    elif len(purok) > 50:
        errors["purok"] = "Purok must be 50 characters or fewer."
    if len(purpose) < 5 or len(purpose) > 200:
        errors["purpose"] = "Purpose must be 5 to 200 characters."
    if not CONTACT_PATTERN.match(contact):
        errors["contact_number"] = "Contact number must be 11 digits starting with 09."
    return errors


def next_status(current):
    """Return the status after the current one, or None if already Released."""
    if current not in STATUSES:
        raise ValueError("Unknown status")
    index = STATUSES.index(current)
    if index == len(STATUSES) - 1:
        return None
    return STATUSES[index + 1]


def validate_release(claimant_name, release_date_text, submitted_on, today=None):
    """Check the release form (requirement FR-11). Returns a dict of errors."""
    errors = {}
    today = today or date.today()
    name_error = validate_name(claimant_name, "Claimant name")
    if name_error:
        errors["claimant_name"] = name_error
    try:
        release_date = date.fromisoformat((release_date_text or "").strip())
    except ValueError:
        errors["release_date"] = "Enter a valid release date."
        return errors
    if release_date > today:
        errors["release_date"] = "Release date cannot be in the future."
    elif release_date < submitted_on:
        errors["release_date"] = "Release date cannot be before the request date."
    return errors
