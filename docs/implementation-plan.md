# IS-003 implementation plan

See the [lifecycle register](../evidence/lifecycle-register.md) for authorization and progress. [Roadmap](roadmap.md) budgets human minutes including review, related tests, brief setup updates and sanitized notes in each block. Estimates assume Codex assistance and ready tools. Reasoning effort is advice, never a usage record. Dependencies are IS numbers. Commit subjects are suggestions only for real changes after review and authorization. Keep private validation and release binaries outside Git.

| Task | Stage | Minutes | Objective | Requires | Files or components | Acceptance | Suggested commit | Effort and reason |
| --- | --- | ---: | --- | --- | --- | --- | --- | --- |
| IS-004 | Plan | 30 | Review initial Git snapshot and prepare GitHub settings | IS-003 approval | 12 planning files | Explicit authorization, inspect staged paths and author privacy, verify first commit and proposed remote visibility. No automatic push | docs: establish planning baseline | Medium, publication risk |
| IS-005 | Build | 30 | Create Python 3.13.3 virtual environment | 004 and Build authorization | requirements files | Separate runtime FastAPI, Pydantic and Uvicorn from pytest, HTTPX for request tests and PyInstaller. Record working pins and import smoke check | build: isolate Windows dependencies | Medium, compatibility |
| IS-006 | Build | 60 | Launch loopback FastAPI and basic dashboard | 005 | launcher, api, web | Browser opens after readiness, three modes show honest availability, no external assets, T12 request checks and shutdown | feat: launch local assessment shell | High, local boundary |
| IS-007 | Build | 45 | Freeze early one-folder shell | 006 | packaging | Launch from path with spaces offline, find local assets, exit cleanly. Resolve missing imports before expansion | build: verify portable shell | Medium, resource paths |
| IS-008 | Build | 60 | Model and persist JSON v1 | 007 | models, store | T04 round trip, reject incompatible versions, preserve scope and timestamps | feat: version evidence snapshots | High, provenance |
| IS-009 | Build | 45 | Load synthetic observations in dashboard | 008 | demo, adapters, web | Healthy, failing, partial and missing variants pass shared validator. Show coverage without scripted findings | feat: load synthetic scenarios | Medium, representative data |
| IS-010 | Build | 90 | Validate imports | 009 | adapters, fixtures | T03 English showrepl CSV and JSON, negative inputs, document fields | feat: validate local exports | High, ambiguous rows |
| IS-011 | Build | 45 | Evaluate replication | 010 | rules, tests | T06 attempt, 8524 and unknown cases retain direction and partition | feat: interpret replication evidence | High, failure semantics |
| IS-012 | Build | 60 | Evaluate forward, alias and PTR evidence | 010 | rules, tests | T06 and T07 distinguish negative, mismatched and unavailable answers | feat: distinguish DNS outcomes | High, false positives |
| IS-013 | Build | 30 | Evaluate imported DC readiness | 010 | rules, fixtures | T08 covers all three indicators independently | feat: assess DC readiness | Medium, missing checks |
| IS-014 | Build | 45 | Correlate evidence and recommendations | 011–013 | correlate, rules | T09 evidence links, severity, uncertainty and independent PTR | feat: explain related observations | High, causal limits |
| IS-015 | Build | 120 | Compare snapshot pairs | 014 | verify, tests | T10 six outcomes and zero false recoveries in negative cases | feat: verify recovery by relationship | High, flagship correctness |
| IS-016 | Build | 135 | Integrate reviewed PowerShell 5.1 collection | 015 | collector, live adapter, api | T05 synthetic cases, target confirmation, bounded errors. Request authorized validation separately | feat: collect selected read-only observations | High, privilege boundary |
| IS-017 | Build | 75 | Complete dashboard | 016 | web, api | T02 and T10 selection, severity, uncovered checks, evidence drilldown and comparison | feat: display scope and verification | Medium, clear presentation |
| IS-018 | Build | 60 | Export offline HTML | 017 | report, web | T11 escaped technical and management views match dashboard | feat: export assessment report | High, untrusted text |
| IS-019 | Test | 60 | Run regression and approved collector validation | 018 | tests, private DEV record | Repeat automated suite. Require independent T05 DEV evidence for live acceptance or record blocked status | test: cover integration boundaries | High, environment differences |
| IS-020 | Review | 45 | Review code and privacy | 019 | review notes, fixes | Inspect imports, loopback, collector allowlist, data paths and false recovery risks. Retest corrections | review: record safety checks | High, cross-component risk |
| IS-021 | Automate | 30 | Prepare Windows GitHub Actions check | 020 | workflow, tests | Synthetic pytest only, read-only permissions. Verify local equivalent and record actual hosted status if authorized | ci: automate synthetic checks | Medium, permissions |
| IS-022 | Document | 45 | Verify beginner setup and demo guide | 021 | README, docs | T01 Python fallback, CSV limits, privacy, troubleshooting and supported systems documented | docs: explain setup and limits | Medium, reproducibility |
| IS-023 | Ship | 75 | Build and verify final portable candidate | 022 | packaging, release notes | T01 clean Windows offline, T02 walkthrough, T13 measurements. Include script and data. Recheck changed builds | build: prepare Windows release | High, clean machine risk |
| IS-024 | Document | 45 | Finalize sanitized evidence | 023 | evidence register and separate archive | T14 eight stages, real references, privacy review and size limit | docs: reconcile competition evidence | Medium, disclosure |
| IS-025 | Ship | 30 | Publish and submit with authorization | 024 | release and submission record | Recheck downloadable bundle, public paths, evidence and required links. Record actual submission or blocker | docs: record release references | Medium, irreversible actions |

