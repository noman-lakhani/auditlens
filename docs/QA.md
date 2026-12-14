# Historical Phase 7 verification report

For the current release see [the readiness report](READINESS.md) and [93 test results](TESTS.md).

AuditLens · Financial Audit Intelligence · [Redesigned release checks](READINESS.md)

December 13, 2026 • Apple Silicon macOS 26.4.1 • Python 3.15.0 • Synthetic fixtures only

## Result

**76 unittest cases executed, 76 passed, 0 failed, 0 skipped** in the final local run. The same suite passed again in a clean virtual environment. Repeat executions are not added to the test count. Discovery also imports test_app.py and executes its original two-year dashboard assertions outside the unittest count. See [individual test results](TESTS.md).

The original 36 cases passed before remediation. The release suite adds 40 cases, including twelve individually named journal-rule tests. Earlier green results did not cover every edge case. The first independent group exposed two failures and one missing output field. Two later test-authoring errors were corrected separately. Neither was counted as an application defect.

## Workflow evidence

| Workflow | What was exercised | Result |
|---|---|---|
| A • Company trials | Uploaded the valid manufacturing, retail and services examples in sequence through Streamlit’s test interface. Reviewed recognition, confirmation, variance flags and exported workbook bytes. Also tested invalid variants, separate sessions and return to Harborline. | Passed |
| B • Statements | Uploaded a two-period PDF. Checked the confirmation gate, selected the reviewed snapshot, verified ratios, opened ratio observations and generated an offline note. Also tested a text-free PDF, repeated labels, omitted values and inconsistent scales or currencies. | Passed |
| C • Journal testing | Imported the invalid journal file, checked seven IDs and two imbalances, read the exported 15-line population and flagged rows, then exercised each rule independently with synthetic examples. | Passed |
| D • Demonstration | Visited the nine restricted sections, checked that no file uploader appeared, generated offline inquiries and a memo, and enabled the seven-sheet draft download. No provider call was made. | Passed |

The workflow suite uses Streamlit AppTest and workbook readback. Browser checks complemented it with viewport, keyboard, label and screenshot review. The browser tests were not unattended downloads in every browser.

## Defects and corrections

| Finding | Action and evidence |
|---|---|
| A loss divided by negative average equity displayed a positive return | Suppressed negative denominators and added an explanatory reason. Kept negative earnings with positive bases. Independent loss and missing-input tests passed. |
| Endpoint growth could imply uninterrupted data across missing periods | Added coverage text, gap warnings and segmented chart lines. A 2021–2024 example has a 10% CAGR and no adjacent-year result. |
| An incomplete pair could match a single account when the engine was called directly | Require two distinct IDs in the engine as well as the UI. A one-ID case now returns no pair flag. |
| Frequency testing could use incomplete preparer fields when called outside the UI | The engine now checks completeness as well as the interface confirmation. Missing baseline tests cover unavailable history. |
| Missing receivables or revenue components could imply a complete growth comparison | Require matched components for the growth comparison. Keep explicit zero-side disclosure for individual account comparisons. |
| Unassigned annual worksheets could be omitted silently | Require a year for each included worksheet and a nonempty selection. |
| A currency symbol could conflict with the PDF header | Exclude the inconsistent amount and mark a conflict. Require review before calculations. |
| Caption opacity reduced contrast. A long chart legend compressed trend lines. | Removed inherited opacity, increased chart height and verified the displayed chart. |
| Weak protection against accidental publication and untrusted spreadsheet input | Added a bundled-data-only entry point, file allowlist, archive and text limits, XML hardening and export checks. |
| Separate test harness mistakes | Added a missing test import. Corrected the expected journal set after verifying J02 exceeded the test's $10,000 threshold. No application logic was relaxed for either case. |

No known unresolved critical or high-severity defect was identified within the tested local demonstration scope. This is not an assurance that none exist.

## Workbook review

- Original six sheets. All 30 normal-side balances, debit and credit totals, variances, growth rates, default and changed flag populations, threshold boundaries, formula strings, source ties, freeze panes, filters, print settings, pending equity status and unfilled human evidence fields were checked.
- Imported company workpapers. Verified company and fiscal year-end labels, formula references, signed amounts, flag populations and blank review fields across companies. The validation report was read back with a literal formula-like test string.
- Optional draft. Compared cell values on the six original sheets before and after adding WP-07. Checked the label, inquiry text and literal treatment of an edited formula-like input.
- Statement and journal reports. Inspected source fields, row counts, numeric cells, filters, frozen panes, reviewer fields and per-ID flags. The full source population is retained independently of screen filters.
- Microsoft Excel is installed on the Mac, but no connected desktop automation session was available. OpenPyXL does not recalculate formulas. Excel desktop recalculation, accessibility and print rendering were **not** tested. Inspect these manually before relying on layout or formula results.

## AI and security

Offline questions were checked for corresponding signed movements, account-specific assertions and suggested evidence. Simulated provider cases covered missing keys, rejected credentials, timeouts, unexpected failures, malformed JSON, prohibited claims and unsupported quantities. Consent tests check that no network call occurs without authorization. An injected description was absent from the provider payload. Model validation is a safeguard, not a guarantee of truth. Neither OpenAI nor Ollama was called live.

[Independent accounting results](ACCOUNTING.md) · [Security and privacy](SECURITY.md) · [Accessibility review](ACCESSIBILITY.md) · [Hosting assessment](PUBLISHING.md)

## Reproduction and limits

From a local installation run the following commands, allowing loopback for the startup test.

```sh
.venv/bin/python -m pip check
.venv/bin/python -m unittest discover -v
```

The tests do not certify suitability for an engagement. Remaining manual work includes desktop Excel, VoiceOver, native 200% zoom, real device and hosted load tests, independent review of audit methodology and evaluation of representative real-world report layouts under appropriate controls. No deployment or public repository was created.
