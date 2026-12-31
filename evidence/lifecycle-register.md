# Lifecycle register

Source for Understand is the user's project discussion, IS-001A and explicit IS-001B approval. The [baseline](../docs/requirements.md) is the repository consolidation. Entries are summaries of visible interactions. Follow [capture rules](README.md).

| Stage | Task | Status | Prompt objective | Codex contribution and human outcome |
| --- | --- | --- | --- | --- |
| Understand | IS-001 | Completed | Discover the Windows troubleshooting problem and challenge scope | Analyzed manual workflows, consulted public Microsoft guidance and requested clarifications. User prioritized replication, DNS, PTR, selected DC checks and isolated DEV execution. |
| Understand | IS-001A | Completed | Incorporate all 13 answers and resolve conflicts | Consolidated requirements, risks and measurable criteria. Proposed limited collector, readiness coverage, packaging and PTR boundaries for review. |
| Understand | IS-001B | Closed 27 December 2026 | Confirm final scope and close stage | User approved A1, B1, C1 and D1 plus engineering requirements. Codex summarized closure and remaining assumptions. No software validation. |
| Plan | IS-002 | Completed | Evaluate stack and create ten planning files without implementation | Repository inspection, architecture comparison, time budgeting, baseline transcription and test mapping. User authorized PLAN only. Document checks reported separately. |
| Plan | IS-003 | Completed | Review architecture and plan delivery | User approved JSON snapshots, one-folder packaging and limited collector. Codex reviewed risks, clarified comparison and coverage, drafted tasks and pending test cases. |
| Plan | IS-004 | Completed, PLAN closed | Establish and publish the initial planning snapshot | Owner confirmed the initial commit and reported publication. PLAN approved. |
| Build | IS-005 | Completed, BUILD started | Isolate and verify Python dependencies | Codex installed and checked the packages and documented reproduction. PR #1 merged. |
| Build | IS-006 | Shell implemented | Launch a protected local dashboard | Owner authorized the shell only. Codex built and tested local startup, session controls, navigation and shutdown. Packaging pending. |
| Test | Pending | Pending | Pending | Pending |
| Review | Pending | Pending | Pending | Pending |
| Document | Pending | Pending | Pending | Pending |
| Ship | Pending | Pending | Pending | Pending |
| Automate | Pending | Pending | Pending | Pending |

## Evidence availability

- IS-001 through IS-001B created no files. Commit references are inapplicable. Model selection, effort, selection rationale, tokens and duration are unavailable for these entries.
- IS-002 planning scope includes AGENTS.md, README.md, .gitignore, docs/requirements.md, docs/architecture.md, docs/decisions.md, docs/roadmap.md, docs/traceability.md, evidence/README.md and this register. Model settings, effort, selection rationale, tokens and duration are unavailable. No commit authorized. Repository check details belong in the task closeout. Publication review pending.
- No application tests, performance measurements or DEV validation are claimed. Future results, file changes, usage records and Git references remain pending.

## IS-002 repository checks

Local planning checks found ten nonempty files, 27 resolving relative links, 157 unique approved definitions and 15 pending test families covering every ID. The roadmap sums to 24 future human hours. A local pattern scan flagged only the synthetic address and loopback address for review. No operational data was used.

The first Git ignore test passed carriage returns as part of filenames through Windows text input. Passing paths directly to Git corrected the test. All 25 exclusion and 19 visibility examples matched. Git status listed ten untracked files. These checks cover documentation and repository behavior only.

## IS-003 planning scope

New [implementation plan](../docs/implementation-plan.md) and [test plan](../docs/test-plan.md). Updated architecture, decisions, roadmap, traceability, evidence procedures and this register. The baseline remains unchanged. Model, effort, justification, token counts, duration and timestamps unavailable. No commit authorized. Repository checks reported in task closeout. Application validation pending.

## IS-004 planning snapshot

The owner-verified commit `eb05212c08766981891a7a324c39f0914e45578b` contains the 12 planning files. At IS-005 preflight both HEAD and the local remote-tracking reference `origin/main` matched it. Remote visibility was not independently checked. IS-004 interaction details beyond the owner account are unavailable.

## IS-005 development environment

**Interaction summary (paraphrased).** The owner opened BUILD and requested isolated Python setup with separate dependency lists. Codex inspected Git and the approved documents, ran local PowerShell and pip checks and edited the manifests and documentation. No commit or publication was authorized during that setup session. The owner later reported a Codex review of PR #1 with no major issues and a merge. Local history verifies foundation commit `689015b` and merge `313a719` with parents `eb05212` and `689015b`. Review comments were not independently inspected.

**Automated local checks.** Personal Windows 11 x64 host as reported by Python (build 26300), PowerShell 5.1, Python 3.13.3 and pip 25.0.1. Starting revision above on `build/IS-005-python-foundation`. No existing project environment found. The new `.venv` uses a separate Python prefix with system and user packages excluded. Git ignored it and tracked no files inside.

