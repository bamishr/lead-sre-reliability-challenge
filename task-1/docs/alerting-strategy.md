# Alerting strategy

This is a proposed starting point for the fictional platform. Thresholds must be validated against real traffic, business impact and agreed SLO windows before use.

## Alert catalogue

| Alert | Initial condition | Severity | Owner and response |
|---|---|---|---|
| API availability burn | Fast burn threatens the 30-day availability budget; use a 5-minute and 1-hour window | Page / critical | API on-call investigates errors, dependencies and recent releases |
| Sustained API error rate | 5xx rate above 1% for 10 minutes with a minimum traffic floor | Page / high | API on-call checks request classes and dependency health |
| API latency | P95 above 1 second for 10 minutes with sufficient eligible traffic | Ticket / warning; page if customer impact is confirmed | API owner checks saturation, traces and downstream latency |
| Queue backlog age | Oldest message age above 5 minutes for 10 minutes | Page / high | Messaging and worker owners inspect consumer health and poison messages |
| Event freshness | Less than 95% of eligible events available within 5 minutes over a defined cohort | Page / high | Pipeline owner checks queue wait, worker throughput and downstream writes |
| Event completeness | Reconciliation below 99% after the agreed processing grace period | Page / critical | Data-pipeline owner stops unsafe replay, reconciles event IDs and protects data integrity |
| Dead-letter growth | Dead-letter count increases continuously for 10 minutes | Ticket / warning; page if critical events are affected | Worker owner identifies poison messages and validates replay safety |

## Alert design rules

1. Alert on user or data impact, not every infrastructure fluctuation.
2. Use multi-window, multi-burn-rate SLO alerts for request-based availability rather than a single static threshold alone.
3. Apply a minimum traffic floor to percentage-based request alerts to avoid noise at very low volume.
4. Define the SLI denominator, observation window, processing grace period and exclusions in the alert configuration.
5. Every page must name the owning team, escalation route, impact and runbook.
6. Deduplicate related symptoms under one incident where possible. A queue backlog, freshness breach and worker saturation may be one underlying incident.
7. Review alert quality monthly: actionable pages, false positives, missed incidents and time to acknowledge.

## Example runbook links to create before production

- API availability/error-rate investigation
- Queue backlog and consumer recovery
- Event reconciliation and safe replay
- Deployment rollback
- Downstream dependency degradation

The analyser in this repository evaluates one synthetic snapshot. It does not implement alert persistence, multi-window burn-rate detection, routing or deduplication.
