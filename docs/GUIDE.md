# AuditLens · Financial Audit Intelligence

Start on Overview. Expand the navy sidebar using the top left arrow on small screens. Select Trial Balance for the year picker. Open Thresholds & planning materiality in Variance Analysis to change the screens. In Journal Entry Testing expand Configure indicators & thresholds. Use Audit Workpapers for the six-sheet download and links to specialized reports.

# AuditLens user guide

## Phase 6 — Three guided exercises

All files below are in **Phase 6 examples**. Alder Mill is fictional. The new analyses are independent snapshots. They do not replace the Harborline demonstration or an activated Phase 4 company. Confirm that the displayed filename, scope and currency are correct before relying on a result. Use **Clear statement and journal snapshots** to remove these snapshots from the session. Download wanted results first.

### 1. Review an annual report

1. Select **Financial Statements**, then **Upload** and choose **Alder_Financial_Statements.pdf**.
2. Inspect the amounts and period headers against each source page. The sample contains 56 candidate amounts on four pages. Its left column is 2025 and its right column is 2024. The figures are USD in thousands. Thus 90 represents USD 90,000. Parentheses mean negative. An accounting dash remains missing unless you can verify its meaning.
3. Double-click a cell to correct an item, fiscal year, amount, currency or multiplier. Untick **Include** for duplicates or unreliable rows. Use the source text and page number to confirm edits. Missing figures are never assumed to be zero. Confirm each column order, including tables that change order between pages.
4. Tick the confirmation box only after review. The application will run five checks per year. **Agrees** means the displayed relationship holds. **Failed** means a difference remains. **Missing inputs** means the equation could not be tested. A failed equation blocks activation. Missing inputs leave affected calculations unavailable. Export the checks and trace table for review.
5. Click **Use confirmed PDF for ratios and trends**. Choose **Financial Ratios & Trends**. Select annual periods, series and a ratio. Click **Export trend analysis**. The workbook includes all series for selected years, definitions, inputs, checks and source pages. The on-screen series selector limits chart clutter only.

The PDF reader targets simple tables of extractable text with identifiable annual year headings on each page and one value per period. It recognizes selected financial statement labels, codes and scale wording. A bare dollar symbol needs an explicit currency. Supply a missing multiplier only when the source supports it. Choose 1 for whole currency units, 1000 for thousands or 1000000 for millions. The stored source text is preserved separately from edited amounts. Review the year-end date shown in the header. The annual comparison key is the fiscal year. Quarterly reports, mixed fiscal calendars, repeated years, note references, multi-line labels, rotated tables and complicated equity matrices can be ambiguous. Unrecognized labels may be omitted. Tables on image-only pages are not transcribed. There is no OCR or currency conversion. Use an unlocked PDF below 10 MB, up to 60 pages and 1,500 proposed figures.

Reconciliation equations check assets against liabilities plus equity, gross profit against revenue less cost of goods sold, operating income against gross profit less operating expenses plus identified other operating income, and net change in cash against operating, investing and financing flows plus identified FX effects. The last check compares ending cash to beginning cash plus net change. Costs and expenses use positive magnitudes. Cash flows use signed amounts. Verify that all relevant components are captured. Different reporting conventions and published rounding can create differences. No balancing adjustments are made.

### 2. Compare three annual trial balances

1. Under **Financial Ratios & Trends**, expand **Add multi-year trial balances**. Upload **Alder_Three_Years.xlsx**. Keep the 2023, 2024 and 2025 tabs selected and use Debit and credit. Separate CSV/XLSX files and stacked rows with a Fiscal Year column are supported too.
2. Review the GL descriptions and category suggestions. The dash retains the GL series only. Confirm cost of goods sold, operating expenses, interest and taxes. Tick **Derive class totals from complete pre-closing annual trial balances** for this example. Select A01 through A04 as current assets. Confirm USD and the annual mappings. Choose **Use these annual balances**.
3. Select Revenue, Net income, Total expenses, Total assets or Total liabilities. Individual accounts are identified by GL code. Use the source table in the export to look up their names. Set an absolute year-over-year percentage screen. A nonzero change meeting the screen, a reversal or a move from zero receives a separate label. Missing accounts remain missing.
4. Expected revenue is $800,000, $1,000,000 and $1,200,000. Annual growth is 25% and 20%. The compound annual growth rate is approximately 22.47% because there are two elapsed years. The 2025 current asset sum is $400,000 and 2025 net income is $100,000.

