# Task 3 - 90-day roadmap

Capacity is constrained and several teams depend on this platform, so the plan starts small: measure first, then make the riskiest paths safer, then automate what is proven. I would not promise improvements until baselines are agreed (by day 30).

## Plan

| Period | Work | Owners and dependencies | Evidence of progress |
|---|---|---|---|
| Days 1-30 | Map the ingestion-to-consumption path. Agree service owners. Define freshness and completeness SLIs for the two most critical event types. Baseline availability, MTTR and toil. | SRE leads; Development adds event IDs and timestamps; Security names critical event types; Product agrees SLO drafts | Service map, owner list, first SLI dashboard (gaps in telemetry are visible) |
| Days 31-60 | Add readiness checks, canary releases and automatic rollback on the ingestion and processing path. Write and test incident and guarded-replay runbooks. | Development and Platform build; SRE defines the health signals; release owners agree gates | One rollback and one queue-backlog exercise completed; runbooks used in the exercise |
| Days 61-90 | Automate the most frequent low-risk toil. Extend tracing across the queue and workers. Run a game day. Review the error-budget policy. | Service teams own fixes; SRE measures; Security checks data integrity | Toil against baseline; game-day actions tracked to closure |

## Trade-offs of the first three changes

1. **Freshness and completeness SLIs.** They make security impact measurable, but cost teams time before any visible benefit, depend on reliable event IDs, and the first numbers may look poor. I would start with two event types, not the whole platform.
2. **Canary releases and rollback.** They reduce release-related outages but add pipeline complexity and slow releases slightly. I would start on the ingestion and processing path only, then extend.
3. **Tested recovery automation.** It cuts MTTR and toil, but automation can repeat a mistake quickly. Automate idempotent, reversible steps first; keep human approval for replay, purge and anything that could lose or corrupt data.

## Adoption

- Pilot with one willing team and use its results, such as a backlog caught early, as the evidence for others.
- Provide shared pipeline templates, dashboards and SLO definitions so adopting costs less than avoiding.
- Agree the error-budget policy with Development and Product leads before it is needed, so it is a shared rule and not an SRE decision.
- Name a reliability champion in each team. SRE enables and coaches; service teams own their services and their on-call.

## Velocity and reliability

- Budget healthy: release at the normal pace. Budget burning fast: slow risky releases and prioritise reliability work. Urgent security fixes go ahead through an explicit risk review with extra monitoring.
- Agree a protected share of capacity for reliability work with Product (I would propose around 20%, revisited monthly). Toil reduction should free capacity over time.

## Outcomes and communication

Proposed targets, to be confirmed against the day-30 baseline:

| Measure | Starting point | Day-90 checkpoint |
|---|---|---|
| Availability | 99.5% | Burn tracked weekly; trend toward 99.9% |
| MTTR | 75 min | Below 45 min for exercised failure types |
| Toil | About 30% | Below 25%, with a plan toward 20% |
| Freshness / completeness | Unmeasured | 95% within 5 min / at least 99% measured |
| Change failure rate, rollback success | Unmeasured | Baselined and reviewed monthly |

- **Weekly:** one-page update to team leads covering risks, SLO status and blockers.
- **Monthly:** SLO and error-budget review with Product, Security and engineering leadership.
- **Day 30, 60, 90:** checkpoint with leadership against the table above.
- Report outcomes (late or missing events, MTTR, safer releases), not activity such as dashboards built or scripts written.
