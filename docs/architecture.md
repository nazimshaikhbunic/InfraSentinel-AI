# Application architecture — proposed

A single local Python application owns the workflow. The browser renders views. Only the live adapter can start the separately reviewed PowerShell collector. The [baseline](requirements.md) governs scope. See [decision trade-offs](decisions.md) and [planned tests](traceability.md).

## Components and flow

```mermaid
flowchart TD
  L[Launcher] --> W[Loopback FastAPI and Uvicorn]
  W <--> UI[Local browser dashboard]
  W --> D[Bundled synthetic observations]
  W --> I[Local import]
  W --> A[Explicit live authorization]
  A --> P[PowerShell 5.1 collector]
  D --> V[Validate and normalize]
  I --> V
  P --> V
  V --> R[Rules and correlation]
  R --> S[Local assessment snapshots]
  S --> C[Recovery verifier]
  S --> O[Findings and offline report]
  C --> O
  O --> W
```

1. Launcher resolves bundled read-only assets independently of the working directory, starts one server on an available loopback port, opens the local URL after readiness and reports launch failures locally. Provide an explicit shutdown path and stop owned workers on exit.
2. Dashboard offers mode selection, scope confirmation for live, coverage counts including unknowns, textual severity, finding details, evidence, recommended checks and two assessment selectors. Never infer a health percentage from returned rows alone.
3. Proposed API under /api uses POST for demo selection, bounded raw import, confirmed live collection, comparison and report requests. GET reads local assets and session results by opaque ID. Return typed JSON or an HTML download. No arbitrary file paths, shell text or remote URLs. One collection at a time with bounded waits and a visible busy/error state.
4. Validate source format and provenance, normalize identities and timestamps, preserve missing values, evaluate rules per check, correlate supported relationships and retain a snapshot. Compare snapshots on request. Both views and reports use the same computed results.
5. Export one self-contained UTF-8 HTML report with scope, synthetic label when applicable, executive impact and remaining uncertainty followed by technical details, rule and evidence references, times, recommendations and comparison. No scripts, remote links loaded automatically or hidden raw data.

### Local shell lifecycle

The launcher owns one server. After readiness, a short-lived spawned process calls the default browser. The launch URL travels to the helper through the multiprocessing pipe. Uvicorn checks the helper's exit code and ten-second deadline alongside normal shutdown requests. The launcher releases the helper on success, failure, Ctrl+C or dashboard shutdown and forcibly stops only its own pending helper when necessary. The browser remains user-owned. Service-only mode skips the helper.

The dashboard checks the protected overview every 15 seconds after a successful read. A failed read retains the session in memory and retries after 1, 2 and 4 seconds with a five-second timeout per request. After exhaustion, a manual retry starts a fresh check. HTTP 401 or 403 ends the session. Confirmed Exit cancels polling and pending reads. A missing shutdown acknowledgement leaves the result uncertain and offers a manual read or Ctrl+C. Neither POST is automatically repeated.

## Application layout and planned components

```text
src/infrasentinel/
  launcher.py       process lifetime and browser
  api.py            local routes and session checks
  models.py         typed normalized contracts
  json_v1.py        bounded observation decoding and serialization
  adapters/         demo, import, live and shared normalization
  rules/            replication, DNS, PTR and DC readiness
  correlate.py      documented supporting relationships
  verify.py         comparison and outcome selection
  store.py          local immutable snapshots
  report.py         offline HTML
  web/              local HTML, CSS and JavaScript
  demo/             synthetic observations
collector/          fixed reviewed PowerShell 5.1 script
tests/              rule, API, comparison and integration cases
  fixtures/synthetic/
packaging/          Windows bundle configuration
docs/               project documents
evidence/           reviewed public competition records
```

Add rules through a small explicit registry. Each rule consumes normalized facts and returns check evaluations without performing I/O. Keep unrelated checks usable when an adapter lacks evidence. Avoid dynamic plugin loading.