The annual importer accepts recognized headers and standardized classes from the two-year workflow. Use a separate file or sheet for each year, or a single stacked table containing years. Year and currency need independent confirmation. It rejects duplicate IDs within a year, conflicting classes, missing critical data, unbalanced sources and duplicate fiscal years. Limits are 2–10 years, at most ten files totaling 20 MB and 1,000 distinct GL accounts. Do not use class derivation on incomplete or post-closing ledgers. Class derivation sums net assets and liabilities by class, deducts contra-revenue from revenue, subtracts expenses for earnings and includes those earnings in equity. Gross and operating profit require complete mapped components. Net credit sales must be separately identifiable. No ending balance is substituted for an unavailable average. Missing or omitted years are explicitly disclosed on endpoint comparisons. Non-calendar fiscal years are identified by the closing year. Compare matching annual cutoffs only. Short transition periods and FX conversion are unsupported.

### Ratio methodology

Negative denominators and negative turnover or days numerators are suppressed. Negative earnings on positive bases are retained. The ratio table gives the available year, source components, numerator, denominator, unit and reason for an unavailable result. All periods must be comparable full fiscal years. Average means the simple mean of current and immediately preceding annual closing balances. A hidden previous period can still supply an opening balance. A zero denominator or missing input gives no result. Industry mix, policies, seasonality and unusual balances can limit comparisons.

| Measure | Definition |
|---|---|
| Current ratio | Current assets / current liabilities |
| Quick ratio | (Cash + short-term investments + accounts receivable) / current liabilities |
| Cash ratio | Cash and cash equivalents / current liabilities |
| Gross, operating and net margins | Corresponding profit / revenue, as percentages |
| Return on assets and equity | Net income / corresponding average balance, as a percentage |
| Receivables turnover | Net credit sales / average receivables |
| Days sales outstanding | 365 × average receivables / net credit sales |
| Inventory turnover | Cost of goods sold / average inventory |
| Days inventory outstanding | 365 × average inventory / cost of goods sold |
| Debt to equity | Interest-bearing debt / equity |
| Debt to assets | Interest-bearing debt / total assets, as a percentage |
| Interest coverage | Operating income / interest expense, using operating income as an EBIT proxy |

Year-over-year relative movement divides the signed change by the absolute prior value. A percentage ratio's direct change is measured in percentage points. CAGR uses positive endpoints only and raises the ending-to-starting amount ratio to the reciprocal of elapsed fiscal years before subtracting one. The PDF sample's 2025 current ratio is 2.00, quick ratio 1.25, gross margin 40%, receivables turnover 8.00 and DSO 45.625 days. No 2024 turnover is reported from this PDF because 2023 closing balances are absent.

### 3. Test journal entries

