"""Optional Phase 6 suggestions from immutable, minimized observation snapshots."""
import hashlib
import json
from types import SimpleNamespace
import streamlit as st
from planning import LIBRARY,Fact,LABEL,NOTICE,draft
from providers import SYSTEM,request_preview,generate,OFFLINE,CLOUD,LOCAL,secret,schema
from ratios import DEFINITIONS

LIBRARY.update({
"Liquidity":("Classification, completeness, valuation","changes in working capital mix","changes in obligation timing",
"current asset and liability schedules and maturity details","Compare liquid balances with current obligations and test classification.",
"Trace subsequent settlements to the aging and verify the maturity split."),
"Profitability":("Accuracy, completeness, cutoff","changes in unit margins or expense levels","differences in recognition or allocation timing",
"the earnings bridge, sales detail and expense breakdown","Reconcile earnings to the source statements and inspect large margin drivers.",
"Test period-end revenue and expense recognition and inspect the allocation basis."),
"Leverage":("Obligations, completeness, classification","changes in financing structure","changes in earnings or equity",
"debt schedules, agreements and equity records","Reconcile financing changes to lender statements and the equity rollforward.",
"Review interest charges, debt classification and maturity terms against agreements."),
"Journal":("Occurrence, accuracy, cutoff","posting and approval timing","account coding or processing differences",
"the original journal, source documents and approval history","Trace journal lines to supporting documents and approvals.",
"Compare posting dates to transaction dates and review account coding."),
"Financial trend":("Accuracy, classification, completeness","changes in business activity","differences in classification between periods",
"comparative account schedules and reconciliation details","Trace major changes to comparative ledger detail.",
"Compare account mappings across years and investigate reclassifications.")})


def topic(name):
    if "inventory" in name.lower(): return "Inventory"
    if "receivable" in name.lower() or "sales outstanding" in name.lower(): return "Receivables"
    if name in ("Interest coverage","Debt to equity","Debt to assets","Interest-bearing debt"): return "Leverage"
    if name in ("Quick ratio","Current ratio","Cash ratio"): return "Liquidity"
    if name in DEFINITIONS or name in ("Net income","Gross profit","Operating income"): return "Profitability"
    if name=="Revenue": return "Revenue"
    if name=="Cash": return "Cash"
    return "Financial trend"


