# Task 3 - 90-day roadmap

Capacity is limited and many teams depend on this platform, so I would start small: measure first, then make the riskiest paths safer, then automate what works. I would not promise improvements until we have a baseline (by day 30).

## Plan

| Period | What we do | Who | Proof of progress |
|---|---|---|---|
| Days 1-30 | Map the event path. Agree owners. Define freshness and completeness SLIs for the 2 most critical event types. Baseline availability, MTTR and toil. | SRE leads. Development adds event IDs and timestamps. Security picks critical events. Product agrees SLO drafts. | Service map, owner list, first SLI dashboard |
| Days 31-60 | Add readiness checks, canary releases and automatic rollback on the ingestion and processing path. Write and test incident and replay runbooks. | Development and Platform build. SRE defines health signals. Release owners agree gates. | One rollback and one queue-backlog exercise done |
| Days 61-90 | Automate the most common low-risk toil. Extend tracing across queue and workers. Run a game day. Review the error-budget policy. | Service teams fix. SRE measures. Security checks data integrity. | Toil vs baseline. Game-day actions closed |

## Trade-offs of the first three changes

1. **Freshness and completeness SLIs.** They make security impact visible, but cost time before any benefit and need reliable event IDs. The first numbers may look bad. Start with 2 event types.
2. **Canary releases and rollback.** Fewer release outages, but a more complex pipeline and slightly slower releases. Start on the ingestion and processing path only.
3. **Recovery automation.** Faster recovery and less toil, but automation can repeat a mistake quickly. Automate safe, reversible steps first. Keep human approval for replay and purge.

## Adoption

- Pilot with one willing team. Use its results, like a backlog caught early, to convince others.
- Give teams shared templates, dashboards and SLO definitions, so adopting is easier than avoiding.
- Agree the error-budget rule with Development and Product early, so it is a shared rule, not an SRE decision.
- Name a reliability champion in each team. SRE coaches; service teams own their services and on-call.

## Speed vs reliability

- Budget healthy: release as normal. Budget burning fast: slow risky releases and fix reliability first. Urgent security fixes still go ahead after a quick risk review.
- Agree a protected share of capacity for reliability work with Product (I would propose about 20%, reviewed monthly). Less toil frees capacity over time.

## Outcomes and communication

Proposed targets, to confirm against the day-30 baseline:

| Measure | Now | Day-90 checkpoint |
|---|---|---|
| Availability | 99.5% | Budget burn tracked weekly, trending to 99.9% |
| MTTR | 75 min | Under 45 min for exercised failures |
| Toil | About 30% | Under 25%, heading to 20% |
| Freshness / completeness | Not measured | 95% within 5 min / at least 99% |
| Change failure rate | Not measured | Baselined, reviewed monthly |

- **Weekly:** one-page update to team leads (risks, SLO status, blockers).
- **Monthly:** SLO and error-budget review with Product, Security and leadership.
- **Day 30, 60, 90:** checkpoint with leadership against the table above.
- Report outcomes (late or missing events, MTTR, safer releases), not activity like dashboards built.
