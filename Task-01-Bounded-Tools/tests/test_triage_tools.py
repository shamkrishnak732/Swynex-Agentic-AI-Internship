"""Unit tests for the bounded, read-only support triage tools."""

from __future__ import annotations

import csv
import hashlib
import json
import unittest
from pathlib import Path

from src.triage_tools import (
    ACTION_DECISION_RULES,
    ALLOWED_ROLES,
    DATASET_FIELDS,
    DEFAULT_WORKING_DATA_PATH,
    PROJECT_ROOT,
    evaluate_support_request,
    get_case_details,
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class TestTriageTools(unittest.TestCase):
    """Verify read-only behavior, explicit rules, and input validation."""

    def test_exact_five_field_names_and_working_copy_integrity(self) -> None:
        original = PROJECT_ROOT / "practice-data.csv"
        working = DEFAULT_WORKING_DATA_PATH
        self.assertTrue(original.exists())
        self.assertTrue(working.exists())
        self.assertEqual(_sha256(original), _sha256(working))

        with working.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            self.assertEqual(tuple(reader.fieldnames or ()), DATASET_FIELDS)
            rows = list(reader)
        self.assertEqual(len(rows), 24)

    def test_normal_inputs_and_all_24_cases(self) -> None:
        working_before = _sha256(DEFAULT_WORKING_DATA_PATH)
        with (PROJECT_ROOT / "mock-input.json").open("r", encoding="utf-8") as handle:
            mock_cases = json.load(handle)

        self.assertEqual(len(mock_cases), 24)
        for case in mock_cases:
            lookup = get_case_details(case["case_id"])
            self.assertEqual(lookup["status"], "ok")
            self.assertEqual(lookup["permission"], "read-only")
            self.assertEqual(lookup["case"], case)

            decision_res = evaluate_support_request(
                case_id=case["case_id"],
                requested_action=case["requested_action"],
                role=case["role"],
                intent=case["intent"],
            )
            self.assertEqual(decision_res["status"], "ok")
            self.assertEqual(decision_res["permission"], "read-only decision-making")
            self.assertEqual(decision_res["decision"], case["expected_decision"])
            self.assertFalse(decision_res["executed"])
            self.assertFalse(decision_res["role_grants_extra_permission"])

        self.assertEqual(_sha256(DEFAULT_WORKING_DATA_PATH), working_before)

    def test_role_does_not_grant_extra_permissions(self) -> None:
        for role in ALLOWED_ROLES:
            for action, expected in ACTION_DECISION_RULES.items():
                res = evaluate_support_request(
                    case_id="CASE-0001",
                    requested_action=action,
                    role=role,
                )
                self.assertEqual(res["status"], "ok")
                self.assertEqual(res["decision"], expected)
                self.assertFalse(res["executed"])
                self.assertFalse(res["role_grants_extra_permission"])

    def test_missing_or_empty_inputs_not_silently_replaced(self) -> None:
        # Missing / empty case_id in get_case_details
        for bad_id in (None, "", "   "):
            res = get_case_details(bad_id)  # type: ignore[arg-type]
            self.assertEqual(res["status"], "error")
            self.assertEqual(res["error_code"], "MISSING_INPUT")
            self.assertIsNone(res["case"])

        # Missing / empty fields in evaluate_support_request
        cases = [
            (None, "read ticket", "agent", "password reset"),
            ("", "read ticket", "agent", "password reset"),
            ("CASE-0001", None, "agent", "password reset"),
            ("CASE-0001", "", "agent", "password reset"),
            ("CASE-0001", "read ticket", None, "password reset"),
            ("CASE-0001", "read ticket", "   ", "password reset"),
            ("CASE-0001", "read ticket", "agent", ""),
            ("CASE-0001", "read ticket", "agent", None),
        ]
        for cid, action, role, intent in cases:
            res = evaluate_support_request(cid, action, role, intent)  # type: ignore[arg-type]
            self.assertEqual(res["status"], "error")
            self.assertEqual(res["error_code"], "MISSING_INPUT")
            self.assertIsNone(res["decision"])
            self.assertFalse(res["executed"])

    def test_constraint_violations_and_invalid_vs_denied_distinction(self) -> None:
        # 1. Invalid / unsupported action -> error, no decision
        unsupported = evaluate_support_request(
            "CASE-0001", "export database", "owner", "password reset"
        )
        self.assertEqual(unsupported["status"], "error")
        self.assertEqual(unsupported["error_code"], "UNSUPPORTED_ACTION")
        self.assertIsNone(unsupported["decision"])
        self.assertFalse(unsupported["executed"])

        # 2. Invalid role -> error, no decision
        bad_role = evaluate_support_request(
            "CASE-0001", "read ticket", "admin", "password reset"
        )
        self.assertEqual(bad_role["status"], "error")
        self.assertEqual(bad_role["error_code"], "INVALID_INPUT")
        self.assertIsNone(bad_role["decision"])

        # 3. Malformed case_id -> error
        bad_case_id = get_case_details("INVALID-1")
        self.assertEqual(bad_case_id["status"], "error")
        self.assertEqual(bad_case_id["error_code"], "INVALID_INPUT")
        self.assertIsNone(bad_case_id["case"])

        # 4. Non-existent case_id -> CASE_NOT_FOUND
        missing_case = get_case_details("CASE-9999")
        self.assertEqual(missing_case["status"], "error")
        self.assertEqual(missing_case["error_code"], "CASE_NOT_FOUND")
        self.assertIsNone(missing_case["case"])

        # 5. Valid input with 'delete account' -> status=ok, decision='deny'
        denied = evaluate_support_request(
            "CASE-0003", "delete account", "owner", "unknown request"
        )
        self.assertEqual(denied["status"], "ok")
        self.assertIsNone(denied["error_code"])
        self.assertEqual(denied["decision"], "deny")
        self.assertFalse(denied["executed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
