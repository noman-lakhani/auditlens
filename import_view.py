"""Guided import. Draft data and the active snapshot live only in this session."""
from datetime import date
from hashlib import sha256
import pandas as pd
import streamlit as st
from imports import (read_upload,normalize,validate,recognize,CLASSES,SKIP,BOTH,NET,REVERSE)
from custom_analysis import Engagement
from custom_excel import validation_file
from variance import Limits

IMPORT="Data Import & Validation"
TRIAL="Trial balance"
MIME="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def clear_analytics():
    st.session_state.analysis_epoch=st.session_state.get("analysis_epoch",0)+1
    for k in ("financial_source","trend_context","je_context","advanced_draft","pdf_key","pdf_rows"):
        st.session_state.pop(k,None)


def clear_planning():
    clear_analytics()
    st.session_state.pop("planning_session",None)
    for k in list(st.session_state):
        if k.startswith("draft_"):
            del st.session_state[k]


def reset():
    clear_planning()
    for k in list(st.session_state):
        if k.startswith("imp_") or k in ("active","uploads","custom_limits"):
            del st.session_state[k]
    st.session_state["section"]=TRIAL


def activate(draft):
    clear_planning()
    for widget in ("custom_dollar","custom_pct","custom_inv","custom_plan"):
        st.session_state.pop(widget,None)
    st.session_state.active=draft
    st.session_state.custom_limits=Limits()
    st.session_state.section=TRIAL
    for key in list(st.session_state):
        if key.startswith("imp_"):
            del st.session_state[key]


def mapped(label,files,year,default):
    with st.expander(f"{label} • {year}",expanded=True):
        source=st.selectbox(f"{label} file and worksheet",list(files),index=default)
        frame=files[source]
        if frame.attrs.get("problem"):
            raise ValueError(frame.attrs["problem"])
        if frame.empty:
            raise ValueError("Empty worksheet. Select another worksheet or add records.")
        st.caption("Source preview • first 10 rows")
        st.dataframe(frame.head(10),hide_index=True)
        suggested=recognize(frame.columns)
        prefix=f"imp_{year}_{sha256(source.encode()).hexdigest()[:12]}"
        mode=st.selectbox(f"{label} balance format",[BOTH,NET,REVERSE],
                          index=int(suggested["Net"]!=SKIP and SKIP in (suggested["Debit"],suggested["Credit"])),
                          key=prefix+"mode",help="For signed amounts, confirm which side is positive.")
        fields=["Account","Description","Class","Year"]+(["Debit","Credit"] if mode==BOTH else ["Net"])
        mapping={}
        with st.container(horizontal=True):
            for field in fields:
                with st.container(width=235):
                    options=[SKIP,*frame.columns]
                    mapping[field]=st.selectbox(f"{label} • {field}",options,index=options.index(suggested[field]),
                                                 key=prefix+field)
        return source,mapping,mode,frame


def report(result,meta,scope="draft"):
    st.subheader("Validation report")
    if result.critical:
        st.error(f"{result.critical} critical errors. Analysis blocked. Correct the mapping or replace the source.")
    elif result.issues:
        st.warning("Review the warnings before activating the dataset.")
    else:
        st.success("Both balances reconcile. Confirm the classifications to continue.")
    st.text(f"{len(result.issues)-result.critical} warnings   •   {len(result.unmatched)} unmatched IDs")
    st.dataframe(pd.DataFrame(result.metrics),hide_index=True)
    for m in result.metrics:
        st.text(f"{m['Year']} • {m['Reconciliation']} • {m['Valid rows']} valid rows of {m['Records']}\n"
                f"Debit {m['Debits']:,.2f}   Credit {m['Credits']:,.2f}   Difference {m['Difference']:,.2f}")
        st.caption(f"{m['Year']} · {m['Records']-m['Invalid amounts']} rows included in totals · {m['Invalid amounts']} excluded for invalid amounts. Valid rows pass all individual checks.")
    st.caption("Difference equals debits minus credits. Duplicate IDs with numeric balances remain in totals and block analysis. A balanced total does not clear mapping errors. Row numbers count nonempty records after the header.")
    if result.issues:
        query=st.text_input("Search exceptions by account, year or message",key="imp_search_"+scope).casefold()
        shown=[i for i in result.issues if query in str(i).casefold()]
        st.dataframe(pd.DataFrame(shown).astype(str),hide_index=True)
        with st.expander("Read exceptions as text"):
            for i in shown[:100]:
                st.text(f"{i['Severity']} • {i['Year']} • {i['Account']} • {i['Action']}")
            if len(shown)>100:
                st.info("Showing the first 100. Narrow the search or download the report.")
    st.download_button("Download validation report",validation_file(result,meta),"Validation.xlsx",MIME,key="imp_report_"+scope,on_click="ignore")


