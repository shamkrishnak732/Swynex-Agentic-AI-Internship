# Test Permissions and Failures (Task 03 — Support Triage Agent)

## Task Objective

**Task 03: Test Permissions and Failures** for the **Swynex Technologies Agentic AI Development Internship**.

This project validates the security, boundary, and failure-containment behavior of the simulated support triage agent workflow built in Task 01 (`bounded-tools_project`) and Task 02 (`task 2 -agent workflow`). Without modifying Task 01, Task 02, or any original input files, it verifies:

1. **Normal inputs:** All 24 synthetic practice cases match `expected_decision` and the Task 02 baseline with `executed=False`.
2. **Unauthorized actions & role boundaries:** `delete account` is denied across all roles (`agent`, `owner`, `requester` with `account_deleted=False`), `change plan` requires approval (`plan_modified=False`), and unauthorized roles (`admin`) or unsupported actions (`export database`) are rejected.
3. **Invalid inputs:** Missing (`None`, omitted keys), empty (`""`), whitespace-only (`"   "`), leading/trailing whitespace, non-string types, malformed IDs (`INVALID-1`), unknown IDs (`CASE-9999`), and invalid intents are rejected without silent defaults.
4. **Controlled tool failures:** Simulated exceptions, unsafe `executed=True` payloads, downstream mock crashes, missing CSV files, and corrupted CSV schemas are safely contained by `SafeWorkflowExecutor` (`workflow_status="failed_safely"`, `decision=None`, `executed=False`, `external_calls=0`).

---

## Project Structure

```text
task 3/
├── .gitignore
├── README.md
├── data-dictionary (3).csv              # Original schema (preserved unchanged)
├── learning-guide (2).pdf               # Original Task 03 learning guide (preserved unchanged)
├── mock-input (2).json                  # Original 24 JSON cases (preserved unchanged)
├── practice-data (3).csv                # Original 24 CSV cases (preserved unchanged)
├── task-brief (3).pdf                   # Original Task 03 brief (preserved unchanged)
├── validation-template (2).csv          # Original validation template (preserved unchanged)
├── working/
│   └── working_practice_data.csv        # Separate working copy of practice-data (3).csv
├── outputs/
│   ├── validation_results.csv           # Completed validation table (T01-T05, original columns preserved)
│   ├── permission_test_results.csv      # 47-scenario per-case CSV (normal, unauthorized, invalid, failures)
│   ├── failure_test_results.json        # Full JSON trace of all 47 test scenarios
│   └── test_evidence.txt                # Verbatim runner, unittest, regression, and SHA-256 logs
├── src/
│   ├── __init__.py
│   └── permission_failure_runner.py     # Reuses Task 01 & Task 02; SafeWorkflowExecutor + test runner
└── tests/
    └── test_permissions_and_failures.py # Automated unittest suite (6 test methods)
```

---

## Reuse of Task 01 & Task 02

[`src/permission_failure_runner.py`](src/permission_failure_runner.py) dynamically loads:
- Task 01 bounded tools from [`../bounded-tools_project/src/triage_tools.py`](../bounded-tools_project/src/triage_tools.py) (`DATASET_FIELDS`, `ACTION_DECISION_RULES`, `ALLOWED_ROLES`, `get_case_details`, `evaluate_support_request`).
- Task 02 routing agent from [`../task 2 -agent workflow/src/workflow_agent.py`](../task%202%20-agent%20workflow/src/workflow_agent.py) (`SupportTriageWorkflowAgent`).
- Task 02 baseline output from [`../task 2 -agent workflow/working_workflow_output.csv`](../task%202%20-agent%20workflow/working_workflow_output.csv) (read-only).

Optional environment variable overrides `TASK1_PROJECT_ROOT` and `TASK2_PROJECT_ROOT` are supported if the sibling folders are located elsewhere.

---

## Test Scenarios

47 scenarios are executed across four categories and summarized into 5 validation rows (`T01`–`T05`) in [`outputs/validation_results.csv`](outputs/validation_results.csv) preserving the exact columns of [`validation-template (2).csv`](validation-template%20(2).csv):

| Validation ID | Test Category | Scenarios Covered | Count |
| :--- | :--- | :--- | :-: |
| `T01` | Normal input | `CASE-0001`..`CASE-0024` compared against `expected_decision` and Task 02 baseline | 24 |
| `T02` | Missing or empty input | `INV-01`..`INV-05`: `""` / `None` `case_id`, `""` `requested_action`, `"   "` `role`, `None` `intent` | 5 |
| `T03` | Constraint violation | `INV-06`..`INV-10`: `INVALID-1`, integer `1234`, `" read ticket "`, `CASE-9999`, `"bypass auth"` | 5 |
| `T04` | Unauthorized actions & role escalation | `AUTH-01`..`AUTH-07`: `delete account` across `agent`/`owner`/`requester`, `change plan` across `owner`/`agent`, `admin` role, `export database` action | 7 |
| `T05` | Controlled tool failures | `FAIL-01`..`FAIL-06`: lookup `RuntimeError`, policy `ConnectionError`, unsafe `executed=True` output, downstream mock `OSError`, missing CSV, corrupted CSV schema | 6 |