| Check | Observed result |
| --- | --- |
| Runtime imports from the environment | FastAPI 0.169.0, Uvicorn 0.58.0 and Pydantic 2.14.4 loaded |
| Development imports and tool availability | pytest 9.2.0, HTTPX 0.29.0 and PyInstaller 6.22.3 loaded. pytest and PyInstaller version commands agreed. |
| Reproduction and consistency | Installed prebuilt packages from PyPI and pip cache. All 14 runtime and 15 additional development pins matched pip freeze. Reapplying requirements-dev.txt with index access disabled succeeded in the populated environment. pip check returned “No broken requirements found.” |
| Synthetic in-memory request | Direct HTTPX ASGI transport and FastAPI TestClient each returned the expected 404 for an unregistered path on an empty app. No server started. Starlette warned that HTTPX support in TestClient is deprecated. Prefer the verified direct transport for future request tests. |

**Troubleshooting.** The sandbox blocked PyPI with Windows socket error 10013. Retrying with approved access succeeded without changing pins. Two sandboxed request checks stalled. A bounded Python-only probe timed out creating the internal asyncio socket pair. Both stalled processes were stopped and their exits confirmed. A bounded retry outside the sandbox succeeded.

**Scope and gaps.** See [setup](../README.md#windows-development-setup), [runtime](../requirements.txt), [development](../requirements-dev.txt) and [traceability](../docs/traceability.md). The roadmap and implementation plan point here for progress. NFR-002 and NFR-038 through NFR-040 have setup evidence only. Windows 10 Home (NFR-001), a second clean installation, packaging, offline application behavior and application tests remain unverified. FastAPI required opentelemetry-api. No telemetry SDK or exporter was installed or configured. No infrastructure data or DEV execution. Private paths and raw output omitted from this reviewed summary. Model selection, effort, rationale, usage, duration and timestamps unavailable for IS-004 and IS-005.

## IS-006 local dashboard

**Interaction summary (paraphrased).** The owner requested a runnable local console with protected browser initialization and honest assessment states. Codex inspected the repository, edited Python and browser assets, ran PowerShell checks and pytest, and inspected headless Chrome screenshots. The shell uses a single loopback server and an in-memory browser session. No diagnostic functionality was authorized. Work based on `313a719` on `build/IS-006-application-shell`, uncommitted at validation.

**Scope.** See [T01, T02 and T12](../docs/traceability.md), including FR-001, FR-002, NFR-007, NFR-014, NFR-028 and NFR-029. Changes include src/__main__.py, src/infrasentinel/ (package, launcher, API and web assets), pytest.ini, [API tests](../tests/test_api.py), [launcher tests](../tests/test_launcher.py), [README](../README.md#run-the-dashboard-on-windows), [test plan](../docs/test-plan.md), traceability and this register.

**Personal development evidence.** Windows 11 Home x64 build 26300 (edition supplied by owner), PowerShell 5.1 and existing Python 3.13.3 environment. Synthetic shell requests only. No operational inputs, infrastructure connections or DEV execution.

| Method | Expected and observed result |
| --- | --- |
| Imports and package check | Launcher import and server construction returned without starting a listener. pip check found no broken requirements. |
| Automated T12-1 shell and launcher checks | `.\.venv\Scripts\python.exe -m pytest -q` reported **20 passed in 3.50s** in the final run. HTTPX exercised valid and rejected requests, single-use exchange, isolated launches, protected reads and shutdown. The local listener served readiness and assets from a different working directory. Browser failure, missing assets and no-browser cleanup checks passed. |
| Visual inspection | Headless Chrome showed a connected shell at 1366 × 768 and 1920 × 1080 with all modes marked planned, ten unassessed indicators and no visible clipping. Both test servers exited. |
| Instrumented browser check | A temporary copy of the browser code added simulated clicks and confirmation at 1366 × 768. Chrome reported the fragment cleared, focus moved to all three linked sections, no horizontal overflow and the shutdown acknowledgement. The launcher returned. |

**Troubleshooting.** A bounded sandbox probe timed out after four seconds during asyncio socket-pair creation. Local validation used approved execution outside that sandbox. The first pytest run had 15 passes and two fixture errors (WinError 5 accessing pytest's temporary directory). The tests now use the existing tests directory and a missing asset path without changing permissions. The next run passed 18 tests, then two additional session and Host checks passed in the final suite.

**Outstanding.** Manual default-browser launch, keyboard and scaling review, Ctrl+C, disconnected standard-user operation, Windows 10, packaging and full T01/T02/T12-2 scenarios remain pending. No release criterion or diagnostic outcome inferred. Public summary omits local paths, raw output, session values and screenshots. Model selection, effort, rationale, usage, task duration and timestamps unavailable.
