import json
import unittest
from pathlib import Path
from src.agent_reliability_demo import analyse


class AgentReliabilityTests(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads(Path("sample-data/agent-executions.json").read_text())

    def test_calculates_core_reliability_measures(self):
        result = analyse(self.payload)
        metrics = result["metrics"]
        self.assertEqual(result["status"], "DEGRADED")
        self.assertEqual(metrics["eligible_workflows"], 6)
        self.assertEqual(metrics["successful_workflows"], 5)
        self.assertEqual(metrics["failed_workflows"], 1)
        self.assertEqual(metrics["workflow_availability_percent"], 83.33)
        self.assertEqual(metrics["workflow_throughput_per_hour"], 8.0)
        self.assertEqual(metrics["mttr_minutes"], 30.0)
        self.assertIn("agent_handoff_latency", result["slo_breaches"])

    def test_policy_blocked_workflows_are_not_counted_as_failures(self):
        result = analyse(self.payload)
        self.assertEqual(result["metrics"]["eligible_workflows"], 6)
        self.assertEqual(result["metrics"]["failed_workflows"], 1)

    def test_error_budget_is_calculated(self):
        metrics = analyse(self.payload)["metrics"]
        self.assertEqual(metrics["error_budget_allowed_failures"], 0.06)
        self.assertGreater(metrics["error_budget_consumed_percent"], 100)

    def test_empty_workflows_rejected(self):
        with self.assertRaises(ValueError):
            analyse({"workflows": []})

    def test_invalid_latency_rejected(self):
        payload = json.loads(json.dumps(self.payload))
        payload["workflows"][0]["handoff_seconds"] = -1
        with self.assertRaises(ValueError):
            analyse(payload)

    def test_invalid_eligible_status_rejected(self):
        payload = json.loads(json.dumps(self.payload))
        payload["workflows"][0]["status"] = "pending"
        with self.assertRaises(ValueError):
            analyse(payload)


if __name__ == "__main__":
    unittest.main()
