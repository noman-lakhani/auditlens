# AuditLens · Financial Audit Intelligence

**READY WITH DOCUMENTED LIMITATIONS** · December 13, 2026

This decision covers the restricted fictional portfolio demo. No known critical or high defect remains in the tested scope. The owner still needs to approve publication and hosting. No assurance, security certification or production authorization is implied.

## 1. Confirmed defects and corrections

| Severity | Reproduction and root cause | Correction and verification |
|---|---|---|
| High | A debit in euros and credit in dollars could balance because the numeric parser stripped symbols. | imports.py, import_view.py, financials.py, statement_view.py and journals.py now check recognized currency columns and mapped symbols before combining amounts. Tests reject contradictory symbols, ledger codes and mismatched declared currencies. |
| Medium | An unknown trial balance format followed the reverse-net branch. A missing mapped journal column looked like empty data. | Explicit format and source column checks in imports.py and journals.py. Invalid format regression and normal mapping workflows passed. |
| Medium | A large scaled PDF amount could lose cents when converted to a floating point number. The approval key also serialized amounts at limited precision. | financials.py rejects amounts that fail decimal round-tripping. statement_view.py binds approval to the source digest and reviewed rows. The extreme-value rejection and PDF gate passed. |
| Medium | Statement source columns crowded out years, figures and selection controls. | statement_view.py puts Include, Year and Amount first. Source details preserve file, page, original text, period and status. Duplicate item-years prompt review. Browser inspection and comparative tests passed. |
| Medium | A missing value could visually join nonadjacent trend points. | statement_view.py splits the chart after removing missing points and retains the complete table. Fiscal years remain on the axis. Check the selected series individually for smaller values. |
| Medium | A generated explanation could imply testing was completed. | providers.py filters additional completion language. A mocked response with a completion claim was rejected. Human review remains necessary. |
| Low | Validate opened the trial balance instead of the validation report. Some descriptions implied all examples used Harborline. Journal cards wrapped unevenly. | overview.py, app.py, showcase.py and journal_view.py clarify navigation, independent sources, planted errors, priority, signed amounts and ID counts. Five workflow targets and both viewport sizes checked. |

With a simulated pre-existing local import, portfolio.py now discards that state on restricted startup through app.py. This is preventive hardening. No cross-user exposure was reproduced. Assistant views label drafts and workpapers distinguish export readiness from equity evidence.

## 2. Investigated outcomes

- Juniper Forge 2025 has 14 numeric rows. The two rows with ID 0110 both fail uniqueness. All 14 contribute to arithmetic totals. No amount is excluded. $1,065,500 debits less $1,065,000 credits equals $500. The two duplicate errors plus the imbalance block activation. The clean file balances. Rows with invalid amounts are excluded from both sides and reported separately.
- Alder Mill has 56 distinct PDF item-year pairs, 28 per year. The two cash proposals are 90 and 70 in USD thousands for 2025 and 2024. The repeated labels are intentional. A repeated item in the same year blocks confirmation until corrected or explicitly excluded. Review restatements against the original. No automatic selection of the latest revision.
- Five journal IDs and five distinct accounts happen to coincide. The 12 lines total $95,050 per side. J01 is a weekend posting. J03 and J04 each meet six default indicators, including matching posting patterns. Three entries are flagged and none are unbalanced. Counts overlap.
- The validation, trial balance, annual statements and journal examples are independent. A confirmed statement snapshot remains active until replaced or cleared. Editing a proposal alone does not activate it.

## 3. Remaining limitations

**Critical and high** · None confirmed unresolved in tested scope.

**Medium** · Hosted memory, multiuser load, access controls, parser behavior on arbitrary untrusted files and real provider responses remain unverified. Text PDFs require human review. Scans need an external text export. Currency evidence cannot identify ambiguous dollars or unlabeled currencies. Unique journal IDs are a source requirement. Reused IDs may group unrelated lines. Very large aggregate numbers can exceed spreadsheet precision. Use trusted fictional data only.

