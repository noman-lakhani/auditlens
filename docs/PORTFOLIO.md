# AuditLens • Portfolio presentation

AuditLens · Financial Audit Intelligence · [Redesigned release checks](READINESS.md)

## GitHub description

An educational Python and Streamlit application for reconciling fictional trial balances, investigating financial trends, screening journal entries and preparing traceable Excel workpapers.

## Interview walkthrough

Start with the $25,000 debt decrease in Harborline. Explain why an investigation threshold can trigger follow-up independently of planning materiality. Show a change in planning materiality without changing the flags. Inspect a proposed management inquiry and identify the lender statement needed to support it.

Switch to Alder Mill. Explain why a prior balance is necessary to calculate turnover. In the journal population, compare J03 and J04. Ask whether the matching line patterns have separate source documentation or a reversal. Finish by exporting a workbook that leaves conclusions blank for a reviewer.

## Technical architecture

| Layer | Responsibilities |
|---|---|
| Streamlit | Local app.py and restricted portfolio.py use the existing views. Session state keeps the active engagement and reviewed snapshots separate. |
| Data quality | imports.py, engagement.py and financials.py normalize source columns, check account classes and amounts, and retain file, worksheet, page and period references. |
| Analytics | variance.py, custom_analysis.py, ratios.py and journals.py apply transparent accounting rules and calculations. |
| Planning | planning.py and analytical_assistant.py use computed results. providers.py optionally requests constrained language. No model calculates balances or changes flag rules. |
| Reporting | workpapers.py, custom_excel.py, analytics_excel.py and assistant_exports.py write the Excel reports. Human evidence, explanations and sign-off remain distinct from screening results. |

I used AI-assisted development to turn accounting requirements into Python modules, construct fictional examples, write regression tests, identify edge cases and improve documentation. Runtime AI drafting is a separate, optional capability. The portfolio demonstration works entirely with rule-based text.

[Trial balance](screenshots/trial.jpg) · [Variance review](screenshots/variance.jpg) · [Trend analysis](screenshots/trends.jpg) · [Industry examples](../Practice%20datasets) · [Alder Mill and journal data](../Phase%206%20examples)

## LinkedIn draft

I built AuditLens to practice an audit question that interests me: once an account changes significantly, how do I decide what to ask next?

Using fictional financial statements and AI-assisted Python development, I created a Streamlit application that reconciles trial balances, calculates 15 ratios, applies 12 journal entry indicators and prepares Excel workpapers. I kept the arithmetic and screening rules separate from optional AI drafting so a reviewer can trace each flag to the source data.

One example from testing was especially useful. A loss divided by negative average equity produced a positive percentage. I added a check that explains why the ratio is unavailable under the project’s policy. I also tested missing periods, invalid journals and provider failures.

This is an educational project built with synthetic data. I would welcome feedback from accounting professionals on how they document follow-up questions and distinguish analytical observations from audit evidence.

## Résumé bullets

- Developed AuditLens using AI-assisted Python, pandas, Streamlit and OpenPyXL to reconcile fictional trial balances, screen journal entries and export traceable workpapers.
- Implemented 15 financial ratios and 12 configurable journal indicators. Tested calculation boundaries, data quality, company isolation and optional AI safeguards in a 93-case automated suite.

## Opportunities for further development

Independent review by an experienced auditor, broader document-layout samples, desktop spreadsheet testing, screen-reader testing and hosted resource profiling would provide stronger evidence of reliability. These are opportunities, not completed capabilities.

## LinkedIn Projects

**AuditLens · Financial Audit Intelligence**

Built a Python audit analytics application using fictional financial statements. It reconciles trial balances, compares account movements, calculates 15 ratios and screens journals against 12 indicators. I used AI assistance during development and kept financial calculations separate from optional drafting. The output includes traceable Excel workpapers for human review.

## LinkedIn Featured

**AuditLens | From a trial balance to an audit inquiry**

Explore a fictional company, investigate a $25,000 debt decrease and download the supporting workpapers. The walkthrough also includes separate statement and journal examples. Designed for educational use.

Use the Overview screenshot as the cover. Add the verified demonstration URL only after publication.
