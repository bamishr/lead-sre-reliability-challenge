# Task 1 | Diagnose and improve reliability

**Assumptions:** The platform has a queue, Kubernetes workers and cloud storage. Every event has an ID (or can be given one). There are no formal SLOs today, only infrastructure monitoring. All targets below are proposals to agree with Security, Product and Engineering.

## End-to-end event flow

Events move from ingestion to the queue, workers, storage and the downstream API. Red boxes are failure scenarios to detect, not problems that are all happening today. A received event is not always a delivered event, so we track the same event ID through every stage.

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

## 1. Main risks and security impact

The biggest risk is not the API going down. The API can accept events while the pipeline fails to process or deliver them. Security teams may then act on late, missing or wrong data.

| Risk | Security impact |
|---|---|
| Events delayed or lost in queue or workers | Threat data arrives late or never |
| Processing or schema bug | Wrong or incomplete intelligence is sent out |
| Storage or downstream API failure | Consumers cannot get current data |
| Bad release, weak rollback | Processing stops during a change |
| Manual recovery, unclear ownership | Longer exposure, slower fix |

## 2. SLIs, SLOs and error budget

| SLI | Proposed SLO |
|---|---|
| API availability | 99.9% over 30 days |
| Event freshness | 95% of events available within 5 minutes |
| Event completeness | At least 99% of received events reach consumers |
| API latency | P95 under 1 second |

- **Freshness:** time the event became available to consumers minus time it arrived.
- **Completeness:** match event IDs, not just totals. Totals can hide missing events.
- **Budget:** 99.9% over 30 days allows 43.2 minutes of downtime. At 99.5% we had 216 minutes, which is 172.8 minutes over.
  30 day × 24 hrs × 60 minute = 43,200 minute !! 43,200 × 0.001 = 43.2 minute
- **Rule:** if the budget is used up, slow risky releases and fix reliability first. Urgent security fixes still go ahead after a quick risk review.

## 3. Better monitoring and alerts

- Add one trace ID that follows each event from ingestion to delivery.
- Track queue age, retries, dead-letter growth, freshness and missing event IDs.
- Use structured logs with event ID and trace ID. Never log secrets.
- Page only for real impact: fast budget burn, freshness breach, or low completeness. Send early warnings as tickets.
- Every alert states the impact, owner, severity and runbook.

## 4. Less toil, faster recovery

- Automate safe, repeatable checks first: health, queue age, failed messages, recent changes.
- Keep purge and bulk replay behind human approval.
- In an incident, name a lead, check recent changes, then fix in a reversible way (roll back, or pause a consumer and keep the queue).
- Do not purge or blindly replay. Test replay on a small batch first.
- Recovery is done only when event IDs match, freshness is back to target and dead-letter growth has stopped, not just when pods are healthy.
- After a significant incident I run a blameless review. We focus on how the system allowed the failure, not who caused it, and every action gets an owner and a due date so repeat failures actually get prevented.

## 5. What to do first

1. **Define data-health SLIs and owners.** We cannot fix what we cannot measure.
2. **Close observability gaps.** Find faster where events are stuck.
3. **Make releases and recovery safer.** Canary releases, rollback and practised replay.

Track availability, freshness, completeness, MTTR, change failure rate, repeat incidents and toil. Review risks weekly and SLO trends monthly.
