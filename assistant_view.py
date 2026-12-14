"""Session-only review workspace. Only the generation button can contact a provider."""
from hashlib import sha256
import json
import streamlit as st
from assistant_exports import memo, memo_file, extended
from planning import prepare, LABEL, NOTICE, draft, summary
from providers import OFFLINE, LOCAL, CLOUD, SYSTEM, request_preview, generate, secret, schema
from variance import Limits


def workbook(active,limits):
    if active:
        from custom_excel import custom_export
        return custom_export(active,limits)
    from engagement import build,load_frames
    from workpapers import export
    return export(build(load_frames(),limits))


def render(active):
    st.caption(LABEL)
    st.info(NOTICE)
    state=st.session_state
    limits=state.get("custom_limits" if active else "limits",Limits())
    try:
        case=prepare(active,limits)
    except (OSError,ValueError,KeyError,TypeError):
        st.error("Cannot prepare a reconciled analysis. Check the trial balances and validation report.")
        return
    fingerprint=case.identity()
    if state.get("planning_session",{}).get("id")!=fingerprint:
        state.planning_session={"id":fingerprint,"plans":{f.code:draft(f) for f in case.facts},
                                "revision":0,"edits":set(),"memo":None,"stale":False}
    work=state.planning_session
    plans=work["plans"]
    st.text(f"{case.company} • {case.period}\n{case.count} accounts • {len(case.facts)} flagged\n{case.relationship}")
    st.caption("Python determines all balances, thresholds and flags. Each flagged account starts with an offline draft. "
               "Generate for one account at a time. Changing the data or analysis settings starts a fresh draft.")
    if active and active.result.issues:
        st.warning(case.warnings)
    if case.facts:
        st.subheader("Select an account for investigation")
        st.badge("Draft only · Auditor review required",color="orange")
        st.dataframe([{"Account":f.code,"Name":f.name,"Rule priority":f.priority.split(" · ")[-1],"Movement":f.delta,
                       "Change %":f.pct,"Draft basis":plans[f.code]["source"]} for f in case.facts],hide_index=True)
        lookup={f.code:f for f in case.facts}
        code=st.selectbox("Account for review",list(lookup),format_func=lambda k:f"{k} · {lookup[k].name}")
        f=lookup[code]
        st.subheader("Numerical facts and rule trigger")
        with st.container(border=True):
            st.text(summary(f))
        st.caption("Amounts come from the selected trial balances. The underlying entries have not been independently audited.")
        provider=st.selectbox("AI provider",[OFFLINE] if state.get("fictional_only") else [OFFLINE,LOCAL,CLOUD])
        model=""
        approved=False
        blocked=False
        if provider==OFFLINE:
            st.success("Offline rules ready. No model or network request is needed.")
        else:
            model=st.text_input("Model name",value="gpt-4o-mini" if provider==CLOUD else "llama3.2:3b",
                                key="draft_model_"+provider).strip()
            if provider==CLOUD:
                blocked=not bool(secret())
                if blocked:
                    st.warning("No OpenAI key configured. Add it locally or select offline rules.")
                else:
                    st.info("OpenAI key configured. Connection untested until you generate. API charges may apply.")
                st.warning("External cloud request. Use fictional data only. Never send confidential client information.")
            else:
                st.info("Local Ollama at 127.0.0.1:11434. Connection checked only on generation. Use a downloaded local model with cloud features disabled.")
            payload=request_preview(case,f)
            with st.expander("Review the complete request before sending",expanded=True):
                st.text(SYSTEM)
                st.json({"model":model,"facts_and_choices":payload,"response_schema":schema(payload)})
            if provider==CLOUD:
                token=sha256((fingerprint+code+model+str(work["revision"])).encode()).hexdigest()
                approved=st.checkbox("I confirm this is fictional data and authorize one request to OpenAI for this preview.",key="draft_approve_"+token)
                blocked=blocked or not approved
        if st.button("Prepare offline analysis" if provider==OFFLINE else "Generate AI Analysis",type="primary",disabled=blocked):
            with st.spinner("Preparing preliminary suggestions…"):
                proposed,msg=generate(case,f,provider,model,clicked=True,cloud_approved=approved)
            if code in work["edits"]:
                proposed["inquiry"]=plans[code]["inquiry"]
            plans[code]=proposed
            work["revision"]+=1
            work["stale"]=work["memo"] is not None
            work["feedback"]=(msg,provider!=OFFLINE and proposed["source"]=="Rule-based")
            st.rerun()
        if "feedback" in work:
            msg,warn=work.pop("feedback")
            (st.warning if warn else st.success)(msg)
        plan=plans[code]
        st.subheader("Preliminary risk considerations")
        st.badge("Draft basis · "+plan["source"],color="blue")
        st.caption("Possible explanations only. No procedures have been performed.")
        st.text(plan["risk"])
        st.subheader("Financial statement assertions")
        st.text(plan["assertions"])
        st.caption("Hypotheses require corroboration. A model can select the emphasis and propose a question. It cannot change the rule priority.")
        inquiry_key="draft_inquiry_"+sha256((fingerprint+code+str(work["revision"])).encode()).hexdigest()
        edited=st.text_area("Proposed management inquiry",plan["inquiry"],height=140,key=inquiry_key,max_chars=1200)
        if edited!=plan["inquiry"]:
            plan["inquiry"]=edited
            work["edits"].add(code)
            work["stale"]=work["memo"] is not None
        if code in work["edits"]:
            st.caption("User-edited inquiry retained. Edits stay local and are excluded from provider requests.")
        st.subheader("Suggested procedures requiring auditor judgment")
        st.text(plan["procedures"])
        st.subheader("Missing supporting information")
        st.text(plan["evidence"])
    else:
        st.info("No flagged movements. No model request is needed.")

    st.divider()
    st.subheader("Draft memorandum")
    st.badge("Preliminary · Auditor review required",color="orange")
    st.caption("Generate after editing the inquiries. Rebuilding replaces the memo text. Download edits before changing settings or companies.")
    if st.button("Generate draft audit memo" if work["memo"] is None else "Rebuild memo from current analysis"):
        work["memo"]=memo(case,plans)
        work["version"]=work.get("version",0)+1
        work["stale"]=False
    if work["memo"] is not None:
        if work["stale"]:
            st.warning("The analysis or an inquiry changed. Rebuild to include the latest edits or keep this earlier version.")
        st.text(LABEL)
        work["memo"]=st.text_area("Edit draft memorandum",work["memo"],height=360,
                                  key=f"draft_memo_{fingerprint}_{work['version']}")
        st.download_button("Download draft memo (.txt)",memo_file(work["memo"]),"AuditLens_Draft_Memo.txt",
                           "text/plain",on_click="ignore")
    st.subheader("Optional Excel workpaper")
    st.caption("The regular export still has six sheets. This copy adds WP-07 with the current draft and edited inquiries. Review status starts as Not reviewed.")
    if st.checkbox("Include AI-Assisted Audit Analysis worksheet"):
        try:
            with st.spinner("Preparing a separate draft copy…"):
                payload=extended(workbook(active,limits),case,plans)
            st.download_button("Download seven-sheet draft workbook",payload,"AuditLens_Draft_Workpapers.xlsx",
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",on_click="ignore")
        except Exception:
            st.error("Draft export could not be prepared. Check the current data and edits. The six-sheet export remains available.")