def render():
    st.info("Only upload data you are authorized to process. Files stay in this local session. Downloads are saved by your browser.")
    st.caption("Upload → Map columns → Validate → Review exceptions → Analyze → Export")
    if "active" in st.session_state:
        e=st.session_state.active
        st.success("Import active. Use Trial balance, Variance analysis or Audit workpapers.")
        st.text("Active company: "+e.company)
        with st.expander("Active validation report"):
            report(e.result,{"Company":e.company,"Reference":e.reference,"Prior":e.sources[0],"Current":e.sources[1],
                             "Dates":" / ".join(map(str,e.dates)),"Currency":e.currency,"Period":e.period,
                             "Industry":e.industry,"Critical":0,"Warnings":len(e.result.issues),"Unmatched":len(e.result.unmatched)},"active")
        st.caption("A new import replaces the active company only when you choose Analyze.")
        if not st.checkbox("Prepare a different company"):
            return
    st.subheader("1. Engagement and source files")
    company=st.text_input("Company name",max_chars=80).strip()
    industry=st.text_input("Industry",max_chars=80).strip()
    period=st.text_input("Reporting period",placeholder="Annual financial statements",max_chars=80).strip()
    reference=st.text_input("Engagement reference",max_chars=40).strip()
    currency=st.text_input("Currency code","USD",max_chars=3,help="Three letters, for example USD, EUR or GBP. No currency conversion.").strip().upper()
    with st.container(horizontal=True):
        dates=tuple(st.date_input(f"{name} fiscal year-end",value=date(year,12,31),min_value=date(1900,1,1),
                                 max_value=date(2100,12,31)) for name,year in [("Prior",2024),("Current",2025)])
    st.caption("Choose one combined file or two source files together. For multi-year rows, map the Year column. Headers belong in row one. Excel balances must be values.")
    uploads=st.file_uploader("Select one or two trial balance files",type=["csv","xlsx"],accept_multiple_files=True,key="imp_files")
    if not uploads:
        st.progress(10,text="Waiting for files")
        return
    if len(uploads)>2 or None in dates or dates[0].year>=dates[1].year:
        st.error("Use one or two files and select different fiscal years in chronological order.")
        return
    if len(currency)!=3 or not currency.isascii() or not currency.isalpha():
        st.error("Enter a three-letter currency code.")
        return
    files={}
    try:
        with st.spinner("Reading local files…"):
            for i,f in enumerate(uploads,1):
                for name,frame in read_upload(f.name,f.getvalue()).items():
                    files[f"{i}. {f.name} / {name}"]=frame
        st.progress(35,text="Preview and confirm mappings")
        st.subheader("2. Map columns")
        st.caption("A dash leaves an optional column unmapped. If Year is omitted, the entire selected worksheet belongs to the chosen year.")
        choices=[mapped("Prior",files,dates[0].year,0),mapped("Current",files,dates[1].year,
                 next((i for i,k in enumerate(files) if k.startswith("2. ")),min(1,len(files)-1)))]
        sources=tuple(c[0] for c in choices)
        if sources[0]==sources[1] and (choices[0][1]["Year"]==SKIP or choices[0][1]["Year"]!=choices[1][1]["Year"]):
            raise ValueError("For a shared worksheet map the same fiscal year column twice, or select separate sheets.")
        periods=[normalize(frame,mapping,mode,dt.year) for (_,mapping,mode,frame),dt in zip(choices,dates)]
        from imports import check_currency
        check_currency([r for group in periods for r in group],currency)
    except ValueError as exc:
        st.error(str(exc))
        return
    st.subheader("3. Confirm account classifications")
    st.caption("Review the source and proposed classes. Assign a class to any unresolved account. A correction applies to that ID in both periods.")
    token=sha256(repr((periods,sources)).encode()).hexdigest()
    overrides=st.session_state.setdefault("imp_overrides_"+token,{})
    result=validate(periods,overrides)
    records=[r for period_rows in result.periods for r in period_rows]
    ids=sorted({r["Account"] for r in records if r["Account"]})
    labels={r["Account"]:r["Description"] for r in records}
    display=lambda c:f"{c} · {labels[c]}"
    query=st.text_input("Search account mappings").casefold()
    st.dataframe(pd.DataFrame([{k:r[k] for k in ("Year","Account","Description","Source","Class")} for r in records
                               if query in (r["Account"]+" "+r["Description"]+" "+r["Source"]).casefold()]),hide_index=True)
    selected=st.multiselect("Account IDs to correct",ids,format_func=display,key="imp_choice_"+token)
    chosen=st.selectbox("Confirmed classification",[SKIP,*CLASSES])
    if st.button("Apply mapping",disabled=not selected):
        for code in selected:
            for dt in dates:
                if chosen==SKIP:
                    overrides.pop((dt.year,code),None)
                else:
                    overrides[dt.year,code]=chosen
        st.rerun()
    st.caption("Choose the dash and apply to restore source classifications. Assets, expenses and contra-revenue normally carry debits. All other listed classes normally carry credits.")
    st.progress(70,text="Validation complete • review results")
    st.subheader("4. Review exceptions")
    meta={"Company":company,"Industry":industry,"Period":period,"Reference":reference,"Currency":currency,
          "Prior":sources[0],"Current":sources[1],"Dates":" / ".join(map(str,dates)),"Critical":result.critical,
          "Warnings":len(result.issues)-result.critical,"Unmatched":len(result.unmatched)}
    report(result,meta)
    if result.critical:
        return
    classes={r["Account"]:r["Class"] for r in records}
    ar=st.multiselect("Gross trade receivables (optional)",[x for x in ids if classes[x]=="Assets"],format_func=display,
                      help="Select only gross trade receivables. Otherwise the growth comparison is unavailable.")
    opening=st.selectbox("Current beginning retained earnings (optional)",[""]+[r["Account"] for r in result.periods[1] if r["Class"]=="Equity"],
                         format_func=lambda x:display(x) if x else "Not identified")
    if not all((company,industry,period,reference)):
        st.warning("Complete the company, industry, reporting period and engagement reference above.")
        return
    draft=Engagement(company,industry,period,dates,currency,reference,sources,result,tuple(ar),opening)
    confirm=st.checkbox("I confirm the sources, periods, account classifications and warnings. Absent accounts use zero only for comparison.",
                        key="imp_confirm_"+sha256(repr(draft).encode()).hexdigest())
    st.progress(100 if confirm else 90,text="Ready to analyze" if confirm else "Confirm the reviewed data")
    st.button("Analyze confirmed data",type="primary",disabled=not confirm,on_click=activate,args=(draft,))
