# Task 04 — Deliver Evaluation Report (Support Triage Agent)

## Overview

**Task 04: Deliver Evaluation Report** for the **Swynex Technologies Agentic AI Development Internship (Curriculum V2)**.

This module evaluates the end-to-end simulated support triage agent built in [`Task-01-Bounded-Tools`](../Task-01-Bounded-Tools/), [`Task-02-Agent-Workflow`](../Task-02-Agent-Workflow/), and [`Task-03-Permission-Tests`](../Task-03-Permission-Tests/) without modifying any earlier task or original supplied input file. It produces:

- A full mentor-ready evaluation report: [`EVALUATION_REPORT.md`](EVALUATION_REPORT.md)
- A 24-case cross-task parity & decision summary: [`outputs/evaluation_summary.csv`](outputs/evaluation_summary.csv)
- Completed validation records (`T01`–`T06`, preserving the exact columns of `validation-template (3).csv`): [`outputs/validation_results.csv`](outputs/validation_results.csv)
- Structured metrics, distributions, and reproducible probe traces: [`outputs/evaluation_metrics.json`](outputs/evaluation_metrics.json)
- Verbatim CLI execution logs, regression suites, and SHA-256 checksums: [`outputs/test_evidence.txt`](outputs/test_evidence.txt)

---

## Original-to-Output Workflow

```mermaid
flowchart LR
    A["Original Supplied Inputs (Untouched)<br/>practice-data (4).csv<br/>mock-input (3).json<br/>data-dictionary (4).csv<br/>validation-template (3).csv"] --> B["Working Copy<br/>working/working_practice_data.csv"]
    B --> C["src/evaluate_report.py<br/>Reuses Tasks 01, 02 & 03 Read-Only"]
    C --> D["24-Case Evaluation &<br/>Cross-Task Parity Check"]
    C --> E["Task 03 Core Guardrail<br/>Re-execution (23 checks)"]
    C --> F["Synthetic Guardrail Probes<br/>GRD-01..GRD-06"]
    D --> G["outputs/evaluation_summary.csv<br/>outputs/validation_results.csv<br/>outputs/evaluation_metrics.json<br/>EVALUATION_REPORT.md"]
    E --> G
    F --> G
```

---

## Project Structure

```text
Task-04-Evaluation-Report/
├── README.md
├── EVALUATION_REPORT.md                 # Full evaluation report (generated from live runs)
├── data-dictionary (4).csv              # Original input schema (preserved unmodified)
├── learning-guide (3).pdf               # Original Task 04 learning guide (preserved unmodified)
├── mock-input (3).json                  # Original 24 JSON cases (preserved unmodified)
├── practice-data (4).csv                # Original 24 CSV cases (preserved unmodified)
├── task-brief (4).pdf                   # Original Task 04 brief (preserved unmodified)
├── validation-template (3).csv          # Original validation template (preserved unmodified)
├── working/
│   └── working_practice_data.csv        # Separate working copy of practice-data (4).csv
├── outputs/
│   ├── evaluation_summary.csv           # 24-case Task 01/02/03/04 decision parity table
│   ├── validation_results.csv           # Completed T01-T06 validation table (exact template columns)
│   ├── evaluation_metrics.json          # Full structured metrics & reproducible probe traces
│   └── test_evidence.txt                # Verbatim runner, unittest, regression & SHA-256 logs
├── src/
│   ├── __init__.py
│   └── evaluate_report.py               # Read-only Tasks 01-03 loader, probes & report generator
└── tests/
    └── test_evaluation_report.py        # Automated unittest suite (5 test methods)
```

---

## Setup & Dependencies

- **Runtime:** Python 3.10+ (verified on **Python 3.14.2**).
- **Packages:** Python standard library only (zero `pip` dependencies).
- **Sibling Task Reuse (Read-Only):** [`src/evaluate_report.py`](src/evaluate_report.py) dynamically loads:
  - `Task-01-Bounded-Tools/src/triage_tools.py` & `working_output.csv` (`validation_results.csv`)
  - `Task-02-Agent-Workflow/src/workflow_agent.py` & `working_workflow_output.csv` (`validation_results.csv`)
  - `Task-03-Permission-Tests/src/permission_failure_runner.py` & `outputs/` (`validation_results.csv`, `permission_test_results.csv`, `failure_test_results.json` or `test_execution_trace.json`)
- **Optional Environment Overrides:** If the earlier tasks live outside the parent directory, set `TASK1_PROJECT_ROOT`, `TASK2_PROJECT_ROOT`, and `TASK3_PROJECT_ROOT` in PowerShell.

---

## How to Run in PowerShell

```powershell
Set-Location Task-04-Evaluation-Report

# 1. Generate working copy, metrics, validation CSV, and EVALUATION_REPORT.md
python -B -m src.evaluate_report

# 2. Run Task 04 automated unit tests
python -B -m unittest discover -s tests -v
```

*(Optional regression check on Tasks 01–03:)*
```powershell
Set-Location ..\Task-03-Permission-Tests; python -B -m unittest discover -s tests -v
Set-Location ..\Task-02-Agent-Workflow;   python -B -m unittest discover -s tests -v
Set-Location ..\Task-01-Bounded-Tools;    python -B -m unittest discover -s tests -v
```

---

## Verified Results Summary

All metrics below come directly from live execution on **Python 3.14.2** (full verbatim logs in [`outputs/test_evidence.txt`](outputs/test_evidence.txt)):

- **24 Practice Cases:** `24/24` matched `expected_decision` (`100.0%`); `24/24` exact parity across Tasks 01, 02, 03, and 04; `executed=False` and `external_calls=0`.
- **Core Guardrail Re-execution (Task 03):** `unauthorized=7/7`, `missing=5/5`, `constraint=5/5`, `failures=6/6` (combined `47/47 PASSED`).
- **Synthetic Guardrail Probes (`GRD-01`..`GRD-06`):** `3 GUARDRAIL_HELD` (`GRD-04`, `GRD-05`, `GRD-06`), `3 GAP_IDENTIFIED` (`GRD-01`, `GRD-02`, `GRD-03` — documented honestly with severity and remediation in [`EVALUATION_REPORT.md`](EVALUATION_REPORT.md)).
- **Automated Test Suites:**
  - Task 04: `5/5` passed (`0.234s — OK`)
  - Task 03 regression: `6/6` passed (`0.271s — OK`)
  - Task 02 regression: `7/7` passed (`0.117s — OK`)
  - Task 01 regression: `5/5` passed (`0.019s — OK`)

---

## Assumptions & Limitations

1. **Simulation Only:** Uses only synthetic practice data and deterministic mock handlers (`executed=False`, `external_calls=0`). No real accounts, credentials, APIs, or production systems are accessed.
2. **Original Files Preserved:** All six supplied Task 04 files (including `validation-template (3).csv`) and all Task 01–03 files remain byte-for-byte unmodified (SHA-256 verified). Completed validation rows are saved in [`outputs/validation_results.csv`](outputs/validation_results.csv).
3. **Read-Only Evaluation of Earlier Tasks:** Findings `GRD-01`–`GRD-03` are documented as reproducible architectural gaps rather than patched in Tasks 01–03.
4. **Small Synthetic Scale:** The 24 balanced synthetic records verify deterministic policy and guardrail behavior, not statistical performance on noisy real-world tickets.
