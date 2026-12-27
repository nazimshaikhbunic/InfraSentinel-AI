# InfraSentinel AI requirements baseline 1.0

Approved under IS-001B on 27 December 2026, incorporating IS-001A. This is the sole definition register. Earlier numbering is superseded. Preserve IDs, record approved changes here and update [traceability](traceability.md). Design choices and test group names do not change requirements.

Windows administrators need to consolidate fragmented evidence, explain related failures, recommend human-reviewed actions and verify recovery in restricted environments. The flagship is **Evidence-Based Recovery Verification**. Status applies only to assessed scope.

## Release boundaries

- A1 mandates a limited read-only PowerShell 5.1 collector alongside independent Demo and Offline Import. No mandatory elevation for demo or import.
- B1 covers AD replication, relevant DNS, DC advertising, SYSVOL and NETLOGON.
- C1 accepts a portable Windows executable with supporting resources or single executable. Include synthetic data and a documented Python fallback.
- D1 limits PTR assessment to selected infrastructure and explicitly supplied server addresses.
- Use one transparent rule engine. A timeout cannot establish absence. Inaccessibility, permission denial and collection failure cannot establish unhealthy infrastructure. Missing or incomplete proof never establishes health or recovery. Verify the same relationship using newer positive evidence. Independent issues stay open.
- Entirely separate personal development from approved internal DEV execution. Only synthetic infrastructure data in public artifacts. No runtime external internet services, telemetry, cloud APIs, paid dependencies, credential storage, permanent agents or automatic infrastructure changes.
- Track synthetic data, automated execution and actual authorized environment validation distinctly. Preserve links from requirements through acceptance criteria to future test cases. Performance figures are proposed targets until measured.
- Protect the original approximately 30-hour total capacity. Prioritize a working release. See [remaining budget](roadmap.md). Defer NTLM whenever mandatory work remains.

M means Must, S Should and C Could for functional and diagnostic entries. NFRs are baseline constraints and ACs are acceptance criteria. Neither had separately assigned MoSCoW priorities. No pass is implied.

## Functional requirements

| ID | Priority | Definition |
| --- | --- | --- |
| FR-001 | M | Show local graphical dashboard with assessment status and coverage. |
| FR-002 | M | Offer Demo, Offline Import and limited Live Assessment. |
| FR-003 | M | Load bundled synthetic evidence. |
| FR-004 | M | Import supported local diagnostic exports. |
| FR-005 | M | Validate structure and required fields before analysis. |
| FR-006 | M | Identify incomplete, malformed and unsupported inputs. |
| FR-007 | M | Record source, system, assessment time and coverage when available. |
| FR-008 | M | Distinguish synthetic, imported and live evidence. |
| FR-009 | M | Retain assessment information sufficient for subsequent comparison. |
| FR-010 | S | Export structured assessments for reuse. |
| FR-011 | M | Allow explicit selection of authorized targets. |
| FR-012 | M | Collect limited read-only diagnostics with PowerShell 5.1. |
| FR-013 | M | Use the existing authorized Windows identity. |
| FR-014 | M | Identify unavailable diagnostic prerequisites. |
| FR-015 | M | Distinguish collection and permission failures from infrastructure failures. |
| FR-016 | M | Present attempted collection outcomes and coverage. |
| FR-017 | S | Expand live diagnostic coverage as capacity permits. |
| FR-018 | M | Identify supported AD replication failures. |
| FR-019 | M | Recognize 8524 and explain its DNS lookup meaning. |
| FR-020 | M | Identify replication source, destination and partition when available. |
| FR-021 | M | Evaluate selected forward DNS resolution evidence. |
| FR-022 | M | Interpret relevant DC DNS registration observations. |
| FR-023 | M | Assess expected reverse mappings for supported addresses. |
| FR-024 | M | Distinguish missing PTR from unsuccessful queries. |
| FR-025 | M | Evaluate selected DC health indicators. |
| FR-026 | S | Flag potentially stale DNS records using context. |
| FR-027 | C | Interpret selected NTLM audit observations. |
| FR-028 | C | Interpret selected Kerberos diagnostic observations. |
| FR-029 | M | Apply transparent deterministic diagnostic rules. |
| FR-030 | M | Correlate observations through documented diagnostic relationships. |
| FR-031 | M | Preserve independent findings where causality lacks support. |
| FR-032 | M | Assign understandable severity. |
| FR-033 | M | Reference supporting evidence for every finding. |
| FR-034 | M | Distinguish observations, hypotheses, verified findings and insufficient evidence. |
| FR-035 | M | Explain why each supported conclusion was reached. |
| FR-036 | M | Identify missing evidence and further investigation needs. |
| FR-037 | M | Provide curated remediation guidance for administrator review. |
| FR-038 | M | Identify expected proof of successful remediation. |
| FR-039 | S | Supply additional authoritative troubleshooting references. |
| FR-040 | M | Select before and after assessments. |
| FR-041 | M | Establish compatibility of evidence for comparison. |
| FR-042 | M | Match findings by relevant system identity, diagnostic condition and scope. |
| FR-043 | M | Check chronology and available freshness information. |
| FR-044 | M | Identify verified recovery using positive subsequent evidence. |
| FR-045 | M | Identify persistent issues. |
| FR-046 | M | Identify new issues against comparable baseline coverage. |
| FR-047 | M | Identify recovery that remains unverified. |
| FR-048 | M | Identify insufficient diagnostic evidence. |
| FR-049 | M | Identify non-comparable assessments or portions. |
| FR-050 | M | Preserve outstanding issues during partial recovery. |
| FR-051 | M | Never classify missing evidence as remediation success. |
| FR-052 | M | Summarize assessment by severity and diagnostic status. |
| FR-053 | M | Allow detailed finding and evidence inspection. |
| FR-054 | M | Present before-and-after results. |
| FR-055 | M | Produce an offline management summary. |
| FR-056 | M | Produce a detailed technical assessment report. |
| FR-057 | M | Include coverage, limitations and outstanding issues in reports. |
| FR-058 | M | Clearly label synthetic reports. |
| FR-059 | M | Export and view reports locally offline. |
| FR-060 | S | Filter by severity, category or affected system. |
| FR-061 | C | Export PDF reports. |

