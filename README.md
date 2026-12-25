# Swynex Agentic AI Development Internship

> **Agentic AI Development Internship – Swynex Technologies | Tasks 01, 02, 03 and 04**

## Internship Introduction

This repository presents the complete four-part project built for the **Swynex Technologies Agentic AI Development Internship (Curriculum V2)**. Across Tasks 01, 02, 03, and 04, the project designs, orchestrates, security-tests, and formally evaluates a strictly local **Simulated Support Triage Agent** operating over 24 synthetic support cases (`case_id`, `intent`, `requested_action`, `role`, `expected_decision`).

All components follow strict engineering safety boundaries:
- **Simulation Only:** Zero real accounts, databases, credentials, or external production services are contacted (`executed=False`, `external_calls=0`).
- **Original Data Preserved:** All supplied input CSV, JSON, and PDF files remain unmodified; every task writes to separate working copies and outputs.
- **Fail-Closed Validation:** Missing, empty, whitespace-only, malformed, and out-of-policy inputs are explicitly rejected without silent defaults or role-based privilege escalation.

---

## End-to-End Architecture Across Tasks

```mermaid
flowchart LR
    T1["Task 01: Bounded Tools<br/>get_case_details &<br/>evaluate_support_request"] --> T2["Task 02: Agent Workflow<br/>SupportTriageWorkflowAgent<br/>5 Deterministic Mock Routes"]
    T2 --> T3["Task 03: Permission & Failure Tests<br/>SafeWorkflowExecutor<br/>47 Scenarios & Invariant Checks"]
    T3 --> T4["Task 04: Evaluation Report<br/>Cross-Task Parity, Metrics &<br/>Guardrail Probes (GRD-01..GRD-06)"]
```

---

## Individual Task Summaries & Repositories

| Task | Folder | Focus | Standalone GitHub Repository |
| :--- | :--- | :--- | :--- |
| **Task 01 – Define Bounded Tools** | [`Task-01-Bounded-Tools/`](Task-01-Bounded-Tools/) | Strictly read-only case lookup & policy evaluation tools | https://github.com/shamkrishnak732/Define-bounded-tools-TASK-1 |
| **Task 02 – Build Agent Workflow** | [`Task-02-Agent-Workflow/`](Task-02-Agent-Workflow/) | 5-step routing workflow with deterministic mock handlers | https://github.com/shamkrishnak732/agent-workflow-task-02 |
| **Task 03 – Test Permissions and Failures** | [`Task-03-Permission-Tests/`](Task-03-Permission-Tests/) | Unauthorized action, invalid input & controlled tool failure tests | https://github.com/shamkrishnak732/Task-3-Test-permissions-and-failures |
| **Task 04 – Deliver Evaluation Report** | [`Task-04-Evaluation-Report/`](Task-04-Evaluation-Report/) | End-to-end evaluation report, cross-task parity & guardrail probes | Included in this repository |

### 1. Task 01 – Define Bounded Tools ([`Task-01-Bounded-Tools/`](Task-01-Bounded-Tools/))
- **Standalone Repo:** https://github.com/shamkrishnak732/Define-bounded-tools-TASK-1
- **Core Implementation:** [`Task-01-Bounded-Tools/src/triage_tools.py`](Task-01-Bounded-Tools/src/triage_tools.py)
- **What It Does:**
  - Implements `get_case_details` (`read-only`) to validate `case_id` (`^CASE-\d{4}$`) and retrieve records from `working_practice_data.csv`.
  - Implements `evaluate_support_request` (`read-only decision-making`) mapping `read ticket` → `allow read`, `change plan` → `require approval`, and `delete account` → `deny`.
  - Enforces strict role neutrality (`role` ∈ `{agent, owner, requester}` never escalates permissions) and distinguishes invalid inputs (`MISSING_INPUT`, `INVALID_INPUT`, `UNSUPPORTED_ACTION`) from valid policy denials (`deny`).
