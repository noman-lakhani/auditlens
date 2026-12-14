import streamlit as st
from interface import sort_rows, search, accessible_rows


def render(frames):
    heading, picker = st.columns([4, 1])
    year = picker.selectbox("Fiscal year", [2025, 2024])
    heading.subheader("Reconciliation")
    heading.caption(f"December 31, {year}  ·  Before closing entries  ·  USD")

    # Read the selected workbook and calculate totals from its account rows.
    table = frames[year - 2024].copy()
    debits = table["Debit"].sum()
    credits = table["Credit"].sum()
    difference = debits - credits

    for column, label, value in zip(st.columns(3), ["Total debits", "Total credits", "Difference"],
                                    [debits, credits, difference]):
        column.metric(label, f"${value:,.0f}", border=True)

    if difference == 0:
        st.success(f"Balanced  ·  Debits equal credits across {len(table)} accounts.")
    else:
        st.error("Out of balance. Review the debit and credit amounts.")

    table["Account"] = table["Account"].astype(str)
    classes={"Assets":1,"Liabilities":2,"Equity":3,"Revenue":4,"Cost of sales":5,"Expenses":6}
    filters=st.multiselect("Account classification",list(classes),placeholder="All classes · totals always include all accounts")
    if filters:
        table=table[table.Account.str[0].isin([str(classes[x]) for x in filters])]
    visible = sort_rows(search(table))
    st.dataframe(visible, hide_index=True, width="stretch", height=535,
                 column_config={
                     "Account name": st.column_config.TextColumn(width="large"),
                     "Debit": st.column_config.NumberColumn("Debit ($)", format="dollar"),
                     "Credit": st.column_config.NumberColumn("Credit ($)", format="dollar"),
                 })
    st.caption("Equal totals confirm arithmetic balance only. Missing or misclassified entries can still exist.")
    accessible_rows(visible)