1. Select **Journal Entry Testing**. Upload **Journal_population.csv**. Review the suggested fields and keep all twelve indicators selected. IDs must represent complete journals across the scope. Each nonempty line needs an ID, a posting date, an account and one positive debit or credit. Invalid fields block testing. Dates accept YYYY-MM-DD, YYYY/MM/DD, MM/DD/YYYY and Excel dates. Transaction date, descriptions, preparer and source may be absent.
2. Confirm December 31, 2025 and three days on either side. Choose **Custom closure dates** and enter 2025-12-25. Confirm revenue ID 400 and pair 100 and 400. Use 25,000 for the amount threshold, 10,000 for the round minimum and 1,000 for the multiple.
3. For the two frequency tests, select **Supply an earlier comparison ledger**. Upload **Historical_baseline.csv**. Keep the minimum at 20 and the rare limit at 1. Confirm comparable preparer IDs only when justified. This training baseline is intentionally narrow. Its flags illustrate the rule, not an appropriate universal benchmark.
4. The valid file contains five IDs and twelve lines with $95,050 on each side. J01 is a weekend entry. J02 falls on the selected closure date. J03 and J04 have identical posting dates, accounts and amounts. Both trigger the duplicate check and count once each in the entry totals. Multiple flags can apply to one ID.
5. Replace the population with **Journal_INVALID.csv**. J06 is short $100 of credits and J07 is a single unmatched $321 debit. Seven entries and fifteen lines total $96,071 of debits and $95,650 of credits. The net difference is $421. Unbalanced postings remain in the population with a warning. Confirm scope and obtain complete support before relying on them.
6. Search and filter the population. Select an ID for all underlying lines. **Export journal testing workpapers** includes all entries regardless of display filters, parameters, source details, per-ID reconciliation and proposed procedures. Document evidence, conclusions, comments and review status in blue fields. **Example_Journal_Workpapers.xlsx** illustrates the deliberately invalid population with the custom rules and history enabled.

Amount means the larger gross entry side. The amount screen is strictly greater than the threshold. Round entries meet the minimum and divide evenly by the configured multiple. Duplicate candidates have equal multisets of dated account/debit/credit lines under different IDs. The pair check requires both selected IDs. Revenue cutoff uses confirmed revenue lines inside the end-date window. Manual status requires an explicit manual source. Weekend means Saturday or Sunday. No holiday calendar is assumed. Frequency counts distinct historical journals per user or account, including a count of zero for unseen IDs. A balanced, earlier comparison population of sufficient size is required. Missing or unreliable user information disables the preparer check. Removing an indicator never hides an underlying reconciliation difference.

### AI, source protection and limitations

After viewing trends or journal results, choose **AI Audit Assistant** and select the corresponding analysis source. Pick a movement or journal. Review the numerical facts, proposed procedures and editable inquiry. Download the preliminary note. The trial balance memo and optional seventh worksheet remain available in their original mode. Only reviewed statement snapshots enter analytics. The assistant cannot alter source amounts, ratios, journal indicators or thresholds. Offline mode is the default. The optional provider preview excludes raw PDFs, journal descriptions and entry identifiers. Numeric values can still be sensitive. Use fictional data only for cloud requests and authorize each transmission.

Trend and journal exports are created in memory. They are separate from the original two-year workpapers. Only use files you have permission to process. No OCR service, hosted database or automatic upload is used. Keyboard-accessible selectors and text alternatives supplement tables. Large grids, file pickers, zoom and assistive technologies have not received a full accessibility audit. Use the spreadsheet exports for detailed review.

Focused verification used synthetic arithmetic checks, the PDF confirmation gate, ledger reconciliation, the Harborline assertions, representative existing exports and a local startup test. Run from the project folder with `.venv/bin/python -m unittest -v test_phase6 test_app test_phase3.Views.test_local_launch test_assistant.PlanningChecks.test_memo_and_optional_sheet test_imports.Imports.test_dynamic_workbook test_review.ReviewTests.test_review_details`. The Phase 7 results are in [QA.md](QA.md). Real-world report accuracy, live external providers and desktop print layouts remain unverified. No production-readiness claim is made.

## Company analysis and assistant


## Phase 5 — AI Audit Assistant

**AuditLens provides preliminary financial analytics and AI-assisted audit planning support. It does not perform an independent audit, verify management representations, establish materiality, or provide an audit opinion. All findings require professional judgment and appropriate supporting evidence.**

### Start without an API key

