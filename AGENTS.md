# Working on InfraSentinel AI

Help Windows administrators verify recovery from comparable evidence. Read [the approved baseline](docs/requirements.md) first. Preserve the final IDs, priorities and scope. Discuss changes before revising them. Follow the user's current lifecycle authorization.

- Inspect Git status and relevant files first. Preserve user edits. Never discard work or publish without authorization.
- Follow [the architecture](docs/architecture.md). Keep mode adapters separate from normalization, rules, correlation and comparison. Use one engine across modes. Keep UI and reports presentation-only.
- Prefer small typed Python functions, explicit errors, UTC-aware times, descriptive names and minimal dependencies. Use PowerShell 5.1-compatible collection and native browser APIs. Explain unfamiliar choices plainly.
- Use only synthetic examples in development, tests, documentation and public evidence. Keep real inputs, reports, transcripts and secrets outside the checkout. Never contact internal targets from development.
- Keep runtime offline and UI loopback-only. Treat imports as hostile data. Never execute them or use them to trigger collection. Live access requires explicit approved targets, existing Windows identity and read-only checks. No credential storage, telemetry, policy bypass or fixes.
- Cite observations and preserve uncertainty. A timeout cannot establish a missing PTR. An inaccessible target cannot establish poor health. Missing or partial proof cannot establish health or recovery.
- Map changes to [traceability](docs/traceability.md). Exercise positive, negative and incomplete cases, especially identity, chronology and coverage. Run relevant checks when authorized. Report exact outcomes and gaps. Separate automated, synthetic and authorized environment evidence.
- Update docs and [sanitized evidence](evidence/README.md) alongside changes. Never invent results, model settings, usage, timings, commits or validation. Mark unavailable data explicitly.

Done means the authorized scope is met, the diff is reviewed for safety and privacy, acceptance evidence or blockers are recorded, and affected documentation and traceability are current. Never mark an unverified criterion passed.
