import json
import unittest
from pathlib import Path
from src.telemetry_analyser import analyse, percentile


class TelemetryAnalyserTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path("sample-data/telemetry.json").read_text(encoding="utf-8"))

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

    def test_healthy_sample_has_no_incidents(self):
        healthy = {
            "api_requests": [{"status_code": 200, "latency_ms": 100} for _ in range(1000)],
            "queue": {"oldest_message_age_seconds": 10},
            "events": {"received": 100, "processed": 100, "ages_seconds": [10, 20, 30]},
        }
        result = analyse(healthy)
        self.assertEqual(result["status"], "HEALTHY")
        self.assertEqual(result["incident_count"], 0)

    def test_nearest_rank_p95(self):
        self.assertEqual(percentile([10, 20, 30, 40, 50], 95), 50)

    def test_invalid_event_counts_rejected(self):
        bad = dict(self.data)
        bad["events"] = {"received": 10, "processed": 11, "ages_seconds": [10]}
        with self.assertRaises(ValueError):
            analyse(bad)


if __name__ == "__main__":
    unittest.main()