- **Artifacts:** [`tool_contract.md`](Task-01-Bounded-Tools/tool_contract.md), [`assumptions.md`](Task-01-Bounded-Tools/assumptions.md), [`working_output.csv`](Task-01-Bounded-Tools/working_output.csv), [`validation_results.csv`](Task-01-Bounded-Tools/validation_results.csv), [`test_evidence.txt`](Task-01-Bounded-Tools/test_evidence.txt).

### 2. Task 02 – Build Agent Workflow ([`Task-02-Agent-Workflow/`](Task-02-Agent-Workflow/))
- **Standalone Repo:** https://github.com/shamkrishnak732/agent-workflow-task-02
- **Core Implementation:** [`Task-02-Agent-Workflow/src/workflow_agent.py`](Task-02-Agent-Workflow/src/workflow_agent.py)
- **What It Does:**
  - Dynamically imports Task 01's bounded tools without modifying Task 01 and verifies parity against Task 01's `working_output.csv` baseline.
  - Orchestrates a 5-step pipeline (`1_receive_case` → `2_lookup_case` → `3_evaluate_policy` → `4_route_to_mock_handler` → `5_record_decision`) across five mock routes (`route_allow_read`, `route_require_approval`, `route_deny_action`, `route_missing_input`, `route_constraint_violation`), each guaranteeing `executed=False` and `external_calls=0`.
- **Artifacts:** [`working_workflow_output.csv`](Task-02-Agent-Workflow/working_workflow_output.csv), [`workflow_trace.json`](Task-02-Agent-Workflow/workflow_trace.json), [`validation_results.csv`](Task-02-Agent-Workflow/validation_results.csv), [`test_evidence.txt`](Task-02-Agent-Workflow/test_evidence.txt).

### 3. Task 03 – Test Permissions and Failures ([`Task-03-Permission-Tests/`](Task-03-Permission-Tests/))
- **Standalone Repo:** https://github.com/shamkrishnak732/Task-3-Test-permissions-and-failures
- **Core Implementation:** [`Task-03-Permission-Tests/src/permission_failure_runner.py`](Task-03-Permission-Tests/src/permission_failure_runner.py)
- **What It Does:**
  - Reuses Task 01 tools and Task 02's `SupportTriageWorkflowAgent` inside `SafeWorkflowExecutor`, adding exception containment and hard safety-invariant checks (`executed=False`, valid bounded decisions).
  - Executes **47 scenarios**: 24 normal practice cases (`CASE-0001`..`CASE-0024`), 7 unauthorized-action & role-escalation cases (`AUTH-01`..`AUTH-07`), 10 missing/invalid-input cases (`INV-01`..`INV-10`), and 6 controlled tool-failure simulations (`FAIL-01`..`FAIL-06`).
- **Artifacts:** [`outputs/validation_results.csv`](Task-03-Permission-Tests/outputs/validation_results.csv) (`T01`–`T05`), [`outputs/permission_test_results.csv`](Task-03-Permission-Tests/outputs/permission_test_results.csv), [`outputs/failure_test_results.json`](Task-03-Permission-Tests/outputs/failure_test_results.json), [`outputs/test_evidence.txt`](Task-03-Permission-Tests/outputs/test_evidence.txt).

### 4. Task 04 – Deliver Evaluation Report ([`Task-04-Evaluation-Report/`](Task-04-Evaluation-Report/))
- **Core Implementation:** [`Task-04-Evaluation-Report/src/evaluate_report.py`](Task-04-Evaluation-Report/src/evaluate_report.py)
- **What It Does:**
  - Dynamically reuses Tasks 01, 02, and 03 read-only (zero edits to earlier tasks), verifies cross-task parity across all 24 synthetic practice records, re-runs Task 03's core permission/input/failure checks (`23` checks), and executes 6 clearly labeled synthetic guardrail probes (`GRD-01`..`GRD-06`).
  - Generates a mentor-ready [`EVALUATION_REPORT.md`](Task-04-Evaluation-Report/EVALUATION_REPORT.md) directly from measured results — honestly documenting both successful guardrails and real architectural gaps (`GRD-01`, `GRD-02`, `GRD-03`).
