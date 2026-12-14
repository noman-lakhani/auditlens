"""Native Streamlit controls shared across the four views."""
import streamlit as st
from workpapers import export


def download(snapshot):
    with st.spinner("Preparing six Excel worksheets…"):
        payload = export(snapshot)
    st.download_button("Export Audit Workpapers", payload,
                       file_name="AuditLens_Workpapers_2025.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                       type="primary", on_click="ignore",
                       help="Download the full analysis using the current thresholds. Search filters only affect the screen.")


def search(table):
    term = st.text_input("Find an account", placeholder="Account number or name", key="find_trial" if "Debit" in table else "find_variance").strip()
    result = table[table.Account.astype(str).str.contains(term, regex=False) |
                   table["Account name"].str.contains(term, case=False, regex=False)]
    if result.empty:
        st.info("No matching accounts. Clear the search or change the filter.")
    return result


def currency(value):
    return f"-${abs(value):,.0f}" if value < 0 else f"${value:,.0f}"


def accessible_rows(table):
    with st.expander("Text view of displayed accounts"):
        for _, r in table.iterrows():
            if "Debit" in table:
                text = f"Debit {currency(r.Debit)}. Credit {currency(r.Credit)}."
            else:
                pct = r["Change (%)"]
                rate = "undefined from zero" if pct != pct else f"{pct:+.2f}%"
                text = (f"2024 {currency(r['2024'])}. 2025 {currency(r['2025'])}. "
                        f"Change {currency(r['Change ($)'])} ({rate}). Priority {r.Priority}. {r.Reason}")
            st.text(f"{r.Account}  {r['Account name']}  ·  {text}")


def sort_rows(table):
    """Keyboard alternative to the interactive grid's column headers."""
    columns = [c for c in table if c not in ("Inquiry", "Review","Reason")]
    with st.expander("Sort displayed accounts"):
        field = st.selectbox("Sort by", ["Default order", *columns], key="sort_"+columns[-1])
        direction = st.selectbox("Direction", ["Ascending", "Descending"],key="direction_"+columns[-1])
    if field == "Default order":
        return table
    return table.sort_values(field, ascending=direction == "Ascending", kind="stable")
