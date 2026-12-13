# Task 3 — 90-day improvement roadmap

Targets are set after baselining in the first two weeks; avoid inventing improvement percentages before the data is trusted.

| Period | Actions | Owners | Evidence |
|---|---|---|---|
| Days 1–30: measure | Map critical event journeys; agree service owners/severity; baseline availability, event age, completeness, MTTR and toil; instrument queue and downstream stages. | Lead SRE coordinates; Development and data teams instrument/validate; Product and Security define criticality. | Agreed SLIs and service map; dashboard exposes end-to-end flow and telemetry gaps. |
| Days 31–60: reduce risk | Add readiness-based rollout gates, canary/progressive delivery and rollback signals; document incident and replay runbooks; test a queue-backlog or dependency-failure scenario. | Development implements; Platform/SRE supplies patterns; release stakeholders agree gates. | Demonstrated rollback and recovery exercise; runbooks validated. |
| Days 61–90: sustain | Automate the top two or three toil sources; expand async tracing; run a game day; review SLO/error-budget policy and prioritise next-quarter work. | Service teams own automation; SRE coaches/measures; Product funds priorities; Security validates integrity controls. | Reduced toil against baseline, improved recovery, measurable freshness/completeness and tracked corrective actions. |

## First three changes and trade-offs

1. **Freshness and completeness SLIs:** essential because API availability can hide stale or missing threat intelligence. Requires trustworthy source acknowledgements/event identity.
2. **Progressive delivery with service-level rollback:** reduces release blast radius but adds pipeline complexity and may lengthen deployments. Start with the highest-risk path.
3. **Safe recovery automation:** reduces toil and MTTR. Automate well-understood, idempotent actions first; retain approvals and audit for actions affecting data integrity or availability.

## Leadership and adoption

Create a lightweight reliability group with Development, SRE/Platform, data pipeline, Product and Security representatives. Service teams remain accountable for operating their services; SRE provides standards, coaching, shared dashboards and incident facilitation. Review risks weekly and outcomes monthly. Prioritise by security impact, SLO burn, recurrence and effort. Preserve delivery velocity where error budgets and safeguards support it; constrain risky change only when evidence warrants it.

Measure availability against the stated 99.9% objective, freshness/completeness from a validated baseline, MTTR against the stated 75-minute baseline, toil against the stated approximately 30% baseline, and change failure/rollback performance. Dashboard creation alone is not an outcome; validate improvements through service data and repeatable recovery exercises.
