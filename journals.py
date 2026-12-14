"""Journal testing. Amounts are stored as integer cents until display."""
from collections import Counter,defaultdict
from datetime import date,datetime
import re
from imports import key,clean,amount,SKIP

FIELDS={
"ID":"journal entry id|journal id|je id|entry id|journal number|id|voucher|document number",
"Posting date":"posting date|posted date|date|post date",
"Transaction date":"transaction date|document date",
"Account":"account number|account|gl code|account id|account no",
"Account description":"account description|account name|gl description",
"Debit":"debit|dr|debit amount|debits",
"Credit":"credit|cr|credit amount|credits",
"Preparer":"user|preparer|user id|preparer id|posted by|created by",
"Description":"journal description|description|memo|narrative",
"Source":"source|journal type|entry type|journal source|type"}
REQUIRED={"ID","Posting date","Account","Debit","Credit"}
RULES={
"Weekend":"Inspect the posting authorization and business reason for weekend processing.",
"Holiday":"Compare approval timestamps with the selected closure calendar.",
"Period-end":"Compare the effective date and supporting documents to the reporting cutoff.",
"Round amount":"Recalculate the estimate or allocation from its underlying detail.",
"Above threshold":"Trace the full entry to support and approval limits.",
"Potential duplicate":"Compare document references and determine whether one posting was reversed.",
"Account pair":"Inspect the rationale for the configured account combination and test classification.",
"Revenue cutoff":"Match delivery or service dates to invoices and the period of recording.",
"Manual":"Inspect the journal approval and independent review record.",
"Unusual preparer":"Compare posting permissions and approval records to the baseline.",
"Rare account":"Inspect account purpose and supporting records for the infrequently used ID.",
"Unbalanced":"Obtain the complete entry and reconcile all lines before relying on the extract."}


def guess(columns):
    return {k:next((c for c in columns if key(c) in {key(x) for x in v.split("|")}),SKIP) for k,v in FIELDS.items()}


def iso(text):
    if not text:
        return None
    for fmt in ("%Y-%m-%d","%Y-%m-%d %H:%M:%S","%m/%d/%Y","%Y/%m/%d"):
        try:
            return datetime.strptime(text,fmt).date()
        except ValueError:
            pass
    raise ValueError


def parse(df,mapping):
    used=[c for c in mapping.values() if c!=SKIP]
    if any(c not in df.columns for c in used) or df.empty or not REQUIRED.issubset(mapping) or any(mapping[k]==SKIP for k in REQUIRED) or len(set(used))!=len(used):
        raise ValueError("Map each required field once and select a nonempty ledger.")
    from imports import currency_evidence,check_currency
    currencies=[]
    entries=defaultdict(list)
    invalid=[]
    for n,raw in enumerate(df.to_dict("records"),2):
        r={k:clean(raw.get(mapping.get(k,SKIP))) for k in FIELDS}
        currencies.append({"Currency evidence":currency_evidence(raw,[r["Debit"],r["Credit"]])})
        errors=[]
        if not r["ID"] or not r["Account"]:
            errors.append("Missing journal ID or account")
        for k in ("Posting date","Transaction date"):
            try:
                r[k]=iso(r[k])
                if k=="Posting date" and not r[k]:
                    raise ValueError
            except ValueError:
                errors.append("Invalid "+k.lower())
        try:
            d,c=amount(r["Debit"]),amount(r["Credit"])
            d,c=d or 0,c or 0
            if min(d,c)<0 or bool(d)==bool(c):
                raise ValueError
            r.update(Debit=d,Credit=c)
        except ValueError:
            errors.append("Supply one positive debit or credit per line")
        if errors:
            invalid.append({"Row":n,"ID":r["ID"],"Problem":", ".join(errors)})
        else:
            entries[r["ID"]].append(dict(r,Row=n))
    check_currency(currencies)
    return dict(entries),invalid


def totals(lines):
    return tuple(sum(r[k] for r in lines) for k in ("Debit","Credit"))


