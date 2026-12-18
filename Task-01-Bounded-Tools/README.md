# Simulated Support Triage Project (Task 01: Define Bounded Tools)

A Python-based simulated support triage project implementing two strictly read-only, bounded tools over synthetic internship datasets.

## Project Structure

- **Original Input Datasets (Preserved Unmodified):**
  - [`practice-data.csv`](practice-data.csv)
  - [`data-dictionary (1).csv`](data-dictionary%20(1).csv)
  - [`validation-template.csv`](validation-template.csv)
  - [`mock-input.json`](mock-input.json)
- **Working Copy & Generated Outputs:**
  - [`working_practice_data.csv`](working_practice_data.csv) — Working copy of `practice-data.csv`.
  - [`working_output.csv`](working_output.csv) — Evaluation results for all 24 synthetic cases (24/24 matched `expected_decision`).
  - [`validation_results.csv`](validation_results.csv) — Completed validation results for `T01`, `T02`, and `T03`.
  - [`test_evidence.txt`](test_evidence.txt) — Verbatim terminal output from running the pipeline and `unittest` suite.
- **Python Source & Tests:**
  - [`src/__init__.py`](src/__init__.py)
  - [`src/triage_tools.py`](src/triage_tools.py) — Implements `get_case_details` and `evaluate_support_request`.
  - [`src/run_triage.py`](src/run_triage.py) — Generates `working_practice_data.csv`, `working_output.csv`, and `validation_results.csv`.
  - [`tests/test_triage_tools.py`](tests/test_triage_tools.py) — Unit tests covering normal inputs, missing inputs, role neutrality, and constraint violations.
- **Documentation:**
  - [`tool_contract.md`](tool_contract.md) — Tool signatures, permissions, explicit rules, and invalid vs. denied distinction.
  - [`assumptions.md`](assumptions.md) — Explicit scope, data, and role-permission assumptions.

## How to Reproduce

Requires Python 3.10+ (verified on Python 3.14.2) with no external dependencies.

1. Run the triage pipeline to refresh `working_practice_data.csv`, `working_output.csv`, and `validation_results.csv`:
   ```powershell
   python -m src.run_triage
   ```
2. Run the automated test suite:
   ```powershell
   python -m unittest discover -s tests -v
   ```