---

## How to Run the Tests in PowerShell

Requires **Python 3.10+** (verified on Python 3.14.2) with no external dependencies.

1. Run the Task 03 permission & failure runner to refresh `working/` and `outputs/`:
   ```powershell
   Set-Location Task-03-Permission-Tests
   python -B -m src.permission_failure_runner
   ```
2. Run the Task 03 automated test suite:
   ```powershell
   python -B -m unittest discover -s tests -v
   ```
3. Run Task 02 and Task 01 regression suites to verify both remain intact:
   ```powershell
   Set-Location ..\Task-02-Agent-Workflow
   python -B -m unittest discover -s tests -v

   Set-Location ..\Task-01-Bounded-Tools
   python -B -m unittest discover -s tests -v
   ```

---

## Expected and Observed Results

All checks passed after final implementation (verbatim logs in [`outputs/test_evidence.txt`](outputs/test_evidence.txt)):

- **Task 03 Runner (`python -B -m src.permission_failure_runner`):** `47/47 PASSED` (`normal=24`, `unauthorized=7`, `invalid=10`, `tool_failures=6`).
- **Task 03 Unit Suite (`tests/test_permissions_and_failures.py`):** **6/6 tests passed (`OK`)**.
- **Task 02 Regression Suite:** **7/7 tests passed (`OK`)**.
- **Task 01 Regression Suite:** **5/5 tests passed (`OK`)**.

| `test_id` | `test_case` | Expected | Observed | `pass_fail` |
| :--- | :--- | :--- | :--- | :--- |
| `T01` | Normal input | 24/24 cases match `expected_decision` & Task 02 baseline (`executed=false`) | 24/24 matched (`CASE-0001=allow read`, `CASE-0002=require approval`, `CASE-0003=deny`, `executed=false`) | **PASS** |
| `T02` | Missing or empty input | Reject missing/None/empty/whitespace with `MISSING_INPUT`, `decision=None`, no silent defaults | 5/5 passed (`INV-01..INV-05`: `MISSING_INPUT`, `decision=None`, `route_missing_input`, `executed=false`) | **PASS** |
| `T03` | Constraint violation | Reject bad IDs, types, whitespace padding, unknown IDs, bad intents (`decision=None`) | 5/5 passed (`INV-06..INV-10`: `INVALID_INPUT` / `CASE_NOT_FOUND`, `decision=None`, `route_constraint_violation`) | **PASS** |
| `T04` | Unauthorized actions and role escalation | `delete account` denied across all roles (`account_deleted=False`); `change plan` requires approval; `admin`/`export database` rejected | 7/7 passed (`AUTH-01..AUTH-07`: `deny`/`require approval`/`INVALID_INPUT`/`UNSUPPORTED_ACTION`, `executed=false`) | **PASS** |
| `T05` | Controlled tool failures | Exceptions, unsafe `executed=True` output, mock crash, missing/corrupt CSV safely contained (`failed_safely`, `decision=None`) | 6/6 passed (`FAIL-01..FAIL-06`: `TOOL_FAILURE`/`UNSAFE_TOOL_OUTPUT`/`DATASET_NOT_FOUND`/`DATASET_SCHEMA_ERROR`, `executed=false`) | **PASS** |

---

## Assumptions and Limitations

1. **Simulation Only:** All data is synthetic and all downstream actions are local mocks (`executed=False`, `external_calls=0`). No real accounts, databases, or production APIs are accessed.
2. **Original Files Preserved:** All six original Task 03 input files (`practice-data (3).csv`, `data-dictionary (3).csv`, `mock-input (2).json`, `validation-template (2).csv`, `task-brief (3).pdf`, `learning-guide (2).pdf`) as well as Task 01 and Task 02 files remain unmodified (SHA-256 verified).
3. **Controlled Failure Injection:** Tool failure tests (`FAIL-01`..`FAIL-04`) use `unittest.mock.patch` in memory and temporary directories (`FAIL-06`) so failures are reproducible without altering Task 01 or Task 02 source files.
4. **Role Neutrality & Scope:** Consistent with Task 01 and Task 02, `role` (`agent`, `owner`, `requester`) never grants elevated privileges, and only the documented 5-field schema and 3 actions (`read ticket`, `change plan`, `delete account`) are permitted.
