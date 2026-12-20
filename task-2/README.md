# Task 2 - Python telemetry analyser (Option B)

A small tool that reads one snapshot of synthetic service telemetry, calculates six reliability indicators, flags any that miss their threshold, and writes a JSON incident summary.

**Why these indicators:** a healthy API does not mean a healthy pipeline. The API can accept events while workers fall behind, so the tool checks queue lag, event freshness and event completeness as well as availability, errors and latency.

## Run it

Needs Python 3.10+ and no extra packages. From the repository root:

```bash
python task-2/src/telemetry_analyser.py --input task-2/sample-data/telemetry.json --output task-2/sample-output/incident-summary.json
python -m unittest discover -s task-2/tests -v
```

The tests work from any directory. The tool exits with code 2 if the input is invalid.

## Files

| File | Purpose |
|---|---|
| `src/telemetry_analyser.py` | The analyser |
| `sample-data/telemetry.json` | Synthetic input (a deliberately degraded platform) |
| `sample-output/incident-summary.json` | Output for that input |
| `tests/test_telemetry_analyser.py` | Unit tests |

## What it calculates

| Indicator | How | Default threshold | Severity |
|---|---|---|---|
| Availability | Successful requests / eligible requests | At least 99.9% | Critical |
| Error rate | 5xx requests / eligible requests | At most 1% | High |
| P95 latency | Nearest-rank 95th percentile | At most 1000 ms | High |
| Queue lag | Age of the oldest queued message | At most 300 s | High |
| Event freshness | Events within 300 s / sampled events | At least 95% | High |
| Event completeness | Processed events / received events | At least 99% | Critical |

Eligible requests are 2xx, 3xx and 5xx. 4xx responses are caller errors and are left out. A value exactly on its threshold is not a breach. Thresholds can be changed in the input file.

## Sample result

The sample input breaches all six thresholds, so the status is `DEGRADED`: availability 80%, error rate 20%, P95 1600 ms, queue lag 480 s, freshness 60%, completeness 97%. Each incident names the indicator, severity, measured value, threshold and a first action.

## Testing performed

- 17 unit tests (`unittest`), also run by GitHub Actions on every push.
- Calculations are checked against hand-worked values for the sample.
- Edge cases: a value exactly at its threshold, 4xx exclusion, and input with no eligible requests.
- Bad input is rejected: negative, NaN, infinite, boolean or missing values, invalid event counts and out-of-range thresholds.
- A test fails if the committed sample output is out of date.
- Not tested: live telemetry, large inputs and performance.

## Assumptions and limitations

- Thresholds are exercise assumptions, not real targets.
- It analyses one synthetic snapshot of a small sample. It is not connected to Datadog, OpenTelemetry or any live system.
- It reports symptoms, not root cause.
- No rolling-window SLO or error-budget burn rate.
- Completeness uses counts, not event-by-event ID matching, so duplicates and losses could hide each other.
- No alert deduplication or persistence.

## With more time

1. Time-windowed input, then rolling SLO compliance and multi-window burn-rate alerts.
2. Event-ID reconciliation to measure completeness properly.
3. Read from real telemetry (OpenTelemetry or Datadog) and add integration tests.
4. Load thresholds from a config file and validate input with a schema.