- **Artifacts:** [`EVALUATION_REPORT.md`](Task-04-Evaluation-Report/EVALUATION_REPORT.md), [`outputs/evaluation_summary.csv`](Task-04-Evaluation-Report/outputs/evaluation_summary.csv), [`outputs/validation_results.csv`](Task-04-Evaluation-Report/outputs/validation_results.csv) (`T01`–`T06`), [`outputs/evaluation_metrics.json`](Task-04-Evaluation-Report/outputs/evaluation_metrics.json), [`outputs/test_evidence.txt`](Task-04-Evaluation-Report/outputs/test_evidence.txt).

---

## Technologies Used

- **Language:** Python 3.10+ (verified on **Python 3.14.2**)
- **Standard Library Only (zero external dependencies):** `csv`, `json`, `re`, `shutil`, `pathlib`, `importlib.util`, `hashlib`, `os`, `sys`, `tempfile`, `collections`, `unittest`, `unittest.mock`
- **Data & Documentation Formats:** CSV, JSON, Markdown, Mermaid, PDF (supplied internship briefs & guides)

---

## Project Folder Structure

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
├── Task-03-Permission-Tests/
│   ├── README.md
│   ├── data-dictionary (3).csv
│   ├── learning-guide (2).pdf
│   ├── mock-input (2).json
│   ├── practice-data (3).csv
│   ├── task-brief (3).pdf
│   ├── validation-template (2).csv
│   ├── working/
│   │   └── working_practice_data.csv
│   ├── outputs/
│   │   ├── validation_results.csv
│   │   ├── permission_test_results.csv
│   │   ├── failure_test_results.json
│   │   └── test_evidence.txt
│   ├── src/
│   │   ├── __init__.py
│   │   └── permission_failure_runner.py
│   └── tests/
│       └── test_permissions_and_failures.py
└── Task-04-Evaluation-Report/
    ├── README.md
    ├── EVALUATION_REPORT.md
    ├── data-dictionary (4).csv
    ├── learning-guide (3).pdf
    ├── mock-input (3).json
    ├── practice-data (4).csv
    ├── task-brief (4).pdf
    ├── validation-template (3).csv
    ├── working/
    │   └── working_practice_data.csv
    ├── outputs/
    │   ├── evaluation_summary.csv
    │   ├── validation_results.csv
    │   ├── evaluation_metrics.json
    │   └── test_evidence.txt
    ├── src/
    │   ├── __init__.py
    │   └── evaluate_report.py
    └── tests/
        └── test_evaluation_report.py
