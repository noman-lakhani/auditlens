# Independent accounting validation

AuditLens · Financial Audit Intelligence · [Redesigned release checks](READINESS.md)

**Scope** • Synthetic USD and EUR examples. Expected results were calculated from the input rows, published formula definitions and separately chosen constants. Tests do not derive their expected values by calling the function under test. Comparison against the UI or workbook is an additional consistency check.

## Trial balances and movement thresholds

- Harborline's source debit and credit columns independently sum to $1,625,000 (2024) and $1,896,000 (2025). Independent account-side checks cover all 30 rows. Gross receivables grew $18,000 on $125,000, or 14.40%. Net revenue rose from $950,000 to $1,094,000, or 15.1579%. The faster-receivables rule should stay off. A modified fictional case turns it on.
- The three practice companies have different account mixes. Each valid file totals $920,000 per side in 2024 and $1,065,000 in 2025. Net sales change from $500,000 to $560,000, or 12%. Gross receivables growth is 27.7778% for manufacturing, 88.8889% for retail and 64.7059% for professional services. All exceed 12%. Each deliberately invalid variant blocks activation.
- The allowance or accumulated depreciation is credit-normal. A $20,000 credit rising to $30,000 is a $10,000 increase. The debit-normal sales allowance rises by $5,000 and reduces net sales. Normal-side amounts can be negative after a reversal. A move from −100 to 25 gives +125%. Zero to zero is treated as no change. Zero to a nonzero amount is flagged with undefined growth. A missing ID is distinct from a reported zero.
- A change meeting both absolute screens qualifies. The independent investigation threshold includes equality. For a $65,000 sales change, a $65,000 investigation threshold is met. Raising screening and investigation amounts to $65,001 leaves that movement unflagged even at $1 planning materiality. Planning status compares absolute movement with planning materiality independently.
- Reversals and receivables growth beyond net sales get the highest preliminary priority. Other investigation amounts come next. Remaining flags are routine review. Risk ranking is a follow-up order.
- Pre-closing class derivation is opt-in. Earnings are added once to pre-closing equity. An already closed ledger must use mapped ending equity without that option. The closing basis cannot be inferred reliably from account labels. WP-06 stays pending without independent prior closing evidence.

## All 15 ratios on an independent example

The separate 2020/2021 fixture in test_release.py uses assets 160 and 240, equity 50 and 70, receivables 14 and 26, and inventory 35 and 45. The resulting averages are 200, 60, 20 and 40. The table uses current activity and comparable adjacent year-ends.

| Measure | Independent arithmetic | Expected |
|---|---|---:|
| Current | 100 / 40 | 2.5000× |
| Quick | (20 + 4 + 26) / 40 | 1.2500× |
| Cash | 20 / 40 | 0.5000× |
| Gross margin | 160 / 400 | 40% |
| Operating margin | 80 / 400 | 20% |
| Net margin | 30 / 400 | 7.5% |
| Return on assets | 30 / 200 | 15% |
| Return on equity | 30 / 60 | 50% |
| Receivable turnover | 300 / 20 | 15× |
| Days sales outstanding | 365 × 20 / 300 | 24.3333 days |
| Inventory turnover | 240 / 40 | 6× |
| Days inventory outstanding | 365 × 40 / 240 | 60.8333 days |
| Debt to equity | 60 / 70 | 0.8571× |
| Debt to assets | 60 / 240 | 25% |
| Interest coverage | 80 / 10 | 8× |

Operating income proxies for EBIT. Debt is interest-bearing debt. DSO uses net credit sales. No total-sales substitution is made. No closing-only substitute is used for averages. Zero or negative denominators are suppressed by policy. Negative earnings on a positive base remain visible. Negative activity or average-balance numerators for turnover and days metrics are suppressed. Results use unrounded inputs and show up to four decimals in ratio tables. Policies, fiscal calendars and business mix affect comparability.

## Trends and statements

Alder Mill revenue progresses from $800,000 to $1 million to $1.2 million. The annual changes are 25% and 20%. The two-year CAGR is (1.2 / 0.8) raised to 1/2, less one, or 22.4745%. From 100 in 2021 to 133.1 in 2024 the endpoint CAGR is 10% over three years. No year-over-year movement is reported without the adjacent selected base. Endpoint coverage discloses skipped years. A single year has no growth. Missing accounts never become an unmarked annual zero.

June year-ends were exercised in engagement metadata and extracted dates. Fiscal years are indexed by their closing year. Partial-year transitions, different annual lengths and mismatched closing months require human assessment. No foreign exchange conversions are attempted. The same currency with explicitly confirmed scale factors is normalized to units. Different currencies cannot be combined into one statement snapshot.

The two-year PDF has 56 candidate values and ten agreeing equations. Removing a required component produces a missing-input status. Changing reported revenue without changing gross profit produces a failed equation. A scan or a missing amount does not supply a zero. Repeated labels require explicit selection.

## Journal interpretation

The valid population contains five IDs and twelve lines, $95,050 on each side. The invalid population adds J06 with a $100 difference and J07 with a $321 difference. The result is seven IDs, fifteen lines, $96,071 debit and $95,650 credit. Each ID contributes once to totals. Indicator counts intentionally overlap.

The tests isolate all twelve rules with positive and negative examples. They cover inclusive date windows, strict amount thresholds, round multiples, reordered multi-line signatures, selected account pairs, missing optional sources, missing or insufficient history, preparer and account frequencies, and a one-cent difference. Missing IDs, dates or invalid amount sides block the population. Date boundaries use calendar days. A duplicate is a matched signature across different IDs, not proof of an erroneous posting. Confirmed exceptions require evidence and auditor judgment.
