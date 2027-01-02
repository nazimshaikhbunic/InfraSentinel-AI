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
| Test | IS-006D.1 | Shell regression | Exercise connection recovery and launcher lifecycle | [Local synthetic checks](#is-006d1-pr-2-review). Owner retest pending. |
| Review | IS-006D.1 | Corrections in working tree | Address two P2 comments on PR #2 | [Review and corrective work](#is-006d1-pr-2-review). GitHub re-review pending. |
| Build | IS-007B | Owner reported merge | Freeze and check the IS-006 shell | [One-folder bundle and local results](#is-007b-portable-shell). No release authorized. |
| Build | IS-008B | Implemented locally, owner review pending | Model and persist versioned observations | [JSON v1 and synthetic checks](#is-008b-evidence-snapshots). No dashboard integration. |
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

## IS-006D.1 PR 2 review

**1 January 2027 · Review / Build / Test.** The owner authorized local fixes and regression testing for two P2 findings in [PR #2](https://github.com/nazimshaikhbunic/InfraSentinel-AI/pull/2) on `build/IS-006-application-shell`. Verified the clean starting revision [84b30f8](https://github.com/nazimshaikhbunic/InfraSentinel-AI/commit/84b30f8ec033eebdaf39e656afe5439b21379cab) against the GitHub review. The owner reported 12 earlier manual checks passed. Those results predate these edits. No commit, publication or conversation resolution authorized.

**Interaction summary (paraphrased).** Codex read the review threads and local code, explained both causes and proposed corrections before editing, and used PowerShell, pytest and headless Chrome for local checks. The owner requested the existing visual design, one-time launch and offline boundary be preserved. Scope follows [T01-3 and T12-3](../docs/test-plan.md) and [T01, T02 and T12](../docs/traceability.md), including FR-001, NFR-007, NFR-014, NFR-028, NFR-029 and NFR-034.

| Finding | Cause | Correction |
| --- | --- | --- |
| [P2 session loss](https://github.com/nazimshaikhbunic/InfraSentinel-AI/pull/2#discussion_r5111899015) | A failed overview read erased the only session and disabled Exit after the launch secret had been consumed. | `src/infrasentinel/web/dashboard.js` retains the session, retries reads after 1, 2 and 4 seconds, then offers a manual check. One timer and one pending read at most. Exit interrupts polling. Ambiguous shutdown offers a read or Ctrl+C. Authorization rejection and acknowledged shutdown end the session. `dashboard.css` underlines only the new retry button. |
| [P2 stalled handoff](https://github.com/nazimshaikhbunic/InfraSentinel-AI/pull/2#discussion_r5111899023) | Awaiting browser launch prevented exit polling. Cancelling the await could leave a blocked thread running. | `src/infrasentinel/launcher.py` uses a spawned helper with a ten-second deadline. Uvicorn continues polling for shutdown. The launcher reaps the helper and stops only its own pending process. `src/__main__.py` calls freeze_support before starting the application. No packaging work performed. |

**Local automated evidence.** Windows build 26300, PowerShell 5.1, Python 3.13.3, synthetic data and temporary loopback listeners only. The initial sandbox run timed out after 30 seconds creating the asyncio socket pair. With approved local socket access, the unmodified suite passed 20 tests in 3.87s. The first instrumented Chrome check read the initial state too early. Waiting for the dashboard status change corrected the harness.

The full working-tree run of `.\.venv\Scripts\python.exe -m pytest -q` reported **30 passed in 32.80s**, with no skips or failures.

| Automated checks | Observations |
| --- | --- |
| [API](../tests/test_api.py) · 16 | Unchanged request boundary, one-time exchange, isolation and protected action cases passed. |
| [Launcher](../tests/test_launcher.py) · 9 | A real spawned helper used controlled openers. Successful handoff, false return, worker start failure, private exception handling, missing files and service-only mode passed. With a blocked opener, authenticated shutdown, an advanced deadline and a simulated SIGINT handler call each released the helper and listener. Signal replay was mocked. |
| [Browser](../tests/test_dashboard.py) with [scenarios](../tests/dashboard_scenarios.js) · 5 | Headless Chrome 159.0.8154.113 ran the shipped dashboard script with a test-only driver. Four cases controlled fetch, timers and confirmations. Observed session reuse, backoff, recovery, exhaustion, manual retry, single polling, 401/403 rejection, failed exchange, cancelled Exit, late reads and unconfirmed shutdown without POST replay. The fifth used real loopback requests for exchange, overview and confirmed shutdown. The listener closed. |

**Documentation and review.** Updated [README](../README.md), [architecture](../docs/architecture.md#local-shell-lifecycle), [implementation plan](../docs/implementation-plan.md), test plan, traceability and this register. Reviewed the local diff and new tests for scope and sensitive content. `git diff --check` reported no whitespace errors. Git issued working-tree line-ending warnings. No operational inputs, raw logs, private paths or session values included in this record. Model selection, reasoning effort, selection rationale, usage and task duration unavailable.

**Remaining owner checks.** Launch normally in the default Windows browser as a standard user. Verify the approved layout, interrupt only the tab's requests temporarily and restore them during retries. Repeat through exhaustion and use **Retry connection**. Confirm Exit during reconnection and check the launch window if shutdown is uncertain. Separately press Ctrl+C as the browser opens and in service-only mode. Verify return to the prompt and no leftover application helper. Physical keyboard, real default-browser delays, Windows 10, packaged execution and authorized DEV remain unverified. No acceptance criterion closed. Corrections are local and await owner review and GitHub re-review.

## IS-007B portable shell

**2 January 2027 · Build.** The owner reported the IS-006 corrections merged and authorized IS-007 packaging, local validation and documentation only. Codex verified a clean `build/IS-007-portable-packaging` at `dbb64b0854edd42ca231cfdfc8a910240ca331f6` (PR #2 merge), inspected the baseline and shell, edited the working tree, built twice and ran local checks. No commit or release. Owner review pending.

**Scope and method.** See [implementation plan](../docs/implementation-plan.md), [test plan](../docs/test-plan.md) and [requirement links](../docs/traceability.md#is-007b-scope). The [spec](../packaging/InfraSentinel-AI.spec) follows ADR-07. The [entry point](../src/__main__.py) handles KeyboardInterrupt during startup imports and keeps freeze dispatch first. [README](../README.md) and [packaging guide](../packaging/README.md) document the commands and limits. No launcher, session, dashboard or dependency changes.

**Personal development environment.** Windows 11 x64 build 26300 (Home per owner), Windows PowerShell 5.1, project-local Python 3.13.3 and PyInstaller 6.22.3. All 29 manifest pins matched. pip check found no broken requirements. PowerShell reported Restricted. The direct Python command needed no policy changes. The sandbox denied loopback with WinError 10013 and a focused test reported a pytest cache permission warning. Socket-dependent checks ran outside the sandbox. Synthetic requests only.

| Check | Expected and observed |
| --- | --- |
| Automated source regression | Before edits, 30 passed in 35.44 s. Final `python -m pytest -q` in the project environment reported 32 passed in 31.13 s, no skips. Includes T01-3, T12-1 and T12-3 plus two [T01-4 entry cases](../tests/test_entrypoint.py). Simulated interruption during launcher import exited zero after freeze dispatch. An unrelated ImportError propagated. |
| Local build | PowerShell Stopwatch around the documented PyInstaller command measured 58.488 s initially and 31.165 s for the revised spec. The first analysis pulled in setuptools and sample data. Excluding development tooling and Pydantic development plugins removed these. The final x64 console manifest requests asInvoker. Archive inspection found the application, server backends, multiprocessing hook and Python runtime support. No project tests, pytest, HTTPX, setuptools or PyInstaller build tools found in the final bundle. |
| T01-4 [post-build tests](../packaging/test_portable.py) | 2 passed in 11.51 s, repeated with 2 passed in 10.27 s. Copies under temporary paths containing spaces ran from another directory. Missing JavaScript caused exit 1 with a safe message before readiness. Service-only mode showed one dynamic IPv4 listener on 127.0.0.1, readiness 204, three HTTP 200 assets matching source bytes and unauthenticated overview 403. Isolated console Ctrl+C yielded exit 0 and a refused reconnect. Zero matching app processes after the runs. |
| Startup observation | Python performance counter from before process creation to observing console readiness in the two successful service tests measured 4.575 s and 3.494 s, polling at 20 ms. Browser readiness and AC-007 unmeasured. |
| Additional local checks | Packaged help listed the service-only option. Separate temporary scripts used a synthetic browser substitute for the copied executable and Python fallback. Each reported one ready message, one handoff, successful exchange, rejected replay, protected empty overview, denied unauthenticated shutdown, authenticated shutdown 204 and a closed listener. Exit 0, empty stderr. These checks exercised the worker without the default browser. |
| Early interruption | The first timed check reached readiness before interruption. With the signal sender prepared first, a console Ctrl+C requested 0.459 s after starting the packaged process returned exit 0 with no console output or leftover application process. Exact instruction at interruption unknown. |

**Local identity.** `dist/InfraSentinel-AI/InfraSentinel-AI.exe` was 4,997,428 bytes. The folder totaled 26,982,719 logical bytes across 46 files, including the executable. Executable SHA-256 was `D9B70E9BB669AD48BAC02190B67385A9D85D331E262886909B6E24060A480987`. The checksum does not cover supporting files.

**Warning assessment.** The Windows zoneinfo hook requested unavailable tzdata. This shell does no named zone lookup. Recheck if that changes. The warning file listed 86 missing or excluded entries including non-Windows modules, version guards, optional server protocols, test integrations and symbols resolved at runtime such as multiprocessing.freeze_support. The configured asyncio and h11 path, FastAPI, Pydantic and spawned helper worked locally. The pinned OpenTelemetry API dependency remains without an SDK or exporter. No new package needed for the exercised paths.

**Test corrections.** Initial console checks encountered an unexpected participant count, a sender failure, a missed interruption and the sender receiving its own event. The final test isolates the app, verifies both participants, enables Ctrl+C inheritance in the test runner and protects the sender. A one-second reconnect probe did not establish refusal. A five-second bound allowed explicit connection refusal. No Windows policy or firewall change.

**Review and limits.** Reviewed source, documentation, ignored outputs and synthetic checks for scope and privacy. No infrastructure inputs, queries, real browser session values, local user paths or raw logs in this record. No DEV validation. Manual browser launch, keyboard Ctrl+C, disconnected standard-user operation, clean Windows without developer tools, Windows 10 Home, Windows Server and final release resources remain pending. No acceptance criterion closed. Model selection, effort, rationale, usage and overall task duration unavailable.

## IS-008B evidence snapshots

**2 January 2027 · Build.** The owner reported IS-007 merged and authorized only IS-008 implementation, validation and documentation. Codex verified clean branch `build/IS-008-evidence-models` at `a02c8e3e0114cd8b8fb15535dfdaf993a0c7cffd` (PR #3 merge), read the baseline, inspected the shell and tests, edited the working tree and ran local PowerShell and pytest checks. Results below cover uncommitted work. Owner review pending.

**Interaction summary (paraphrased).** Preserve provenance and uncertainty across saves without trusting imported verdicts. The [models](../src/infrasentinel/models.py) separate observations from local evaluations. [Bounded JSON](../src/infrasentinel/json_v1.py) and the [store](../src/infrasentinel/store.py) retain source times, original rules, coverage and references under fresh local IDs. Review identified an overly restrictive hostname check for replication aliases. CNAME queries now allow the `_msdcs` label. Additional cases address unrelated zone coverage and incomplete proof. See [README](../README.md), [reference](../docs/evidence-v1.md), [architecture](../docs/architecture.md), [plan](../docs/implementation-plan.md), [cases](../docs/test-plan.md) and [requirement links](../docs/traceability.md#is-008b-scope).

**Local automated evidence.** Windows 11 x64 build 26300 (Home per owner), Windows PowerShell 5.1, project Python 3.13.3, Pydantic 2.14.4 and pytest 9.2.0. Only [synthetic Northstar data](../tests/fixtures/synthetic/replication-v1.json), temporary storage and local shell requests. Socket-dependent runs used local access outside the sandbox.

| Check | Expected and observed |
| --- | --- |
| T04-1 and T04-2 plus JSON portion of T03-2 | Final focused `python -m pytest -q -p no:cacheprovider tests/test_models.py tests/test_store.py --tb=short` reported **121 passed in 6.13 s**. [Model tests](../tests/test_models.py) exercised typed values, missing proof, invalid references, unsupported versions, hostile fields and limits. [Storage tests](../tests/test_store.py) reopened two snapshots, preserved partial and denied coverage and kept original times through two imports. Forced synchronization and publication failures and a UUID collision preserved the previous file. Both namespace labels used fictional data. |
| Supplemental synthetic probe | An in-memory Python check varied each of 57 field or list positions in the fixture with 13 substitutions including nulls, wrong types and malformed strings. Of 741 variants, 736 raised a controlled evidence error. All five accepted variants round-tripped. This probe checked error handling and round trips only. |
| Existing source regression | The four unchanged API, dashboard, entry point and launcher modules under tests reported **32 passed in 69.95 s**. |
| Combined source run | Project Python with `-m pytest -q` reported **153 passed in 71.56 s**, no skips or failures. |
| Existing IS-007 shell only | The executable SHA-256 matched the [IS-007B record](#is-007b-portable-shell). `python -m pytest -q -s .\packaging\test_portable.py` reported **2 passed in 23.81 s** on temporary copies. Missing assets, loopback readiness, protected overview, matching dashboard assets, console interruption and shutdown were exercised. No rebuild or frozen IS-008 validation. |

**Review.** Inspected the diff and new files for scope and privacy. A local scan of additions found only documentation-range IPv4 examples and no matches for the checked user-directory, email, private-key, credential assignment or HTTP URL patterns. The reference JSON matched the fixture observation. Whitespace checks covered 13 files and 129 relative documentation links resolved. These checks do not replace release review.

**Limits.** No dashboard, launcher, API, dependency or packaging changes. No diagnostic rules, live activity, import UI, CSV, comparison or authorized DEV validation. Local files remain editable plaintext. The source time, identity and origin claims in a well-formed input are unauthenticated. T04 provides storage evidence only. No full acceptance criterion closed. Raw outputs, private paths and session values omitted. Model selection, effort, rationale, usage and overall duration unavailable. No commit or publication.
