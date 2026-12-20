# Lead SRE Reliability Challenge

> A practical reliability assessment for a fictional Threat Intelligence Processing Platform.
>
> **Task 2 approach:** Option B - a lightweight Python telemetry analyser using synthetic data.

## At a glance

| Challenge task | Deliverable |
|---|---|
| Task 1 | Reliability assessment, alerting strategy and incident exercise |
| Task 2 | Python telemetry analyser, synthetic input/output and unit tests |
| Task 3 | Prioritised 90-day reliability improvement roadmap |

**Scope:** This is an exercise prototype. It analyses a supplied snapshot; it is not connected to a live platform or monitoring service.

## Platform overview

The platform receives threat intelligence, processes events asynchronously and makes the results available to downstream consumers.

```mermaid
flowchart LR
    A[Threat feeds] --> B[Ingestion API]
    B --> C[Message queue]
    C --> D[Workers]
    D --> E[Object storage]
    E --> F[Downstream API]

    B -. telemetry .-> G[Monitoring]
    C -. telemetry .-> G
    D -. telemetry .-> G
    F -. telemetry .-> G
    G --> H[Alerts and incident response]
```

**Reliability point:** A healthy API does not necessarily mean the platform is healthy. The API may accept events while workers fall behind. Queue age, event freshness and event completeness help reveal that failure mode.

## Task 1 - Reliability assessment

The assessment covers the key reliability risks and security impact, proposed SLIs/SLOs and error-budget approach, observability, alerting, toil reduction and recovery improvements.

- [Reliability assessment](task-1/reliability-assessment.md)
- [Alerting strategy](task-1/docs/alerting-strategy.md)
- [Incident exercise](task-1/docs/incident-exercise.md)

## Task 2 - Python telemetry analyser (Option B)

The analyser processes synthetic telemetry, calculates six reliability indicators, identifies threshold breaches and writes a structured incident summary.

- [Task 2 README and run instructions](task-2/README.md)
- [Python analyser](task-2/src/telemetry_analyser.py)
- [Synthetic input](task-2/sample-data/telemetry.json)
- [Example output](task-2/sample-output/incident-summary.json)
- [Unit tests](task-2/tests/test_telemetry_analyser.py)

### Run the analyser

Requirements: Python 3.10+ and no third-party Python packages.

```bash
python task-2/src/telemetry_analyser.py --input task-2/sample-data/telemetry.json --output task-2/sample-output/incident-summary.json
python -m unittest discover -s task-2/tests -v
```

The supplied sample intentionally represents a degraded platform snapshot. The analyser exits with code `2` when the input is invalid.

### Indicators calculated

| Indicator | Calculation |
|---|---|
| Availability | Successful eligible requests ÷ all eligible requests |
| Error rate | Server-error requests ÷ eligible requests |
| P95 latency | Nearest-rank 95th percentile |
| Queue lag | Age of the oldest queued message |
| Event freshness | Fresh sampled events ÷ sampled events |
| Event completeness | Processed events ÷ received events |

The input is a synthetic point-in-time snapshot. It does not calculate rolling-window SLO compliance or error-budget burn rate and is not a live monitoring integration. See the Task 2 README for assumptions and limitations.

## Task 3 - 90-day improvement roadmap

The roadmap sets out prioritised improvements, sequencing, ownership, dependencies and measurable outcomes.

- [90-day roadmap](task-3/90-day-roadmap.md)

## AI assistance

- [AI assistance and review note](AI-ASSISTANCE.md)

## Repository structure

```text
.
├── task-1/
│   ├── reliability-assessment.md
│   └── docs/
│       ├── alerting-strategy.md
│       └── incident-exercise.md
├── task-2/
│   ├── README.md
│   ├── sample-data/telemetry.json
│   ├── sample-output/incident-summary.json
│   ├── src/telemetry_analyser.py
│   └── tests/test_telemetry_analyser.py
├── task-3/
│   └── 90-day-roadmap.md
├── .github/workflows/tests.yml
├── AI-ASSISTANCE.md
└── README.md
```

## Production considerations

Before using an approach like this in production, I would add live OpenTelemetry instrumentation, rolling-window SLO calculations, event-level reconciliation, alert persistence and deduplication, and integration with the team's incident-management process.
