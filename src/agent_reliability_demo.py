#!/usr/bin/env python3
"""Small synthetic demo of a policy-controlled EC2 assessment and patch workflow."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any


def analyse(payload: dict[str, Any]) -> dict[str, Any]:
    instances = payload.get("instances")
    if not isinstance(instances, list) or not instances:
        raise ValueError("instances must be a non-empty array")

    spans: list[dict[str, Any]] = []
    incidents: list[dict[str, Any]] = []
    counts = {k: 0 for k in ("assessed", "assessment_failed", "blocked", "approved", "rejected", "patched", "patch_failed", "verified", "verification_failed")}

    for item in instances:
        instance_id = item.get("instance_id")
        if not isinstance(instance_id, str) or not instance_id:
            raise ValueError("each instance requires instance_id")
        os_flavour = item.get("os", "unknown")
        base = {"instance_id": instance_id, "os": os_flavour}

        # Boty performs a restricted, read-only assessment. No write action is modelled.
        auth_ok = item.get("idm_auth", "success") == "success" and item.get("break_glass_auth", "success") == "success"
        disk = item.get("disk_percent", 0)
        services_ok = item.get("services_ok", True)
        spans.append({**base, "agent": "Boty", "operation": "read_only_assessment", "status": "ok" if auth_ok else "error"})
        if not auth_ok:
            counts["assessment_failed"] += 1
            incidents.append({**base, "severity": "high", "reason": "IDM or restricted break-glass authentication failed", "owner": "RunOps/BAU"})
            continue
        counts["assessed"] += 1

        threshold = payload.get("disk_threshold_percent", 80)
        if disk >= threshold or not services_ok:
            counts["blocked"] += 1
            reason = "disk usage threshold exceeded" if disk >= threshold else "required service check failed"
            incidents.append({**base, "severity": "high", "reason": reason, "owner": "RunOps/BAU"})
            spans.append({**base, "agent": "workflow", "operation": "patch_readiness_gate", "status": "blocked"})
            continue

        # Scout prepares the patch workflow. Human approval is mandatory.
        spans.append({**base, "agent": "Scout", "operation": "patch_orchestration", "status": "ok"})
        approval = item.get("approval", "pending")
        if approval != "approved":
            counts["rejected" if approval == "rejected" else "blocked"] += 1
            incidents.append({**base, "severity": "medium", "reason": f"human approval {approval}; Patchy not invoked", "owner": "Authorised approver"})
            spans.append({**base, "agent": "approval", "operation": "human_in_the_loop", "status": approval})
            continue
        counts["approved"] += 1
        spans.append({**base, "agent": "approval", "operation": "human_in_the_loop", "status": "approved"})

        # Patchy performs a write action only after explicit approval and policy gate.
        patch_ok = item.get("patch_result", "success") == "success"
        spans.append({**base, "agent": "Patchy", "operation": "approved_patch", "status": "ok" if patch_ok else "error"})
        if not patch_ok:
            counts["patch_failed"] += 1
            incidents.append({**base, "severity": "high", "reason": "patch execution failed", "owner": "Platform/SRE"})
            continue
        counts["patched"] += 1

        verified = item.get("verification", "success") == "success"
        spans.append({**base, "agent": "verification", "operation": "post_patch_check", "status": "ok" if verified else "error"})
        if verified:
            counts["verified"] += 1
        else:
            counts["verification_failed"] += 1
            incidents.append({**base, "severity": "high", "reason": "post-patch verification failed", "owner": "Platform/SRE"})

    total = len(instances)
    metrics = {
        "instances_total": total,
        "assessment_completion_percent": round(counts["assessed"] / total * 100, 2),
        "patch_success_percent_of_approved": round(counts["patched"] / counts["approved"] * 100, 2) if counts["approved"] else None,
        "verified_success_percent_of_patched": round(counts["verified"] / counts["patched"] * 100, 2) if counts["patched"] else None,
        "incident_count": len(incidents),
        "agent_span_count": len(spans),
    }
    return {
        "workflow": payload.get("workflow", "synthetic-ec2-patching"),
        "status": "DEGRADED" if incidents else "HEALTHY",
        "counts": counts,
        "metrics": metrics,
        "incidents": incidents,
        "traces": [{"trace_id": payload.get("trace_id", "demo-trace-001"), "spans": spans}],
        "notes": [
            "Synthetic demonstration only; no SSH, AWS, Satellite, Cognito, Cedar, Datadog or Kong calls are made.",
            "Boty is read-only. Patchy is invoked only after an approved human decision.",
            "Patch success and post-patch verification are measured separately.",
            "Trace records are OTel-inspired examples, not exported OpenTelemetry spans."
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
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.exit(2, f"ERROR: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
