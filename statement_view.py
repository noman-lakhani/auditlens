import hashlib
import re
from pathlib import Path
import pandas as pd
import altair as alt
import streamlit as st
from financials import LABELS,INDEX,extract,confirm,reconcile,trial_rows,trial_data
from imports import SKIP,NET,BOTH,REVERSE,read_upload,key,recognize
from ratios import calculate,movements,endpoints,DEFINITIONS
from analytics_excel import report,fields
from import_view import MIME


def store(data,currency,trace,kind):
    st.session_state.pop("advanced_draft",None)
    st.session_state.financial_source=(data,currency,trace,kind)
    st.session_state.pop("trend_context",None)


def checks(data,cc,trace):
    rows=reconcile(data)
    st.subheader("Reconciliation checks")
    if any(r["Result"]=="Failed" for r in rows):
        st.warning("One or more differences require investigation. No figures were adjusted. Correct the review before ratio analysis.")
    st.dataframe(rows,hide_index=True)
    st.download_button("Export reconciliation and source references",
                       report({"Source figures":trace,"Checks":rows}),"Statement_checks.xlsx",MIME,on_click="ignore")
    return not any(r["Result"]=="Failed" for r in rows)


def statements():
    st.info("Use an authorized text PDF. Review every amount before calculation. Statements remain separate from trial balances.")
    demo=st.session_state.get("fictional_only",False)
    if demo:
        st.caption("Alder Mill · Fictional comparative statements · Separate from Harborline")
        from showcase import EXAMPLES,sample
        uploaded=sample(EXAMPLES/"Alder_Financial_Statements.pdf")
        st.download_button("Read the fictional source PDF",uploaded.getvalue(),uploaded.name,"application/pdf")
    else:
        uploaded=st.file_uploader("Annual financial statements • PDF",type=["pdf"],key="pdf_source_"+str(st.session_state.get("analysis_epoch",0)))
    if not uploaded:
        st.session_state.pop("pdf_rows",None)
        st.session_state.pop("pdf_key",None)
        st.caption("Use the included two-year PDF for practice. Scans are not converted with OCR.")
        return
    token=hashlib.sha256(uploaded.getvalue()+uploaded.name.encode()).hexdigest()
    try:
        if st.session_state.get("pdf_key")!=token:
            with st.spinner("Reading text and period headings locally…"):
                st.session_state.pdf_rows=extract(uploaded.getvalue(),uploaded.name)
                st.session_state.pdf_key=token
        rows,missing=st.session_state.pdf_rows
        if missing:
            st.warning("No recognized rows on pages "+", ".join(map(str,missing))+". Review the originals. Image-only pages cannot be read.")
        st.subheader("Review proposed figures")
        st.caption("1 · Check each year and amount    /    2 · Compare the original text    /    3 · Confirm below the table")
        st.caption("Open source details for the original page and headings. Deselect uncertain or repeated lines. Use positive cost and expense amounts and signed cash flows. Missing amounts remain excluded unless you supply and confirm them.")
        with st.expander("Resolve missing currency or scale"):
            cc=st.text_input("Currency for unresolved symbols only • leave blank if unknown",max_chars=3).upper().strip()
            unit=st.selectbox("Scale for unspecified rows only",[None,1,1000,1000000],format_func=lambda x:"Unspecified" if x is None else f"{x:,}")
        df=pd.DataFrame(rows)
        df["Amount"]=pd.to_numeric(df.Amount,errors="coerce").astype(float)
        df["Multiplier"]=pd.to_numeric(df.Multiplier,errors="coerce").fillna(unit if unit else float("nan")).astype(float)
        if cc:
            df.loc[df.Currency.isin(["","$"]),"Currency"]=cc
        st.caption("Each row represents one item in one year. Compare the source below before confirming. Tick Include to select a row for review.")
        columns=["Include","Year","Amount","Item","Currency","Multiplier","Page"]
        edits=st.data_editor(df[columns],key="review_"+token+"_"+cc+str(unit),hide_index=True,
            disabled=["Page"],width="stretch",height=310,
            column_order=columns,
            column_config={"Item":st.column_config.SelectboxColumn(options=list(LABELS),width="medium",required=True),
                           "Year":st.column_config.TextColumn("Fiscal year"),
                           "Multiplier":st.column_config.NumberColumn(format="%.0f"),
                           "Amount":st.column_config.NumberColumn(format="%.2f")})
        reviewed=df.copy()
        reviewed[columns]=edits
        duplicates=reviewed[reviewed.Include==True].duplicated(["Item","Year"],keep=False)
        if duplicates.any():
            st.warning("Repeated item and year. Review each source occurrence and exclude or correct conflicting rows. Nothing has been removed.")
        with st.expander("Source details by item · original text and period headings",expanded=True):
            item=st.selectbox("Review item",list(dict.fromkeys(reviewed["Item"])))
            for row in reviewed[reviewed.Item==item].to_dict("records"):
                st.text(f"{row['File']} · {row['Period header']} · {row['Original label']} · {row['Status']} · Page {row['Page']} • {row['Source text']} • {row['Year']} • {row['Amount']} {row['Currency']} × {row['Multiplier']}")
        st.subheader("Confirm selected figures")
        st.caption(f"{reviewed.Include.sum()} selected of {len(reviewed)} · {reviewed.Amount.isna().sum()} missing amounts · No automatic confirmation")
        st.caption("Only included rows enter the analysis. A missing line never means zero. Verify period headings, currency, units and whether all relevant operating and cash flow components are present.")
        digest=hashlib.sha256((token+repr(reviewed.to_dict("records"))).encode()).hexdigest()
        approved=st.checkbox("I reviewed the source and confirm the included annual amounts, periods, units and currency.",key="approve_"+digest)
        if not approved:
            st.info("Proposals only · Confirm to run reconciliation. Existing activated snapshots stay separate until replaced.")
            return
        data,currency,trace=confirm(reviewed.to_dict("records"),approved)
        st.success(f"{len(trace)} confirmed figures • {currency} • {sorted(data)}")
        if checks(data,currency,trace):
            if st.button("Use confirmed PDF for ratios and trends",type="primary"):
                store(data,currency,trace,"Reviewed PDF")
                st.success("Confirmed snapshot ready. Select Financial Ratios & Trends.")
    except ValueError as exc:
        st.error(str(exc))


