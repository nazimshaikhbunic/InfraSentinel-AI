# Competition evidence procedures

Use [the lifecycle register](lifecycle-register.md) as the index. Keep only reviewed summaries and deliberately sanitized public excerpts here. The [baseline](../docs/requirements.md) is authoritative.

## Capture each meaningful interaction

1. Preserve the original prompt and visible response privately outside the public checkout when permitted. Keep internal evidence in its authorized environment. Never copy operational excerpts to personal storage. If capture is prohibited, record unavailable.
2. Produce a short public account of the problem, relevant prompt, visible response excerpt, human decision and its effect. Label paraphrases, redactions and omissions. Preserve corrections and rejected suggestions. Do not collect hidden reasoning.
3. Record actual model and selected reasoning effort only from visible controls or reliable records, plus the human reason for that choice. Never deduce them from output quality. Include token usage and duration only when displayed or measured with a documented basis. Use unavailable for absent data and pending for future work.
4. Record Codex capabilities actually used, changed paths, checks, scope, outcome and unresolved risks. Link a Git commit only after verifying the actual revision and matching changes.
5. Distinguish data (synthetic or authorized operational), execution (automated or manual) and environment (personal, hosted or authorized DEV). An automated synthetic run cannot demonstrate real environment behavior. Report failures and unmeasured targets explicitly.

## Per-task entry fields

| Group | Record |
| --- | --- |
| Context | Task, lifecycle stage, objective, approved requirement IDs, recorded date if available |
| Interaction | Sanitized prompt and visible response or reviewed references, Codex capabilities, human decision |
| Selection | Actual model, effort, selection rationale, available usage units, duration and source |
| Changes | Relative paths, verified Git reference, checks and results, data origin, method and environment |
| Review | Redactions, privacy review status, limitations and next decision |

## Public release gate

Before the first commit verify intended public Git author name and email, staged paths and repository visibility. Use fictional infrastructure throughout. Review every file and screenshot for private paths, hostnames, real identifiers, addresses, credentials, transcript content, metadata, browser tabs and employer references. Remove embedded data, inspect archive contents and staged changes, and exclude raw logs, operational files, secrets and unreviewed attachments. Git ignore rules are a convenience and cannot guarantee privacy. Keep raw private transcripts outside this repository.

Cover all eight stages. Prefer concise Markdown excerpts with verified references. Avoid duplicate screenshots and binaries. Build the evidence pack separately from the executable. Check the final archive size in bytes against a conservative 10,000,000-byte ceiling (10 MB), reopen it, validate references and repeat privacy review after changes. Record the measured size only when available.