## Non-functional requirements

| ID | Definition |
| --- | --- |
| NFR-001 | Support Windows 10 Home 64-bit development. |
| NFR-002 | Support Python 3.13.3 development. |
| NFR-003 | Keep collection compatible with PowerShell 5.1. |
| NFR-004 | Distribute standalone Windows application without requiring Python installation. |
| NFR-005 | Require no Git, VS Code, Docker or Codex at runtime. |
| NFR-006 | Bundle required offline demo and report resources. |
| NFR-007 | Document a Python launch fallback. |
| NFR-008 | Accurately document supported Windows versions and runtime prerequisites. |
| NFR-009 | Remain usable on Intel Core i3-8130U with 8 GB RAM. |
| NFR-010 | Avoid mandatory resource-intensive AI models. |
| NFR-011 | Keep bundled analysis responsive on reference hardware. |
| NFR-012 | Bound processing and clearly report oversized or unsupported inputs. |
| NFR-013 | Avoid indefinite waits for unavailable live targets. |
| NFR-014 | Avoid unnecessary persistent background processes. |
| NFR-015 | Produce reproducible conclusions for equivalent evidence and rule versions. |
| NFR-016 | Keep diagnostic limitations visible. |
| NFR-017 | Never fabricate findings from unsupported evidence. |
| NFR-018 | Unavailable checks must preserve unrelated successful observations. |
| NFR-019 | Require sufficient compatible evidence for recovery. |
| NFR-020 | Distinguish diagnostic failures from collection failures. |
| NFR-021 | Apply consistent diagnostics to equivalent synthetic and operational evidence. |
| NFR-022 | Process diagnostic information locally. |
| NFR-023 | Require no external APIs, cloud AI or mandatory telemetry. |
| NFR-024 | Never request, store or export domain passwords. |
| NFR-025 | Respect existing Windows permissions and application controls. |
| NFR-026 | Prevent automatic infrastructure changes. |
| NFR-027 | Treat imported evidence as untrusted data. |
| NFR-028 | Restrict browser interface to the local machine by default. |
| NFR-029 | Avoid external application resources, scripts and fonts. |
| NFR-030 | Keep confidential information out of public repository and competition artifacts. |
| NFR-031 | Render diagnostic content safely as data in UI and reports. |
| NFR-032 | Prevent imports from initiating live infrastructure activity. |
| NFR-033 | Enable judges to complete the demo without AD expertise. |
| NFR-034 | Use clear explanations and actionable descriptions. |
| NFR-035 | Use text alongside color for severity and status. |
| NFR-036 | Allow independent diagnostic capability expansion. |
| NFR-037 | Maintain identifiable rules and assessment provenance. |
| NFR-038 | Provide beginner-friendly development and setup documentation. |
| NFR-039 | Support repeatable automated verification of diagnostics. |
| NFR-040 | Avoid unnecessary application and deployment complexity. |

## Diagnostic coverage

