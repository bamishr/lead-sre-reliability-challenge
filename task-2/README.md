# Task 2 - Python telemetry analyser (Option B)

This is a small exercise prototype that reads synthetic service telemetry, calculates reliability indicators, detects threshold breaches and writes a structured incident summary.

## Requirements

- Python 3.10+
- No third-party Python packages

## Run

From the repository root:

```bash
python task-2/src/telemetry_analyser.py --input task-2/sample-data/telemetry.json --output task-2/sample-output/incident-summary.json
python -m unittest discover -s task-2/tests -v
```

The test command works from the repository root, from `task-2/` or from any other directory.

## Testing performed

- 17 unit tests with Python's `unittest`, run in GitHub Actions on every push and pull request.
- Calculations: availability, error rate, nearest-rank P95, freshness and completeness are checked against hand-calculated values for the sample.
- Boundaries: a value exactly at its threshold is not a breach; 4xx responses are excluded from the availability denominator; an all-4xx input is rejected because there is no denominator.
- Validation: negative, NaN, infinite, boolean and missing values, invalid event counts and out-of-range thresholds are rejected. The CLI exits with code 2 on invalid JSON.
- Regression: the committed sample output must match what the analyser produces from the sample input.
- Not tested: live telemetry sources, large inputs, performance, and time-windowed behaviour, because the tool does not support them.

## Input and output

- Input: `sample-data/telemetry.json`
- Output: `sample-output/incident-summary.json`. Each incident names the breached `indicator`, its severity, measured value, threshold and a recommended first action.

The sample input intentionally represents a degraded platform snapshot.

## Indicators

- Availability
- Error rate
- P95 latency
- Queue lag
- Event freshness
- Event completeness

## Assumptions and limitations

The tool analyses a synthetic, point-in-time snapshot. It is not connected to a live platform, Datadog or OpenTelemetry. Thresholds are exercise assumptions. The tool identifies symptoms and threshold breaches; it does not establish root cause. It does not calculate rolling-window SLO compliance, error-budget burn rate, alert persistence or deduplication. Event completeness is based on aggregate counts and does not provide event-by-event reconciliation.

With more time, I would add time-windowed input, event-ID reconciliation, configurable thresholds, stronger schema validation and integration tests around the telemetry source.
