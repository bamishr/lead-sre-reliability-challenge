# Task 1 | Diagnose and improve reliability

## End-to-end event flow

The platform receives threat events, processes them asynchronously and makes the resulting intelligence available to downstream security consumers. The diagram shows the expected path and where events can be delayed, fail processing or fail to reach consumers. These are failure scenarios to detect, not claims that every failure is currently occurring.

![End-to-end event flow with failure scenarios and observability](event-flow.png)

<details>
<summary>Diagram source (Mermaid)</summary>

```mermaid
flowchart TD
  A["Threat intelligence sources"] --> B["Ingestion API"]
  B --> C["Event queue"]
  C --> D["Kubernetes workers"]
  D --> E["Cloud storage"]
  E --> F["Downstream API"]
  F --> G["Security teams and downstream consumers"]

  B -.-> X["Ingestion rejected or unavailable"]
  C -.-> Y["Queue backlog or dead-letter events"]
  D -.-> Y
  E -.-> Z["Storage write failure"]
  F -.-> W["Downstream delivery failure"]

  C -.-> H["Pipeline health and event ID reconciliation"]
  D -.-> H
  F -.-> H
  H --> I["Metrics, logs, traces and alerts"]

  classDef path fill:#e8f0fb,stroke:#4a6fa5
  classDef fail fill:#fdeaea,stroke:#b94a48
  classDef obs fill:#eaf6ea,stroke:#4a8a4a
  class A,B,C,D,E,F,G path
  class X,Y,Z,W fail
  class H,I obs
```

</details>

A received event is not necessarily a delivered event. The platform must track the same event ID across each stage. This distinguishes an event that is delayed in the queue, one that failed processing, and one that was processed but did not reach a downstream consumer.

## 1. The most important reliability risks and their likely impact on security outcomes

The exercise gives a baseline of 99.5% availability against a 99.9% target, 75-minute mean recovery time, limited end-to-end observability, disruptive releases, manual recovery and approximately 30% engineering toil.

The main risk is not simply API downtime. The platform may accept events but fail to process or deliver them correctly. Security teams could then make decisions using stale, incomplete or incorrect intelligence.

| Reliability risk | Likely security outcome |
|---|---|
| Events delayed or lost between ingestion, queue and workers | Threat indicators reach analysts or controls late or not at all |
| Processing or schema defect | Incorrect or incomplete intelligence is distributed |
| Storage or downstream API failure | Consumers cannot access current intelligence |
| Unsafe release or weak rollback | Ingestion or processing is interrupted during a change |
| Manual recovery and unclear ownership | Longer exposure window and delayed restoration |

## 2. The SLIs, SLOs and error-budget approach, including event freshness and completeness

These are initial proposals to agree with Security, product and engineering owners; they are not existing production targets.

| SLI | Proposed SLO | Measurement |
|---|---:|---|
| API availability | 99.9% over 30 days | Eligible successful requests / eligible requests |
| Event freshness | 95% within 5 minutes | Eligible events available to consumers within 5 minutes of receipt |
| Event completeness | At least 99% | Eligible event IDs confirmed downstream / eligible event IDs received |
| Critical API latency | P95 below 1 second | Eligible request latency |

Define denominators and exclusions before reporting. Count service-side 5xx responses and timeouts as failures; normally exclude caller 4xx errors. For freshness, record event-received and downstream-available timestamps and measure the difference. For completeness, reconcile stable event IDs over a defined cohort after an agreed processing grace period. Comparing totals alone cannot prove that the same events arrived.

A 99.9% availability SLO over 30 days allows 43.2 minutes of unavailability (43,200 × 0.001). The stated 99.5% baseline represents 216 minutes, or 172.8 minutes beyond that budget. Track request-based budgets separately from time-based budgets. Freshness and completeness need their own event-based objectives; a healthy API must not mask a failing pipeline.

Review budget burn weekly. Page on fast burn with confirmed impact; create an owned ticket for slower sustained burn. When a budget is exhausted, pause non-essential risky releases and prioritise reliability work. Allow urgent security fixes through an explicit risk review and enhanced monitoring.

## 3. How monitoring, logging, tracing and actionable alerting would be improved

Instrument the complete event path and propagate a correlation or trace ID across ingestion, queue, workers, storage and downstream delivery.

- **Metrics:** request rate, errors and latency; queue depth and oldest-message age; worker throughput, retries and dead-letter growth; event freshness and event-ID reconciliation gaps.
- **Logs:** structured records containing timestamp, event ID, trace ID, component and processing outcome. Do not log credentials or sensitive threat payloads.
- **Traces:** follow an event across services; separate queue wait, processing and storage time to locate bottlenecks.
- **Alerts:** page for fast availability-budget burn, sustained freshness breach, or completeness below target after its grace period. For example, alert when oldest-message age exceeds five minutes for ten minutes, after validating that threshold against normal traffic. Route early capacity warnings to an owned ticket.

Every page should state the user or security impact, owning team, severity, runbook and escalation path. Apply traffic floors, deduplicate correlated symptoms, and review false positives and missed incidents monthly.

## 4. How operational toil would be reduced, incident recovery strengthened and repeat failures prevented

Automate repeatable, low-risk checks and evidence collection first: service health, queue age, failed-message summaries and deployment/change context. Keep destructive actions, bulk replay and security-impacting decisions behind human approval until safeguards are proven. Assign clear service ownership across Development, SRE, data-pipeline and Security teams.

During an incident, name an incident lead and a technical lead. Check the change timeline, queue age, worker errors, dependencies and traces. Prefer reversible mitigation: roll back a faulty release or pause an unhealthy consumer while preserving queued events. Do not purge or blindly replay messages. Verify idempotency, ordering and duplicate handling; test replay on a small batch first.

Declare recovery only when event IDs reconcile, freshness returns to target and dead-letter growth stops—not merely when pods are healthy. After significant incidents, run a blameless review. Record contributing causes, detection gaps and actions with owners and due dates; track repeat incidents and action completion.

## 5. The engineering changes to prioritise and why

1. **Define data-health SLIs and ownership first.** Agree event identity, freshness boundaries, completeness grace period and service owners. This makes security impact measurable and clarifies who acts when delivery fails.
2. **Close observability gaps.** Add end-to-end metrics, structured logs, distributed traces and SLO-based alerts. This reduces time to detect and diagnose where events are delayed or lost.
3. **Make releases and recovery safer.** Use readiness checks, progressive delivery, service-signal rollback and rehearsed, guarded replay. This limits change-related impact and reduces recovery risk.

Measure progress through availability, freshness, completeness, MTTR, change failure rate, repeat incidents and toil. Review operational risks weekly and SLO/reliability trends monthly.
