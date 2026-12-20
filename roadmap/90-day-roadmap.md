# Task 3 - 90-day roadmap

The first two weeks should establish a trustworthy baseline. I would not promise percentage improvements before the measurements are agreed.

| Period | Work | Who needs to be involved | Evidence of progress |
|---|---|---|---|
| Days 1–30 | Map the ingestion-to-consumption path. Agree service owners and critical event types. Baseline availability, event age, completeness, MTTR and toil. | SRE, Development, data teams, Product and Security | Agreed SLIs, service map and dashboard showing gaps in telemetry |
| Days 31–60 | Add deployment health gates and progressive rollout. Write incident and replay runbooks. Test a queue backlog and a downstream dependency failure. | Development and Platform implement; SRE supports; release owners agree gates | Rollback and recovery exercise completed; runbooks tested |
| Days 61–90 | Automate the most frequent low-risk toil. Extend tracing across async stages. Run a game day and review the SLO/error-budget policy. | Service teams own fixes; SRE measures; Product prioritises; Security checks data integrity | Toil measured against baseline; recovery actions and data-health trends reviewed |

## First three changes

1. **Freshness and completeness SLIs.** These show whether threat data is arriving intact and on time. The dependency is reliable event IDs or source acknowledgements.
2. **Progressive delivery and rollback.** This reduces release risk, but adds pipeline complexity. Start with the ingestion and processing path.
3. **Tested recovery automation.** Automate repeatable, idempotent actions first. Keep human approval for actions that could lose or corrupt data.

## Ownership and measures

Service teams remain responsible for their services. SRE sets common reliability practices, helps teams use them and coordinates incident learning; it should not become the owner of every service problem.

Review risks weekly with Development, Platform, Product and Security. Review SLOs and progress monthly. Measure against the brief's starting points: 99.5% availability, 75-minute MTTR and around 30% toil. Add freshness, completeness, change failure rate and rollback success once their baselines are reliable.

Do not treat a dashboard or an automation count as the outcome. The outcomes are fewer missing or late events, safer releases and faster, repeatable recovery.
