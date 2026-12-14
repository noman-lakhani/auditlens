import altair as alt
import pandas as pd
import streamlit as st
from custom_analysis import analyze
from custom_excel import custom_export
from import_view import MIME,TRIAL
from interface import sort_rows,search
from variance import Limits


def download(e,limits):
    with st.spinner("Building the company workbook…"):
        st.download_button("Export Audit Workpapers",custom_export(e,limits),
                           f"AuditLens_Workpapers_{e.years[1]}.xlsx",MIME,type="primary",on_click="ignore")


def controls(e):
    l=st.session_state.custom_limits
    with st.expander("Thresholds & planning materiality"):
        a,b,c,d=st.columns(4)
    unit=e.currency
    limits=Limits(a.number_input(f"Amount screen ({unit})",0,value=l.dollars,step=1000,key="custom_dollar"),
                  b.number_input("Percentage screen (%)",0.0,value=float(l.percent),key="custom_pct"),
                  c.number_input(f"Investigation ({unit})",1,value=l.investigation,step=1000,key="custom_inv"),
                  d.number_input(f"Planning materiality ({unit})",1,value=l.planning,step=5000,key="custom_plan"))
    st.session_state.custom_limits=limits
    st.caption("The two screens together or the investigation threshold alone trigger review. A new nonzero balance, sign reversal or faster receivables growth also triggers review. Planning materiality provides context only.")
    return limits


def grid(rows,money,extra=None):
    display=sort_rows(search(rows))
    st.dataframe(display,hide_index=True,column_config={
        **{k:st.column_config.NumberColumn(format="%.2f") for k in money},**(extra or {})})
    with st.expander("Text view of displayed accounts"):
        for row in display.head(100).to_dict("records"):
            st.text("  ·  ".join(f"{k} {v if pd.notna(v) else 'undefined'}" for k,v in row.items()))
        if len(display)>100:
            st.info("First 100 rows shown in text. Narrow the search for other accounts.")


def render(e,view):
    st.text(f"{e.company}  /  {e.industry}  /  {e.reference}\n{e.period}  •  {e.dates[0]} → {e.dates[1]}  •  {e.currency}")
    if e.result.issues:
        st.warning(f"{len(e.result.issues)} warnings • {len(e.result.unmatched)} unmatched accounts. Absent accounts use zero only for comparison. See Data Import & Validation for details.")
    if view==TRIAL:
        year=st.selectbox("Fiscal year",list(reversed(e.years)))
        i=e.years.index(year)
        st.text(e.sources[i])
        rows=pd.DataFrame(e.result.periods[i])[["Account","Description","Class","Debit","Credit"]].rename(columns={"Description":"Account name"})
        d,c=rows.Debit.sum(),rows.Credit.sum()
        with st.container(horizontal=True):
            for label,value in [("Total debits",d),("Total credits",c),("Difference",d-c)]:
                st.metric(label,e.money(value),border=True,width=300)
        st.success(f"Balanced • {len(rows)} accounts")
        rows[["Debit","Credit"]]=rows[["Debit","Credit"]]/100
        selected=st.multiselect("Account classification",sorted(rows.Class.unique()),placeholder="All classes · totals include all accounts")
        grid(rows[rows.Class.isin(selected)] if selected else rows,["Debit","Credit"])
        return
    limits=controls(e) if view=="Variance analysis" else st.session_state.custom_limits
    table,rates,risk=analyze(e,limits)
    flagged=table[table.Reason!=""].sort_values("Priority",kind="stable")
    download(e,limits)
    if view=="Audit workpapers":
        st.text(f"Combined screens {e.money(limits.dollars*100)} and {limits.percent:g}%\nInvestigation {e.money(limits.investigation*100)} • Planning {e.money(limits.planning*100)}")
        for source in e.sources:
            st.text(source)
        st.success(f"Six sheets • {len(table)} accounts • {len(flagged)} preliminary inquiries.")
        st.warning("Equity check pending. Verified closing records are required.")
        st.write("Enter responses and conclusions in the blue fields of your downloaded copy. Save it separately.")
        return
    with st.container(horizontal=True):
        for key,value in [("Accounts",len(table)),("Flagged",len(flagged)),("At planning level",int(table.Planning.sum())),
                          ("Largest movement",e.money(table.Change.abs().max()))]:
            st.metric(key,value,border=True,width=255)
    if None in rates:
        st.info("Growth comparison unavailable. Identify gross receivables and check that both bases are positive and ending balances are nonnegative.")
    else:
        message=f"Gross receivables {rates[0]:+.2f}% • Net revenue {rates[1]:+.2f}%"
        (st.warning if risk else st.info)(message+(" • Review collection delays and sales cutoff." if risk else " • No trigger."))
        st.bar_chart(pd.DataFrame({"Growth (%)":rates},index=["Gross receivables","Net revenue"]))
    st.subheader("Largest movements by amount")
    top=table.sort_values("Change",key=lambda x:x.abs(),ascending=False).head(8).copy()
    top["Movement"]=top.Change/100
    top["Label"]=top.Account+" · "+top.Description
    chart=alt.Chart(top).mark_bar(color="#006A65").encode(
        x=alt.X("Movement:Q",title=e.currency),y=alt.Y("Label:N",title=None,axis=alt.Axis(labelLimit=200),sort=top.Label.tolist()),
        tooltip=["Label:N",alt.Tooltip("Movement:Q",format=",.2f")])
    st.altair_chart(chart,width="stretch")
    with st.expander("Chart data in text"):
        for r in top.itertuples():
            st.text(f"{r.Label}  {e.money(r.Change)}")
    st.subheader("Account comparison")
    st.caption("High covers reversals and faster receivables growth. Medium covers other investigation movements. Routine covers remaining flags. A blank percentage means growth from zero.")
    only=st.checkbox("Show flagged accounts only")
    rows=(flagged if only else table).drop(columns="Inquiry").copy()
    rows[["Prior","Current","Change"]]=rows[["Prior","Current","Change"]]/100
    y,z=map(str,e.years)
    rows=rows.rename(columns={"Description":"Account name","Prior":y,"Current":z})
    grid(rows,[y,z,"Change"],{"Percent":st.column_config.NumberColumn(format="%.2f%%")})
    st.subheader("Preliminary audit inquiries")
    if flagged.empty:
        st.info("No accounts meet the current review rules.")
    else:
        options=list(flagged.Account)
        code=st.selectbox("Select a flagged account",options,format_func=lambda x:"Account "+x)
        r=flagged[flagged.Account==code].iloc[0]
        st.text(f"{r.Description} • {r.Priority}\n{r.Reason}\n{r.Inquiry}")