## Input boundaries

- Demo loads a known bundled file by scenario ID. Use the same validator as import. Fixtures contain observations only. Test expectations live separately.
- Import supports a proposed versioned JSON observation bundle and an English Repadmin showrepl CSV profile. Validate headers, encoding, quoted partitions, status and timestamps against representative synthetic exports. Require explicit environment, collection scope and time zone if absent. Keep user-supplied context labeled. Never infer coverage from silence. Unsupported variants get a readable explanation. CSV alone cannot establish DNS or readiness.
- Live accepts only individually confirmed DC names and explicit server addresses within authorized scope. Review selected checks and configured internal resolver before execution. Use existing identity and a fixed bundled script with structured validated parameters, no shell interpolation, free-form switches, discovery, elevation or policy bypass. Reject ranges, wildcards, option-like strings and unapproved destinations. No targets derived automatically from imports or DNS answers.
- Approved initial live scope collects selected replication status through available read-only Repadmin reporting and targeted DNS A and PTR observations through approved internal DNS. Record resolver and observation vantage point. A management server lookup does not prove what the destination DC resolved. Alias and DC readiness evidence can enter via the documented bundle. Validate the exact collector allowlist and tool behavior before use. No dynamic update tests, forced replication, service changes or record creation.
- Capture bounded structured output, tool availability and per-target failures. Proposed starting limits are 5 MiB per input, 5,000 observations, bounded strings and nesting, 30 seconds per live operation and a bounded overall run. Tune after measurement. Stop on limits and flag lost coverage. Validate bytes before parsing, reject duplicate keys or IDs, unsupported versions, invalid enums, dangling references and incompatible value types. Preserve partial inputs as explicitly incomplete when still interpretable. Never load supplied rules, findings, instructions or executable content.

## IS-003 boundaries

Show expected, attempted, complete and unavailable checks with reasons per system and in both reports. Live starts with selected replication, forward DNS and PTR. Advertising, SYSVOL and NETLOGON remain mandatory through validated JSON import. Show these checks as unavailable without evidence. No global healthy state on partial coverage.

Define an English CSV profile with explicit headers and UTF-8 with optional BOM or BOM-marked UTF-16LE. Reject undecodable or unrecognized exports without guessing. Validate actual Windows output before claiming compatibility. Capture collector output using an agreed encoding. Ambiguous time zones or local times prevent chronology claims. A blank failure code or zero failures cannot prove a later successful replication attempt. Require explicit success with a later relevant source time. Preserve missing data even for newly imported files.

## Normalized contracts v1

See the [implemented JSON v1 reference](evidence-v1.md) for IS-008 field names, limits and examples. The table also describes later components. IDs are opaque strings scoped to a snapshot unless stated otherwise. Times are offset-aware ISO 8601 converted to UTC with original offset retained. Unknown values remain explicit with a reason. IDs and file timestamps alone never prove identity or freshness.

