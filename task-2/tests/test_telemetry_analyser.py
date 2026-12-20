import copy
import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TASK_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TASK_DIR))

from src.telemetry_analyser import analyse, percentile  # noqa: E402

SAMPLE_INPUT = TASK_DIR / "sample-data" / "telemetry.json"
ANALYSER = TASK_DIR / "src" / "telemetry_analyser.py"


class TelemetryAnalyserTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(SAMPLE_INPUT.read_text(encoding="utf-8"))

    def test_sample_detects_degradation(self):
        result = analyse(self.data)
        self.assertEqual(result["status"], "DEGRADED")
        self.assertEqual(result["metrics"]["availability_percent"], 80.0)
        self.assertEqual(result["metrics"]["error_rate_percent"], 20.0)
        self.assertEqual(result["metrics"]["p95_latency_ms"], 1600)
        self.assertEqual(result["metrics"]["queue_oldest_message_age_seconds"], 480)
        self.assertEqual(result["metrics"]["event_freshness_percent"], 60.0)
        self.assertEqual(result["metrics"]["event_completeness_percent"], 97.0)
        self.assertEqual(result["incident_count"], 6)

    def test_incidents_identify_the_breached_indicator(self):
        result = analyse(self.data)
        indicators = [incident["indicator"] for incident in result["incidents"]]
        self.assertEqual(
            indicators,
            ["availability", "error_rate", "p95_latency", "queue_lag",
             "event_freshness", "event_completeness"],
        )

    def test_committed_sample_output_is_current(self):
        committed = json.loads(
            (TASK_DIR / "sample-output" / "incident-summary.json").read_text(encoding="utf-8")
        )
        self.assertEqual(analyse(self.data), committed)

    def test_healthy_sample_has_no_incidents(self):
        healthy = {
            "api_requests": [{"status_code": 200, "latency_ms": 100} for _ in range(1000)],
            "queue": {"oldest_message_age_seconds": 10},
            "events": {"received": 100, "processed": 100, "ages_seconds": [10, 20, 30]},
        }
        result = analyse(healthy)
        self.assertEqual(result["status"], "HEALTHY")
        self.assertEqual(result["incident_count"], 0)

    def test_client_errors_are_excluded_from_availability(self):
        sample = copy.deepcopy(self.data)
        sample["api_requests"] = [
            {"status_code": 200, "latency_ms": 100},
            {"status_code": 404, "latency_ms": 20},
            {"status_code": 503, "latency_ms": 200},
        ]
        result = analyse(sample)
        self.assertEqual(result["metrics"]["eligible_request_count"], 2)
        self.assertEqual(result["metrics"]["excluded_4xx_request_count"], 1)
        self.assertEqual(result["metrics"]["availability_percent"], 50.0)
        self.assertEqual(result["metrics"]["error_rate_percent"], 50.0)

    def test_exact_threshold_is_not_a_breach(self):
        sample = {
            "api_requests": [{"status_code": 200, "latency_ms": 100}],
            "queue": {"oldest_message_age_seconds": 300},
            "events": {"received": 100, "processed": 99, "ages_seconds": [300, 301]},
            "thresholds": {
                "availability_min_percent": 100,
                "error_rate_max_percent": 0,
                "p95_latency_max_ms": 100,
                "queue_lag_max_seconds": 300,
                "freshness_limit_seconds": 300,
                "freshness_min_percent": 50,
                "completeness_min_percent": 99,
            },
        }
        result = analyse(sample)
        self.assertEqual(result["status"], "HEALTHY")

    def test_nearest_rank_p95(self):
        self.assertEqual(percentile([10, 20, 30, 40, 50], 95), 50)
        self.assertEqual(percentile([], 95), None)

    def test_invalid_event_counts_rejected(self):
        bad = copy.deepcopy(self.data)
        bad["events"]["processed"] = 1001
        with self.assertRaisesRegex(ValueError, "events requires"):
            analyse(bad)

    def test_missing_latency_rejected(self):
        bad = copy.deepcopy(self.data)
        del bad["api_requests"][0]["latency_ms"]
        with self.assertRaisesRegex(ValueError, "latency_ms"):
            analyse(bad)

    def test_negative_and_non_finite_latency_rejected(self):
        for value in (-1, float("nan"), float("inf")):
            bad = copy.deepcopy(self.data)
            bad["api_requests"][0]["latency_ms"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                analyse(bad)

    def test_boolean_status_code_rejected(self):
        bad = copy.deepcopy(self.data)
        bad["api_requests"][0]["status_code"] = True
        with self.assertRaisesRegex(ValueError, "HTTP status"):
            analyse(bad)

    def test_all_client_errors_has_no_availability_denominator(self):
        bad = copy.deepcopy(self.data)
        bad["api_requests"] = [{"status_code": 404, "latency_ms": 10}]
        with self.assertRaisesRegex(ValueError, "eligible"):
            analyse(bad)

    def test_invalid_top_level_and_nested_objects_rejected(self):
        with self.assertRaisesRegex(ValueError, "input must be an object"):
            analyse([])
        bad = copy.deepcopy(self.data)
        bad["queue"] = []
        with self.assertRaisesRegex(ValueError, "queue must be an object"):
            analyse(bad)

    def test_negative_event_age_rejected(self):
        bad = copy.deepcopy(self.data)
        bad["events"]["ages_seconds"][0] = -1
        with self.assertRaisesRegex(ValueError, "ages_seconds"):
            analyse(bad)

    def test_invalid_threshold_rejected(self):
        bad = copy.deepcopy(self.data)
        bad["thresholds"]["availability_min_percent"] = 101
        with self.assertRaisesRegex(ValueError, "availability_min_percent"):
            analyse(bad)

    def test_percentile_validates_input(self):
        with self.assertRaises(ValueError):
            percentile([1, -2], 95)
        with self.assertRaises(ValueError):
            percentile([1, 2], 101)
        with self.assertRaises(ValueError):
            percentile([1, 2], math.nan)

    def test_cli_returns_nonzero_for_invalid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("{invalid", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ANALYSER), "--input", str(path)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("ERROR:", result.stderr)


if __name__ == "__main__":
    unittest.main()