1. Open **Variance analysis**. Check the company and thresholds. The default Harborline case has nine flagged accounts. You can also activate a validated import first.
2. Select **AI Audit Assistant**. Choose an account under **Account for review**. The numbers, flag reasons and priority come from the accounting engine. The page uses each account's confirmed class and descriptive keywords to suggest a planning topic. Check that the topic and proposed assertions fit the account.
3. Leave **Rule-based • offline** selected. Click **Prepare offline analysis (or Generate AI Analysis for connected providers)** to refresh the selected account's offline planning draft. This mode uses curated rules only. It needs no key, model or internet. All other flagged accounts also have an initial rule-based draft.
4. Read the possible explanations and missing records. Edit **Proposed management inquiry** and click outside the box to apply. An edited inquiry takes precedence over a new suggestion. No question is sent to management.
5. Click **Generate draft audit memo**. Review and edit the text, then choose **Download draft memo (.txt)**. Rebuilding replaces the memo body. The download always includes the draft label and disclaimer. If an inquiry changes after generation, the earlier memo is marked stale.
6. Check **Include AI-Assisted Audit Analysis worksheet** and click **Download seven-sheet draft workbook**. WP-07 identifies the source of each draft. The six regular workpapers retain their original inquiries and calculations. The ordinary download on the other pages remains six sheets.
7. Download wanted edits before changing companies, thresholds or source data. Drafts live only in the current session. A new analysis replaces the old planning workspace. Reopening or refreshing the app may reset the session.

The samples in **Draft examples** use only Harborline and the offline rules. The mandatory AI-assisted draft heading describes the workspace. See the basis for each account to determine whether a model contributed.

### Optional local Ollama setup for Apple Silicon

Skip this section to stay offline with no model. No model is bundled or automatically downloaded. If you decide to install one, the following steps require a separate download.

