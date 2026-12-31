# IS-003 test plan

A means automated pytest with synthetic data or mocks. M means manual acceptance with synthetic cases or public artifact inspection. D requires independent approved internal execution and private results. T15 is deferred. For each case inherit the FR, DIAG and NFR links of its family in [traceability](traceability.md). AC references below specify the focus. Use [baseline](requirements.md) as the oracle. Store expected results separately from fixtures.

| Case | Method | Criteria | Input and expected check | Status |
| --- | --- | --- | --- | --- |
| T01-1 | M | AC-001, AC-036 | Clean supported Windows without Python or developer tools, offline and standard user. Unpack to spaced path, launch from another directory, verify assets, close and check workers exit. | Pending |
| T01-2 | M | AC-003, AC-042 | Follow Python fallback on reference Windows. Missing asset or occupied port gives safe failure or alternate port. Check documented prerequisites. | Pending |
| T02-1 | M | AC-002, AC-004, AC-006, AC-025 | Without AD, internet or elevation, run healthy and partial demos. Inspect all modes, textual severity, keyboard navigation, expected versus available counts and explicit unavailable checks. No blanket health claim. | Pending |
| T03-1 | A | AC-016, AC-018 | Compare English showrepl CSV containing quoted partition and JSON equivalent. Same scoped facts, no invented DNS. Repeat with BOM and supported encodings. | Pending |
| T03-2 | A | AC-017 | Truncated JSON, duplicate keys or IDs, dangling refs, excessive depth, oversized input, wrong type or unknown schema version yields bounded validation error. | Pending |
| T03-3 | A | AC-017, AC-025 | Unsupported format, encoding or localized CSV header rejected clearly. Valid row missing zone or fields stays incomplete. Embedded live instructions never launch collector. | Pending |
| T04-1 | A | AC-014, AC-016, AC-026 | Save and reopen two v1 snapshots. Preserve IDs, evidence links, time zones, origin, scope and rule versions. Reimport gives new local ID without changing observation time. | Pending |
| T04-2 | A | AC-041 | Reject mixed references, incompatible schema and supplied computed verdicts. Interrupted write leaves previous snapshot readable outside checkout. | Pending |
| T05-1 | A | AC-021, AC-022, AC-024 | Empty, wildcard, invalid or unconfirmed targets start no process. Mock approved selection passes only validated parameters with no credentials or modifying actions. | Pending |
| T05-2 | A | AC-023, AC-025 | Mock unavailable tool, denied access, unreachable source, timeout and truncated output. Bounded termination, visible partial coverage, no failed health inference. Offline modes still work. | Pending |
| T05-3 | D | AC-020, AC-021, AC-022, AC-023, AC-024 | In approved DEV only, inspect script and permissions then observe selected replication, forward and PTR collection under existing identity on PS 5.1. Verify scope, resolver context, timeout handling and no writes to infrastructure or credential storage. Compare local evidence to authorized observations. | Pending |
| T06-1 | A | AC-010, AC-016, AC-019 | Repeat healthy full fixture via demo and import. All supported checks with positive proof pass, adding isolated rule leaves existing results stable. | Pending |
| T06-2 | A | AC-011, AC-019 | Failed inbound attempt 8524 gives DNS explanation and correct partner direction and partition. Other failed status stays distinct. Blank failure code alone cannot pass. | Pending |
| T06-3 | A | AC-010, AC-019 | Host succeeds while alias fails and vice versa. Missing registration evidence yields unknown for that check only. | Pending |
| T07-1 | A | AC-010, AC-012, AC-019 | Expected PTR passes. Covered reverse zone with conclusive expected record absence yields missing PTR. | Pending |
| T07-2 | A | AC-012, AC-013, AC-019 | Timeout, wrong name, denied or unknown zone cannot prove absence or replication cause. | Pending |
| T08-1 | A | AC-010, AC-015, AC-019 | Parameterize imported advertising, SYSVOL and NETLOGON independently with positive, explicit failed and omitted evidence. Display corresponding pass, failure and unknown. | Pending |
| T08-2 | A | AC-015, AC-023 | Inaccessible DC leaves readiness unavailable while unrelated successful observations remain visible. | Pending |
| T09-1 | A | AC-011, AC-013, AC-014, AC-034 | Match 8524 and alias failure with compatible context. Assert severity, evidence links, hypothesis, reasons, review advice and recovery proof. Keep PTR separate. | Pending |
| T09-2 | A | AC-013, AC-019 | Vary partner, time window, resolver, partition or remove alias evidence. Withhold unsupported correlation and explain missing proof. | Pending |
| T10-1 | A | AC-026, AC-029 | Same relation newer successful attempt plus still missing PTR yields Verified recovery and Persistent issue respectively. Later confirmed mapping clears PTR. | Pending |
| T10-2 | A | AC-026, AC-032 | Prior pass then confirmed failure yields New issue. Newly covered system without prior proof yields Insufficient evidence for change. | Pending |
| T10-3 | A | AC-026, AC-027, AC-030 | Remove affected controller or supply only DNS success, truncated or conflicting proof. Recovery unverified for prior replication failure. | Pending |
| T10-4 | A | AC-027, AC-028 | Replay, equal or older attempt, unknown zone, stale observation or pre-change success despite newer import time yields Recovery unverified. | Pending |
| T10-5 | A | AC-026, AC-027, AC-031 | Different environment, mixed provenance or incompatible rule meanings yield Non-comparable assessments. Reverse direction, change partition or replace DC identity and ensure no false recovery. | Pending |
| T10-6 | M | AC-026, AC-029 | Select both snapshots and inspect all six displayed outcomes against controlled cases. Partial recovery keeps open count and links. | Pending |
| T11-1 | M | AC-005, AC-014, AC-033, AC-034, AC-035 | Open report offline. Match executive and technical sections to dashboard, scope, synthetic labels, evidence, recommendations, verification and open limitations. | Pending |
| T11-2 | A | AC-005, AC-034 | Import markup in observation text. Export contains escaped text only with no executable content or remote assets. | Pending |
| T12-1 | A | AC-005, AC-021, AC-024 | Reject wrong Host, cross-origin, missing or invalid session header for reads and actions. No GET side effects, debug traces or sensitive logs. | [Shell checks passed](../evidence/lifecycle-register.md#is-006-local-dashboard). Repeat as routes are added. |
| T12-2 | M | AC-002, AC-004, AC-005, AC-041 | Inspect loopback binding, network behavior, hostile text rendering, shutdown and log privacy during standard-user offline import and demo. No external requests or live actions. | Pending |
| T13-1 | M | AC-006, AC-007, AC-008, AC-009 | On reference laptop measure launch to usable UI, bundled analysis duration, peak app memory excluding browser and full walkthrough. Compare to 30 s, 10 s, below 1 GB and five minutes respectively. | Pending |
| T14-1 | M | AC-036, AC-037, AC-038, AC-042 | Review authorized public release and history, source, AGENTS.md, tests, local automation and hosted status. Follow setup and compare limitations to actual validation. | Pending |
| T14-2 | M | AC-039, AC-040, AC-041 | Inspect eight-stage archive, usage gaps, public identity, sanitized content and final bytes at most 10,000,000. Reject secrets and real operational artifacts. | Pending |
| T15-1 | A | AC-010, AC-019 | If later authorized, test round-trip export, expanded collection, stale versus static, extra service and authentication rules with incomplete inputs. Require feature-specific assertions. | Pending |
| T15-2 | M | AC-034 | If later authorized, check filter scope, references and PDF against offline report. Preserve limitations. | Pending |

Run affected cases with each slice in the [implementation plan](implementation-plan.md). Use the Northstar pair in [architecture](architecture.md) and vary one field per negative case. Repeat automated tests before release. Require zero false recoveries in negative cases. Record case ID, revision, fixture, data origin, environment, method, expected versus actual, result and evidence location. Mark unavailable dependencies blocked. Recheck after fixes. Keep DEV records internal and never substitute synthetic checks for actual environment validation.