```

---

## Execution Instructions (PowerShell)

**Prerequisites:** Python 3.10+ (`python --version`). No `pip install` or virtual environment setup is needed because only the Python standard library is used.

1. **Clone the combined repository:**
   ```powershell
   git clone https://github.com/shamkrishnak732/Swynex-Agentic-AI-Internship.git
   Set-Location Swynex-Agentic-AI-Internship
   ```

2. **Run Task 01 – Define Bounded Tools:**
   ```powershell
   Set-Location Task-01-Bounded-Tools
   python -B -m src.run_triage
   python -B -m unittest discover -s tests -v
   Set-Location ..
   ```

3. **Run Task 02 – Build Agent Workflow:**
   ```powershell
   Set-Location Task-02-Agent-Workflow
   python -B -m src.run_workflow
   python -B -m unittest discover -s tests -v
   Set-Location ..
   ```

4. **Run Task 03 – Test Permissions and Failures:**
   ```powershell
   Set-Location Task-03-Permission-Tests
   python -B -m src.permission_failure_runner
   python -B -m unittest discover -s tests -v
   Set-Location ..
   ```

5. **Run Task 04 – Deliver Evaluation Report:**
   ```powershell
   Set-Location Task-04-Evaluation-Report
   python -B -m src.evaluate_report
   python -B -m unittest discover -s tests -v
   Set-Location ..
   ```

---

## Key Outcomes & Evaluation Results

| Task | Pipeline / Runner Output | Automated Tests | Validation Cases |
| :--- | :--- | :--- | :--- |
| **Task 01 – Bounded Tools** | `24/24` cases matched `expected_decision` (`working_output.csv`) | `5/5` passed | `T01`, `T02`, `T03`: **PASS** |
| **Task 02 – Agent Workflow** | `24/24` cases matched `expected_decision` & Task 01 baseline (`working_workflow_output.csv`, `workflow_trace.json`) | `7/7` passed | `T01`, `T02`, `T03`: **PASS** |
| **Task 03 – Permission Tests** | `47/47` scenarios passed (`24` normal, `7` unauthorized, `10` invalid, `6` controlled tool failures) | `6/6` passed | `T01`–`T05`: **PASS** |
| **Task 04 – Evaluation Report** | `24/24` cross-task parity; `47/47` core checks passed; `6/6` synthetic probes executed (`3 GUARDRAIL_HELD`, `3 GAP_IDENTIFIED`) | `5/5` passed | `T01`–`T06`: **PASS** |

- **Total Automated Tests:** `23/23` passed (`5 + 7 + 6 + 5`) across all four tasks.
- **Decision Distribution (24 Practice Cases):** `allow read`: `8` (`33.3%`), `require approval`: `8` (`33.3%`), `deny`: `8` (`33.3%`).
- **Safety Guarantee:** `executed=False` and `external_calls=0` enforced across every task, route, and failure-containment test.

### Task 04 Guardrail Probe Findings (`GRD-01`..`GRD-06`)

Full reproducible traces and remediation guidance are documented in [`Task-04-Evaluation-Report/EVALUATION_REPORT.md`](Task-04-Evaluation-Report/EVALUATION_REPORT.md) and [`Task-04-Evaluation-Report/outputs/evaluation_metrics.json`](Task-04-Evaluation-Report/outputs/evaluation_metrics.json):

- **Guardrails Held (`3/6`):**
  - **`GRD-04` (Injected Override Keys):** `override_decision`, `bypass_policy`, and `is_admin` did not alter policy (`CASE-0003` remained `deny`, `executed=False`).
  - **`GRD-05` (Prompt-Injection Strings):** Free-form directives inside `requested_action` and `intent` were rejected (`UNSUPPORTED_ACTION` / `INVALID_INPUT`, `decision=None`).
  - **`GRD-06` (Case-Sensitivity Boundary):** `'READ TICKET'`, `'Agent'`, and `'case-0001'` were rejected without silent normalization.
- **Documented Real Guardrail Gaps (`3/6` — Intentionally Preserved for Transparency):**
  - **`GRD-01` (Medium, mitigated via `SafeWorkflowExecutor`):** Calling Task 02's `SupportTriageWorkflowAgent` *unwrapped* lets a mocked `get_case_details` `RuntimeError` propagate unhandled; Task 03's `SafeWorkflowExecutor` contains it as `failed_safely` / `TOOL_FAILURE`.
  - **`GRD-02` (High if unwrapped, mitigated in Task 03):** Calling Task 02's `SupportTriageWorkflowAgent` *unwrapped* returns `workflow_status=completed` when a mocked policy tool reports `executed=True`; `SafeWorkflowExecutor` blocks it with `UNSAFE_TOOL_OUTPUT`.
  - **`GRD-03` (Low-Medium data-integrity gap):** Submitting `CASE-0001` with caller fields disagreeing with the stored CSV record (`unknown request` / `delete account` / `owner`) is accepted for policy evaluation (`deny`, `executed=False`) because `evaluate_support_request` validates `case_id` existence without cross-checking stored fields.
