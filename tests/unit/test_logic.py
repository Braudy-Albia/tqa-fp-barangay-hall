"""Unit tests for app/logic.py.

Run from the repository root with one command:
    python -m unittest discover -s tests/unit -v
"""
import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "app"))

from logic import (compute_fee, format_reference, is_valid_reference, next_status,  # noqa: E402
                   validate_release, validate_request)

VALID = {
    "document_type": "Barangay Clearance",
    "full_name": "Juan Dela Cruz",
    "purok": "Purok 2",
    "purpose": "Employment requirement",
    "contact_number": "09171234567",
}


class FeeTests(unittest.TestCase):
    def test_ut01_fee_for_each_document_type(self):
        self.assertEqual(compute_fee("Barangay Clearance"), 100)
        self.assertEqual(compute_fee("Certificate of Residency"), 50)
        self.assertEqual(compute_fee("Certificate of Indigency"), 0)

    def test_ut02_unknown_document_type_is_rejected(self):
        with self.assertRaises(ValueError):
            compute_fee("Business Permit")


class ReferenceTests(unittest.TestCase):
    def test_ut03_reference_is_padded_to_four_digits(self):
        self.assertEqual(format_reference(2026, 1), "BRGY-2026-0001")
        self.assertEqual(format_reference(2026, 9999), "BRGY-2026-9999")

    def test_ut04_reference_number_out_of_range(self):
        for number in (0, 10000):
            with self.assertRaises(ValueError):
                format_reference(2026, number)

    def test_ut05_reference_format_check(self):
        self.assertTrue(is_valid_reference("BRGY-2026-0001"))
        self.assertFalse(is_valid_reference("BHR-2026-00001"))
        self.assertFalse(is_valid_reference(""))


class ValidationTests(unittest.TestCase):
    def test_ut06_valid_request_has_no_errors(self):
        self.assertEqual(validate_request(VALID), {})

    def test_ut07_purpose_boundaries(self):
        for purpose, ok in (("a" * 4, False), ("a" * 5, True), ("a" * 200, True), ("a" * 201, False)):
            errors = validate_request(dict(VALID, purpose=purpose))
            self.assertEqual("purpose" not in errors, ok, f"purpose length {len(purpose)}")

    def test_ut08_contact_number_rules(self):
        for contact, ok in (("09171234567", True), ("0917123456", False), ("08171234567", False), ("0917123456a", False)):
            errors = validate_request(dict(VALID, contact_number=contact))
            self.assertEqual("contact_number" not in errors, ok, contact)

    def test_ut09_missing_fields_are_reported(self):
        errors = validate_request({})
        self.assertEqual(set(errors), {"document_type", "full_name", "purok", "purpose", "contact_number"})


class StatusAndReleaseTests(unittest.TestCase):
    def test_ut10_status_moves_in_order_without_skipping(self):
        self.assertEqual(next_status("Pending"), "Processing")
        self.assertEqual(next_status("Processing"), "Ready for release")
        self.assertEqual(next_status("Ready for release"), "Released")
        self.assertIsNone(next_status("Released"))

    def test_ut11_release_date_rules(self):
        submitted, today = date(2026, 12, 10), date(2026, 12, 14)
        self.assertEqual(validate_release("Juan Dela Cruz", "2026-12-14", submitted, today), {})
        self.assertIn("release_date", validate_release("Juan Dela Cruz", "2026-12-15", submitted, today))
        self.assertIn("release_date", validate_release("Juan Dela Cruz", "2026-12-09", submitted, today))
        self.assertIn("claimant_name", validate_release("J", "2026-12-14", submitted, today))


if __name__ == "__main__":
    unittest.main()
