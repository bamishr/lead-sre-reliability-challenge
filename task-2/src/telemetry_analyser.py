#!/usr/bin/env python3
"""Read one synthetic telemetry snapshot, calculate six reliability indicators
and write a JSON incident summary."""
import argparse
import json
import math
from pathlib import Path

# Thresholds used when the input file does not set them.
DEFAULTS = {
    "availability_min_percent": 99.9,
    "error_rate_max_percent": 1.0,
    "p95_latency_max_ms": 1000,
    "queue_lag_max_seconds": 300,
    "freshness_min_percent": 95.0,
    "completeness_min_percent": 99.0,
    "freshness_limit_seconds": 300,  # an event older than this is "stale"
}

# indicator, threshold, "min" or "max", unit, severity, first action
CHECKS = [
    ("availability", "availability_min_percent", "min", "%", "critical", "Investigate API and dependency failures; compare against recent deployments."),
    ("error_rate", "error_rate_max_percent", "max", "%", "high", "Inspect failing requests and downstream dependencies."),
    ("p95_latency", "p95_latency_max_ms", "max", "ms", "high", "Trace slow requests and check saturation."),
    ("queue_lag", "queue_lag_max_seconds", "max", "seconds", "high", "Check consumer health, throughput and poison messages."),
    ("event_freshness", "freshness_min_percent", "min", "%", "high", "Check queue age, worker throughput and downstream processing delay."),
    ("event_completeness", "completeness_min_percent", "min", "%", "critical", "Reconcile source acknowledgements against processed event IDs before replay."),
]


def num(value, name, maximum=None):
    """Return a finite number from 0 up to `maximum`, or raise ValueError."""
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or value < 0
            or (maximum is not None and value > maximum)):
        raise ValueError(f"{name} must be a number from 0" + (f" to {maximum}" if maximum else ""))
    return value


def obj(value, name):
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def percentile(values, p):
    """Nearest-rank percentile: sort, then take the value at rank ceil(p% x n)."""
    num(p, "percentile", 100)
    ordered = sorted(num(v, "sample value") for v in values)
    return ordered[max(1, math.ceil(p / 100 * len(ordered))) - 1] if ordered else None


def analyse(data):
    """Return metrics and threshold breaches for one telemetry snapshot."""
    data = obj(data, "input")

    # 1. Thresholds: defaults, overridden by the input file.
    given = obj(data.get("thresholds", {}), "thresholds")
    limit = {name: num(given.get(name, default), name, 100 if name.endswith("_percent") else None)
             for name, default in DEFAULTS.items()}

    # 2. API requests. 2xx/3xx succeed, 5xx fail, 4xx are caller errors (ignored).
    requests = data.get("api_requests")
    if not isinstance(requests, list) or not requests:
        raise ValueError("api_requests must be a non-empty list")
    succeeded = failed = ignored_4xx = 0
    latencies = []
    for i, request in enumerate(requests):
        request = obj(request, f"api_requests[{i}]")
        status = request.get("status_code")
        if isinstance(status, bool) or not isinstance(status, int) or not 100 <= status <= 599:
            raise ValueError(f"api_requests[{i}].status_code must be an HTTP status code")
        latencies.append(num(request.get("latency_ms"), f"api_requests[{i}].latency_ms"))
        if 500 <= status <= 599:
            failed += 1
        elif 200 <= status <= 399:
            succeeded += 1
        elif 400 <= status <= 499:
            ignored_4xx += 1
    eligible = succeeded + failed
    if eligible == 0:
        raise ValueError("no eligible (2xx, 3xx or 5xx) requests to measure")

    # 3. Events: freshness from event ages, completeness from the counts.
    events = obj(data.get("events", {}), "events")
    received, processed = events.get("received"), events.get("processed")
    if (not all(isinstance(n, int) and not isinstance(n, bool) for n in (received, processed))
            or received <= 0 or not 0 <= processed <= received):
        raise ValueError("events requires received > 0 and 0 <= processed <= received")
    ages = events.get("ages_seconds")
    if not isinstance(ages, list) or not ages:
        raise ValueError("events.ages_seconds must be a non-empty list")
    ages = [num(age, f"events.ages_seconds[{i}]") for i, age in enumerate(ages)]

    # 4. Queue.
    queue = obj(data.get("queue", {}), "queue")
    queue_lag = num(queue.get("oldest_message_age_seconds"), "queue.oldest_message_age_seconds")

    # 5. Indicators, then compare each with its threshold.
    value = {
        "availability": succeeded / eligible * 100,
        "error_rate": failed / eligible * 100,
        "p95_latency": percentile(latencies, 95),
        "queue_lag": queue_lag,
        "event_freshness": sum(a <= limit["freshness_limit_seconds"] for a in ages) / len(ages) * 100,
        "event_completeness": processed / received * 100,
    }
    incidents = []
    for indicator, threshold, direction, unit, severity, action in CHECKS:
        v, t = value[indicator], limit[threshold]
        if v < t if direction == "min" else v > t:
            incidents.append({
                "indicator": indicator,
                "severity": severity,
                "measured_value": round(v, 2) if isinstance(v, float) else v,
                "threshold": t,
                "unit": unit,
                "summary": f"{indicator.replace('_', ' ')} breached its threshold",
                "recommended_action": action,
            })

    return {
        "platform": data.get("platform", "synthetic-threat-intelligence-platform"),
        "status": "DEGRADED" if incidents else "HEALTHY",
        "metrics": {
            "availability_percent": round(value["availability"], 2),
            "error_rate_percent": round(value["error_rate"], 2),
            "eligible_request_count": eligible,
            "excluded_4xx_request_count": ignored_4xx,
            "p95_latency_ms": value["p95_latency"],
            "queue_oldest_message_age_seconds": queue_lag,
            "event_freshness_percent": round(value["event_freshness"], 2),
            "event_completeness_percent": round(value["event_completeness"], 2),
        },
        "incidents": incidents,
        "incident_count": len(incidents),
        "notes": [
            "Synthetic demonstration only; no live systems are queried.",
            "Availability counts 2xx/3xx as success and 5xx as failure; 4xx caller errors are excluded.",
            "Snapshot only: no rolling-window SLO or error-budget burn rate. P95 uses nearest-rank on a small sample.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Input telemetry JSON")
    parser.add_argument("--output", help="Optional path for the JSON summary")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        rendered = json.dumps(analyse(data), indent=2)
        if args.output:
            Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        parser.exit(2, f"ERROR: {error}\n")


if __name__ == "__main__":
    main()
