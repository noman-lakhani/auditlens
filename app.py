"""AuditLens local training application."""
from zipfile import BadZipFile
import streamlit as st
from openpyxl.utils.exceptions import InvalidFileException
import import_view
import company_view
import analysis_view
import trial_view
from engagement import load_frames, build, Limits, PENDING
from interface import download, currency
from workpapers import TITLES

import design
import overview
design.setup()

def switch_mode():
    mode=st.session_state.get("portfolio_switch",False)
    for name in list(st.session_state):
        if name!="portfolio_switch":
            del st.session_state[name]
    st.session_state.fictional_only=mode


restricted=bool(globals().get("RESTRICTED_DEMO",False))
if restricted:
    if st.session_state.get("active") is not None or not st.session_state.get("fictional_only"):
        st.session_state.clear()
    st.session_state.fictional_only=True
demo=st.session_state.get("fictional_only",False)
active=st.session_state.get("active")
sections=design.PAGES[4:7]
view=design.sidebar(demo,restricted,switch_mode)
heading,actions=st.columns([3,1])
heading.title(design.TITLES[design.PAGES.index(view)])
if view=="Overview":
    actions.button("Workpapers",icon=":material/download:",type="primary",on_click=design.go,args=(8,))
elif demo:
    actions.badge("Fictional demo  ·  Offline",color="blue",icon=":material/verified_user:")
elif active:
    actions.badge("Active import",color="green")
else:
    actions.badge("Local workspace",color="blue")
if view in ("Trial balance","Variance analysis","Audit workpapers") and not active:
    st.caption("Harborline Supply Co.  /  Fictional demonstration  /  December 2025")
if view=="Overview":
    st.caption("Explore financial statements, screen unusual movements and prepare audit workpapers for human review.")
    if active:
        overview.render(active,demo)
        st.stop()
if demo and view==import_view.IMPORT:
    from showcase import preview
    preview()
    st.stop()
if active or view==import_view.IMPORT:
    st.button("Clear import and return to Harborline demo",on_click=import_view.reset)
if view==import_view.IMPORT:
    import_view.render()
    st.stop()
if view in sections:
    from statement_view import statements,trends
    from journal_view import render as journal
    if not demo and st.button("Clear statement and journal snapshots"):
        import_view.clear_analytics()
        st.rerun()
    {sections[0]:statements,sections[1]:trends,sections[2]:journal}[view]()
    st.stop()
if view=="AI Audit Assistant":
    modes=["Trial balance variances"]
    if st.session_state.get("trend_context"):
        modes+=["Financial statement and multi-year trends","Ratio movements"]
    if st.session_state.get("je_context"):
        modes+=["Journal indicators"]
    if len(modes)>1:
        mode=st.sidebar.radio("Analysis source",modes,horizontal=True)
        if mode!=modes[0]:
            from analytical_assistant import render as explain
            explain(mode)
            st.stop()
    else:
        st.caption("Open Financial Ratios & Trends or Journal Entry Testing with data to enable additional review sources.")
    from assistant_view import render
    render(active)
    st.stop()
if active and view!="Methodology & help":
    company_view.render(active,view)
    if view=="Audit workpapers":
        overview.exports()
    st.stop()
if "limits" not in st.session_state:
    st.session_state.limits = Limits()

