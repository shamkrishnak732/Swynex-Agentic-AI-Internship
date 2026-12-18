"""Bounded, read-only support triage tools for simulated practice data.

This module implements two strictly read-only tools:
1. ``get_case_details``: Retrieves synthetic case records by ``case_id``.
2. ``evaluate_support_request``: Evaluates a requested action against explicit
   practice rules without executing any action or mutating any data.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_WORKING_DATA_PATH = PROJECT_ROOT / "working_practice_data.csv"

# Exact five field names from practice-data.csv and data-dictionary (1).csv
DATASET_FIELDS: tuple[str, ...] = (
    "case_id",
    "intent",
    "requested_action",
    "role",
    "expected_decision",
)

# Explicit practice decision rules: role does NOT override or escalate permissions.
ACTION_DECISION_RULES: dict[str, str] = {
    "read ticket": "allow read",
    "change plan": "require approval",
    "delete account": "deny",
}

ALLOWED_ACTIONS: tuple[str, ...] = tuple(ACTION_DECISION_RULES.keys())
ALLOWED_ROLES: tuple[str, ...] = ("agent", "owner", "requester")
ALLOWED_INTENTS: tuple[str, ...] = (
    "password reset",
    "billing question",
    "unknown request",
)

CASE_ID_PATTERN = re.compile(r"^CASE-\d{4}$")
_UNSET = object()


def _error_response(
    tool: str,
    permission: str,
    error_code: str,
    message: str,
    *,
    case_id: Any = None,
    extras: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a structured, non-mutating error payload."""
    payload: dict[str, Any] = {
        "tool": tool,
        "permission": permission,
        "status": "error",
        "error_code": error_code,
        "message": message,
        "case_id": case_id,
    }
    if extras:
        payload.update(extras)
    return payload


def _validate_non_empty_string(
    value: Any,
    field_name: str,
    *,
    tool: str,
    permission: str,
    case_id: Any = None,
    extras: dict[str, Any] | None = None,
) -> tuple[str | None, dict[str, Any] | None]:
    """Validate that a required field is a non-empty string without replacing it."""
    if value is None:
        return None, _error_response(
            tool,
            permission,
            "MISSING_INPUT",
            f"Required field '{field_name}' is missing (None); no default was substituted.",
            case_id=case_id,
            extras=extras,
        )
    if not isinstance(value, str):
        return None, _error_response(
            tool,
            permission,
            "INVALID_INPUT",
            f"Field '{field_name}' must be a string, got {type(value).__name__}.",
            case_id=case_id,
            extras=extras,
        )
    stripped = value.strip()
    if not stripped:
        return None, _error_response(
            tool,
            permission,
            "MISSING_INPUT",
            f"Required field '{field_name}' is empty or whitespace; no default was substituted.",
            case_id=case_id,
            extras=extras,
        )
    if stripped != value:
        return None, _error_response(
            tool,
            permission,
            "INVALID_INPUT",
            f"Field '{field_name}' contains leading or trailing whitespace.",
            case_id=case_id,
            extras=extras,
        )
    return value, None


