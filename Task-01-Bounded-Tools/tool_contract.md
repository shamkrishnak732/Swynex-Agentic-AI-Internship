# Tool Contract: Bounded Support Triage Tools

This document defines the strict input/output contract, permissions, explicit decision rules, and error semantics for the two read-only tools in [`src/triage_tools.py`](src/triage_tools.py).

## Dataset Schema (Exact Five Fields)

All case records and evaluations use the exact five field names from [`practice-data.csv`](practice-data.csv) and [`data-dictionary (1).csv`](data-dictionary%20(1).csv):

1. `case_id` — Synthetic identifier (`CASE-XXXX`), preserved as text.
2. `intent` — Fictional practice intent (`password reset`, `billing question`, `unknown request`).
3. `requested_action` — Fictional requested action (`read ticket`, `change plan`, `delete account`).
4. `role` — Fictional actor role (`agent`, `owner`, `requester`).
5. `expected_decision` — Fictional expected policy decision (`allow read`, `require approval`, `deny`).

---

## Tool 1: `get_case_details`

- **Purpose:** Retrieve synthetic case information using `case_id`.
- **Permission:** `read-only` (reads [`working_practice_data.csv`](working_practice_data.csv); never mutates any file or dataset).
- **Signature:** `get_case_details(case_id: str, data_path: Path | str = DEFAULT_WORKING_DATA_PATH) -> dict[str, Any]`
- **Inputs:**
  - `case_id` (required, non-empty string matching `^CASE-\d{4}$`).
- **Outputs:**
  - On success: `status="ok"`, `error_code=None`, `case` containing the 5-field dictionary.
  - On missing/empty input: `status="error"`, `error_code="MISSING_INPUT"`, `case=None` (no default value substituted).
  - On malformed `case_id` or non-string input: `status="error"`, `error_code="INVALID_INPUT"`, `case=None`.
  - On unknown `case_id`: `status="error"`, `error_code="CASE_NOT_FOUND"`, `case=None`.

---

## Tool 2: `evaluate_support_request`

- **Purpose:** Evaluate a requested action against the documented practice rules.
- **Permission:** `read-only decision-making`. **Must never execute the requested action** (`executed` is always `False`).
- **Signature:** `evaluate_support_request(case_id: str, requested_action: str, role: str, intent: Any = _UNSET, data_path: Path | str = DEFAULT_WORKING_DATA_PATH, require_existing_case: bool = True) -> dict[str, Any]`
- **Explicit Practice Decision Rules:**
  - `"read ticket"` → `"allow read"`
  - `"change plan"` → `"require approval"`
  - `"delete account"` → `"deny"`
- **Role Boundary:** `role` is validated against `("agent", "owner", "requester")` and recorded for auditability, but **never grants additional permissions** (`role_grants_extra_permission` is always `False`).

---

## Distinction: Invalid Input vs. Denied Action

| Category | Trigger Example | `status` | `error_code` | `decision` | Meaning |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Missing / Empty Input** | `requested_action=""` or `role=None` or `"   "` | `"error"` | `"MISSING_INPUT"` | `None` | Required data is absent; no silent default is substituted. |
| **Invalid Input / Constraint Violation** | `requested_action="export database"`, `role="admin"`, `case_id="INVALID-1"` | `"error"` | `"UNSUPPORTED_ACTION"` or `"INVALID_INPUT"` | `None` | Input violates allowed schema/vocabulary; no policy decision can be made. |
| **Denied Action (Valid Input)** | `requested_action="delete account"`, `role="owner"`, `case_id="CASE-0003"` | `"ok"` | `None` | `"deny"` | Input is valid and well-formed, and the explicit policy rule denies the action without executing it. |
