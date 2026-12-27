# Time-boxed roadmap - IS-003

Internal target **12 January 2027**, expected deadline 14 January. Original total approximately 30 human hours. At most 27 scheduled hours remained before elapsed work on 27 December. This PLAN task uses part of that day's possible 3 hours. Actual elapsed time is unavailable. Do not count any of today again. From 28 December through 12 January there are 12 weekdays at one hour and four weekend days at three hours. The following estimates total 24 human hours including 2 hours contingency. No deadline extension assumed.

See [task estimates](implementation-plan.md). Each task includes incremental checks, documentation and evidence notes. This schedule preserves the original planning estimates. See the [lifecycle register](../evidence/lifecycle-register.md) for actual progress and authorization.

| Dates | Minutes | Allocation and exit |
| --- | ---: | --- |
| 28 Dec-1 Jan | 300 | IS-004 through IS-009 plus first 30 minutes of IS-010. Prepare Git, run dashboard shell by 29 Dec and early frozen check by 30 Dec. Start imports. |
| 2-3 Jan | 360 | Finish IS-010 then IS-011 through IS-015. Demonstrate evidence through recovery with negative tests. |
| 4-8 Jan | 300 | IS-016 through IS-018 and first 30 minutes of IS-019. Exercise limited collector, complete UI and report, start regression. |
| 9-10 Jan | 360 | Finish IS-019 then IS-020 through IS-024. Review, automate, document, verify portable release and evidence. Includes 90 minutes contingency. |
| 11 Jan | 60 | Contingency for repairs and revalidation. |
| 12 Jan | 60 | IS-025 submission and 30 minutes contingency. |

Total 1,260 task minutes plus 180 reserve. Reserve can move earlier for blockers. Check access and machine availability before relying on this schedule. If approval slips, subtract missed hours and reassess. No optional functionality scheduled.

## Capacity and release gates

- The largest uncertainty is delivering a packaged UI, genuine Windows import and mandatory live collector in this budget. Confirm host access, supported language, tool availability, signing policy and clean test machine early. Administrative waiting is outside effort estimates but consumes calendar time.
- Protect comparison tests, limited collector, portable build, reporting and public evidence. Use one dashboard and one report. No optional module has allocated time. Defer stale DNS, expanded collection, NTLM, Kerberos, PDF, charts and history first.
- If the initial bundle fails, diagnose before adding UI polish. Python fallback alone does not meet standalone acceptance. If DEV validation is unavailable, retain the limited collector requirement and report the unverified criteria. Never substitute synthetic runs for live validation.
- Review remaining time on 3 and 9 January. If mandatory work is threatened after contingency, report the shortfall and seek an explicit scope or schedule decision. Do not silently lower acceptance standards.
- Require genuine milestone history, reviewed source and tests, AGENTS.md, runnable offline package, setup documentation and sanitized evidence within 10 MB. Publication, commits and submission require appropriate authorization. Expected 13–14 January buffer is outside this budget.