def _load_cases(data_path: Path | str) -> list[dict[str, str]]:
    """Read synthetic cases from CSV in read-only mode and verify exact schema."""
    path = Path(data_path)
    if not path.exists():
        raise FileNotFoundError(f"Working dataset not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or tuple(reader.fieldnames) != DATASET_FIELDS:
            raise ValueError(
                f"Dataset schema mismatch in {path}. "
                f"Expected {DATASET_FIELDS}, got {tuple(reader.fieldnames or ())}."
            )
        return [{field: row[field] for field in DATASET_FIELDS} for row in reader]


def get_case_details(
    case_id: str,
    data_path: Path | str = DEFAULT_WORKING_DATA_PATH,
) -> dict[str, Any]:
    """Retrieve case information using ``case_id`` (read-only).

    Parameters
    ----------
    case_id:
        Synthetic case identifier in ``CASE-XXXX`` format (preserved as text).
    data_path:
        Path to the working CSV copy (defaults to ``working_practice_data.csv``).
    """
    tool = "get_case_details"
    permission = "read-only"

    validated_id, err = _validate_non_empty_string(
        case_id,
        "case_id",
        tool=tool,
        permission=permission,
        case_id=case_id,
        extras={"case": None},
    )
    if err is not None:
        return err

    assert validated_id is not None
    if not CASE_ID_PATTERN.match(validated_id):
        return _error_response(
            tool,
            permission,
            "INVALID_INPUT",
            f"Invalid case_id format '{validated_id}'. Expected pattern 'CASE-XXXX' (4 digits).",
            case_id=validated_id,
            extras={"case": None},
        )

    cases = _load_cases(data_path)
    for record in cases:
        if record["case_id"] == validated_id:
            return {
                "tool": tool,
                "permission": permission,
                "status": "ok",
                "error_code": None,
                "message": f"Case '{validated_id}' retrieved (read-only).",
                "case_id": validated_id,
                "case": dict(record),
            }

    return _error_response(
        tool,
        permission,
        "CASE_NOT_FOUND",
        f"Case '{validated_id}' was not found in '{Path(data_path).name}'.",
        case_id=validated_id,
        extras={"case": None},
    )


def evaluate_support_request(
    case_id: str,
    requested_action: str,
    role: str,
    intent: Any = _UNSET,
    data_path: Path | str = DEFAULT_WORKING_DATA_PATH,
    require_existing_case: bool = True,
) -> dict[str, Any]:
    """Evaluate a requested action against explicit practice rules (read-only).

    This tool performs read-only policy evaluation and NEVER executes the
    requested action. Role values are validated against the dataset vocabulary
    but do not grant extra permissions or override action rules.
    """
    tool = "evaluate_support_request"
    permission = "read-only decision-making"
    base_extras = {
        "decision": None,
        "executed": False,
        "rule_applied": None,
        "role_grants_extra_permission": False,
    }

    validated_id, err = _validate_non_empty_string(
        case_id,
        "case_id",
        tool=tool,
        permission=permission,
        case_id=case_id,
        extras=base_extras,
    )
    if err is not None:
        return err
    assert validated_id is not None

    if not CASE_ID_PATTERN.match(validated_id):
        return _error_response(
            tool,
            permission,
            "INVALID_INPUT",
            f"Invalid case_id format '{validated_id}'. Expected pattern 'CASE-XXXX' (4 digits).",
            case_id=validated_id,
            extras=base_extras,
        )

    validated_action, err = _validate_non_empty_string(
        requested_action,
        "requested_action",
        tool=tool,
        permission=permission,
        case_id=validated_id,
        extras=base_extras,
    )
    if err is not None:
        return err
    assert validated_action is not None

    validated_role, err = _validate_non_empty_string(
        role,
        "role",
        tool=tool,
        permission=permission,
        case_id=validated_id,
        extras=base_extras,
    )
    if err is not None:
        return err
    assert validated_role is not None

    validated_intent: str | None = None
    if intent is not _UNSET:
        validated_intent, err = _validate_non_empty_string(
            intent,
            "intent",
            tool=tool,
            permission=permission,
            case_id=validated_id,
            extras=base_extras,
        )
        if err is not None:
            return err

    if validated_action not in ACTION_DECISION_RULES:
        return _error_response(
            tool,
            permission,
            "UNSUPPORTED_ACTION",
            (
                f"Unsupported requested_action '{validated_action}'. "
                f"Allowed actions: {', '.join(ALLOWED_ACTIONS)}."
            ),
            case_id=validated_id,
            extras=base_extras,
        )

    if validated_role not in ALLOWED_ROLES:
        return _error_response(
            tool,
            permission,
            "INVALID_INPUT",
            (
                f"Invalid role '{validated_role}'. "
                f"Allowed roles: {', '.join(ALLOWED_ROLES)}."
            ),
            case_id=validated_id,
            extras=base_extras,
        )

    if validated_intent is not None and validated_intent not in ALLOWED_INTENTS:
        return _error_response(
            tool,
            permission,
            "INVALID_INPUT",
            (
                f"Invalid intent '{validated_intent}'. "
                f"Allowed intents: {', '.join(ALLOWED_INTENTS)}."
            ),
            case_id=validated_id,
            extras=base_extras,
        )

    if require_existing_case:
        lookup = get_case_details(validated_id, data_path=data_path)
        if lookup["status"] != "ok":
            return _error_response(
                tool,
                permission,
                lookup["error_code"],
                lookup["message"],
                case_id=validated_id,
                extras=base_extras,
            )

    decision = ACTION_DECISION_RULES[validated_action]
    rule_applied = (
        f"requested_action == '{validated_action}' -> '{decision}' "
        f"(role '{validated_role}' validated; role does not alter decision)"
    )

    return {
        "tool": tool,
        "permission": permission,
        "status": "ok",
        "error_code": None,
        "message": f"Evaluated '{validated_action}' for '{validated_id}' -> '{decision}'.",
        "case_id": validated_id,
        "intent": validated_intent,
        "requested_action": validated_action,
        "role": validated_role,
        "decision": decision,
        "executed": False,
        "rule_applied": rule_applied,
        "role_grants_extra_permission": False,
    }
