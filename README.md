# <img src="auditlens.png" alt="" width="46"> AuditLens

**Financial Audit Intelligence**

**A financial statement and journal review tool for an accounting portfolio.** AuditLens helps a reviewer move from a trial balance to a documented follow-up question. I built it to connect accounting coursework and audit experience with Python, data validation and responsible AI-assisted development.

This is an educational portfolio project, not certified audit software. All bundled companies, ledger entries and reports are fictional. No public deployment is included.

![Overview showing 30 accounts, nine flags and four changes at planning level](docs/screenshots/overview.jpg)

## A two-minute demonstration

Start on **Overview**. Follow the sidebar or select the workflow buttons beneath the charts. The trial balances, annual ratios and practice ledger are separate exercises. For Streamlit Community Cloud select Python 3.15 if available, leave secrets blank and follow the [release guide](docs/PUBLISHING.md). Use the fictional-only entry point **portfolio.py**. There is no upload or model connection in this mode.

1. **Trial balance.** Choose 2024 and 2025. Harborline has 30 accounts and equal debits and credits of $1,625,000 and $1,896,000 respectively.
2. **Variance analysis.** Inspect the $25,000 decrease in long-term debt. It meets the investigation threshold exactly. Raise planning materiality and notice that the review flag remains.
3. **Financial Ratios & Trends.** Switch examples to Alder Mill. Compare three years of revenue with operating expenses. Revenue grew from $800,000 to $1.2 million over two years.
4. **Journal Entry Testing.** Find J03 and J04. Their matched line patterns call for checking source documents. The tool cannot determine whether one posting is an error.
5. **AI Audit Assistant.** Select Trial balance variances. Generate an offline inquiry and draft memo. The source label distinguishes rules from model-assisted content. Download the optional seven-sheet workbook or choose **Audit workpapers** for the original six sheets.

For a second demonstration, open **Data Import & Validation** and toggle the planted errors. For a PDF exercise, open **Financial Statements**, compare the source PDF with the extracted rows, and confirm the reviewed figures.

## Running locally

On the prepared Mac, double-click **Portfolio Demo.command** for the fictional demonstration or **Launch AuditLens.command** for the full private application. Keep Terminal open. Stop the server you started with Control+C.

On a fresh Mac, use Python 3.15 and Terminal in the extracted project folder. Run each line in order.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run portfolio.py --server.address=127.0.0.1 --server.port=8510
```

Visit [the local portfolio demo](http://127.0.0.1:8510). For private local use, stop it and run the following command.

```sh
.venv/bin/python -m streamlit run app.py --server.address=127.0.0.1 --server.port=8511
```

Use [the local full application](http://127.0.0.1:8511). Keep imported files out of the repository. Do not host the full entry point.

## What the application checks

| Workflow | Approach | Review output |
|---|---|---|
| Trial balances | Match IDs, confirm normal sides, check each annual total and identify missing accounts | Validation report and traceable workpapers |
| Variances | Compare changes against configurable dollar and percentage screens and a separate investigation threshold | Reasons, priorities and proposed questions |
| Statements | Extract annual PDF tables locally and require confirmation before use | Source pages, scale, currency and consistency checks |
| Financial ratios | Calculate 15 ratios and require adjacent opening data for averages | Trend tables, definitions and missing-input reasons |
| Journal entries | Group lines by ID and apply 12 configurable indicators | Complete population, flag reasons and documentation fields |
| Drafting | Prepare offline questions or explicitly request a single-account model suggestion in local mode | Editable drafts marked for auditor review |

### Accounting decisions

Normal balances display as positive. Debit-normal amounts use debit less credit. Credit-normal amounts use credit less debit, including contra-assets. Relative change divides the difference by the **absolute** prior amount. A move from zero has no defined percentage. New and discontinued accounts are identified before any comparison-only zero is used. Planning materiality provides context only. A balanced ledger, an unusual ratio or a flagged movement cannot establish an audit conclusion.

The [accounting report](docs/ACCOUNTING.md) documents the independent examples. The [user guide](docs/GUIDE.md) explains formulas, annual period selection, reporting units, thresholds, upload formats and optional provider configuration.

## Architecture and AI safeguards

Python and pandas perform the calculations. Streamlit manages the interface and session state. Altair provides the charts, OpenPyXL writes Excel files, pdfplumber reads PDF text, and ReportLab creates the fictional statements. See the [architecture and portfolio summary](docs/PORTFOLIO.md).

The project was developed with AI assistance for implementation, testing and documentation. Runtime model use is optional. Local mode supports offline rules, a separately installed local Ollama model or opt-in OpenAI requests. Model output cannot change source balances, ratios, thresholds or rule priorities. An offline draft uses no language model. Review the [security and privacy limitations](docs/SECURITY.md) before using the full application.

## Examples and screenshots

[Statement confirmation](docs/screenshots/statements.jpg) · [Journal screening](docs/screenshots/journal.jpg)

![Dollar changes and revenue growth comparison](docs/screenshots/variance.jpg)

[Trial balance screenshot](docs/screenshots/trial.jpg) · [Trend screenshot](docs/screenshots/trends.jpg) · [Six-sheet workpapers](AuditLens_Workpapers_2025.xlsx) · [Draft examples](Draft%20examples) · [Three industries](Practice%20datasets) · [Statements and journal samples](Phase%206%20examples)

## Verification

```sh
.venv/bin/python -m pip check
.venv/bin/python -m unittest discover -v
```

Run from the project root with local loopback available. All 93 tests passed, including the previous 80 and 13 release-candidate checks. The original trial balance assertions also passed. See [release checks](docs/READINESS.md). The [QA report](docs/QA.md) lists fixes, limitations and reproduction steps. No live provider test, desktop Excel recalculation, independent security certification or full accessibility certification is claimed.

[Accessibility review](docs/ACCESSIBILITY.md) · [GitHub and hosting instructions](docs/PUBLISHING.md) · [Project and résumé copy](docs/PORTFOLIO.md) · [License](LICENSE)

**Limitations.** Scans need a text export. Mixed reporting bases require human review. Desktop printing, assistive technology and hosting capacity require further testing. Do not use this project to provide assurance or to process confidential client records on a public service.
