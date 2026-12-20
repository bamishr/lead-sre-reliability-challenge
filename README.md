# Lead SRE Reliability Challenge

> A practical reliability assessment for a fictional Threat Intelligence Processing Platform.
>
> **Task 2 approach:** Option B - a lightweight Python telemetry analyser using synthetic data.

---

## At a glance

| Area | What this repository contains |
|---|---|
| Reliability assessment | Key risks, service-level indicators and proposed SLOs |
| Telemetry analyser | Python tool that calculates six reliability indicators |
| Alerting strategy | Threshold-based alerts and SLO burn-rate approach |
| Incident exercise | A worker degradation scenario and safe recovery steps |
| 90-day roadmap | Prioritised reliability improvements |

**Scope:** This is an exercise prototype. It analyses a supplied snapshot; it is not connected to a live platform or monitoring service.

## 1. Platform overview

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

## 2. Run the analyser

### Requirements

- Python 3.10+
- No third-party Python packages

### Analyse the sample telemetry

```bash
python src/telemetry_analyser.py --input sample-data/telemetry.json --output sample-output/incident-summary.json
```

### Run the unit tests

```bash
python -m unittest discover -s tests -v
```

The analyser writes a JSON summary. It exits with code `2` when the input is invalid. The sample input intentionally represents a degraded platform snapshot.

## 3. What the analyser measures

| Indicator | Meaning | Calculation used here |
|---|---|---|
| Availability | Proportion of eligible requests that succeeded | 2xx/3xx ÷ (2xx/3xx + 5xx) |
| Error rate | Proportion of eligible requests that returned a server error | 5xx ÷ eligible requests |
| P95 latency | Response time at the 95th percentile | Nearest-rank percentile |
| Queue lag | How long the oldest queued message has waited | Age of oldest queued message |
| Event freshness | Proportion of sampled events within the age limit | Fresh sampled events ÷ sampled events |
| Event completeness | Proportion of received events processed | Processed count ÷ received count |

HTTP 4xx responses are excluded from the availability and server-error calculations because they usually represent caller-side errors. Latency still includes all supplied requests. In a production SLI, request eligibility must be defined carefully: some 4xx responses, such as rate limiting, may represent a service-side customer impact and need separate treatment.

## 4. Example result

The supplied sample is intentionally degraded. Running the analyser produces these values:

| Indicator | Sample result | Exercise threshold | Assessment |
|---|---:|---:|---|
| Availability | 80% | 99.9% minimum | Breach |
| Error rate | 20% | 1% maximum | Breach |
| P95 latency | 1,600 ms | 1,000 ms maximum | Breach |
| Queue lag | 480 sec | 300 sec maximum | Breach |
| Event freshness | 60% | 95% minimum | Breach |
| Event completeness | 97% | 99% minimum | Breach |

**Interpretation:** The snapshot shows API errors and latency problems alongside delayed and incomplete event processing. These signals identify the impact, but do not prove the root cause. Logs, traces and worker-level metrics would be needed to investigate further.

## 5. Design decisions and limitations

- The input is a synthetic, point-in-time snapshot, not a live monitoring integration.
- Freshness is calculated from sampled event ages; completeness is calculated from aggregate counts. Together they do not prove event-by-event reconciliation.
- A production completeness SLI should use stable event IDs or source acknowledgements and a clearly defined cohort and time window.
- Nearest-rank P95 is straightforward to explain and test. A small sample is illustrative, not statistically representative.
- The tool detects threshold breaches in one snapshot. It does not calculate rolling-window SLO compliance, error-budget burn rate, alert persistence or alert deduplication.
- Thresholds are exercise assumptions. In production, they should be agreed with Product, Security and service owners.
- HTTP 4xx responses may need separate monitoring and, depending on the user journey, may need to be included in a customer-impact SLI.

## 6. Repository structure

```text
.
├── assessment/
│   └── reliability-assessment.md
├── docs/
│   ├── alerting-strategy.md
│   └── incident-exercise.md
├── roadmap/
│   └── 90-day-roadmap.md
├── sample-data/
│   └── telemetry.json
├── sample-output/
│   └── incident-summary.json
├── src/
│   └── telemetry_analyser.py
├── tests/
│   └── test_telemetry_analyser.py
├── AI-ASSISTANCE.md
└── README.md
```

## 7. Challenge deliverables

| Deliverable | Description |
|---|---|
| [Task 1 - Reliability assessment](assessment/reliability-assessment.md) | Current risks, SLI/SLO proposals and reliability approach |
| [Task 2 - Python analyser](src/telemetry_analyser.py) | Telemetry calculations and threshold evaluation |
| [Sample input](sample-data/telemetry.json) | Synthetic telemetry used by the analyser |
| [Sample output](sample-output/incident-summary.json) | Generated health summary and detected breaches |
| [Unit tests](tests/test_telemetry_analyser.py) | Automated checks for calculations and invalid input |
| [Alerting strategy](docs/alerting-strategy.md) | Alert conditions, severity and ownership |
| [Incident exercise](docs/incident-exercise.md) | Detection, mitigation, recovery and verification |
| [Task 3 - 90-day roadmap](roadmap/90-day-roadmap.md) | Prioritised reliability improvement plan |
| [AI assistance note](AI-ASSISTANCE.md) | How AI assistance was used and reviewed |

---

## Production considerations

Before using an approach like this in production, I would add live OpenTelemetry instrumentation, rolling-window SLO calculations, event-level reconciliation, alert persistence and deduplication, and integration with the team's incident-management process.