**IS-007B checkpoint.** The [one-folder build and verification instructions](../packaging/README.md) implement ADR-07 for the IS-006 shell. See [local observations and pending checks](../evidence/lifecycle-register.md#is-007b-portable-shell). The owner reported the merge before IS-008B. IS-023 still requires a fresh build with final resources and clean offline Windows evidence.

**IS-008B checkpoint.** [JSON v1](evidence-v1.md) implements the IS-008 model and local persistence scope under ADR-04. [T04 results](../evidence/lifecycle-register.md#is-008b-evidence-snapshots) await owner review. The byte validator is shared infrastructure for later adapters. Demo, Windows export parsing, evaluation and comparison remain separate tasks.

Use the [test plan](test-plan.md) throughout. For multi-session tasks checkpoint at one hour. Split IS-015 into matching and verdicts, IS-016 into script review, adapter and timeout handling, IS-017 into assessment and comparison views. Review failed gates before proceeding. A blocked DEV check allows independent offline work but leaves live acceptance pending. Revalidate the actual release if the collector changes. No optional module has budget.

## Review of IS-002 before corrections

Severity reflects potential impact. No critical finding identified. These are design risks, not observed software defects.

| Severity | Document and section | Problem | Impact | Correction |
| --- | --- | --- | --- | --- |
| High | architecture.md, Local security and storage | Recompute on read lacked original rule preservation | A changed rule could rewrite past evidence interpretation | Preserve source and rule version, refuse incompatible comparison, T04 and T10 |
| High | architecture.md, Recovery decision order | No explicit handling of sparse CSV success or replay | Reimport or absent error could count as recovery | Require newer positive attempt proof, T06 and T10 |
| High | architecture.md, Input boundaries | Live and imported DC coverage split implicit | A partial dashboard could imply all checks passed | Display expected, attempted and unavailable checks per system, T02 and T08 |
| High | roadmap.md, Capacity | No Git preparation budget and final submission shared contingency | Delay can consume submission window | Reserve IS-004 and IS-025 separately, test shell early and retain slack |
| Medium | decisions.md, ADR-02 and ADR-08 | Request test dependency unspecified | Clean environment tests may fail | Separate HTTPX and packaging tools from runtime, check compatible pins at IS-005 |
| Medium | architecture.md, Input boundaries | Windows encoding and language boundaries vague | Corrupted rows or incorrect time comparisons | Decode explicitly and reject ambiguous time or format, T03 |
| Medium | architecture.md, Local security | Operator session and local machine trust limits unclear | Other local users may read bootstrap material | Use private launch handoff, no shared host assumption, T12 |
| Medium | traceability.md, Planned checks | Group coverage lacked case identities | Negative cases easily missed | Add stable test cases linked by family and acceptance ID |
| Medium | evidence/README.md, Public release gate | File review alone misses Git author metadata | Private address in permanent history | Check intended public attribution before initial commit |
| Low | decisions.md, ADR-04 and ADR-07 | Storage and package choices still provisional | Unnecessary alternative work | Record approvals and defer database |
| Low | lifecycle-register.md, Plan | IS-002 still current | Misleading stage history | Close IS-002 and record active IS-003 |

Retain one long-running Python process plus the approved collector child. IS-006D.1 uses a [temporary browser helper](architecture.md#local-shell-lifecycle) during launch so shutdown can interrupt a stalled handoff. Keep direct calls between modules, one report and native browser UI. Avoid a job queue, database, frontend build system or second rules path. The earliest usable shell tests launch and packaging, not diagnostic readiness.