1. Install [Ollama for Mac](https://ollama.com/download/mac). Quit the Ollama app completely before changing its environment.
2. In Terminal run `launchctl setenv OLLAMA_NO_CLOUD 1` and reopen Ollama. Confirm cloud features are disabled in Ollama settings. Keep the service bound to loopback. See [Ollama local-only configuration](https://docs.ollama.com/faq). Recheck after restarting macOS.
3. If you approve the model download, run `ollama pull llama3.2:3b`. This [small quantized model](https://ollama.com/library/llama3.2:3b) is a starting point for a 16 GB Mac. Disk size is smaller than runtime memory use. Close other memory-heavy applications if needed. Confirm installation with `ollama list`.
4. In AuditLens choose **Ollama • local**. Enter the exact local model name and review the preview. Choose **Prepare offline analysis (or Generate AI Analysis for connected providers)**. Only the loopback server at 127.0.0.1:11434 is contacted. AuditLens checks model metadata, rejects remote models and uses a 4,096-token context. It never runs a pull command.
5. A stopped service, timeout or unsupported [structured output](https://docs.ollama.com/capabilities/structured-outputs) returns the offline draft. Use only a trusted local Ollama installation. The application cannot independently audit a separate server's behavior.

### Optional OpenAI cloud setup

Use fictional data only. Never submit confidential client information. API usage may cost money and is billed separately from ChatGPT. You do not need to activate this option to use AuditLens.

1. Only if you have your own API key, open Terminal in the project directory. Run `mkdir -p .streamlit`, then `nano .streamlit/secrets.toml`. Add a line containing `OPENAI_API_KEY = "your-key-here"` with your own value locally. Do not paste keys into chat, workbooks or Python code.
2. Press Control+O, Return, then Control+X. Run `chmod 600 .streamlit/secrets.toml`. Restart AuditLens. The local secrets file is ignored by Git. Alternatively supply OPENAI_API_KEY through the launch environment. Do not share the secrets file or include it in project archives.
3. Choose **OpenAI • cloud**. The default is gpt-4o-mini. Use an available model that supports [structured outputs](https://platform.openai.com/docs/guides/structured-outputs) with Chat Completions. A configured key is not proof of connectivity or credits.
4. Read the request preview. Consent applies to one selected account and one generation. Check the fictional-data authorization and click **Prepare offline analysis (or Generate AI Analysis for connected providers)**. Selecting the provider, editing text and exporting do not call the API. Only one account is requested at a time. No automatic retries are made.
5. The request contains the category, signed balances, change, rule context, thresholds, relevant growth rates and allowed planning choices. Company and account names, identifiers, file names, raw descriptions and reviewer edits are omitted. The model and fixed instructions are shown. Numeric facts can still be sensitive. The cloud request uses store=false, which is not a guarantee of zero provider retention.

### Boundaries and verification

The model may propose a conditional explanation, choose which applicable procedure to emphasize and draft an extra neutral question. AuditLens checks response structure, question and hypothesis forms, selected choices, digits and common unsupported claims. Failed responses fall back to offline rules. These filters do not guarantee accuracy. Account relationships, balances, thresholds, priorities and exception flags are calculated by Python alone. Model output never feeds the accounting engine. Editable text can introduce errors and requires review.

The memo is assembled locally from facts and current account drafts. The app does not send the full memo to a model. WP-07 begins with **Not reviewed**. Supporting evidence, responses and sign-off remain the auditor's responsibility.

For a focused developer check use `.venv/bin/python -m unittest -v test_assistant test_review.ReviewTests.test_review_details test_phase3.Views.test_local_launch`. Provider tests use synthetic replies, including timeouts and malformed results. They do not establish live provider performance, accuracy of suggestions, or full production readiness. See [QA.md](QA.md) for the final synthetic campaign.

### Phase 4 practice cases

Open **Practice datasets** for manufacturing, retail and professional services. Each folder contains a valid and deliberately invalid file. See **Practice datasets/README.md** for intended exceptions. The original two-sheet starter below remains available.


## Phase 4 — Import a company

### Five-minute practice walkthrough

1. Choose **Data Import & Validation**. Enter **Lake Demo** for company, **Services** for industry, **Annual** for reporting period and **Practice-01** for reference. Keep USD and the December 2024 and 2025 dates.
2. Click **Upload** and select **Practice_Trial_Balances.xlsx** in this project folder. The two tabs are fictional. Confirm **2024** for Prior and **2025** for Current. Use **Debit and credit**. Verify the suggested GL Code, Description, DR, CR and Classification fields. Leave Year unmapped for these separate tabs.
3. Check the mapping table. For corrections, select one or more IDs, choose the confirmed class and click **Apply mapping**. A correction applies to the same ID across years. Choosing the dash restores the source classification. Unknown classes block analysis.
4. Read the validation report and choose **Download validation report**. You should see eight prior accounts totaling $140,000 per side and nine current accounts totaling $166,000 per side. Account 0600 was added. The warning remains visible after activation.
5. Under **Gross trade receivables**, select **0110 · Trade receivables**. Leave beginning retained earnings unidentified because share capital is the only equity account in this example. Confirm the sources and warnings, then click **Analyze confirmed data**.
6. Verify the company name above the navigation. Open **Variance analysis**. Receivables increased 60.00% while net revenue increased 19.39%. This prompts follow-up. Set thresholds in the company's currency and press Return. The defaults are illustrative and reset on import.
7. Open **Audit workpapers** and click **Export Audit Workpapers**. The six sheets use the active company, dates, currency, source names, classifications, warnings, thresholds and inquiries. The report is a snapshot. Save completed documentation separately.
8. Choose **Clear import and return to Harborline demo** to discard the active import, or open **Data Import & Validation** and choose **Prepare a different company**. The current company stays active until the replacement passes validation and you confirm it. Finish a draft on the import page before switching views.

### Accepted source layouts

- Choose one or two files together. Use UTF-8 CSV with commas or semicolons, or unencrypted .xlsx with one header row. Use one row per account per year. Remove subtotals, report titles, merged headers, footers and blank headings. Export formulas as values first. Empty lines are ignored. Export numeric identifiers as text to preserve leading zeros.
- Use separate prior/current files, two worksheets from one workbook, or one stacked table with a four-digit Year column. Select the same sheet twice for a stacked table. Map its Year field for both periods. A wide table with separate year columns must be reshaped first. If Year is unmapped on separate sheets, the chosen dates assign each complete sheet to a year.
- Limits per file are 10 MB, 20 worksheets, 100 columns, 5,000 data rows per sheet and 50 MB expanded workbook size. Use at most two decimal places and a decimal point. Thousands separators must follow standard three-digit grouping. In a comma-delimited CSV, quote amounts containing commas. Keep currency consistent. There is no FX conversion.
- Choose **Debit and credit** for nonnegative separate columns. An empty opposite side counts as zero if the other side is supplied. Two blanks, two nonzero sides or negative entries require correction. For a single balance column specify whether positive amounts represent debits or credits. Parentheses represent negative amounts.
- Common column names are suggested by matching normalized text. Review every suggestion. Names are descriptive, identifiers drive matching. Exact ID matching is case-sensitive after trimming outer spaces. If IDs changed, reconcile them in the source first. Distinct IDs remain separate. No fuzzy merging or automatic assumption about account numbers.

### What the checks mean

Reconciliation uses integer cents. Valid row counts exclude rows with critical row errors. A difference between the two totals is a separate period-level blocker even when individual rows are well formed. Invalid amounts are excluded from subtotal calculations and marked incomplete. Correct structural problems before a report can be built. Once rows can be read, a validation report is available even when activation is blocked.

Missing IDs, descriptions, unknown classes, duplicate IDs, conflicting classes, invalid amounts, missing mapped years and unbalanced totals prevent activation. Changed descriptions, newly appearing or discontinued accounts, overrides, unusual sides and sign reversals require review. Check that the export is complete before accepting any unmatched items. WP-02 leaves absent sides blank. WP-03 and the variance dashboard use a disclosed zero for that comparison only. A missing account is different from a reported zero.

Assets, expenses and contra-revenue use debit less credit. Liabilities, equity, revenue and contra-assets use credit less debit. Gross receivables use only explicitly selected asset IDs. Net revenue uses all revenue less contra-revenue. Without an eligible positive base the comparison is unavailable. A reversal or faster combined receivables growth takes priority over the amount rules. No verified closing ledger is imported, so the equity comparison stays pending. Selecting an opening equity account does not establish the previous year's closing balance.

### Privacy, accessibility and testing

Use only files you are authorized to process. The launcher binds to the local loopback address. Upload processing uses in-memory buffers and per-session state. Imports do not contact an AI provider. The separate cloud assistant requires approval. Source files are not automatically saved. The original files and any browser downloads remain on your device. Clear imports after use and stop the local server with Control+C. This local training application has no multi-user authorization system. Do not publish the server or expose it to a network.

Arrow keys navigate the dashboard sections. Use Tab for fields, Return to apply entries and Space for confirmation. Exceptions have severity text, suggested actions, search and text alternatives. Large text views show the first 100 matches. Narrow the search or download the report for the remaining records. Keyboard navigation and the practice workflow were exercised locally. Full screen reader coverage, every operating-system file picker, true 200% zoom and WCAG 2.2 AA conformance remain unverified.

Run `.venv/bin/python -m unittest discover -v` inside this directory. Phase 4 tests add synthetic Excel and CSV ingestion, period selection, blockers, class overrides, account matching, signed amounts, workbook isolation and end-to-end Streamlit activation and reset. The existing tests remain in place. Excel formulas are written by OpenPyXL. Their recalculation and print rendering in desktop Excel have not been verified.

**Module guide.** imports.py parses and validates, import_view.py guides setup, custom_analysis.py computes company results, company_view.py presents the active company, and custom_excel.py writes both report types. The fixed 30-account validation applies only to the Harborline demonstration.


A Streamlit dashboard for reviewing two fictional pre-closing trial balances for Harborline Supply Co. All amounts are synthetic and shown in whole US dollars.

## Launch on this Mac

1. In Finder, open the AuditLens folder and double-click **Launch AuditLens.command**.
2. Keep Terminal open. If the browser does not open, visit http://127.0.0.1:8511.
3. Click **Fiscal year** and select **2024** or **2025**. Scroll inside the table to see all 30 accounts.
4. To stop a server you launched, click its Terminal window and press Control+C.

## How it works

- The hidden .venv folder keeps this project's Python libraries separate from other projects.
- requirements.txt lists the tested library versions. Streamlit displays the dashboard, Pandas calculates totals, and OpenPyXL handles Excel files.
- generate_data.py creates both workbooks in data/. It calculates operating cash as the balancing figure for this fictional example. Running it again replaces the sample workbooks.
- app.py reads the selected workbook and compares total debits with total credits. Equal totals alone cannot establish that all entries are correct.
- test_app.py checks both year selections, displayed rows, account consistency and balance.

## Fresh installation for another developer

Tested on Apple Silicon with Python 3.15. From the project folder run the following commands. The prepared Mac already has these dependencies.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python test_app.py
.venv/bin/python -m streamlit run app.py
```

## Phase 2 — Variance analysis

Choose **Variance analysis** at the top. Edit a threshold and press Return. Click column headers to sort, select **Show flagged accounts only**, then open an account under **Preliminary audit inquiries**. Switch to **Trial balance** to view a single year.

The fictional workbooks use whole dollars. The comparison matches account numbers, so row order can differ. Normal credit balances (including the allowance and accumulated depreciation) use credits minus debits. All others use debits minus credits. Sales returns reduce net revenue.

Dollar change equals 2025 less 2024. Percentage change divides that difference by the absolute 2024 amount and multiplies by 100. A move from 100 to −25 is −125%. No movement from zero shows 0%. A new balance has no meaningful percentage and is flagged automatically.

Example settings, adjustable in the dashboard:

- Flag changes of at least $10,000 AND 15% in either direction.
- Independently flag changes of at least $25,000, sign reversals and movements from zero.
- Flag gross receivables if growth exceeds growth in product and service sales less returns. Check aging and cutoff before drawing conclusions.
- Show changes at or above $50,000 planning materiality for context only. This benchmark is separate from the investigation rules. A large change may be expected, such as prior earnings rolling into retained earnings.

Run both checks from the project folder with `.venv/bin/python test_app.py` and `.venv/bin/python -m unittest -v test_variance`. Tests use fictional data and leave the Excel files unchanged.

## Phase 3 — Professional workpapers

The original six-sheet demo uses only Harborline Supply Co. training data. The workpaper export sends no financial data to an AI service. The questions are rule-based. No public deployment or audit opinion is provided.

### Interview walkthrough

1. Double-click **Launch AuditLens.command**. Open http://127.0.0.1:8511 if needed.
2. **Trial balance** opens first. Select 2024 or 2025. Search for 1100 to locate gross receivables. Clearing the search restores all accounts. Totals always cover the full year.
3. Choose **Variance analysis**. Enter thresholds and press Return after each change. The default results are 30 accounts, nine flags, four movements at planning level and a largest movement of $140,000. The $25,000 decrease in long-term debt meets the investigation threshold exactly.
4. Select **Show flagged accounts only**, open **Sort displayed accounts**, then choose a field and direction. Expand an inquiry to see why the account was selected. Screen filters affect the displayed rows only. The inquiries and workbook always cover all qualifying accounts.
5. Select **Audit workpapers** and verify the displayed thresholds. Click **Export Audit Workpapers** here or in Variance analysis. Find AuditLens_Workpapers_2025.xlsx in Downloads. If your browser asks, select a save location. Open in Microsoft Excel and save your completed copy under a new name. The included sample uses defaults.
6. Choose **Methodology & help** for a quick reference. Settings persist while navigating the same session. Reloading or restarting may restore defaults.

### Workbook guide

| Reference | Worksheet | What to check |
|---|---|---|
| WP-01 | Audit Summary | Confirm the reporting period, preparation date, four settings and Python reconciliation results. |
| WP-02 | Trial Balance Reconciliation | Both annual differences should be zero. Columns show separate unsigned debits and credits. |
| WP-03 | Variance Analysis | Check each normal-side balance and change against WP-02 using the source check. |
| WP-04 | Flagged Accounts | Read the numeric reasons in preliminary priority order. |
| WP-05 | Audit Inquiries | Record responses, evidence references, conclusions, comments and status only after review. |
| WP-06 | Equity Rollforward Check | Obtain the prior closing ledger. Current-year beginning retained earnings are $190,000. Prior-year closing retained earnings are unavailable. |

The workbook is a snapshot. Change settings in AuditLens and export a new file to update the analysis. Excel formulas check totals and ties to source columns. OpenPyXL writes formulas without evaluating them. Open with automatic recalculation enabled. Use landscape A3 or adjust print scaling for your printer. Blue cells are intended for documentation. No evidence or review sign-off is supplied.

Equity remains **Pending — Supporting Data Required**. Opening retained earnings plus pre-closing income alone cannot establish the prior closing balance without confirming dividends and other adjustments. The app does not ingest closing records or import reviewer edits. A verified closing balance can be passed to the workbook function for testing. Blank and zero are different.

### Review methodology and limitations

High takes precedence for reversals or faster receivables growth. Medium covers other movements meeting the investigation threshold. Routine covers remaining flagged movements. Equal or slower receivables growth does not trigger the indicator. Nonpositive bases or negative ending amounts suppress that growth comparison. At default settings gross receivables grow 14.40% and net revenue grows 15.16%. The rules provide an order for follow-up only.

Source validation is specific to these 30 fictional accounts, names and whole-dollar USD amounts. Missing, duplicate or renamed accounts, negative source amounts and simultaneous debit and credit balances are rejected. Out-of-balance years display warnings and remain available for reconciliation. This is a teaching dataset, with synthetic cash derived to balance each year.

### Accessibility and verification

Use Tab and Shift+Tab, arrows for navigation and selectors, Space for checkboxes and Return for buttons. Enable keyboard navigation in macOS settings if Tab skips controls. Use Command and + to enlarge the page and Command and 0 to reset. Text alternatives are available under **Chart data in text** and **Text view of displayed accounts**. Sort using the selectors if the grid header is difficult to access. The interface provides visible focus styles, written exception labels and reduced-motion styles.

Browser checks covered section changes using arrow keys, Return on download and summary widths at 1100 and 550 CSS pixels. Half-width simulation is not an actual 200% zoom test. Native grids can scroll horizontally. Chart tooltips and canvas grids may not work with every keyboard or screen reader. VoiceOver, cross-browser behavior, printed page breaks, Excel recalculation and full WCAG 2.2 AA conformance have not been independently certified.

From the project folder run:

```sh
.venv/bin/python -m unittest discover -v
```

Discovery also runs the original trial balance assertions. The launch test requires permission to bind a temporary local loopback port. The tests read back workbook bytes, compare source rows independently, simulate threshold edits, check exceptional balances and exercise the original sections. No public service is needed.

### Code map

- app.py handles navigation and input errors. trial_view.py and analysis_view.py render the financial views. interface.py contains search, keyboard sorting, text alternatives and download controls.
- engagement.py validates both sources and prepares a single analysis snapshot. variance.py and review.py supply the original calculations and priorities.
- workpapers.py builds the six Excel sheets in memory. test_phase3.py checks the export, navigation and local server.
