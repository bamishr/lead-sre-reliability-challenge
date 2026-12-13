# Task 3 — 90-day improvement roadmap

The plan is deliberately sequenced: make the service measurable, make change/recovery safer, then scale ownership and toil reduction. Targets below are proposed and must be baselined with service and security stakeholders in the first two weeks.

| Period | Priority and actions | Accountable partners | Evidence of progress |
|---|---|---|---|
| Days 1–30: establish control | Map critical event journeys and dependencies; agree service ownership and severity model; baseline request availability, event age, completeness, MTTR and toil; add missing queue/event instrumentation and an initial service dashboard. | Lead SRE coordinates; Development owns service instrumentation; Data pipeline owners validate event identity; Security/product define criticality. | Agreed service map and SLI definitions; dashboard shows end-to-end event flow; known telemetry gaps have owners. |
| Days 31–60: reduce change and recovery risk | Introduce readiness-based deployment gates and progressive rollout for the highest-risk service; define rollback criteria using error and latency signals; document incident roles, replay safeguards and recovery runbooks; test one failure scenario. | Development teams implement; Platform/SRE provide templates and review; Change/release stakeholders agree controls. | Demonstrated rollback; recovery exercise completed; runbooks validated; change-related incidents tracked. |
| Days 61–90: institutionalise reliability | Automate the top two or three repeatable toil sources; expand tracing to critical asynchronous boundaries; run a game day for queue backlog or downstream outage; review SLO/error-budget policy and agree next-quarter work. | Service teams own automation; SRE coaches and measures; Product prioritises capacity; Security validates data integrity controls. | Reduced manual toil against baseline; improved MTTR; measurable freshness/completeness; corrective actions closed or scheduled. |

## First three changes and trade-offs

1. **Event freshness and completeness SLIs:** highest value because API availability alone can mask missing or stale threat intelligence. Requires agreement on source acknowledgements and event identity; do not publish a misleading completeness SLO before the denominator is trustworthy.
2. **Progressive delivery with service-level rollback signals:** reduces release blast radius. It adds pipeline complexity and may lengthen deployments, so start with the most critical path and tune gates using observed data.
3. **Repeatable recovery automation:** reduces toil and recovery time. Automate only well-understood, idempotent actions first; retain approval and audit controls for changes that can affect data integrity or service availability.

## Leadership, adoption and communication

I would establish a lightweight reliability working group with named representatives from Development, SRE/Platform, data pipeline owners and security/product. Each service team remains accountable for operating its service; SRE provides standards, coaching, shared dashboards and incident facilitation rather than becoming the owner of every operational task.

Use existing planning and change forums to make reliability work visible. Agree a small set of service-level measures, review operational risks weekly and report outcomes and decisions monthly. If capacity is constrained, prioritise work by security impact, SLO burn, recurrence and effort. Preserve delivery velocity where error budgets and safeguards support it; constrain risky change only when evidence shows reliability is threatened.

## Measures

- Availability: move from the stated 99.5% baseline toward the 99.9% objective.
- Freshness and completeness: baseline in month one, then agree improvement targets based on source criticality.
- Recovery: reduce the stated 75-minute mean recovery time through rehearsed runbooks and faster detection.
- Toil: reduce the stated approximately 30% engineering-time baseline; quantify the top toil sources before setting a numeric reduction target.
- Change safety: track change failure rate, rollback time and incidents linked to releases.

Avoid claiming success from dashboard creation alone. Demonstrate improved outcomes through measured service data and a repeatable recovery exercise.