def multiyear():
    st.caption("Combine annual trial balances with recognized headers and standard classifications. Use the same currency and fiscal year-end. This import is separate from the two-year company.")
    uploads=st.file_uploader("Annual Excel or CSV balances",["xlsx","csv"],accept_multiple_files=True,key="annual_source_"+str(st.session_state.get("analysis_epoch",0)))
    if not uploads:
        return
    if len(uploads)>10 or sum(f.size for f in uploads)>20000000:
        st.error("Use at most ten files totaling 20 MB.")
        return
    selected=[]
    for i,f in enumerate(uploads):
        sheets=read_upload(f.name,f.getvalue())
        tabs=st.multiselect("Include worksheets • "+f.name,list(sheets),default=list(sheets),key=f"tabs{i}")
        for tab in tabs:
            df=sheets[tab]
            name=f"{i+1}. {f.name} / {tab}"
            st.text(name)
            m=recognize(df.columns)
            year=None
            if m["Year"]==SKIP:
                years=re.findall(r"(?:19|20)[0-9]{2}",tab) or re.findall(r"(?:19|20)[0-9]{2}",f.name)
                year=st.text_input("Fiscal year",years[-1] if years else "",key="year"+name)
                if not year:
                    raise ValueError("Assign a four-digit year to every selected worksheet.")
            mode=st.selectbox("Amount format",[BOTH,NET,REVERSE],index=int(m["Net"]!=SKIP and m["Debit"]==SKIP),key="mode"+name)
            selected.append((name,df,year,mode))
    if not selected:
        raise ValueError("Select the worksheets to analyze.")
    if len(selected)>10:
        raise ValueError("Choose at most ten annual worksheets.")
    periods=trial_rows(selected)
    rows={r["Account"]:r for rr in periods.values() for r in rr}
    mapped=[]
    for code,r in rows.items():
        kind=r["Class"]
        proposed=INDEX.get(key(r["Description"]),SKIP)
        if kind in ("Revenue","Contra-revenue"):
            proposed="Revenue"
        if kind=="Contra-assets":
            proposed=SKIP
        mapped.append({"Account":code,"Description":r["Description"],"Class":kind,"Category":proposed})
    st.caption("Confirm each proposed line. A dash keeps the individual account only. Multiple accounts can feed one category. Contra amounts reduce their mapped category. Never combine a subtotal with its components.")
    mapped=st.data_editor(pd.DataFrame(mapped),disabled=["Account","Description","Class"],hide_index=True,
                          column_config={"Category":st.column_config.SelectboxColumn(options=[SKIP,*LABELS],required=True)})
    preclosing=st.checkbox("Derive class totals from complete pre-closing annual trial balances")
    if preclosing:
        st.caption("Class totals replace mapped totals for assets, liabilities, revenue, expenses, profit and equity including earnings. Confirm complete COGS and operating expenses before deriving gross and operating profit.")
    assets={code:r["Description"] for code,r in rows.items() if r["Class"] in ("Assets","Contra-assets")}
    current_ids=st.multiselect("Optional • confirm all current asset IDs including related allowances",list(assets),
                               format_func=lambda code:code+" • "+assets[code])
    cc=st.text_input("Shared three-letter currency","USD",max_chars=3).upper()
    from imports import check_currency
    check_currency([r for group in periods.values() for r in group],cc)
    if not re.fullmatch("[A-Z]{3}",cc):
        raise ValueError("Enter a valid currency code.")
    st.text(f"Balanced source years: {sorted(periods)}")
    token=hashlib.sha256((repr(periods)+mapped.to_json()+cc+str(preclosing)+repr(current_ids)).encode()).hexdigest()
    if st.checkbox("I confirm the periods, mappings, comparable scope and shared currency.",key=token):
        data,trace=trial_data(periods,dict(zip(mapped.Account,mapped.Category)),preclosing,current_ids)
        if checks(data,cc,trace) and st.button("Use these annual balances",type="primary"):
            store(data,cc,trace,"Annual trial balances"+(" • pre-closing class totals" if preclosing else " • mapped lines"))
            st.success("Trend data activated.")


