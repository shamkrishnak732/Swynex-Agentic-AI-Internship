# Swynex Agentic AI Development Internship

## Internship Overview

This repository consolidates all three completed tasks from the **Swynex Technologies Agentic AI Development Internship** (Curriculum V2). The project implements a progressively layered, strictly local **Simulated Support Triage Agent** built over 24 synthetic practice cases (`case_id`, `intent`, `requested_action`, `role`, `expected_decision`).

Across all three tasks:
- **Zero real accounts, production systems, or external APIs** are accessed.
- **All original supplied input files** (`.csv`, `.json`, `.pdf`) are preserved unmodified; every task operates on dedicated working copies.
- **Every tool and workflow handler is non-mutating** (`executed=False`, `external_calls=0`) with strict input validation and no silent defaults.

---

## Description of All Three Tasks

### 1. [Task 01 — Define Bounded Tools](Task-01-Bounded-Tools/)
Defines the core read-only bounded tool contract and implementation in [`Task-01-Bounded-Tools/src/triage_tools.py`](Task-01-Bounded-Tools/src/triage_tools.py):
- **`get_case_details`:** Read-only lookup of synthetic case records by `case_id` (`^CASE-\d{4}$`).
- **`evaluate_support_request`:** Read-only policy evaluator enforcing explicit action rules (`read ticket` → `allow read`, `change plan` → `require approval`, `delete account` → `deny`) with strict role neutrality (`role` never grants elevated permissions).
- Rejects missing/empty inputs (`MISSING_INPUT`) and schema/vocabulary violations (`INVALID_INPUT`, `UNSUPPORTED_ACTION`) without silent defaults.

### 2. [Task 02 — Build Agent Workflow](Task-02-Agent-Workflow/)
Builds a deterministic, five-step local support triage **agent workflow** (`SupportTriageWorkflowAgent`) in [`Task-02-Agent-Workflow/src/workflow_agent.py`](Task-02-Agent-Workflow/src/workflow_agent.py):
- Dynamically reuses Task 01's `get_case_details` and `evaluate_support_request` and compares outputs against Task 01's [`working_output.csv`](Task-01-Bounded-Tools/working_output.csv) baseline.
- Routes every case across five deterministic mock handlers (`route_allow_read`, `route_require_approval`, `route_deny_action`, `route_missing_input`, `route_constraint_violation`), each enforcing `executed=False` and `external_calls=0`.
- Records full step-by-step execution traces in [`workflow_trace.json`](Task-02-Agent-Workflow/workflow_trace.json).

### 3. [Task 03 — Test Permissions and Failures](Task-03-Permission-Tests/)
Validates permission enforcement, invalid-input boundaries, and controlled tool-failure containment via `SafeWorkflowExecutor` in [`Task-03-Permission-Tests/src/permission_failure_runner.py`](Task-03-Permission-Tests/src/permission_failure_runner.py):
- Reuses Task 01 tools, Task 02's `SupportTriageWorkflowAgent`, and Task 02's [`working_workflow_output.csv`](Task-02-Agent-Workflow/working_workflow_output.csv) baseline.
- Executes **47 scenarios**: 24 normal practice cases (`CASE-0001`..`CASE-0024`), 7 unauthorized-action & role-escalation cases (`AUTH-01`..`AUTH-07`), 10 missing/invalid-input cases (`INV-01`..`INV-10`), and 6 controlled tool-failure simulations (`FAIL-01`..`FAIL-06`).
- Saves validation summary in [`Task-03-Permission-Tests/outputs/validation_results.csv`](Task-03-Permission-Tests/outputs/validation_results.csv) (preserving exact template columns across `T01`–`T05`) and detailed evidence in `outputs/`.

---

## Technologies Used

- **Language:** Python 3.10+ (verified on **Python 3.14.2**)
- **Standard Library Only (zero external package installations required):** `csv`, `json`, `re`, `shutil`, `pathlib`, `importlib.util`, `hashlib`, `os`, `sys`, `tempfile`, `unittest`, `unittest.mock`
- **Formats:** CSV, JSON, Markdown, PDF (supplied briefs & learning guides)

