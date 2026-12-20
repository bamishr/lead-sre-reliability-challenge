#!/usr/bin/env python3
"""Calculate simple reliability measures for a synthetic agent workflow."""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
from typing import Any


def percentile(values: list[float], percentile_value: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, math.ceil(percentile_value / 100 * len(ordered)))
    return round(ordered[rank - 1], 2)


def analyse(payload: dict[str, Any]) -> dict[str, Any]:
    workflows = payload.get("workflows")
    if not isinstance(workflows, list) or not workflows:
        raise ValueError("workflows must be a non-empty array")

    slo = payload.get("slo", {})
    availability_target = float(slo.get("availability_percent", 99.0))
    e2e_target = float(slo.get("e2e_p95_seconds", 300))
    handoff_target = float(slo.get("handoff_p95_seconds", 30))
    window_minutes = float(payload.get("window_minutes", 60))
    if not 0 < availability_target < 100 or e2e_target <= 0 or handoff_target <= 0 or window_minutes <= 0:
        raise ValueError("SLO targets and window_minutes must be positive; availability must be below 100")

    eligible = [w for w in workflows if w.get("eligible", True)]
    successful = [w for w in eligible if w.get("status") == "success"]
    failed = [w for w in eligible if w.get("status") == "failed"]
    if len(successful) + len(failed) != len(eligible):
        raise ValueError("eligible workflows must have status 'success' or 'failed'")

    e2e = [float(w["e2e_seconds"]) for w in eligible if "e2e_seconds" in w]
    handoffs = [float(w["handoff_seconds"]) for w in eligible if "handoff_seconds" in w]
    if len(e2e) != len(eligible) or len(handoffs) != len(eligible):
        raise ValueError("each eligible workflow requires e2e_seconds and handoff_seconds")
    if any(v < 0 or not math.isfinite(v) for v in e2e + handoffs):
        raise ValueError("latencies must be finite and non-negative")

    availability = len(successful) / len(eligible) * 100 if eligible else 100.0
    e2e_p95 = percentile(e2e, 95)
    handoff_p95 = percentile(handoffs, 95)
    allowed_failures = len(eligible) * (1 - availability_target / 100)
    failures = len(failed)
    budget_consumed = failures / allowed_failures * 100 if allowed_failures else (0 if failures == 0 else 100)

    incident_durations = payload.get("incident_durations_minutes", [])
    if not isinstance(incident_durations, list) or any(not isinstance(v, (int, float)) or isinstance(v, bool) or v < 0 for v in incident_durations):
        raise ValueError("incident_durations_minutes must contain non-negative numbers")
    mttr = round(sum(incident_durations) / len(incident_durations), 2) if incident_durations else None

    manual_minutes = sum(float(w.get("manual_minutes", 0)) for w in workflows)
    baseline_minutes = float(payload.get("manual_baseline_minutes_per_workflow", 20)) * len(workflows)
    toil_saved = max(0, round(baseline_minutes - manual_minutes, 2))

    breaches = []
    if availability < availability_target:
        breaches.append("workflow_availability")
    if e2e_p95 is not None and e2e_p95 > e2e_target:
        breaches.append("end_to_end_latency")
    if handoff_p95 is not None and handoff_p95 > handoff_target:
        breaches.append("agent_handoff_latency")

    metrics = {
        "eligible_workflows": len(eligible),
        "successful_workflows": len(successful),
        "failed_workflows": failures,
        "workflow_availability_percent": round(availability, 2),
        "end_to_end_p95_seconds": e2e_p95,
        "agent_handoff_p95_seconds": handoff_p95,
        "workflow_throughput_per_hour": round(len(workflows) / window_minutes * 60, 2),
        "mttr_minutes": mttr,
        "error_budget_allowed_failures": round(allowed_failures, 2),
        "error_budget_consumed_percent": round(budget_consumed, 2),
        "manual_effort_minutes": round(manual_minutes, 2),
        "estimated_manual_effort_saved_minutes": toil_saved,
    }
    return {
        "workflow": payload.get("workflow", "agent-workflow-demo"),
        "status": "DEGRADED" if breaches or failures else "HEALTHY",
        "slo_targets": {
            "availability_percent": availability_target,
            "end_to_end_p95_seconds": e2e_target,
            "agent_handoff_p95_seconds": handoff_target,
        },
        "metrics": metrics,
        "slo_breaches": breaches,
        "notes": [
            "Synthetic local simulation only; it does not deploy or call live agents or AWS services.",
            "Availability counts successful eligible workflows; policy-blocked or approval-rejected workflows are excluded when eligible is false.",
            "MTTR is the average of supplied incident durations, measured from detection to verified restoration.",
            "Toil saved is an estimate against the supplied manual baseline, not a measured production saving.",
            "P95 uses the nearest-rank method. Sample values are illustrative, not production SLO recommendations.",
            "The small sample is for demonstrating calculations; use a representative rolling window for real SLO reporting."
        ]
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        result = analyse(payload)
        rendered = json.dumps(result, indent=2)
        if args.output:
            Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
        return 0
    except (OSError, json.JSONDecodeError, ValueError, TypeError, KeyError) as exc:
        parser.exit(2, f"ERROR: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
