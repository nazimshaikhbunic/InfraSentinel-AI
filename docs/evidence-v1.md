# JSON v1 evidence snapshots

IS-008 supplies [typed records](../src/infrasentinel/models.py), [JSON validation](../src/infrasentinel/json_v1.py) and [local persistence](../src/infrasentinel/store.py). There is no import button or analysis in the shell yet.

## Read an observation

The [complete synthetic example](../tests/fixtures/synthetic/replication-v1.json) is the input to the round-trip tests. This entry from its `evidence` array records a failed replication attempt.

```json
{
  "evidenceId": "B1", "systemKey": "branch", "statusRef": "s1",
  "kind": "replication", "observedAt": "2026-01-01T15:30:00+05:30",
  "source": "synthetic", "locator": "row-1", "quality": "complete",
  "value": {"outcome": "failure", "errorCode": 8524}
}
```

`s1` says the collector obtained the observation. Its `scopeKey` leads to the requested inbound relationship from `hq` to `branch` for `DC=northstar,DC=example`. Collection succeeded even though the recorded attempt failed. No finding is supplied.

## Contract

| Section | Required meaning |
| --- | --- |
| Identity | Integer `schemaVersion` 1, nonzero dashed UUID `assessmentId`, opaque `environmentKey`, `environmentSource` (synthetic, forest or operator), `origin` (synthetic or operational), `mode` (demo, import or live) and original `ruleSetVersion`. Demo requires synthetic provenance. Live requires operational provenance. |
| Time | `collectedFrom` through `collectedTo` bound collection attempts. `importedAt` is null except for imports and cannot predate the end. A historical source observation can predate collection. It cannot postdate the end. |
| `systems` | Unique `systemKey`, matching environment, canonical `fqdn`, `role` (dc or server), optional `stableDirectoryId` UUID and selected IP `addresses`. Duplicate canonical names or stable IDs are ambiguous. Names are lowercase without a final dot. Addresses use canonical IP text. |
| `expectedScope` | Each `scopeKey` identifies a target and check. Replication requires `relation` with source and destination keys, inbound or outbound direction and partition (null if unknown). Simple CN/DC partitions normalize to lowercase without separator spaces. Other partition text is preserved. DNS requires `context` with query, query type, resolver and vantage (explicit null if unknown), optionally expectedName, zone and zoneCovered. PTR queries must use a selected address. |
| `statuses` | Exactly one per requested scope. Unique `statusId`, matching `scopeKey`, `targetKey` and `checkId`, plus tool, attemptedAt, state and completeness. Collected requires complete coverage, a time and observations. Partial allows partial coverage. Unavailable, denied, timeout, error and skipped require completeness `none` and no observations. All incomplete states require a reason and allow null attempt time. Skipped requires null. |
| `evidence` | Each unique `evidenceId` cites a matching status via `statusRef`. The system and kind must match that status. Source and locator are bounded identifiers, never paths. Complete facts need a source time and typed value. Partial and unknown facts need a reason and partial collection. Unknown uses a null value. Unknown time is null on incomplete facts. |

Replication stores explicit success or failure with an optional consistent numeric code. Forward (A or AAAA), alias (CNAME) and PTR store a response and typed answers. Only `answer` has a nonempty answer list. Other responses are `nxdomain`, `nodata`, `servfail` or `refused`. A timeout belongs in collection status. Advertising, SYSVOL and NETLOGON store independent boolean observations. No missing record or health verdict follows from a collection failure.

Supply offset-aware ISO text with `T` and `Z` or a known numeric offset, optionally seconds and up to six fractional digits. The normalized example time is `{"utc":"2026-01-01T10:00:00Z","originalOffset":"+05:30"}`. V1 retains offsets, without guessing a regional time zone. Reimport preserves source times and rule version. Later verification will need compatible identity, scope, rules, coverage and newer positive proof. Import order and file dates cannot establish recovery.

## Python boundary

Use `load_assessment(data)` from `infrasentinel.json_v1` for UTF-8 bytes and `dump_assessment(snapshot)` for normalized bytes. Use the byte boundary for untrusted data so duplicate keys and resource limits are checked before model validation. Do not display raw decoder or model exceptions.

- Maximum 5 MiB per input or stored file, 5,000 items per list, 12 nesting levels, 32 fields per object and 500,000 JSON separators outside strings. Text is limited to 512 characters. Opaque keys use 1–128 ASCII letters, digits, dots, hyphens or underscores starting with a letter or digit.
- Unknown fields, duplicate keys, unsupported versions, incompatible types, inconsistent references and imported results are rejected. Local `Evaluation` records carry an evaluator version, checks and findings. Call `validate_references(assessment)` before use. These records are outside snapshot JSON.
- `store.save_assessment(capture)` assigns a fresh local UUID to an application capture. `store.import_assessment(data)` validates bytes, assigns a fresh UUID, records local import time and preserves original `sourceAssessmentId`, `sourceMode` and origin across repeated imports. Both return the saved assessment. `store.reopen_assessment(origin, assessment_id)` revalidates bytes and checks the stored identity. Handle `EvidenceError` for invalid data and `StorageError` for local storage problems.

## Storage and removal

Windows uses `%LOCALAPPDATA%\InfraSentinel-AI\snapshots\v1\synthetic\` or `%LOCALAPPDATA%\InfraSentinel-AI\snapshots\v1\operational\`. Only canonical lowercase local UUIDv4 names with a `.json` extension are used. A same-directory temporary write is flushed and synchronized before publication. Windows rename refuses an existing destination. On collision, retry the save to generate another ID. Previous files remain intact.

Files persist until manually removed. With the application closed, use File Explorer to open the appropriate folder and remove only approved snapshot files and any abandoned `.tmp` files according to local retention policy. Respect organizational controls, including Recycle Bin handling. There is no automatic cleanup, upload or sync.

Use a private, local, access-controlled Windows profile. Files are plaintext. Validation cannot authenticate provenance, detect all edits or remove secrets embedded in text. Exclude credentials, personal details, raw transcripts and paths at the source. Keep operational data in its approved environment. Tests use only fictional data in temporary directories, including when exercising the operational namespace.
