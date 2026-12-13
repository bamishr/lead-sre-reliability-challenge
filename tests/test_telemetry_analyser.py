import unittest

from src.telemetry_analyser import TelemetryError, analyse, percentile, validate_payload


def healthy_payload():
    return {
        "service": "demo",
        "samples": [{
            "timestamp": "2026-12-13T09:00:00Z",
            "requests_total": 1000,
            "requests_successful": 1000,
            "latency_ms": [10, 20, 30, 40, 50],
            "events_expected": 100,
            "events_processed": 100,
            "oldest_event_age_seconds": 10
        }]
    }


class TelemetryAnalyserTests(unittest.TestCase):
    def test_percentile_nearest_rank(self):
        self.assertEqual(percentile([5, 1, 4, 2, 3], 50), 3.0)
        self.assertEqual(percentile([5, 1, 4, 2, 3], 95), 5.0)

    def test_healthy_payload_is_healthy(self):
        result = analyse(healthy_payload())
        self.assertEqual(result["status"], "HEALTHY")
        self.assertEqual(result["metrics"]["availability_percent"], 100.0)
        self.assertEqual(result["metrics"]["event_completeness_percent"], 100.0)

    def test_degraded_payload_identifies_breaches(self):
        payload = healthy_payload()
        sample = payload["samples"][0]
        sample["requests_successful"] = 900
        sample["events_processed"] = 80
        sample["oldest_event_age_seconds"] = 600
        sample["latency_ms"] = [100, 200, 300, 1200, 1500]
        result = analyse(payload)
        self.assertEqual(result["status"], "DEGRADED")
        self.assertEqual(result["severity"], "SEV-1")
        breached = {item["sli"] for item in result["breaches"]}
        self.assertIn("availability_percent", breached)
        self.assertIn("event_completeness_percent", breached)
        self.assertIn("freshness_windows_within_threshold_percent", breached)
        self.assertIn("latency_p95_ms", breached)

    def test_invalid_success_count_is_rejected(self):
        payload = healthy_payload()
        payload["samples"][0]["requests_successful"] = 1001
        with self.assertRaises(TelemetryError):
            validate_payload(payload)

    def test_empty_samples_are_rejected(self):
        with self.assertRaises(TelemetryError):
            validate_payload({"service": "demo", "samples": []})


if __name__ == "__main__":
    unittest.main()
