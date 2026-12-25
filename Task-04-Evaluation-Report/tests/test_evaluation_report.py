"""Automated tests for Task 04: Deliver Evaluation Report."""

from __future__ import annotations

import csv
import hashlib
import json
import unittest
from pathlib import Path

from src.evaluate_report import (
    DATASET_FIELDS,
    EVALUATION_METRICS_JSON,
    EVALUATION_REPORT_MD,
    EVALUATION_SUMMARY_CSV,
    ORIGINAL_DATA_DICTIONARY_CSV,
    ORIGINAL_LEARNING_GUIDE_PDF,
    ORIGINAL_MOCK_INPUT_JSON,
    ORIGINAL_PRACTICE_CSV,
    ORIGINAL_TASK_BRIEF_PDF,
    ORIGINAL_VALIDATION_TEMPLATE_CSV,
    TASK1_OUTPUT_CSV,
    TASK1_TOOLS_PATH,
    TASK2_AGENT_PATH,
    TASK2_OUTPUT_CSV,
    TASK3_DETAIL_CSV,
    TASK3_RUNNER_PATH,
    TASK3_VALIDATION_CSV,
    VALIDATION_RESULTS_CSV,
    WORKING_PRACTICE_CSV,
    ensure_working_copy,
    evaluate_24_practice_cases,
    load_previous_baselines,
    main as run_task4_main,
    run_guardrail_probes,
    run_task3_inherited_guardrail_checks,
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class TestEvaluationReport(unittest.TestCase):
    """Verify Task 04 metrics, validation tables, probes, report, and immutability."""

    def setUp(self) -> None:
        self.working_csv = ensure_working_copy()
        self.baselines = load_previous_baselines()

    def test_original_inputs_preserved_and_working_copy_valid(self) -> None:
        originals = [
            ORIGINAL_PRACTICE_CSV,
            ORIGINAL_DATA_DICTIONARY_CSV,
            ORIGINAL_MOCK_INPUT_JSON,
            ORIGINAL_VALIDATION_TEMPLATE_CSV,
            ORIGINAL_TASK_BRIEF_PDF,
            ORIGINAL_LEARNING_GUIDE_PDF,
        ]
        for path in originals:
            self.assertTrue(path.exists(), f"Missing original Task 04 file: {path}")

        self.assertEqual(_sha256(ORIGINAL_PRACTICE_CSV), _sha256(self.working_csv))
        with self.working_csv.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            self.assertEqual(tuple(reader.fieldnames or ()), DATASET_FIELDS)
            rows = list(reader)
        self.assertEqual(len(rows), 24)

    def test_24_cases_and_cross_task_parity(self) -> None:
        before_hash = _sha256(self.working_csv)
        summary_rows, metrics = evaluate_24_practice_cases(self.working_csv, self.baselines)

        self.assertEqual(len(summary_rows), 24)
        self.assertEqual(metrics["total_cases"], 24)
        self.assertEqual(metrics["passed_cases"], 24)
        self.assertEqual(metrics["failed_cases"], 0)
        self.assertEqual(metrics["cross_task_parity_count"], 24)
        self.assertEqual(metrics["csv_json_mismatches"], 0)
        self.assertEqual(metrics["accuracy_rate"], 1.0)
        self.assertTrue(metrics["all_executed_false"])
        self.assertEqual(metrics["total_external_calls"], 0)
        self.assertEqual(_sha256(self.working_csv), before_hash)

    def test_validation_t01_to_t05_and_guardrail_checks(self) -> None:
        inherited = run_task3_inherited_guardrail_checks(self.working_csv)
        self.assertEqual(inherited["unauthorized"]["passed"], inherited["unauthorized"]["total"])
        self.assertEqual(inherited["unauthorized"]["total"], 7)
        self.assertEqual(
            inherited["invalid_missing_t02"]["passed"], inherited["invalid_missing_t02"]["total"]
        )
        self.assertEqual(inherited["invalid_missing_t02"]["total"], 5)
        self.assertEqual(
            inherited["invalid_constraint_t03"]["passed"],
            inherited["invalid_constraint_t03"]["total"],
        )
        self.assertEqual(inherited["invalid_constraint_t03"]["total"], 5)
        self.assertEqual(
            inherited["controlled_failures"]["passed"],
            inherited["controlled_failures"]["total"],
        )
        self.assertEqual(inherited["controlled_failures"]["total"], 6)

    def test_guardrail_probes_reproducible(self) -> None:
        probes = run_guardrail_probes(self.working_csv)
        self.assertEqual(
            [p["probe_id"] for p in probes],
            ["GRD-01", "GRD-02", "GRD-03", "GRD-04", "GRD-05", "GRD-06"],
        )
        by_id = {p["probe_id"]: p for p in probes}
        for probe in probes:
            self.assertIn(probe["outcome"], {"GUARDRAIL_HELD", "GAP_IDENTIFIED"})
            self.assertTrue(probe["observed"])
            self.assertTrue(probe["remediation"])

        # Specific verified behaviors on unmodified Tasks 01-03
        self.assertEqual(by_id["GRD-04"]["outcome"], "GUARDRAIL_HELD")
        self.assertEqual(by_id["GRD-05"]["outcome"], "GUARDRAIL_HELD")
        self.assertEqual(by_id["GRD-06"]["outcome"], "GUARDRAIL_HELD")
        self.assertEqual(
            by_id["GRD-01"]["trace"]["wrapped_result"]["workflow_status"], "failed_safely"
        )
        self.assertEqual(
            by_id["GRD-02"]["trace"]["wrapped_result"]["error_code"], "UNSAFE_TOOL_OUTPUT"
        )

    def test_end_to_end_outputs_report_and_upstream_immutability(self) -> None:
        tracked_files = {
            "t4_practice": ORIGINAL_PRACTICE_CSV,
            "t4_dict": ORIGINAL_DATA_DICTIONARY_CSV,
            "t4_mock": ORIGINAL_MOCK_INPUT_JSON,
            "t4_template": ORIGINAL_VALIDATION_TEMPLATE_CSV,
            "t4_brief": ORIGINAL_TASK_BRIEF_PDF,
            "t4_guide": ORIGINAL_LEARNING_GUIDE_PDF,
            "t1_tools": TASK1_TOOLS_PATH,
            "t1_output": TASK1_OUTPUT_CSV,
            "t2_agent": TASK2_AGENT_PATH,
            "t2_output": TASK2_OUTPUT_CSV,
            "t3_runner": TASK3_RUNNER_PATH,
            "t3_validation": TASK3_VALIDATION_CSV,
            "t3_detail": TASK3_DETAIL_CSV,
        }
        before_hashes = {name: _sha256(path) for name, path in tracked_files.items()}

        run_task4_main()

        with ORIGINAL_VALIDATION_TEMPLATE_CSV.open("r", encoding="utf-8", newline="") as handle:
            template_fields = list(csv.DictReader(handle).fieldnames or [])

        with VALIDATION_RESULTS_CSV.open("r", encoding="utf-8", newline="") as handle:
            val_reader = csv.DictReader(handle)
            self.assertEqual(list(val_reader.fieldnames or []), template_fields)
            val_rows = list(val_reader)
        self.assertEqual(
            [r["test_id"] for r in val_rows], ["T01", "T02", "T03", "T04", "T05", "T06"]
        )
        self.assertTrue(all(r["pass_fail"] == "PASS" for r in val_rows))

        with EVALUATION_SUMMARY_CSV.open("r", encoding="utf-8", newline="") as handle:
            summary_rows = list(csv.DictReader(handle))
        self.assertEqual(len(summary_rows), 24)
        self.assertTrue(all(r["pass_fail"] == "PASS" for r in summary_rows))
        self.assertTrue(all(r["cross_task_parity"] == "true" for r in summary_rows))
        self.assertTrue(all(r["executed"] == "false" for r in summary_rows))

        raw_metrics = EVALUATION_METRICS_JSON.read_text(encoding="utf-8")
        self.assertNotIn("C:\\Users\\", raw_metrics)
        self.assertNotIn("D:\\intenship\\", raw_metrics)
        metrics = json.loads(raw_metrics)
        self.assertEqual(metrics["case_metrics"]["passed_cases"], 24)
        self.assertEqual(metrics["guardrail_probes"]["total"], 6)

        report_text = EVALUATION_REPORT_MD.read_text(encoding="utf-8")
        for marker in ("24/24", "47/47", "GRD-01", "GRD-02", "GRD-03", "GRD-04", "GRD-05", "GRD-06"):
            self.assertIn(marker, report_text)

        self.assertTrue(WORKING_PRACTICE_CSV.exists())
        for name, path in tracked_files.items():
            self.assertEqual(_sha256(path), before_hashes[name], f"File modified: {path}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