| Record | Proposed fields and invariants |
| --- | --- |
| Assessment | schemaVersion, assessmentId, environmentKey, environmentSource, origin (synthetic or operational), mode, optional sourceAssessmentId and sourceMode, collectedFrom/To, importedAt, ruleSetVersion, systems, expectedScope, statuses and evidence. Preserve synthetic origin through reimport. Only local Evaluation holds checks and findings. Unknown origin cannot establish comparability. |
| Affected system | systemKey, environmentKey, stableDirectoryId if known, canonical FQDN, role, selected addresses. Prefer verified stable IDs. Use unambiguous canonical names within one environment when no stronger ID exists. Conflicts block matching. |
| Expected scope | scopeKey, targetKey and checkId with replication relation or DNS context where applicable. Keep direction, partners, partition or query, resolver, vantage, zone and expectation even when observations are absent. |
| Collection status | statusId, scopeKey, targetKey, checkId, attemptedAt, tool, state (collected, partial, unavailable, denied, timeout, error, skipped), reason, completeness. Track requested checks even when absent. Collection success is independent of check health. |
| Evidence | evidenceId, systemKey, kind, observedAt, source and row locator, statusRef, typed value, quality and optional reason. Follow statusRef to the matching scope. Keep only necessary observations. |
| Diagnostic rule | ruleId, version, compatibleVersions, requiredKinds, scopeKey, freshness policy, evaluator, severity policy, explanation and recovery proof. Bundled trusted definitions only. |
| Check evaluation | ruleId and version, scopeKey, state (pass, fail, unknown, excluded), evidenceIds and reason. Keep successful checks to prove later changes. |
| Diagnostic finding | findingId, rule reference, affected keys, severity, classification, observed facts, evidenceIds, hypothesis and limitations, recommendation references. A hypothesis may be absent. |
| Recommendation | recommendationId, applicability, investigation steps, prerequisites, impact, administrator review, expected recovery proof, reference. Advisory text only. |
| Verification result | beforeId, afterId, matched scope, rule versions, prior/current evidenceIds, outcome, reason and missing proof. Results are derived locally. |

Use a stable forest or operator-confirmed environment identifier with provenance and a distinct synthetic namespace. Normalize DNS case and trailing dots, addresses and partition identifiers conservatively. Preserve direction, query type and lookup context. Reject ambiguous merges.

### Synthetic observation examples

Fictional Northstar snapshots share synthetic environment northstar.example, source HQ-DC01, destination BRANCH-DC01 and partition DC=northstar,DC=example. Times below are scenario data only.

| Evidence | UTC observation | Kind | Value |
| --- | --- | --- | --- |
| B1 | 2026-01-01T10:00Z | Inbound attempt | Failed, 8524 |
| B2 | 2026-01-01T10:01Z | Source alias from branch resolver context | Confirmed negative |
| B3 | 2026-01-01T10:02Z | Expected PTR for 192.0.2.20 in covered zone | Confirmed absent |
| A1 | 2026-01-01T11:00Z | Same inbound relationship | Successful attempt |
| A2 | 2026-01-01T11:01Z | Same alias and resolver context | Expected answer |
| A3 | 2026-01-01T11:02Z | Same expected PTR | Confirmed absent |

Use variants for healthy baseline, partial and complete recovery, removed controller, different environment, previously healthy PTR becoming absent and DNS timeout. Replace one observation at a time to test sensitivity. Never key the result to a scenario name.

## Rules and correlation

Evaluate each check first. Require positive, complete evidence for a pass. Record direct failed attempts even when the reason remains uncertain. Unknown and excluded checks are visible separately. A missing expected PTR requires a conclusive negative response with confirmed reverse coverage and expectation. Timeout, denied query, unknown zone and unexpected answer do not prove absence.

Group 8524 with compatible partner alias observations or relevant event 2087 only when the destination, partner, assessment window and DNS context support the link. Keep event scope distinct if partition is unknown. Explain DNS lookup as the observed failure category and alias problems as a supported hypothesis. Preserve alternatives such as resolver configuration. A separate PTR warning cannot establish replication causation. Never assign invented confidence percentages.

## Recovery decision order

Compare the union of prior and current check keys including passes, requested scope and collection status. Decide per relationship. Keep valid comparable portions when other portions fail.