if view == "Methodology & help":
    if demo:
        st.info("Use Variance analysis for Harborline, Financial Ratios & Trends for Alder Mill and Journal Entry Testing for a separate practice ledger. Import and provider setup instructions below apply only to local mode.")
    st.subheader("Getting started")
    st.write("Start on Overview. Check both years in Trial Balance, then open Variance Analysis and inspect a flagged account. Review a draft question in AI Audit Assistant. Download the Excel workbook in Audit Workpapers.")
    if demo:
        st.caption("Juniper Forge illustrates validation. The public demo uses fixed samples and offline rules. Keep all edits fictional.")
    with st.expander("Review statements and journals"):
        st.write("Confirm PDF amounts, dates and units before using a statement snapshot. Ratios use adjacent annual averages where required. Load annual trial balances separately in Financial Ratios & Trends. Journal testing works on the full uploaded population. Select the holiday dates, revenue IDs and prior baseline explicitly. Use the new sections to export their own workpapers.")
    with st.expander("Local app only · Import an authorized trial balance"):
        st.write("Open Data Import & Validation. Choose both files together or map one workbook twice. Set year-end dates, check the column preview and confirm account classes. Correct critical errors before activating. Read warnings and download the validation report. Return to the demo to clear the import.")
    with st.expander("Start with the trial balance"):
        st.write("Select a year and check that total debits equal total credits. Equal totals alone cannot reveal missing or misclassified entries.")
    with st.expander("Compare the years"):
        st.write("A normal balance is positive. Credits less debits measure sales, liabilities, equity and contra-assets. Debits less credits measure the other accounts. Change equals 2025 less 2024, divided by the absolute 2024 amount for percentage change.")
        st.write("Two zeroes give 0%. A new balance has no defined growth rate. New balances and sign reversals trigger review. Growth in gross receivables above net sales growth also triggers review. Sales include services and exclude returns.")
    with st.expander("Choose what to investigate"):
        st.write("Both dollar and percentage screens must be met together. The investigation threshold works independently. Planning materiality provides context only. High priority covers reversals or faster receivables growth, Medium covers other investigation amounts and Routine covers the remaining flags.")
    with st.expander("Save your work"):
        st.write("Press Return after editing a threshold. Choose Audit workpapers and download the workbook. Add evidence and conclusions only after review. Save your annotated copy separately.")
    with st.expander("Keyboard and zoom"):
        st.write("Use Tab or Shift+Tab to move, arrow keys to change sections, Space to toggle filters and Return to activate downloads. Use the text views for charts and account rows. On Mac, Command and + enlarges the page.")
    with st.expander("Journal entry indicators"):
        from journals import RULES
        st.write("A journal can meet several rules. Counts refer to distinct IDs. Check source documents and approvals for each selection. Missing inputs disable some tests.")
        st.write(" • ".join(RULES))
    with st.expander("AI limitations and data privacy"):
        st.write("Offline rules work without a key. Connected providers are optional in the full app. Use fictional data only. Cloud requests require an explicit preview and approval. Check all draft suggestions against independent evidence before documenting conclusions.")
    with st.expander("Ratio calculations"):
        from ratios import DEFINITIONS
        for name,(numerator,denominator,unit) in DEFINITIONS.items():
            st.write(f"**{name}** · {numerator} divided by {denominator} · {unit}")
    st.stop()

try:
    frames = load_frames()
    snapshot = build(frames, st.session_state.limits)
except (OSError, ValueError, KeyError, BadZipFile, InvalidFileException, TypeError) as exc:
    st.error("Cannot prepare the analysis. Check both fictional workbooks in data/.")
    st.stop()

for year, frame in zip((2024,2025),frames):
    if frame.Debit.sum() != frame.Credit.sum():
        st.warning(f"{year} is out of balance. Resolve the difference before relying on these results.")

if view=="Overview":
    overview.render(None,demo,snapshot)
elif view == "Trial balance":
    trial_view.render(frames)
elif view == "Variance analysis":
    analysis_view.render(frames)
else:
    st.subheader("Trial balance & variance workbook")
    st.write("Excel workbook  ·  Six worksheets  ·  2024–2025  ·  USD")
    limits = snapshot.limits
    st.text(f"Combined screens  {currency(limits.dollars)} and {limits.percent:g}%\n"
            f"Investigation  {currency(limits.investigation)}    ·    Planning  {currency(limits.planning)}")
    download(snapshot)
    st.success(f"Ready for download. All {len(snapshot.table)} accounts and {len(snapshot.flagged)} flagged movements are included.")
    st.warning(f"Exporting does not complete the equity rollforward • {PENDING}. Obtain the 2024 closing ledger before comparing retained earnings.")
    st.subheader("Workbook index")
    for index, (name, description) in enumerate(zip(TITLES, [
        "Review thresholds, growth indicators and reconciliation results.",
        "Check debits and credits against the source balances.",
        "Trace each movement to both years.",
        "Review exceptions in priority order.",
        "Record responses, evidence, conclusions and reviewer comments in blue cells.",
        "Document closing records and review the opening balance."]), 1):
        with st.container(border=True):
            st.write(f"**WP-{index:02}  ·  {name}**")
            st.caption(description)
    st.caption("Change thresholds in Variance analysis. Each export is a new snapshot. Save your completed copy separately.")
    overview.exports()
