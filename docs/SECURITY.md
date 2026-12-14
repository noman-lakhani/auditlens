# Security and privacy review

AuditLens · Financial Audit Intelligence · [Redesigned release checks](READINESS.md)

Review date • December 13, 2026. Scope • local code, fictional fixtures, dependency metadata, Streamlit session behavior and the proposed release package. This is a defensive engineering review, not a penetration test, regulatory assessment or certification.

## Boundaries

| Area | Control checked | Remaining limitation |
|---|---|---|
| Local processing | The full launcher uses loopback. Importers read bytes in memory. The application does not save source uploads to a permanent directory. | Browser downloads, OS swap, local caches and framework session lifetime are outside the reset function. Closing a page is not secure erasure. |
| Public demo | portfolio.py forces bundled fictional cases. All ten pages were checked for absence of upload widgets. Only offline drafting is offered. | A hosted app still sends interactions to its server. Never type client information or secrets there. Hosting and network controls must be reviewed separately. |
| Isolation | Activation and reset clear analysis snapshots and planning state. Changing companies resets imported thresholds. A second session retained its own company. | Session separation is not multi-tenant authentication. No access-control, audit-log or retention-management system is provided. |
| Source files | File types, dimensions, row counts, lengths, dates, identifiers and sign conventions are checked. Plain filenames are required. Archive path checks, entry counts, expanded-size limits and hardened XML parsing reduce risk. No archive extraction to disk. | Parsers still process untrusted input in the application process. Compressed PDFs, complex documents or concurrent requests may exhaust resources before later checks. Use only trusted, authorized files locally. |
| Spreadsheet output | User-controlled strings are written as text. Source formulas are rejected during import. Tests inspect cell types in company, validation, journal and extended workbooks. | Do not assume text pasted into another workbook retains its original cell type. Review files before distributing them. |
| Logs and keys | No embedded provider credentials are required. Streamlit secrets and OPENAI_API_KEY remain local configuration. UI errors avoid raw provider exceptions. Framework error detail is reduced. | Never put secrets in filenames, fields or prompts. Server administrators may see framework error metadata. No guarantee about third-party logs. |
| Network | No remote provider is selected by default. OpenAI requires preview, fictional data attestation and a generation action. Local Ollama uses loopback and rejects known remote models. HTTP calls use fixed destinations and timeouts. | Provider responses were simulated. An independently configured Ollama service cannot be audited by this app. Keep cloud features disabled. Numeric facts can be sensitive even after omitting names. |
| AI integrity | The model receives bounded facts and approved options. Raw descriptions and user edits are excluded from prompts. Validation rejects invalid choices, unsupported numeric output and selected accusatory language. | Rule and text filters cannot prove plausibility or prevent every misleading phrase. A human must check relevance and factual support. |
| Dependencies | pip check passed. All 44 installed distributions, including pip, were looked up by package and version against PyPI release vulnerability metadata. No active entries were returned in that snapshot. | One advisory source and one platform. No guarantee against undisclosed issues. Direct versions are pinned. Transitive dependencies can change. Recheck on each build. |

## Operational limits

- Per input up to 10 MB using the application byte limit, up to 5,000 sheet records, 100 columns, 20 worksheets, 600,000 declared workbook cells, 1,000 archive entries and 50 MB expanded workbook content. Input fields are capped at 2,048 characters. Annual comparisons allow up to ten files totaling 20 MB and 1,000 distinct accounts.
- The PDF reader accepts up to 60 pages, a page text budget and 1,500 candidate figures. Content is extracted as data. No OCR, document macros or embedded instructions run. PDF decompression is not isolated in a resource-limited container.
- A user must explicitly download exports. Use the package copy for publishing. The local working folder contains a virtual environment, logs and development artifacts which are excluded from the package.
- Recheck exact allowed file paths and contents before any publication. Ignore rules cannot protect a previously tracked file or a private document saved over an approved sample. Never use forced staging. If a credential may have been disclosed, revoke it and inspect repository history before continuing.

## Hosting decision

The restricted fictional entry point is a candidate for a private preview after approval. Never publish the full upload-enabled application as a client portal. Before a public launch, check framework and hosting versions, disable developer tools, test session isolation on the host, inspect request logs, review resource limits and verify accessibility with assistive technology. No live hosting or load testing was performed.

Reference: [PyPI release JSON and vulnerability data](https://docs.pypi.org/api/json/).
