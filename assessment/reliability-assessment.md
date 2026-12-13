# Task 1 — Reliability assessment

## Current risks

The brief gives a current availability of 99.5% against a 99.9% target and a mean recovery time of 75 minutes. It also highlights limited end-to-end visibility, disruptive releases, manual recovery, around 30% engineering toil and unclear Development/SRE ownership.

For a threat-intelligence platform, an API returning HTTP 200 is not enough. Events can still be delayed, dropped or processed incorrectly. That is the main reliability risk because security teams may be working with stale or incomplete information.

The main risks are:

- **Missing or late events:** security decisions are based on incomplete or old intelligence.
- **Queue or worker failure:** backlog grows while the API may still look healthy.
- **Unsafe releases:** a schema or application change interrupts ingestion or processing.
- **Slow recovery:** manual diagnosis and recovery extend the impact of incidents.
- **Unclear ownership:** issues move between teams and corrective actions are missed.
- **High toil:** routine operational work takes time away from prevention.

## SLIs and SLOs

I would start with these proposed objectives and validate them with Product, Security and service owners.

| SLI | Initial objective | How to measure |
|---|---:|---|
| API availability | 99.9% over 30 days | Successful eligible requests / total eligible requests |
| Event freshness | 95% within 5 minutes | Time from event creation to downstream availability |
| Event completeness | At least 99% | Eligible events processed / eligible events received |
| Critical API latency | P95 under 1 second | Latency of eligible requests |

The brief does not define these measurements, so the definitions matter as much as the targets. Agree how to treat client errors, retries, duplicates and excluded traffic. For completeness, use event IDs or source acknowledgements so that the denominator is trustworthy.

Use a rolling 30-day error budget for the 99.9% availability objective. Alert on sustained, fast budget burn rather than every short spike. Freshness and completeness should also alert when their objectives are breached; otherwise the service could appear available while the data pipeline is failing.

## Monitoring and incident response

Instrument the full path: ingestion API, queue, workers, storage and downstream API.

- **Metrics:** request rate, errors, latency, queue depth and oldest-message age, processing rate, retries, dead-letter count, freshness and reconciliation gaps.
- **Logs:** structured logs with trace ID, event ID, source and processing outcome. Do not log secrets or sensitive event payloads.
- **Traces:** carry trace context through API and worker stages. Measure queue wait separately from processing and storage time.
- **Alerts:** page on user-impacting availability or sustained freshness/completeness breaches. Every page should identify an owner, impact and runbook. Send early capacity warnings to a ticket rather than paging.

During an incident, assign an incident lead and a technical lead. Restore the data path safely: roll back a bad release, pause a faulty consumer or reduce non-critical work. Preserve messages. Replay only when ordering and idempotency are understood. Confirm recovery by checking event reconciliation and freshness, not just pod health.

## Improvements in priority order

1. **Make data health visible.** Add freshness and completeness measures across the pipeline. Agree event identity and ownership with source and consumer teams.
2. **Make releases safer.** Use readiness checks, progressive rollout and rollback based on service-level signals. This adds deployment steps but limits the impact of a bad change.
3. **Make recovery repeatable.** Document and rehearse recovery and replay procedures. Automate frequent, low-risk tasks only after they are understood and tested.
4. **Clarify service ownership.** Publish service owners, escalation paths and operational responsibilities across Development, SRE, data and Security teams.

Track availability, freshness, completeness, MTTR, change failures, repeat incidents and toil. Review operational risks weekly and reliability outcomes monthly.