1. **Non-comparable assessments** for confirmed environment or provenance conflicts, incompatible rule meanings or intentionally different scopes with no common identity. Do not pair synthetic with operational. A renamed or rebuilt DC requires reliable continuity.
2. Match rule and system. Replication keys include source, destination, partition and direction. DNS keys include queried name or address, type, resolver context and expectation. DC readiness includes DC and indicator. A missing previously assessed target is a coverage gap.
3. Require a strictly newer relevant observation or attempt within the rule's documented freshness limits and after any recorded remediation boundary. Check source times rather than import order. Missing zone information, stale results, conflicting evidence, incompatible coverage or truncated collection cannot prove recovery.
4. For a prior confirmed failure, absent or inadequate later proof yields **Recovery unverified**. A comparable newer failure yields **Persistent issue**. A comparable newer explicit pass satisfying the same rule's recovery proof yields **Verified recovery**. DNS success alone cannot clear replication.
5. A confirmed prior pass followed by a comparable later failure yields **New issue**. Without a comparable prior assessment, show the current finding separately. Use **Insufficient evidence** for undecidable conditions without a known prior failure, including newly covered systems. Two confirmed passes remain unchanged checks outside the six issue outcomes.
6. Aggregate counts without clearing persistent or unverified issues. Report recovery as observed for the specific assessment, without claiming causality or permanent stability.

## Snapshot compatibility

Store schemaVersion as integer 1. Reject missing or unsupported versions before evaluation. No implicit migration or SQLite. Generate a local UUID assessmentId per capture, preserve source identity separately and never overwrite by imported ID. Reimporting the same capture never advances observedAt. Record UTC capture interval, import time and per-fact source time with original offset. Keep unknown times explicitly unknown. Compare only relevant source times.

IS-008 implements the observation boundary and local storage only. The [store](../src/infrasentinel/store.py) flushes a temporary file beside the destination and uses a Windows rename that fails if the name exists. Reads check the namespace, local UUID and full v1 contract. The [decoder](../src/infrasentinel/json_v1.py) accepts bytes only. No API route, collection or rule execution is attached. Future code must validate local evaluation references against the reopened assessment.

Keep stored evidence and original rule version immutable by application convention. Revalidate inputs and recompute derived results separately with a recorded evaluator version. Never trust supplied results. For MVP require identical evaluation semantics and original rule versions across both sides and the running engine. If unavailable, retain the originals and mark comparison non-comparable. A missing identity or time cannot verify recovery. Reject replay as subsequent proof.

## Local security, storage and failure handling

- Bind only to 127.0.0.1. Validate exact Host and port, require same-origin requests, reject permissive CORS and require a random per-launch token in a custom header on API actions. Pass a one-time launch secret in the browser URL fragment, remove it from history immediately and exchange once for an in-memory session token. Require that token on all data reads and actions. No unauthenticated token endpoint, query strings or logs. Use a trusted single-user session. Loopback alone cannot protect against hostile local processes. No side effects via GET. Disable external API docs assets and debug output. Limit requests, reject framing and apply a restrictive self-only content policy.
- Render imported strings with textContent and escaped report text. No dynamic HTML from observations. Serve only fixed local assets. Exclude tracebacks, sensitive content and credentials from logs. Show a safe error with scope and corrective action. Distinguish parsing, unavailable tool, denied, timeout, skipped and explicit infrastructure failure.
- Store versioned JSON snapshots in a per-user approved local directory outside the repository and executable folder. Use a fresh ID, temporary write then atomic rename. Revalidate on read, recompute results and retain provenance. Keep previous assessment intact on disk failure. Separate demo and operational namespaces. No automatic sync or upload. Document retention and manual removal. Local files are sensitive and require organizational access controls. No tamper-proof claim.
- Development has synthetic data only. Transfer only approved builds into DEV. Keep operational evidence and reports there. Never capture credentials. Respect application controls. Offline paths must work if collection is blocked.
- Package on Windows using a PyInstaller one-folder bundle with interpreter, assets, demo observations, rule resources and reviewed script. Verify paths with spaces, offline startup and shutdown as a standard user without Python. Document Python fallback separately. No installer, agents, updates, telemetry or external runtime services.

Background reading for diagnostic interpretation: [Microsoft on 8524](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/replication-error-8524) and [reverse lookups](https://learn.microsoft.com/en-us/windows-server/networking/dns/reverse-lookup). These are documentation references only.
