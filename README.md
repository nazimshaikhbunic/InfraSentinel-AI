# InfraSentinel AI

**Can we prove that replication recovered after a change?**

A Windows administrator may have a replication error, a failed DNS lookup and a second report that omits the affected server. A shorter error list alone cannot answer that question.

InfraSentinel AI is a planned portable Windows application for Active Directory administrators, Windows operations teams and support engineers. It will connect findings to source observations and produce a management summary alongside technical evidence.

**Status — PLAN.** Requirements are approved. This repository contains planning materials only. There is no runnable build, tested collector or installation procedure yet.

## What recovery should look like

In the fictional Northstar scenario, a branch controller reports replication error 8524. A partner DNS alias lookup fails and an independent PTR record is missing. After an administrator acts outside the application, a newer successful replication attempt can verify recovery for that relationship. The PTR finding stays open. If the branch controller disappears from the second export, recovery remains unverified.

## Planned modes

| Mode | Input |
| --- | --- |
| Demo | Bundled fictional cases, usable without Active Directory |
| Offline Import | Supported local exports from a previous assessment |
| Limited Live Assessment | Read-only PowerShell 5.1 observations from explicitly approved internal targets |

The local browser dashboard will show coverage, severity, evidence, probable explanations, administrator guidance and before-and-after results. Python will convert inputs to one evidence format. Transparent rules will evaluate replication, relevant DNS, reverse mappings, advertising, SYSVOL and NETLOGON.

## Privacy and limits

The target release is a Windows executable with supporting resources and a documented Python fallback. Demo and import should need neither elevation nor internet. Live collection requires separately approved internal access and local prerequisites. No cloud AI, telemetry, stored credentials or automatic remediation is planned.

Public examples must be synthetic. Keep operational exports and reports in their approved environment. A pass will apply only to assessed checks. Packaging, performance, Windows compatibility and real environment behavior await validation.

[Requirements](docs/requirements.md) · [Architecture](docs/architecture.md) · [Decisions](docs/decisions.md) · [Roadmap](docs/roadmap.md) · [Traceability](docs/traceability.md) · [Evidence procedures](evidence/README.md) · [Lifecycle register](evidence/lifecycle-register.md)
