import json
import unittest
from pathlib import Path
from src.agent_reliability_demo import analyse


class AgentReliabilityTests(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads(Path("sample-data/agent-executions.json").read_text())

    def test_demo_reports_expected_failure_modes(self):
        result = analyse(self.payload)
        self.assertEqual(result["status"], "DEGRADED")
        self.assertEqual(result["counts"]["assessed"], 5)
        self.assertEqual(result["counts"]["approved"], 3)
        self.assertEqual(result["counts"]["patched"], 2)
        self.assertEqual(result["counts"]["verified"], 1)

    def test_patchy_never_runs_without_approval(self):
        result = analyse(self.payload)
        patch_instances = {s["instance_id"] for s in result["traces"][0]["spans"] if s["agent"] == "Patchy"}
        self.assertEqual(patch_instances, {"i-demo-001", "i-demo-004", "i-demo-005"})
        self.assertNotIn("i-demo-002", patch_instances)
        self.assertNotIn("i-demo-006", patch_instances)

    def test_boty_assessment_is_read_only(self):
        result = analyse(self.payload)
        boty_spans = [s for s in result["traces"][0]["spans"] if s["agent"] == "Boty"]
        self.assertEqual(len(boty_spans), len(self.payload["instances"]))
        self.assertTrue(all(s["operation"] == "read_only_assessment" for s in boty_spans))

    def test_empty_instances_rejected(self):
        with self.assertRaises(ValueError):
            analyse({"instances": []})


if __name__ == "__main__":
    unittest.main()