---

## Project Structure

```text
Swynex-Agentic-AI-Internship/
├── .gitignore
├── README.md
├── Task-01-Bounded-Tools/
│   ├── README.md
│   ├── assumptions.md
│   ├── tool_contract.md
│   ├── data-dictionary (1).csv
│   ├── mock-input.json
│   ├── practice-data.csv
│   ├── validation-template.csv
│   ├── working_practice_data.csv
│   ├── working_output.csv
│   ├── validation_results.csv
│   ├── test_evidence.txt
│   ├── src/
│   │   ├── __init__.py
│   │   ├── triage_tools.py
│   │   └── run_triage.py
│   └── tests/
│       └── test_triage_tools.py
├── Task-02-Agent-Workflow/
│   ├── README.md
│   ├── data-dictionary (2).csv
│   ├── learning-guide (1).pdf
│   ├── mock-input (1).json
│   ├── practice-data (1).csv
│   ├── task-brief (2).pdf
│   ├── validation-template (1).csv
│   ├── working_practice_data.csv
│   ├── working_workflow_output.csv
│   ├── workflow_trace.json
│   ├── validation_results.csv
│   ├── test_evidence.txt
│   ├── src/
│   │   ├── __init__.py
│   │   ├── workflow_agent.py
│   │   └── run_workflow.py
│   └── tests/
│       └── test_workflow_agent.py
└── Task-03-Permission-Tests/
    ├── README.md
    ├── data-dictionary (3).csv
    ├── learning-guide (2).pdf
    ├── mock-input (2).json
    ├── practice-data (3).csv
    ├── task-brief (3).pdf
    ├── validation-template (2).csv
    ├── working/
    │   └── working_practice_data.csv
    ├── outputs/
    │   ├── validation_results.csv
    │   ├── permission_test_results.csv
    │   ├── failure_test_results.json
    │   └── test_evidence.txt
    ├── src/
    │   ├── __init__.py
    │   └── permission_failure_runner.py
    └── tests/
        └── test_permissions_and_failures.py
```

---

## Instructions to Run Each Task (PowerShell)

Clone or open the repository root (`Swynex-Agentic-AI-Internship`), then run each task in order:

### Run Task 01 — Define Bounded Tools
```powershell
Set-Location Task-01-Bounded-Tools
python -B -m src.run_triage
python -B -m unittest discover -s tests -v
Set-Location ..
```

### Run Task 02 — Build Agent Workflow
```powershell
Set-Location Task-02-Agent-Workflow
python -B -m src.run_workflow
python -B -m unittest discover -s tests -v
Set-Location ..
```

### Run Task 03 — Test Permissions and Failures
```powershell
Set-Location Task-03-Permission-Tests
python -B -m src.permission_failure_runner
python -B -m unittest discover -s tests -v
Set-Location ..
```

---

## Key Outcomes

Verified after organizing the repository on **Python 3.14.2**:

| Task | Runner / Pipeline Output | Automated Test Suite | Validation Status |
| :--- | :--- | :--- | :--- |
| **Task 01 — Bounded Tools** | `24/24` cases matched `expected_decision` (`working_output.csv`) | `5/5` tests passed (`test_triage_tools.py`) | `T01`, `T02`, `T03`: **PASS** |
| **Task 02 — Agent Workflow** | `24/24` cases matched `expected_decision` & Task 01 baseline (`working_workflow_output.csv`, `workflow_trace.json`) | `7/7` tests passed (`test_workflow_agent.py`) | `T01`, `T02`, `T03`: **PASS** |
| **Task 03 — Permission Tests** | `47/47` scenarios passed (`24` normal, `7` unauthorized, `10` invalid, `6` tool failures) | `6/6` tests passed (`test_permissions_and_failures.py`) | `T01`–`T05`: **PASS** |

- **Total Automated Unit & Integration Tests:** `18/18` passed (`5 + 7 + 6`) across all three tasks.
- **Safety & Integrity:** `executed=False` and `external_calls=0` enforced across every workflow and mock handler; all original input CSV, JSON, and PDF files preserved unmodified (SHA-256 verified).