def render(mode):
    st.caption(LABEL)
    st.info(NOTICE)
    extra=""
    if mode=="Journal indicators":
        ref,rows,p=st.session_state.je_context
        flagged=[r for r in rows if r["Indicators"]]
        if not flagged:
            st.info("There are no flagged entries in the selected population.")
            return
        r=st.selectbox("Journal entry",flagged,format_func=lambda x:x["ID"]+" • "+x["Indicators"])
        reason=r["Indicators"]
        f=Fact(r["ID"],"Journal entry","Journal",f"Debit {r['Debit']:,.2f}",f"Credit {r['Credit']:,.2f}",
               f"Difference {r['Difference']:,.2f}","Not applicable","journal activity","Review",reason,"Journal",False,False)
        facts=f"{ref} • ID {r['ID']} • {r['First posting']} through {r['Last posting']}\nAccounts {r['Accounts']}\n{f.prior} • {f.current} • {f.delta}\n{r['Reasons']}"
        criteria={k:p[k] for k in ("threshold","round_min","multiple","window","rare","minimum")}
        extra=r["Follow-up"]
    else:
        movements,ratios,cc,trace,threshold=st.session_state.trend_context
        is_ratio=mode=="Ratio movements"
        choices=[r for r in (ratios if is_ratio else movements) if r["Change"] is not None]
        if not choices:
            st.info("No adjacent annual comparison is available for this selection.")
            return
        r=st.selectbox("Annual movement",choices,format_func=lambda x:f"{x['Series']} • {x['Year']} • {x['Screen']}")
        name=r["Series"]
        unit=r["Unit"] if is_ratio else cc
        rate="Undefined from zero" if r["YoY %"] is None else f"{r['YoY %']:+.2f}%"
        delta_unit="percentage points" if unit=="%" else unit
        f=Fact(str(r["Year"]),name,topic(name),f"{r['Prior']:,.4f} {unit}",f"{r['Value']:,.4f} {unit}",
               f"{r['Change']:+,.4f} {delta_unit}",rate,
               "increase" if r["Change"]>0 else "decrease" if r["Change"]<0 else "unchanged balance",
               r["Screen"],f"Absolute YoY screen {threshold:g}% • {r['Screen']}","Both",False,r["Screen"]=="Sign reversal")
        refs=sorted({x["File"]+(f" p. {x['Page']}" if "Page" in x else "") for x in trace if int(x["Year"]) in range(r["Year"]-2,r["Year"]+1)})
        facts=f"{name} • {r['Year']-1} to {r['Year']}\n{f.prior} → {f.current} • {f.delta} • {rate}\n{f.reason}\nSources: "+", ".join(refs)
        criteria={"YoY screen":threshold}
        if is_ratio:
            num,den,_=DEFINITIONS[name]
            extra=f"Inspect movements in {num} and {den} separately and recompute the ratio from the source periods."
            criteria["ratio"]=name
    case=SimpleNamespace(limits=criteria,relationship="Review the selected indicator using only the provided facts.")
    st.text(facts)
    provider=st.selectbox("Provider for this observation",[OFFLINE] if st.session_state.get("fictional_only") else [OFFLINE,LOCAL,CLOUD])
    model=""
    approved=False
    disabled=False
    token=hashlib.sha256((facts+repr(criteria)+provider+str(st.session_state.get("analysis_epoch",0))).encode()).hexdigest()
    prior=st.session_state.get("advanced_draft")
    revision=st.session_state.get("advanced_revision",0)
    if provider!=OFFLINE:
        model=st.text_input("Model",value="gpt-4o-mini" if provider==CLOUD else "llama3.2:3b",key="phase6_"+provider)
        payload=request_preview(case,f)
        payload.pop("planning_met",None)
        with st.expander("Preview provider request",expanded=True):
            st.text(SYSTEM)
            st.json({"model":model,"facts":payload,"schema":schema(payload)})
        if provider==CLOUD:
            st.warning("Cloud • Fictional data only. API costs may apply. Never submit confidential figures.")
            if not secret():
                st.info("No OpenAI key configured.")
            approved=st.checkbox("I authorize one OpenAI request for this fictional preview.",key="approval"+token+model+str(revision))
            disabled=not approved or not secret()
        else:
            st.info("Local Ollama • Use a downloaded local model and disable cloud features.")
    if st.button("Prepare offline analysis" if provider==OFFLINE else "Generate AI Analysis",disabled=disabled,type="primary"):
        with st.spinner("Preparing suggestions…"):
            plan,message=generate(case,f,provider,model,clicked=True,cloud_approved=approved)
        st.session_state.advanced_draft=(token,plan,message)
        st.session_state.advanced_revision=revision+1
        st.rerun()
    plan,message=prior[1:] if prior and prior[0]==token else (draft(f),"Offline suggestions ready.")
    st.badge("Preliminary · Auditor review required",color="orange")
    st.text(plan["source"]+" • "+message)
    st.subheader("Possible explanations")
    st.text(plan["risk"])
    inquiry=plan["inquiry"]
    if mode=="Journal indicators":
        inquiry="Please explain the business purpose and approvals for this journal, addressing the following indicators: "+reason+". "+inquiry.partition("). ")[2]
    edited=st.text_area("Management inquiry",inquiry,key=token+str(revision),height=125)
    st.subheader("Proposed procedures and missing evidence")
    steps=extra+" "+plan["procedures"]+" "+plan["evidence"]
    st.text(steps)
    st.download_button("Download preliminary review note","\n\n".join([LABEL,facts,plan["source"],plan["risk"],edited,steps,NOTICE]),
                       "Analytical_review.txt","text/plain",on_click="ignore")