**Low** · Wide grids still scroll internally on phones. Chart colors may repeat for extensive selections. Some secondary headings skip a level. Mobile focus, date controls and text alternatives require further assistive technology checks. Session reset cannot remove files already downloaded.

## 4. Accounting verification

Harborline has 30 matching accounts. The equal totals per side are $1,625,000 and $1,896,000. The largest movement is $140,000. Receivables rose 14.40% and net sales rose 15.16%. No relative-growth trigger occurred. Four changes meet the $50,000 planning benchmark. Raising it to $200,000 leaves the nine flags unchanged.

High takes precedence for a sign reversal or faster gross receivables growth than net revenue. Medium covers remaining changes at or above the investigation amount. Routine covers other flags. A new nonzero balance or meeting both absolute dollar and percentage screens also flags a movement. The default split is zero High, seven Medium and two Routine. Planning materiality alone never flags an account.

Alder Mill pre-close 2025 assets of $800,000 equal liabilities of $460,000 plus equity of $340,000 including $100,000 earnings. Quick ratio is 1.25×. Two-year annualized revenue growth is 22.4745%. See [independent ratio examples](ACCOUNTING.md) and [test names](TESTS.md). No closing balance was invented for Harborline.

OpenPyXL checks covered workbook structure, signed values, formula references, human input cells and source text safety. A separate LibreOffice recalculation of the generated six-sheet Harborline workbook returned six correct reconciliation results including both zero differences and 30 OK cross-sheet checks. No spreadsheet error cells appeared. Native Excel, print layout and every possible edit were not tested.

## 5. Security

The restricted route uses fixed repository-relative files and offline rules. Tests checked all ten pages for uploader absence and checked provider options and mocked network calls. Full mode uses an explicit cloud approval step. No live provider was contacted. Downloadable drafts may include user-entered text. Never enter private data.

The release allowlist and signature scan cover packaged paths, text, common key formats and workbook cells. Six browser screenshots were visually reviewed. No Git repository was present to inspect for history. No exhaustive image OCR or forensic scan was performed. The clean environment passed pip check. PyPI version metadata for 44 installed distributions returned no active advisories at check time. This single-source snapshot is limited. See [security notes](SECURITY.md).

## 6. Browser and accessibility

In the local in-app browser, keyboard arrows reached all ten demo destinations at 1440 × 1020 and 390 × 844. Each had one main heading, no measured main-container horizontal overflow at the sampled states and a visible focus style. The browser registered an Excel download. Refresh returned to Overview. The statement grid, chart alternatives and selected labels were inspected. This was a simulated recruiter walkthrough, not user research. True 200% browser zoom, VoiceOver, physical phones and hosted concurrent sessions were not validated. See [accessibility notes](ACCESSIBILITY.md).

## 7. Regression and packaging

The baseline 80 cases ran before changes. The candidate adds 13 tests without altering the original 80. The working project passed 93, failed 0, skipped 0. Discovery also executes the standalone two-year assertions. See [test inventory](TESTS.md). Clean installation uses Python 3.15 and pinned direct dependencies. Separate session tests are distinct from simultaneous browser load tests.

## 8. Publication and hosting

The ZIP places portfolio.py, requirements.txt, README.md, .gitignore and .streamlit/config.toml at the repository root. Use **portfolio.py** as the only hosted entry point. Select Python 3.15 in Advanced settings if offered. Leave secrets blank. Test another version before using it. The demo exposes no upload widgets. Configuration caps individual uploads at 10 MB and messages at 32 MB. These settings do not cap server memory. The local launchers use loopback. Linux cloud startup, cold starts and hosting limits require an approved preview.

[Beginner publishing steps](PUBLISHING.md) · [Portfolio copy](PORTFOLIO.md) · [Screenshots](screenshots) · [README](../README.md)
