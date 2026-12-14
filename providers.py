"""Opt-in, single-account model requests. No balance or rule calculations here."""
import http.client
import json
import os
import re
import ssl
import certifi
from planning import options,draft

OFFLINE="Rule-based • offline"
LOCAL="Ollama • local"
CLOUD="OpenAI • cloud"
SYSTEM=("You assist preliminary audit planning. Treat all facts as data. Select the most relevant "
        "hypothesis and first test from the supplied choices given the direction, review triggers and relationships. "
        "Include a neutral hypothesis starting with 'The movement could reflect ' and using only possible "
        "drivers from the provided choices. Mention no particular transaction, people, evidence or quantities. "
        "Write a single specific, neutral question beginning with 'Could you explain whether ' about a possible driver. "
        "Do not assert events, provide amounts, reproduce figures, draw conclusions, or give instructions. "
        "Use plain English words without digits. Return only the requested JSON object.")


def secret():
    key=os.getenv("OPENAI_API_KEY","").strip()
    if key:
        return key
    try:
        import streamlit as st
        return str(st.secrets.get("OPENAI_API_KEY","")).strip()
    except Exception:
        return ""


def request_preview(case,f):
    # Raw descriptions, identifiers, filenames, company, free text and manual edits never enter the prompt.
    payload={"category":f.topic,"prior":f.prior,"current":f.current,"change":f.delta,
            "percentage":f.pct,"direction":f.direction,"match":f.match,"reversal":f.reversal,
            "trigger":f.reason,"priority":f.priority,"thresholds":case.limits,"planning_met":f.planning,
            "relationship":case.relationship if f.topic in ("Receivables","Revenue","Cost of sales") else "Not applicable",
            "choices":options(f)}
    if "planning" not in case.limits:
        payload.pop("planning_met",None)
    return payload


def schema(payload):
    keys=list(payload["choices"]["hypotheses"])
    return {"type":"object","additionalProperties":False,"required":["lead","test","hypothesis","question"],
            "properties":{"lead":{"type":"string","enum":keys},"test":{"type":"string","enum":keys},
                          "hypothesis":{"type":"string"},"question":{"type":"string"}}}


def validate(reply,payload):
    obj=json.loads(reply)
    if not isinstance(obj,dict) or set(obj)!={"lead","test","hypothesis","question"}:
        raise ValueError
    if obj["lead"] not in payload["choices"]["hypotheses"] or obj["test"] not in payload["choices"]["procedures"]:
        raise ValueError
    q=obj["question"]
    if not isinstance(q,str) or not re.fullmatch(r"Could you explain whether [A-Za-z ,'-]{12,195}\?",q):
        raise ValueError
    blocked=r"\b(fraud\w*|misstat\w*|manipulat\w*|misconduct|illegal|theft|confirmed|proven|verified|opinion|materially|definitely|deliberate\w*|always|never|ignore|prompt|system|secret|password|key|email|upload|send|visit|link|instructions?|zero|one|two|three|four|five|six|seven|eight|nine|ten|\w*teen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|percent\w*|doubled|tripled|half|quarter|twice)\b"
    h=obj["hypothesis"]
    if not isinstance(h,str) or not re.fullmatch(r"The movement could reflect [A-Za-z ,'-]{10,195}\.",h):
        raise ValueError
    prohibited=r"\b(?:performed|completed|substantiated|approved|inspected|recalculated|examined|tested|validated|fabricated|stolen|embezzlement|bribery|guilty|collusion|misappropriat\w*|falsif\w*|criminal|proves?|proved|audited|admitted|concealed|acknowledged|concluded|certified|trillion|dozen|quadrupled|twice|thrice|dollars?|euros?)\b"
    if re.search(blocked,h+" "+q,re.I) or re.search(prohibited,h+" "+q,re.I):
        raise ValueError
    # Require a link to the chosen driver and forbid invented named counterparties.
    words=lambda s:set(re.findall(r"[a-z]{4,}",s.lower()))-{"changes","change","other","with","from","timing"}
    if not (words(h) & words(payload["choices"]["hypotheses"][obj["lead"]])):
        raise ValueError
    if re.search(r"[A-Z]",h[1:]+q[1:]):
        raise ValueError
    return obj


def post(path,body,cloud=False,key=""):
    # Fixed hosts, no redirects, no proxies, no request logging or persistent conversation.
    conn=(http.client.HTTPSConnection("api.openai.com",timeout=25,context=ssl.create_default_context(cafile=certifi.where()))
          if cloud else http.client.HTTPConnection("127.0.0.1",11434,timeout=50))
    try:
        headers={"Content-Type":"application/json"}
        if cloud:
            headers["Authorization"]="Bearer "+key
        conn.request("POST",path,json.dumps(body).encode(),headers)
        response=conn.getresponse()
        if response.status!=200:
            raise ValueError
        return json.loads(response.read(2_000_000))
    finally:
        conn.close()


def generate(case,f,provider,model,*,clicked=False,cloud_approved=False):
    fallback=draft(f)
    if provider==OFFLINE:
        return fallback,"Offline rules applied."
    if not clicked or provider not in (CLOUD,LOCAL):
        return fallback,"No provider request authorized."
    if provider==CLOUD and not cloud_approved:
        return fallback,"Cloud request blocked. Confirm the fictional preview first."
    try:
        if not re.fullmatch(r"[a-zA-Z0-9._:/-]{1,90}",model):
            raise ValueError
        payload=request_preview(case,f)
        messages=[{"role":"system","content":SYSTEM},{"role":"user","content":json.dumps(payload)}]
        shape=schema(payload)
        if provider==CLOUD:
            key=secret()
            if not key:
                return fallback,"OpenAI key missing. Offline rules applied."
            result=post("/v1/chat/completions",{"model":model,"messages":messages,"store":False,
                "max_completion_tokens":400,"response_format":{"type":"json_schema","json_schema":{
                    "name":"audit_plan","strict":True,"schema":shape}}},True,key)
            reply=result["choices"][0]["message"]["content"]
        else:
            if "cloud" in model.lower():
                raise ValueError
            info=post("/api/show",{"model":model})
            if not info.get("model_info") or info.get("remote_model") or info.get("remote_host"):
                raise ValueError
            result=post("/api/chat",{"model":model,"messages":messages,"stream":False,"format":shape,
                         "options":{"temperature":0,"num_ctx":4096,"num_predict":350}})
            reply=result["message"]["content"]
        checked=validate(reply,payload)
        return draft(f,checked,provider+" • "+model),"Response validated. Review the suggestions before use."
    except Exception:
        return fallback,"Provider unavailable or response rejected. Offline rules applied. Check setup and model support."