def chart(rows,unit):
    if not rows:
        return
    df=pd.DataFrame(rows)
    if df.Value.notna().any():
        # Split a series at missing years instead of drawing a continuous history.
        df=df.dropna(subset=["Value"]).copy()
        df["Segment"]=df.groupby("Series").Year.transform(lambda y:y.diff().ne(1).cumsum())
        series=alt.Chart(df).mark_line(point=True,strokeWidth=2.5).encode(detail="Segment:N",
                 x=alt.X("Year:O",scale=alt.Scale(domain=sorted({r["Year"] for r in rows})),title="Fiscal year",axis=alt.Axis(labelAngle=0)),y=alt.Y("Value:Q",title=unit,axis=alt.Axis(format="~s")),
                 color=alt.Color("Series:N",scale=alt.Scale(range=["#1d4ed8","#b45309","#047857","#7437aa","#b91c1c","#334155","#0e7490","#89512c","#7c2855","#455c16","#394892","#00615a"]),legend=alt.Legend(orient="bottom",columns=1)),tooltip=["Series","Year:O",alt.Tooltip("Value:Q",format=",.4f"),"Change:Q","YoY %:Q","Screen"])
        st.altair_chart(series.properties(height=290+26*df.Series.nunique()),width="stretch")
    st.dataframe(pd.DataFrame(rows),hide_index=True,column_config={k:st.column_config.NumberColumn(format="%.4f" if unit in ("x","%","days") else "%.2f") for k in ("Value","Prior","Change","YoY %")})


