# Fictional trial balances for future testing

Use one file at a time. Choose Annual, USD, December 31 year-ends for 2024 and 2025. Each file covers both years. Each Valid file contains 14 accounts per year. Select 0110 for gross receivables and 0310 for beginning retained earnings. Both opening and closing information must be independently supported before drawing conclusions.

| Folder | Fictional company | Reference | Intended 2025 errors in INVALID |
|---|---|---|---|
| Manufacturing | Juniper Forge | JF-25 | Duplicate 0110 and $500 extra debit |
| Retail | Elm Market | EM-25 | Non-numeric debt, unmapped equipment and $500 extra debit |
| Professional services | Fern Advisory | FA-25 | Missing description and ID, conflicting payable class and $500 extra debit |

Select 2024 and 2025 worksheets for Excel. For Retail, upload the CSV once and map Fiscal Year for both periods. Keep IDs as text. Invalid files should block analysis. Phase 7 checked all six inputs. See docs/QA.md for results and limitations.
