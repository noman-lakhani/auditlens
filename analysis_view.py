import altair as alt
import pandas as pd
import streamlit as st

from engagement import build, Limits
from interface import sort_rows, download, search, accessible_rows, currency


def render(frames):
    st.caption("2025 vs. 2024  ·  Year ended December 31  ·  USD")
    defaults = st.session_state.limits
    with st.expander("Thresholds & planning materiality"):
        a,b,c,d=st.columns(4)
    limits = Limits(
        a.number_input("Dollar screen ($)", 0, value=defaults.dollars, step=1000, key="dollar",
                       help="Minimum absolute change for the combined screen."),
        b.number_input("Percentage screen (%)", 0.0, value=float(defaults.percent), step=1.0, key="percent",
                       help="Minimum relative movement for the combined screen."),
        c.number_input("Investigation threshold ($)", 1, value=defaults.investigation, step=1000, key="investigate",
                       help="Any movement of this size triggers review by itself."),
        d.number_input("Planning materiality ($)", 1, value=defaults.planning, step=5000, key="planning",
                       help="Statement-level benchmark. It does not set review priority."))
    snapshot = build(frames, limits)
    st.session_state.limits = limits
    table, rates, risk, flagged = snapshot.table, snapshot.rates, snapshot.risk, snapshot.flagged
    download(snapshot)
    st.caption("Flag a movement if it meets both screens or reaches the investigation threshold. "
               "Sign reversals, new balances and faster receivables growth also trigger review. "
               "Planning materiality is shown separately and never triggers a flag.")
    # Let whole cards wrap before shrinking or clipping the dollar value.
    with st.container(horizontal=True, key="variance_totals"):
        for label, value in (
            ("Accounts", len(table)),
            ("Flagged", len(flagged)),
            ("At planning level", int(table["At planning level"].sum())),
            ("Largest movement", f"${table['Change ($)'].abs().max():,.0f}"),
        ):
            with st.container(width=218):
                st.metric(label, value, border=True)
    if None in rates:
        st.info("Growth comparison unavailable. Check for zero or negative starting balances or negative ending balances.")
    else:
        message = f"Gross receivables {rates[0]:+.2f}%  ·  Net revenue {rates[1]:+.2f}%"
        if risk:
            st.warning(message + "  ·  Receivables grew faster. Check collection delays and year-end sales cutoff.")
        else:
            st.info(message + "  ·  Receivables growth did not exceed revenue growth.")

    left, right = st.columns([3, 2])
    left.subheader("Largest dollar movements")
    top = table.sort_values("Change ($)", key=lambda s: s.abs(), ascending=False).head(8)
    chart = alt.Chart(top).mark_bar(cornerRadiusEnd=4).encode(
        y=alt.Y("Account name:N", sort=top["Account name"].tolist(), axis=alt.Axis(labelLimit=190), title=None),
        x=alt.X("Change ($):Q", axis=alt.Axis(format="$~s",tickCount=4), title=None),
        color=alt.condition(alt.datum["Change ($)"] < 0, alt.value("#BB572D"), alt.value("#2563EB")),
        tooltip=["Account name:N", alt.Tooltip("Change ($):Q", format="$,.0f")])
    left.altair_chart(chart.properties(height=240), width="stretch")
    if None not in rates:
        right.subheader("Growth comparison")
        growth_data = pd.DataFrame({"Measure": ["Receivables", "Net revenue"], "Growth": rates})
        bars = alt.Chart(growth_data).mark_bar(size=64, color="#0F766E").encode(
            x=alt.X("Measure:N", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Growth:Q", title="Growth (%)"),
            tooltip=["Measure:N", alt.Tooltip("Growth:Q", format=".2f")])
        right.altair_chart(bars.properties(height=240), width="stretch")
    left.caption("Left of zero indicates a decrease. Right indicates an increase. Hover for dollars.")
    with st.expander("Chart data in text"):
        for _, r in top.iterrows():
            st.text(f"{r['Account name']}  ·  {currency(r['Change ($)'])}")
        if None not in rates:
            st.text(message)
    st.subheader("Account comparison")
    with st.expander("How to read the numbers"):
        st.write("Normal balances appear positive. For credit accounts such as sales and accumulated "
                 "depreciation, we subtract debits from credits. For debit accounts, including sales "
                 "returns, we subtract credits from debits. A negative amount means the opposite side.")
        st.write("Change = 2025 less 2024. Divide by the absolute 2024 balance for the percentage. "
                 "A dash means growth from zero is undefined. Two zero balances show 0%. "
                 "Screens use absolute changes before rounding. Net revenue is product sales plus "
                 "service revenue less sales returns. Gross receivables exclude the allowance.")
        st.write("Planning materiality gives context for the statements as a whole. The checkbox column "
                 "compares movement size to that benchmark. A movement is not a measured misstatement.")
    st.caption("Preliminary priority sets the order of follow-up. High covers sign reversals or faster "
               "receivables growth. Medium covers other movements at the investigation threshold or above. "
               "Routine covers remaining flags. The highest applicable priority wins.")
    only = st.checkbox("Show flagged accounts only")
    visible = sort_rows(search(flagged if only else table))
    st.caption("Use Sort displayed accounts or select a column heading. Open the text view below for full reasons.")
    st.dataframe(visible.drop(columns=["Inquiry", "Review"]), hide_index=True, width="stretch",
                 column_config={"Change (%)": st.column_config.NumberColumn(format="%.2f%%"),
                                **{k: st.column_config.NumberColumn(format="dollar")
                                   for k in ["2024", "2025", "Change ($)"]}})
    accessible_rows(visible)
    st.subheader("Preliminary audit inquiries")
    st.caption("Rule-based questions for follow-up. Flags do not establish errors.")
    for _, row in flagged.iterrows():
        with st.expander(f"{row.Priority}  ·  {row['Account']}  ·  {row['Account name']}"):
            st.markdown("**Why flagged**")
            st.text(row.Reason)
            st.markdown("**Suggested inquiry**")
            st.write(row.Inquiry)
    if flagged.empty:
        st.info("No accounts meet the current review rules.")
