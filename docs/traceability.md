# Traceability matrix

[IS-005 environment evidence](../evidence/lifecycle-register.md#is-005-development-environment) supports T01 (NFR-002) and T14 (NFR-038, NFR-039, NFR-040). NFR-001 still needs Windows 10 Home verification. Setup checks leave all application and release cases pending.

See [authoritative definitions](requirements.md) and [component boundaries](architecture.md). Each row links a group of related requirements to a component and its planned test family. ACs within a row are collective checks. Some constraints require the additional checks described below. T numbers identify test families only. See [identified cases](test-plan.md) by T prefix. When implementing, translate cases into named tests and append exact test paths or manual records, outcome, environment and revision. Split a row when status differs. Pending includes deferred scope. No planned case is evidence of execution.

| Test | Component | Functional and diagnostic IDs | Constraints | Acceptance | Implementation | Validation |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | Launcher and package | Cross-cutting | NFR-001, NFR-002, NFR-004, NFR-005, NFR-006, NFR-007, NFR-008, NFR-014, NFR-040 | AC-001, AC-003, AC-036, AC-042 | [Python launcher](../src/infrasentinel/launcher.py), [entry point](../src/__main__.py) and [one-folder shell](../packaging/InfraSentinel-AI.spec) | [T01-3 launcher](../tests/test_launcher.py), [T01-4 startup](../tests/test_entrypoint.py) and [packaged checks](../packaging/test_portable.py). [Local evidence](../evidence/lifecycle-register.md#is-007b-portable-shell). Manual cases and release resources pending |
| T02 | Dashboard and demo | FR-001, FR-002, FR-003, FR-052 | NFR-033, NFR-034, NFR-035 | AC-002, AC-004, AC-006, AC-025 | [Empty dashboard](../src/infrasentinel/web/index.html). Assessments pending | [IS-006 visual checks](../evidence/lifecycle-register.md#is-006-local-dashboard). Demo pending |
| T03 | Importer and normalizer | FR-004, FR-005, FR-006, DIAG-010 | NFR-012, NFR-017, NFR-027, NFR-032 | AC-016, AC-017, AC-018, AC-025 | [JSON byte validator](../src/infrasentinel/json_v1.py). Adapters pending | [T03-2 JSON subset](../tests/test_models.py). CSV and end-to-end import pending |
| T04 | Local assessment store | FR-007, FR-008, FR-009 | NFR-022, NFR-037 | AC-014, AC-016, AC-026, AC-041 | [V1 models](../src/infrasentinel/models.py) and [store](../src/infrasentinel/store.py) | [T04-1 and T04-2 synthetic results](../evidence/lifecycle-register.md#is-008b-evidence-snapshots) |
| T05 | Collector | FR-011, FR-012, FR-013, FR-014, FR-015, FR-016 | NFR-003, NFR-013, NFR-020, NFR-024, NFR-025, NFR-026 | AC-020, AC-021, AC-022, AC-023, AC-024, AC-025 | Pending | Pending |
| T06 | Rules for replication and DNS | FR-018, FR-019, FR-020, FR-021, FR-022, DIAG-001, DIAG-002, DIAG-003, DIAG-004 | NFR-015, NFR-021, NFR-036, NFR-039 | AC-010, AC-011, AC-016, AC-019 | Pending | Pending |
| T07 | PTR rule | FR-023, FR-024, DIAG-005 | NFR-017, NFR-020 | AC-010, AC-012, AC-013, AC-019 | Pending | Pending |
| T08 | DC readiness rules | FR-025, DIAG-007, DIAG-008, DIAG-009 | NFR-016, NFR-018, NFR-020 | AC-010, AC-015, AC-019, AC-023 | Pending | Pending |
| T09 | Correlation and guidance | FR-029, FR-030, FR-031, FR-032, FR-033, FR-034, FR-035, FR-036, FR-037, FR-038 | NFR-015, NFR-016, NFR-034, NFR-037 | AC-010, AC-011, AC-013, AC-014, AC-019, AC-034 | Pending | Pending |
| T10 | Verifier and comparison view | FR-040, FR-041, FR-042, FR-043, FR-044, FR-045, FR-046, FR-047, FR-048, FR-049, FR-050, FR-051, FR-054 | NFR-019, NFR-037 | AC-026, AC-027, AC-028, AC-029, AC-030, AC-031, AC-032 | Pending | Pending |
| T11 | Report and evidence view | FR-053, FR-055, FR-056, FR-057, FR-058, FR-059 | NFR-006, NFR-016, NFR-029, NFR-031, NFR-034, NFR-035 | AC-005, AC-014, AC-033, AC-034, AC-035 | Pending | Pending |
| T12 | Launcher and local API | Cross-cutting | NFR-022, NFR-023, NFR-027, NFR-028, NFR-029, NFR-031, NFR-032 | AC-002, AC-004, AC-005, AC-021, AC-024, AC-041 | [Shell boundary](../src/infrasentinel/api.py) and [dashboard session](../src/infrasentinel/web/dashboard.js) | [T12-1 API](../tests/test_api.py) and [T12-3 browser tests](../tests/test_dashboard.py). [Shell results](../evidence/lifecycle-register.md#is-006d1-pr-2-review). T12-2 pending |
| T13 | Performance | Cross-cutting | NFR-009, NFR-010, NFR-011 | AC-006, AC-007, AC-008, AC-009 | Pending | Pending |
| T14 | Repository and evidence | Cross-cutting | NFR-030, NFR-038, NFR-039, NFR-040 | AC-036, AC-037, AC-038, AC-039, AC-040, AC-041, AC-042 | Pending | Pending |
| T15 | Optional modules and UI | FR-010, FR-017, FR-026, FR-027, FR-028, FR-039, FR-060, FR-061, DIAG-006, DIAG-011, DIAG-012, DIAG-013, DIAG-014 | NFR-036 | AC-010, AC-019, AC-034 | Pending | Pending |

## IS-008B scope

[V1 reference](evidence-v1.md) and [execution record](../evidence/lifecycle-register.md#is-008b-evidence-snapshots) cover T04 on the development host. The [model cases](../tests/test_models.py) include `test_v1_round_trip`, `test_local_result_references`, `test_invalid_records`, `test_untrusted_fields_are_private` and `test_resource_limits`. The [storage cases](../tests/test_store.py) include `test_two_independent_snapshots`, `test_reimport_preserves_original_source_and_missing_data`, `test_interrupted_write`, `test_collision_never_replaces` and `test_revalidate_on_read`.

T03-2 contributes to FR-005, FR-006, DIAG-010 and AC-017. The data shapes support future T05–T10 work on FR-015, FR-016, FR-018 through FR-025, FR-033, FR-034, FR-041 through FR-043 and FR-051. DIAG-001 through DIAG-005 and DIAG-007 through DIAG-009 have representation only. NFR-012, NFR-017 through NFR-020, NFR-023 through NFR-027, NFR-030, NFR-032, NFR-036 and NFR-039 also guide this boundary. No rule, collection, verdict, display, complete import or public artifact acceptance is implied. AC-014, AC-016, AC-026 and AC-041 remain open beyond the storage checks.

## IS-007B scope

[Build and fallback instructions](../packaging/README.md) and [local results](../evidence/lifecycle-register.md#is-007b-portable-shell) support T01 (NFR-002, NFR-004 through NFR-008, NFR-014, NFR-040), T12 (NFR-022, NFR-023, NFR-028, NFR-029) and T14 (NFR-030, NFR-038, NFR-039). T01-4 covers only shell portions of AC-001, AC-003, AC-005 and AC-042. T12 session regression includes the frozen helper with a synthetic browser substitute. T13 AC-007 requires a usable browser screen. No inference from console timing. NFR-001, clean Windows acceptance, final demo and report resources, and release publication (AC-036) remain open.

## Planned checks

| Test | Expected coverage |
| --- | --- |
| T01 | Clean Windows launch without Python or developer tools, then fallback on reference laptop. Check resources, working directory, startup failure, shutdown and prerequisites. |
| T02 | Standard user without AD, internet or PowerShell collection. Time complete incident walkthrough. Inspect labels, severity text, coverage and clarity. |
| T03 | Import synthetic English showrepl CSV and bundle equivalent. Try unsupported headers, invalid types, size limits, duplicate IDs, absent fields and live-trigger text. Assert no collection. |
| T04 | Reopen two snapshots locally. Preserve evidence IDs, origin, scope, times and rule version. Reject mixed or invalid references and keep previous data on failure. |
| T05 | Simulate empty selection, malformed targets, unavailable tools, denied access and hung process. Inspect allowlist and identity, then separately validate scope, read-only behavior and timeout under approved Windows execution. |
| T06 | Parameterize success, 8524, other failures, alias versus host failure and missing fields. Repeat across adapters and check stable relation IDs and isolated rule registration. |
| T07 | Expected answer, confirmed absence, ambiguous reverse zone, timeout and mismatch. Ensure no automatic causal link. |
| T08 | Pass, explicit failure and inaccessible evidence separately for advertising, SYSVOL and NETLOGON. Preserve unrelated results. |
| T09 | Join supported alias and 8524 observations. Vary time, resolver, controller and partition. Inspect independent findings, evidence links, severity, uncertainty, next steps and verification proof. |
| T10 | Table-test all six outcomes, partial recovery, removed system, older or unknown times, mixed origins, changed partition, incompatible rules, new coverage and conflicting proof. Inspect displayed result and references. |
| T11 | Open exported HTML offline. Check both audiences, coverage, evidence, verification, demo label and hostile text in browser and report. |
| T12 | Inspect loopback binding and network behavior. Reject wrong host, origin, token and cross-site requests. Verify imports and demo cannot trigger collection. Check logs and no elevation for import. |
| T13 | Measure prepared startup, bundled analysis, peak process memory excluding browser and walkthrough on reference laptop. Record method and values. |
| T14 | Review clean release instructions, history, tests, automation, eight stages, usage gaps, archive byte count, synthetic-only contents and limitations before publication. |
| T15 | If adopted, add feature-specific checks for round-trip export, extra checks, stale versus static records, authentication evidence, filters, references and PDF. Existing ACs cover regression only. |

Use pytest with synthetic inputs for the core of T03–T11 and request-level checks in T12. Supplement with manual browser, portable and offline checks. T05 needs independent authorized validation for live claims. T13 needs real measurements. T14 is a release review. For each result record data origin, execution method and environment separately. No passing synthetic case establishes DEV compatibility.
