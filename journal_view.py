from datetime import date
from collections import Counter
import streamlit as st
import pandas as pd
from imports import read_upload,SKIP
from journals import guess,parse,REQUIRED,RULES,test_entries,counts,population,iso
from analytics_excel import journal_report
from import_view import MIME


def ledger(label):
    if st.session_state.get("fictional_only"):
        from showcase import EXAMPLES,sample
        name="Historical_baseline.csv" if label=="Historical baseline" else "Journal_population.csv"
        f=sample(EXAMPLES/name)
        st.caption("Fictional ledger • "+name)
    else:
        f=st.file_uploader(label,type=["xlsx","csv"],key="je_"+label+str(st.session_state.get("analysis_epoch",0)))
    if not f:
        return None
    files=read_upload(f.name,f.getvalue())
    selected=st.selectbox(label+" worksheet",list(files))
    df=files[selected]
    if df.empty:
        raise ValueError("Choose a populated ledger with one header row.")
    with st.expander(label+" • preview and map columns",expanded=not st.session_state.get("fictional_only")):
        st.dataframe(df.head(5),hide_index=True)
        options=[SKIP,*df.columns]
        mapping={}
        with st.container(horizontal=True):
            for k,v in guess(df.columns).items():
                with st.container(width=215):
                    mapping[k]=st.selectbox(k+(" *" if k in REQUIRED else ""),options,index=options.index(v),
                                            key=f"je_{label}_{k}_{selected}_{v}")
    entries,errors=parse(df,mapping)
    if errors:
        st.error("Invalid lines. Testing is blocked to avoid dropping part of an entry. Correct the listed source rows.")
        st.dataframe(errors,hide_index=True)
        return None
    return entries,f.name+" / "+selected,mapping


