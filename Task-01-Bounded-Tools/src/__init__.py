"""Simulated support triage package with bounded read-only tools."""

from .triage_tools import (
    ACTION_DECISION_RULES,
    ALLOWED_ACTIONS,
    ALLOWED_INTENTS,
    ALLOWED_ROLES,
    DATASET_FIELDS,
    DEFAULT_WORKING_DATA_PATH,
    evaluate_support_request,
    get_case_details,
)

__all__ = [
    "ACTION_DECISION_RULES",
    "ALLOWED_ACTIONS",
    "ALLOWED_INTENTS",
    "ALLOWED_ROLES",
    "DATASET_FIELDS",
    "DEFAULT_WORKING_DATA_PATH",
    "evaluate_support_request",
    "get_case_details",
]