def trends():
    if st.session_state.get("fictional_only"):
        from showcase import annual
        if "financial_source" not in st.session_state:
            store(*annual())
        elif st.session_state.financial_source[-1]=="Reviewed PDF":
            if st.button("Show Alder Mill’s three-year trial balances"):
                store(*annual())
    else:
        with st.expander("Add multi-year trial balances"):
            try:
                multiyear()
            except ValueError as exc:
                st.error(str(exc))
    source=st.session_state.get("financial_source")
    if not source:
        st.info("Confirm a financial statement PDF or add annual trial balances above. No demo or company data are mixed in.")
        return
    data,cc,trace,kind=source
    refs=sorted({r["File"] for r in trace})
    st.text(f"Active snapshot • {kind} • {cc}\n"+", ".join(refs))
    st.caption("Only explicitly activated snapshots are used. Blank values are unavailable. Select consecutive years to compute year-over-year changes.")
    st.session_state.pop("trend_context",None)
    years=sorted(st.multiselect("Annual periods",sorted(data),default=sorted(data)))
    if not years:
        st.info('Select at least one annual period.')
        return
    threshold=st.number_input("Flag absolute year-over-year changes at or above (%)",0.0,value=20.0)
    all_fields=sorted(set().union(*[set(data[y]) for y in years]))
    preferred=[x for x in ("Revenue","Net income","Total expenses","Operating expenses","Total assets","Total liabilities") if x in all_fields]
    chosen=st.multiselect("Compare statement lines or GL accounts",all_fields,default=preferred or all_fields[:3],max_selections=12)
    ratios,details=calculate(data)
    trends_all=movements(data,all_fields,years,threshold)
    ratios_all=movements(ratios,list(DEFINITIONS),years,threshold,True)
    periods=list(endpoints(data,all_fields,years))
    if any("Gap" in r["Coverage"] for r in periods):
        st.warning("Some series have missing or excluded years. Endpoint growth does not imply continuous coverage.")
    st.subheader("Financial trends")
    st.caption("Use the series selector to isolate smaller lines. Gaps break the line. Tables retain missing periods and signed values.")
    chart([r for r in trends_all if r["Series"] in chosen],cc)
    st.dataframe([r for r in periods if r["Series"] in chosen],hide_index=True)
    st.subheader("Financial ratios")
    st.caption("Negative denominators are excluded. Negative earnings remain visible when the base is positive.")
    st.caption("Averages require the previous fiscal year, including when that year is hidden. Percentage ratio changes are percentage points. YoY % measures relative change. Day metrics use 365 days.")
    from design import ratio_cards
    groups={"Liquidity":(0,3),"Profitability":(3,8),"Efficiency":(8,12),"Leverage":(12,15)}
    category=st.segmented_control("Ratio group",list(groups),default="Liquidity")
    if category:
        start,end=groups[category]
        ratio_cards(ratios[max(years)],list(DEFINITIONS)[start:end],max(years))
    available=[k for k in DEFINITIONS if any(k in ratios[y] for y in years)]
    if available:
        selected=st.selectbox("Ratio trend",available)
        chart([r for r in ratios_all if r["Series"]==selected],DEFINITIONS[selected][2])
    else:
        st.info("No ratios have sufficient inputs. See the missing-input table below.")
    st.dataframe(ratios_all,hide_index=True,column_config={key:st.column_config.NumberColumn(format="%.4f") for key in ("Value","Prior","Change","YoY %")})
    with st.expander("Read selected trends as text"):
        for r in [r for r in trends_all if r["Series"] in chosen]+ratios_all:
            value="unavailable" if r["Value"] is None else f"{r['Value']:,.4f}"
            st.text(f"{r['Year']} • {r['Series']} • {value} {r['Unit']} • {r['Screen']}")
    with st.expander("Definitions, periods and missing inputs"):
        st.dataframe(details,hide_index=True)
        st.caption("Each result equals numerator divided by denominator times scale. Compare similar accounting policies, industries and reporting periods only.")
    observations=[r for r in trends_all+ratios_all if r["Screen"] in ("Sign reversal","From zero","Threshold met")]
    st.text(f"{len(observations)} movements require attention under the selected rules. They do not establish an error.")
    if observations:
        st.dataframe(observations,hide_index=True)
    st.session_state.trend_context=(trends_all,ratios_all,cc,trace,threshold)
    st.download_button("Export trend analysis",report({"Scope":fields({"Type":kind,"Currency":cc,"Years":years,"Screen %":threshold,
                "Basis":"Full series for selected years. Supporting source rows and definitions include prior inputs."}),
                "Annual changes":trends_all,"Growth":periods,"Ratios":ratios_all,"Definitions":details,
                "Reconciliation":reconcile(data),"Source details":trace}),"Financial_trends.xlsx",MIME,on_click="ignore")