| ID | Priority | Definition |
| --- | --- | --- |
| DIAG-001 | M | AD replication attempt failure |
| DIAG-002 | M | AD replication error 8524 |
| DIAG-003 | M | Relevant forward DNS resolution failure |
| DIAG-004 | M | Replication-related DNS alias resolution failure |
| DIAG-005 | M | Missing expected PTR record |
| DIAG-006 | S | Unexpected reverse DNS mapping |
| DIAG-007 | M | DC advertising evidence |
| DIAG-008 | M | SYSVOL availability evidence |
| DIAG-009 | M | NETLOGON availability evidence |
| DIAG-010 | M | Missing or incomplete evidence |
| DIAG-011 | S | Potentially stale DNS records |
| DIAG-012 | S | Additional essential service observations |
| DIAG-013 | C | Selected NTLM authentication observations |
| DIAG-014 | C | Selected Kerberos failure observations |

## Acceptance criteria

| ID | Definition |
| --- | --- |
| AC-001 | Launch standalone on supported Windows without separately installed Python. |
| AC-002 | Complete bundled demo without internet or domain connectivity. |
| AC-003 | Launch documented Python fallback in supported development environment. |
| AC-004 | Complete Demo without administrator privileges. |
| AC-005 | Load assets and reports without external services. |
| AC-006 | Complete principal judge demo within five minutes after launch. |
| AC-007 | Reach first usable portable screen within 30 seconds on reference laptop. |
| AC-008 | Analyze bundled assessment within 10 seconds on reference laptop. |
| AC-009 | Target below 1 GB process memory during demo excluding browser. |
| AC-010 | Correctly evaluate every approved mandatory synthetic scenario. |
| AC-011 | Recognize synthetic replication error 8524 and explain DNS meaning. |
| AC-012 | Distinguish missing PTR from DNS timeout in defined tests. |
| AC-013 | Avoid blaming PTR absence for replication failure without support. |
| AC-014 | Display supporting evidence for every finding. |
| AC-015 | Missing health evidence yields unavailable or unknown. |
| AC-016 | Equivalent synthetic and imported evidence yields consistent findings. |
| AC-017 | Malformed and unsupported test inputs produce no unhandled failure. |
| AC-018 | Import at least one documented Windows diagnostic export beyond bundled synthetic data. |
| AC-019 | Provide positive, negative and incomplete tests for critical rules. |
| AC-020 | Demonstrate limited PowerShell 5.1-compatible collection in an approved supported environment. |
| AC-021 | Restrict collection to explicitly selected targets. |
| AC-022 | Complete supported live collection without stored domain credentials. |
| AC-023 | Identify missing prerequisites, inaccessible targets and permission failures accurately. |
| AC-024 | Confirm approved collection makes no infrastructure modifications. |
| AC-025 | Preserve offline import and demo when live collection is unavailable. |
| AC-026 | Demonstrate all six verification outcomes in controlled scenarios. |
| AC-027 | Zero false verified recoveries across defined negative verification tests. |
| AC-028 | Reject older subsequent evidence as proof of new recovery. |
| AC-029 | Preserve persistent PTR finding when replication recovers. |
| AC-030 | Never declare recovery when the affected system disappears. |
| AC-031 | Avoid direct comparison of different environments. |
| AC-032 | Distinguish new findings from newly assessed systems lacking a baseline. |
| AC-033 | Generate offline-readable management and technical sections. |
| AC-034 | Include findings, evidence, recommendations, verification outcomes and limitations. |
| AC-035 | Identify synthetic data clearly in demo reports. |
| AC-036 | Publish runnable release with clear setup instructions. |
| AC-037 | Public repository includes source code, automated tests and AGENTS.md. |
| AC-038 | Maintain meaningful Git history of genuine development activities. |
| AC-039 | Supply authentic Codex evidence for all eight lifecycle stages. |
| AC-040 | Keep final Codex Evidence Pack within 10 MB. |
| AC-041 | Exclude confidential employer information, credentials and customer data from public artifacts. |
| AC-042 | Accurately document supported environments, limitations and validation gaps. |

## Scope beyond the minimum

Should also pursue additional Windows import formats, synthetic scenarios, graceful collection failure demonstrations and repository quality automation. Could add relationship visuals, history or educational text. The S and C entries above remain outside the release minimum.

Defer broad discovery, complete forest certification, universal event analysis, continuous monitoring, autonomous agents, multi-tenant services, application identity management, mandatory models and advanced retention. DNS cleanup and remediation execution remain prohibited. Never trade core verification, packaging, testing or release evidence for optional work.

## Submission

New independent project, public GitHub repository, meaningful history, source, tests, AGENTS.md, runnable release with instructions and a sanitized Codex Evidence Pack up to 10 MB. Cover Understand, Plan, Build, Test, Review, Document, Ship and Automate. Record capabilities, actual model and effort selection, justification and available usage honestly. See [evidence procedures](../evidence/README.md).