def render():
    demo=st.session_state.get("fictional_only",False)
    if demo:
        st.info("Fictional ledger • Compare J03 and J04. The duplicate test checks posting dates, accounts and line amounts across different IDs.")
    st.caption("Local, standalone ledger • Use authorized data only. Map starred fields. Keep each ID unique to one journal. Dates use YYYY-MM-DD or MM/DD/YYYY.")
    st.session_state.pop("je_context",None)
    st.session_state.pop("advanced_draft",None)
    try:
        source=ledger("Journal population")
        if not source:
            return
        entries,ref,mapping=source
        if any(len({line["Posting date"] for line in lines})>1 for lines in entries.values()):
            st.warning("A journal ID spans posting dates. Confirm IDs were not reused. All lines with the same ID are grouped together.")
        codes=sorted({r["Account"] for lines in entries.values() for r in lines})
        all_dates=[r["Posting date"] for lines in entries.values() for r in lines]
        with st.expander("Configure indicators & thresholds"):
            st.subheader("Review rules")
            st.caption("Amounts use the larger entry side. Unbalanced IDs remain visible even if their indicator is disabled. A flag is a reason to investigate, not a finding.")
            enabled=st.multiselect("Enabled indicators",list(RULES),default=list(RULES))
            end=st.date_input("Period-end",date(max(all_dates).year,12,31))
            if not end:
                return
            with st.container(horizontal=True):
                window=st.number_input("Days on either side",0,365,3,width=225)
                threshold=st.number_input("Amount above",0,value=25000,width=225)
                round_min=st.number_input("Round amount minimum",1,value=10000,width=225)
                multiple=st.number_input("Round multiple",1,value=1000,width=225)
            revenue=st.multiselect("Confirmed revenue account IDs",codes,default=["400"] if demo and "400" in codes else [])
            pair=st.multiselect("Unusual account pair • select two",codes,max_selections=2)
            if len(pair)==1:
                st.info("Choose a second account to enable the pair test.")
            calendar=st.selectbox("Holiday calendar",["None","Custom closure dates"])
            holidays=[]
            if calendar!="None":
                text=st.text_input("Holiday dates separated by commas",placeholder="2025-12-25, 2025-01-01")
                try:
                    holidays=[iso(x.strip()) for x in text.split(",") if x.strip()]
                except ValueError:
                    raise ValueError("Check custom holiday dates. Use YYYY-MM-DD.") from None
            history=None
            history_ref="No baseline"
            minimum,rare=20,1
            if st.checkbox("Supply an earlier comparison ledger"):
                prior=ledger("Historical baseline")
                if prior:
                    history,history_ref,baseline_map=prior
                    minimum=st.number_input("Minimum prior journal IDs",5,5000,20)
                    rare=st.number_input("Rare • maximum prior IDs",0,minimum-1,1)
                    if any(r["Posting date"]>=min(all_dates) for lines in history.values() for r in lines) or any(
                        sum(r["Debit"]-r["Credit"] for r in lines) for lines in history.values()):
                        raise ValueError("Baseline must be balanced and precede the current population.")
                    if len(history)<minimum:
                        st.warning("Historical population is below the minimum. Frequency checks are unavailable.")
            users_ok=bool(history and len(history)>=minimum and all(r["Preparer"] for lines in history.values() for r in lines)
                          and all(r["Preparer"] for lines in entries.values() for r in lines))
            if users_ok:
                users_ok=st.checkbox("Preparer IDs are reliable and comparable between ledgers")
            unavailable=[]
            if not users_ok:
                unavailable.append("Unusual preparer")
            if not history or len(history)<minimum:
                unavailable.append("Rare account")
            if not holidays:
                unavailable.append("Holiday")
            if not revenue:
                unavailable.append("Revenue cutoff")
            if len(pair)!=2:
                unavailable.append("Account pair")
            if not any(r["Source"] for lines in entries.values() for r in lines):
                unavailable.append("Manual")
            if any(not r["Source"] for lines in entries.values() for r in lines) and "Manual" not in unavailable:
                st.warning("Source is missing for some lines. Manual-entry coverage is incomplete.")
            if unavailable:
                st.info("Unavailable without additional inputs • "+", ".join(unavailable))
            p=dict(enabled=[x for x in enabled if x not in unavailable],end=end,window=window,threshold=threshold,
                   round_min=round_min,multiple=multiple,holidays=holidays,revenue=revenue,pair=pair,minimum=minimum,rare=rare)
        results=test_entries(entries,p,history)
        metrics=counts(results)
        sources={"File / sheet":ref,"Posting range":f"{min(all_dates)} to {max(all_dates)}","Columns":mapping,
                 "Baseline":history_ref,"Baseline entries":len(history or {}),"Calendar":calendar,
                 "Unavailable":unavailable,"Distinct accounts":len(codes)}
        st.subheader("Population summary")
        for start in (0,3):
            for col,(k,v) in zip(st.columns(3),list(metrics.items())[start:start+3]):
                col.metric(k,f"{v:,.2f}" if k in ("Debits","Credits") else str(v),border=True)
        if metrics["Unbalanced"]:
            st.warning("Some journals do not reconcile. Resolve these before relying on the population.")
        st.caption(f"{len(entries)} journal entries · {len(codes)} distinct accounts. Each indicator counts journal IDs once, even across several lines. One entry may trigger multiple indicators.")
        counter=Counter(k for r in results for k in r["Indicators"].split(" | ") if k)
        st.subheader("Journal entries by indicator")
        if p["enabled"]:
            st.bar_chart(pd.DataFrame({"Flagged IDs":[counter[k] for k in p["enabled"]]},index=p["enabled"]),horizontal=True,color="#2563EB")
        st.dataframe([{"Indicator":k,"Flagged IDs":counter[k]} for k in p["enabled"]],hide_index=True)
        with st.expander("Read indicator counts as text"):
            st.text("   •   ".join(f"{k}: {counter[k]}" for k in p["enabled"]) or "No rules enabled.")
        st.download_button("Export journal testing workpapers",journal_report(entries,results,p,sources),
                           "Journal_testing.xlsx",MIME,on_click="ignore")
        st.session_state.je_context=(ref,results,p)
        st.subheader("Inspect entries")
        with st.expander("Filter journal entries"):
            term=st.text_input("Search IDs, descriptions or preparers").casefold()
            dates=st.date_input("Posting range",(min(all_dates),max(all_dates)))
            ac=st.multiselect("Filter accounts",codes)
            rules=st.multiselect("Filter by any indicator",p["enabled"])
            minimum_amount=st.number_input("Minimum entry amount",0.0)
            maximum_amount=st.number_input("Maximum entry amount",0.0,value=max(r["Amount"] for r in results))
        if minimum_amount>maximum_amount:
            st.error("Minimum amount cannot exceed maximum amount.")
            return
        if len(dates)!=2:
            return
        visible=[r for r in results if minimum_amount<=r["Amount"]<=maximum_amount
                 and (not rules or set(rules)&set(r["Indicators"].split(" | ")))
                 and any(dates[0]<=x["Posting date"]<=dates[1] and (not ac or x["Account"] in ac)
                         for x in entries[r["ID"]])
                 and term in str(entries[r["ID"]]).casefold()]
        st.text(f"{len(visible)} matching IDs")
        if visible:
            with st.expander("Sort matching entries"):
                by=st.selectbox("Sort by entry field",["ID","First posting","Amount","Difference","Lines"])
                descending=st.checkbox("Descending")
            visible.sort(key=lambda row:row[by],reverse=descending)
            st.dataframe(visible,hide_index=True)
            code=st.selectbox("Inspect journal ID",[r["ID"] for r in visible])
            row=next(x for x in visible if x["ID"]==code)
            st.text(row["Status"]+" • "+(row["Reasons"] or "No selected indicators.")+" "+row["Follow-up"])
            detail=population({code:entries[code]})
            st.dataframe(detail,hide_index=True)
            with st.expander("Read journal lines as text"):
                for line in detail[:100]:
                    st.text(" • ".join(f"{k}: {v}" for k,v in line.items() if v not in ("",None)))
    except ValueError as exc:
        st.error(str(exc))
