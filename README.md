# Production Under Pressure — Lead SRE Challenge

A small, dependency-free Python demo for **Task 2, Option B (observability and automation)**. It uses a synthetic agent-led EC2 patching workflow to demonstrate least privilege, approval gates, failure detection, traceability and safe recovery. The written assessment and 90-day plan address the fictional Threat Intelligence Processing Platform in the Lloyds candidate brief.

## End-to-end architecture

```mermaid
flowchart TD
    A[Authorised user] --> B[Route 53 / ALB]
    B --> C[API Gateway]
    C --> D[Cognito federation / Azure groups]
    D --> E[Agent runtime]
    E --> F[Boty: read-only EC2 assessment]
    F --> G{Assessment ready?}
    G -- No --> H[Incident to RunOps / BAU]
    G -- Yes --> I[Scout: Satellite REX orchestration]
    I --> J[Human approval]
    J -- Reject / expire --> K[Stop and audit decision]
    J -- Approve --> L[Patchy: scoped write action]
    L --> M[Post-patch verification]
    M --> N[Verified outcome / incident]
    E -. scoped tool call .-> O[MCP Lambda / API Gateway]
    O -. policy .-> P[Cedar + IAM + SigV4]
    I -. bounded concurrency .-> Q[Step Functions Distributed Map]
    J -. approval record .-> R[DynamoDB + notification]
    F -. read-only SSH .-> S[Linux EC2 fleet]
    L -. approved patch .-> S
    E --> T[OpenTelemetry]
    F --> T
    I --> T
    L --> T
    M --> T
    T --> U[Datadog logs / metrics / traces / AI Observability]
    U --> V[Dashboards / alerts / AI Guard / kill switch]
    E -. model request .-> W[Kong AI Gateway - planned]
    W -. route / guard .-> X[Approved Bedrock inference profile]
```

### Workflow and security boundaries

1. **Entry and identity:** Route 53 and ALB expose the API Gateway entry point. Cognito federates identity and checks permitted Azure tenant/groups for approval actions.
2. **Boty — assessment only:** restricted IDM service account (or restricted break-glass path) for SSH checks across supported Linux distributions. Checks required services and disk usage, generates a report and raises incidents for failed access, missing services or disk usage at/above threshold. No sudo/write permissions.
3. **Scout — orchestration:** prepares Satellite Remote Execution (REX), including required content/errata steps, and controls Sandbox/Development → Test → Pre-Production → Production progression. Step Functions Distributed Map bounds concurrency/timeouts; a scoped MCP Lambda exposes only required tools.
4. **Human approval:** only authorised approvers can approve/reject. Decisions and execution references are recorded for audit. Rejected, missing or expired approval must not invoke Patchy.
5. **Patchy — remediation:** performs the approved patch action using narrowly scoped write permissions. Cedar, IAM and SigV4 protect tool/API calls. Post-patch verification is a separate outcome; command success alone does not prove instance health.
6. **Observability and safety:** OpenTelemetry carries logs, metrics and traces to Datadog. Dashboards cover execution outcomes, latency, failures, approval state and model usage/cost. AI security controls and the execution kill switch provide separate detection and containment controls.
7. **Model gateway:** Kong is shown as a planned integration for approved model routing and gateway-level policy controls. Do not describe it as deployed until enabled and validated.

> This documents the architecture described for the candidate's experience. The code is a **local synthetic simulation** only: it does not connect to AWS, IDM, EC2, Satellite, Cognito, Azure, Cedar, Datadog, Kong or Bedrock. No production configuration or data is included.

## Run

Requires Python 3.10+; no third-party packages or cloud account.

```bash
python src/agent_reliability_demo.py --input sample-data/agent-executions.json --output sample-output/incident-summary.json
python -m unittest discover -s tests -v
```

The sample deliberately includes an IDM failure, disk threshold breach, pending/rejected approvals, patch failure and verification failure. Output includes counts, simple SLIs, incident records and OTel-inspired span records.

## SRE value demonstrated

- **Safety:** Boty is read-only; Patchy runs only after explicit approval in the simulation.
- **Reliability:** assessment completion, patch success and verification success are measured separately.
- **Failure isolation:** failed assessment or approval prevents downstream write execution.
- **Observability:** per-instance spans and incident records make the workflow inspectable.
- **Ownership:** assessment issues route to RunOps/BAU; execution and verification failures route to Platform/SRE.

## Assumptions and limitations

- The sample contains six synthetic instances, not the real fleet. The described assessment fleet is approximately 1,200 EC2 instances; no production inventory is present.
- The 80% disk threshold is illustrative and configurable.
- This is a deterministic workflow simulation, not an agent, SSH client, patch engine, policy evaluator or production alerting integration.
- Span records are OTel-inspired examples, not spans exported by an OpenTelemetry SDK.
- SLOs must be agreed from service baselines and business impact. No production availability or cost is inferred.
- Production controls should additionally validate approval expiry/replay, idempotency, per-environment concurrency, retry limits, circuit breaking, secrets rotation, audit retention and kill-switch behaviour.

## Challenge deliverables

| Candidate brief | File |
|---|---|
| Task 1 — reliability assessment | [assessment/reliability-assessment.md](assessment/reliability-assessment.md) |
| Task 2 — runnable Python artefact and data | [src/agent_reliability_demo.py](src/agent_reliability_demo.py), [sample-data/agent-executions.json](sample-data/agent-executions.json) |
| Task 2 — output and tests | [sample-output/incident-summary.json](sample-output/incident-summary.json), [tests/test_agent_reliability.py](tests/test_agent_reliability.py) |
| Task 3 — 90-day roadmap | [roadmap/90-day-roadmap.md](roadmap/90-day-roadmap.md) |
| AI assistance disclosure | [AI-ASSISTANCE.md](AI-ASSISTANCE.md) |

All data is synthetic. No live infrastructure, paid cloud services, credentials or employer-confidential information are used.