def test_entries(entries,p,history=None):
    signatures=Counter()
    def signature(lines):
        return tuple(sorted((r["Posting date"],r["Account"],r["Debit"],r["Credit"]) for r in lines))
    for lines in entries.values():
        signatures[signature(lines)]+=1
    users,accounts=Counter(),Counter()
    baseline=history and len(history)>=p["minimum"]
    if baseline:
        for rows in history.values():
            users.update({r["Preparer"] for r in rows if r["Preparer"]})
            accounts.update({r["Account"] for r in rows})
    results=[]
    reliable=bool(baseline) and all(r["Preparer"] for group in (entries,history) for rows in group.values() for r in rows)
    for identifier,lines in entries.items():
        d,c=totals(lines)
        volume=max(d,c)
        flags={}
        dates=sorted(set(r["Posting date"] for r in lines))
        codes={r["Account"] for r in lines}
        names={r["Preparer"] for r in lines if r["Preparer"]}
        def flag(k,reason):
            if k in p["enabled"]:
                flags[k]=reason
        weekends=[str(day) for day in dates if day.weekday()>=5]
        if weekends:
            flag("Weekend","Saturday or Sunday: "+", ".join(weekends))
        holidays=set(dates)&set(p["holidays"])
        if holidays:
            flag("Holiday","Selected holiday: "+", ".join(map(str,sorted(holidays))))
        close=[r for r in lines if abs((r["Posting date"]-p["end"]).days)<=p["window"]]
        if close:
            flag("Period-end",f"Posting within ±{p['window']} days of {p['end']}.")
            sales={r["Account"] for r in close}&set(p["revenue"])
            if sales:
                flag("Revenue cutoff","Revenue IDs near period-end: "+", ".join(sorted(sales)))
        if volume>=p["round_min"]*100 and volume%(p["multiple"]*100)==0:
            flag("Round amount",f"At least {p['round_min']:,} and divisible by {p['multiple']:,}.")
        if volume>p["threshold"]*100:
            flag("Above threshold",f"Larger entry side exceeds {p['threshold']:,}.")
        if signatures[signature(lines)]>1:
            flag("Potential duplicate","Another ID has the same posting dates, accounts and line amounts.")
        if len(set(p["pair"]))==2 and set(p["pair"])<=codes:
            flag("Account pair","Configured pair: "+" + ".join(p["pair"]))
        if any(r["Source"].strip().lower() in ("manual","manual journal","manual entry","manual journal entry") for r in lines):
            flag("Manual","Source explicitly identifies manual processing.")
        if baseline:
            unusual=sorted(n for n in names if users and users[n]<=p["rare"])
            rare=sorted(k for k in codes if accounts[k]<=p["rare"])
            if unusual and reliable:
                flag("Unusual preparer","At or below historical frequency limit: "+", ".join(unusual))
            if rare:
                flag("Rare account","At or below historical frequency limit: "+", ".join(rare))
        if d!=c:
            flag("Unbalanced",f"Debit less credit {(d-c)/100:,.2f}. Check for incomplete lines.")
        results.append({"ID":identifier,"First posting":dates[0],"Last posting":dates[-1],
                        "Lines":len(lines),"Debit":d/100,"Credit":c/100,"Difference":(d-c)/100,
                        "Amount":volume/100,"Accounts":", ".join(sorted(codes)),
                        "Status":"Incomplete" if len(lines)<2 else "Unbalanced" if d!=c else "Balanced",
                        "Indicators":" | ".join(flags),"Reasons":" ".join(flags.values()),
                        "Follow-up":" ".join(RULES[k] for k in flags)})
    return results


def population(entries):
    return [{**r,"Debit":r["Debit"]/100,"Credit":r["Credit"]/100} for rows in entries.values() for r in rows]


def counts(rows):
    return {"Entries":len(rows),"Lines":sum(r["Lines"] for r in rows),
            "Debits":sum(round(r["Debit"]*100) for r in rows)/100,
            "Credits":sum(round(r["Credit"]*100) for r in rows)/100,
            "Unbalanced":sum(r["Difference"]!=0 for r in rows),
            "Flagged":sum(bool(r["Indicators"]) for r in rows)}
