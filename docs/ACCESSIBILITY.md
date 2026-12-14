# Accessibility and usability review

The target is [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/). No conformance claim is made.

## Release candidate

All ten demo pages were visited by keyboard at 1440 × 1020 and 390 × 844. See [the current report](READINESS.md) for scope and outstanding checks.

## Earlier redesigned interface

At 1440 × 1000 the sidebar exposed ten named radio options. Arrow Down switched from Trial Balance to Variance Analysis with a visible 3 px outline. Overview and Variance Analysis fit a 390 × 844 viewport after reflow. Trends fit at 640 × 480. The chart text alternative lists exact signed balances. Full account names and reasons are available in text views. Narrow tables can scroll horizontally.

Computed contrast ratios include 15.16 to 1 for primary text on the workspace, 5.81 to 1 for captions, 5.97 to 1 for active navigation text, 8.63 to 1 for sidebar group labels and 3.43 to 1 for the focus outline against active blue. These checks cover selected color pairs. Native zoom, real devices and assistive technology still require manual acceptance.

## Earlier Phase 7 baseline before redesign

The fictional portfolio entry point was navigated at 1,100 × 800, 640 × 480 and 390 × 844 CSS pixels. Each of the nine destinations exposed one main title and its own section heading. The document scroll width matched the viewport at all 27 checks. Wide financial grids can still scroll internally. A narrow viewport is not evidence of full browser zoom compliance.

| Section | Review focus |
|---|---|
| Data Import & Validation | Fictional case switch, row counts, corrective actions, text exceptions and report download |
| Trial balance | Labeled year, metric values, search, keyboard sort controls and text view |
| Variance analysis | Four labeled thresholds, priority and reason in text, chart data in text and full inquiries |
| Financial Statement Analysis | Original labels, source references, manual confirmation and read-only text alternative |
| Financial Ratios & Trends | Year and series selectors, unavailable reasons, chart data table and text output |
| Journal Entry Testing | Rule controls, date groups, counts, account filters and line detail |
| AI Audit Assistant | Source and account selectors, provider identification, draft warnings and explicit generation |
| Audit workpapers | Threshold summary, file download and human review warning |
| Methodology & help | Descriptive headings, keyboard instructions and scope of fictional examples |

The dashboard radio group responded to an arrow key and moved focus from Trial balance to Variance analysis. Browser inspection showed a 3-pixel blue focus outline. Search and keyboard sorting provide alternatives to grid-header interactions. Text labels accompany risk colors. Charts have accompanying tables or text. Reduced-motion CSS limits transitions.

A DOM check found three non-tab-stop native date inputs without direct labels in the journal controls. The exposed year, month and day spinbuttons and their groups carried date-specific labels. Verify whether VoiceOver announces any duplicate unnamed fields. Accessibility-tree inspection cannot establish screen-reader usability.

## Contrast and layout corrections

The original caption container applied 60% opacity. The updated container was checked at full opacity. Selected CSS colors against white give approximately 13.19:1 for primary text (#16324B), 7.37:1 for captions (#405870), 5.51:1 for teal (#00766C) and 6.60:1 for the focus indicator (#005EAA). These are selected pair checks only. Native canvas tables and all possible chart colors were not exhaustively measured. The chart height now accommodates multiple legend entries.

## Manual acceptance checklist before public distribution

- In Safari and Chrome, use actual 200% zoom. Check labels, currencies, dialogs, legends, scroll position, focus visibility and downloads. The automated zoom shortcut did not change the measured browser scale. The 640-pixel check was a reflow proxy only.
- With macOS VoiceOver, navigate by landmark and heading. Check calendar widgets, multiple-select chips, error announcements, editable PDF rows, table sorting and export progress. Check the hidden date inputs above.
- Use only Tab, Shift+Tab, arrow keys, Space, Escape and Return for the complete file-picker and correction workflow. Verify focus is preserved after Streamlit reruns.
- Test a physical phone, high contrast, increased text size and reduced motion. Review controls near viewport edges and small chart labels. Confirm accessible equivalents for any information that requires hovering.
- Check downloaded workbook accessibility with desktop Excel and the reviewer’s assistive technology. These steps were not automated.
