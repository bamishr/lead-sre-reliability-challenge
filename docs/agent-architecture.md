# Agentic Operations Demo — Architecture

## Purpose

This branch contains a synthetic example of an agent-assisted infrastructure assessment and controlled remediation workflow. It is intentionally vendor-neutral and contains no employer, customer, environment, account, fleet-size or production-system details.

## End-to-end flow

```mermaid
flowchart TD
    U[Authorised operator] --> API[Authenticated API]
    API --> RT[Agent workflow]
    RT --> A[Assessment agent: read-only checks]
    A --> G{Assessment passed?}
    G -- No --> INC[Incident for operations team]
    G -- Yes --> O[Orchestrator: prepare remediation]
    O --> AP[Human approval]
    AP -- Reject / timeout --> STOP[Stop and record decision]
    AP -- Approve --> R[Remediation agent: scoped change]
    R --> V[Post-change verification]
    V --> OUT[Verified result or incident]
    RT --> TOOLS[Restricted tool interface]
    TOOLS --> POLICY[Authorisation and policy checks]
    O --> WF[Workflow engine with bounded concurrency]
    AP --> AUDIT[Approval and audit record]
    A --> TARGET[Managed compute resource]
    R --> TARGET
    RT --> OT[Telemetry: logs, metrics and traces]
    A --> OT
    O --> OT
    R --> OT
    V --> OT
    OT --> OBS[Observability platform]
    OBS --> ALERT[Dashboards, alerts and emergency stop]
```

## Component responsibilities

| Component | Responsibility | Safety boundary |
|---|---|---|
| Assessment agent | Checks access, disk, required services and readiness | Read-only; no remediation permissions |
| Orchestrator | Prepares and coordinates the workflow | Cannot approve its own changes |
| Human approval | Accepts or rejects a proposed change | Only an authorised person can approve |
| Remediation agent | Executes an approved change | Scoped write access; approval required |
| Verification | Checks service health after the change | A successful command is not proof of recovery |

## Reliability and security controls

- Authenticate operators and authorise each action.
- Expose only the minimum required tools and permissions.
- Keep assessment permissions separate from remediation permissions.
- Require human approval before any write action.
- Record approval decisions and execution references for audit.
- Bound concurrency, execution time and retries.
- Instrument workflow and tool calls with correlated logs, metrics and traces.
- Alert on failed assessments, stalled approvals, remediation failures and failed verification.
- Provide an independently controlled emergency stop.

## What is implemented

The Python program is a deterministic local simulation. It reads synthetic input and produces incident records and example trace spans. Tests cover failure handling, read-only assessment and the rule that remediation cannot run without approval.

It does not connect to cloud services, virtual machines, SSH, identity providers, patching systems, telemetry platforms or model gateways. It does not execute changes or export real OpenTelemetry spans. The diagram is a generic reference architecture, not a description of any employer's or customer's environment.
