"""Read-only adapters and curated audit planning language. No provider calls."""
from dataclasses import dataclass,asdict
from hashlib import sha256
import json
import math
from custom_analysis import analyze
from engagement import build,load_frames

LABEL="AI-Assisted Draft — Requires Auditor Review"
NOTICE=("AuditLens provides preliminary financial analytics and AI-assisted audit planning support. "
        "It does not perform an independent audit, verify management representations, establish materiality, "
        "or provide an audit opinion. All findings require professional judgment and appropriate supporting evidence.")

# Each row supplies two review paths. Either may be explored without claiming that it occurred.
# assertions | hypothesis A | hypothesis B | records | test A | test B
LIBRARY={
"Receivables":("Existence, valuation, rights, cutoff","slower collections or extended credit terms","a concentration of billings near year-end",
 "the aging, credit terms, subsequent receipts and sales cutoff records",
 "Trace overdue items to subsequent bank receipts and evaluate the allowance.",
 "Compare selected invoices with delivery evidence on both sides of year-end and confirm balances and rights."),
"Revenue":("Occurrence, completeness, accuracy, cutoff","changes in volume, price or product mix","shifts in the timing of delivery or service completion",
 "a sales bridge, contracts, invoices, fulfillment records and subsequent credits",
 "Recalculate invoice prices against contracts and reconcile quantities to fulfillment records.",
 "Trace deliveries in both directions between source records and sales around year-end and inspect subsequent credits."),
"Inventory":("Existence, valuation, completeness","changes in purchase quantities or production levels","changes in unit costs or slow-moving stock",
 "count sheets, stock movements, cost records and subsequent selling prices",
 "Trace count sheets to the inventory listing and select listed items for physical verification.",
 "Compare recorded unit costs to invoices and subsequent selling prices and assess write-downs."),
"Payables":("Completeness, cutoff, accuracy","changes in supplier terms or payment schedules","differences between receipt and invoice timing",
 "supplier statements, receiving reports, invoices and subsequent disbursements",
 "Reconcile supplier statements and trace post-year-end payments to underlying liabilities.",
 "Match receipts near year-end to invoices and accruals and recalculate recorded amounts."),
"Cash":("Existence, rights, completeness","changes in operating collections or payment timing","transfers between accounts near year-end",
 "bank reconciliations, bank statements and transfer schedules",
 "Confirm account ownership and balances directly with banks and reconcile outstanding items.",
 "Trace transfers through both bank accounts across year-end and compare recording dates."),
"Debt":("Completeness, obligations, classification","scheduled repayments or drawdowns","refinancing or a change in maturity classification",
 "lender statements, debt agreements and the repayment schedule",
 "Reconcile principal movements to lender confirmations and bank activity.",
 "Inspect maturity and covenant terms and assess current versus long-term presentation."),
"Equipment":("Existence, rights, valuation","changes in capital spending or disposals","changes in capitalization or depreciation timing",
 "the fixed asset register, invoices, disposal approvals and depreciation schedules",
 "Trace additions to invoices and asset records and check disposal authorizations.",
 "Inspect in-service dates and recalculate depreciation against approved useful lives."),
"Depreciation":("Valuation, accuracy, completeness","changes in the depreciable asset base","changes in useful lives or in-service dates",
 "the fixed asset register and depreciation rollforward",
 "Reconcile opening accumulated depreciation, charges and disposals to closing records.",
 "Recalculate selected charges using supported service dates, methods and useful lives."),
"Equity":("Completeness, accuracy, classification","the rollforward of prior earnings","distributions, capital activity or adjustments",
 "the final prior closing ledger, equity rollforward and authorizing minutes",
 "Agree the opening amount to verified prior closing records and investigate differences.",
 "Trace equity entries to approvals and supporting schedules and check classification."),
"Cost of sales":("Accuracy, cutoff, completeness","changes in sales volume or purchase costs","changes in inventory relief or production allocations",
 "the gross margin bridge, purchase invoices and inventory movement records",
 "Compare volume and unit cost trends with sales and recalculate the margin bridge.",
 "Trace inventory issues to related sales and test the allocation of production costs."),
"Expenses":("Occurrence, accuracy, cutoff","changes in activity levels or contracted rates","changes in accrual or prepayment timing",
 "a monthly expense breakdown, invoices, agreements and accrual schedules",
 "Compare expense trends to activity drivers and recalculate selected charges from agreements.",
 "Inspect transactions around year-end and trace accrual reversals to invoices."),
"Assets":("Existence, rights, valuation","new purchases or settlements","changes in recoverability or classification",
 "the asset rollforward, contracts and supporting statements",
 "Reconcile additions and settlements to third-party records and check ownership.",
 "Evaluate recoverability against subsequent realization and inspect classification entries."),
"Liabilities":("Completeness, obligations, cutoff","changes in settlement timing","changes in year-end estimates or accruals",
 "the liability reconciliation, contracts and subsequent payment records",
 "Trace subsequent settlements to obligations existing at year-end.",
 "Recalculate accruals against contractual terms and inspect unrecorded obligations."),
"Contra-assets":("Valuation, accuracy","changes in the underlying asset population","changes in valuation assumptions",
 "the underlying asset listing and allowance calculation",
 "Reconcile the allowance base to the asset register and test changes in exposure.",
 "Recalculate the estimate and compare its assumptions with subsequent outcomes."),
}


@dataclass(frozen=True)
class Fact:
    code:str
    name:str
    topic:str
    prior:str
    current:str
    delta:str
    pct:str
    direction:str
    priority:str
    reason:str
    match:str
    planning:bool
    reversal:bool


@dataclass
class Case:
    company:str
    period:str
    sources:str
    limits:dict
    relationship:str
    facts:list
    count:int
    warnings:str
    reference:str

    def identity(self):
        return sha256(json.dumps(asdict(self),sort_keys=True).encode()).hexdigest()


def category(name,kind,receivable):
    name=name.lower()
    if receivable or (kind=="Assets" and "receivable" in name):
        return "Receivables"
    if kind in ("Revenue","Contra-revenue"):
        return "Revenue"
    for family,terms,topic in [
        ("Assets",("inventory","merchandise","finished goods","raw material"),"Inventory"),
        ("Assets",("cash","savings","bank account"),"Cash"),
        ("Assets",("equipment","machinery","fixed assets"),"Equipment"),
        ("Liabilities",("accounts payable","trade payable","supplier payable"),"Payables"),
        ("Liabilities",("debt","loan","borrowings"),"Debt"),
        ("Expenses",("cost of goods","cost of sales","purchases"),"Cost of sales")]:
        if kind==family and any(t in name for t in terms):
            return topic
    if kind in ("Expenses","Contra-assets") and "depreciation" in name:
        return "Depreciation"
    return kind


def prepare(active,limits):
    facts=[]
    if active:
        if active.result.critical:
            raise ValueError("Resolve import errors before planning.")
        table,rates,risk=analyze(active,limits)
        company=active.company
        period=f"{active.period} • {active.dates[0]} vs {active.dates[1]} • {active.currency}"
        sources=" and ".join(active.sources)
        currency=active.currency
        warnings=f"{len(active.result.issues)} import warnings, including {len(active.result.unmatched)} unmatched IDs. See validation report."
        reference=active.reference
        for r in table[table.Reason!=""].sort_values("Priority",kind="stable").itertuples():
            topic=category(r.Description,r.Class,r.Account in active.receivables)
            facts.append(fact(r.Account,r.Description,topic,r.Prior,r.Current,r.Change,r.Percent,r.Priority,
                              r.Reason,r.Match,r.Planning,active.money))
    else:
        snapshot=build(load_frames(),limits)
        if any(f.Debit.sum()!=f.Credit.sum() for f in snapshot.frames):
            raise ValueError("Reconcile the demonstration balances before planning.")
        table,rates,risk=snapshot.table,snapshot.rates,snapshot.risk
        company="Harborline Supply Co."
        period="December 31, 2024 vs December 31, 2025 • USD"
        sources="trial_balance_2024.xlsx and trial_balance_2025.xlsx"
        currency="USD"
        warnings="Pre-closing fictional balances. Closing ledger not provided."
        reference="Harborline demonstration"
        for _,r in snapshot.flagged.iterrows():
            n=int(r.Account)
            kind=("Contra-assets" if n in (1110,1510) else "Assets" if n<2000 else "Liabilities" if n<3000
                  else "Equity" if n<4000 else "Revenue" if n<5000 else "Expenses")
            topic=category(r["Account name"],kind,n==1100)
            facts.append(fact(r.Account,r["Account name"],topic,r["2024"],r["2025"],r["Change ($)"],
                              r["Change (%)"],r.Priority,r.Reason,"Both",r["At planning level"],lambda x:f"USD {x:,.2f}"))
    relation="Receivables comparison unavailable."
    if None not in rates:
        relation=(f"Gross receivables growth {rates[0]:+.2f}% vs net revenue growth {rates[1]:+.2f}%. "
                  +("Receivables grew faster. Examine collections and cutoff." if risk else "No faster-growth trigger."))
    return Case(company,period,sources,{"currency":currency,**asdict(limits)},relation,facts,len(table),warnings,reference)


def fact(code,name,topic,a,b,delta,pct,priority,reason,match,planning,money):
    return Fact(str(code),name,topic,money(a),money(b),money(delta),
                "Undefined from zero" if pct is None or math.isnan(pct) else f"{pct:+.2f}%",
                "increase" if delta>0 else "decrease" if delta<0 else "unchanged balance",
                priority,reason,match,bool(planning),bool(a*b<0))


def summary(f):
    return (f"{f.code} • {f.name} • {f.priority}\nPrior {f.prior} → current {f.current}. "
            f"Change {f.delta} ({f.pct}). Planning level {'met' if f.planning else 'not met'}.\n"
            f"Trigger: {f.reason}"+(f" {f.match} account. Missing side uses zero for comparison only." if f.match!="Both" else ""))


def options(f):
    assertions,a,b,docs,pa,pb=LIBRARY[f.topic]
    hypotheses={"activity":a,"timing_or_estimate":b}
    procedures={"activity":pa,"timing_or_estimate":pb}
    if f.reversal or f.match!="Both":
        hypotheses["classification"]="a change in ledger mapping or a reclassification"
        procedures["classification"]="Inspect the account crosswalk and trace opening and reversing entries to approved journals."
    return {"hypotheses":hypotheses,"procedures":procedures,"assertions":assertions,"records":docs}


def draft(f,selection=None,source="Rule-based"):
    choices=options(f)
    primary="classification" if "classification" in choices["hypotheses"] else "activity"
    if selection:
        primary=selection["lead"]
    other=[k for k in choices["hypotheses"] if k!=primary]
    test=selection["test"] if selection else primary
    hypotheses=choices["hypotheses"]
    procedures=choices["procedures"]
    focus=hypotheses[primary]
    second=hypotheses[other[0]]
    docs=choices["records"]
    assertions=choices["assertions"]
    risk=(f"The {f.direction} in {f.name} warrants consideration of {assertions.lower()}. "
          f"Possible drivers include {focus} or {second}. The cause has not been established.")
    if selection:
        risk=(f"The {f.direction} in {f.name} raises questions about {assertions.lower()}. "
              f"{selection['hypothesis']} Also consider {second}. Neither explanation is corroborated.")
    if f.topic=="Receivables" and ("Receivables grew" in f.reason or "receivables grew" in f.reason.lower()):
        risk+=" Faster receivables growth warrants checking collection patterns against revenue cutoff."
    if f.priority.startswith("3"):
        risk+=" This is a routine follow-up under the selected rules."
    inquiry=(f"Please explain the {f.direction} in {f.name} (change of {f.delta}). "
             f"To what extent, if any, did {focus} affect the balance? Please provide {docs}.")
    if selection and selection.get("question"):
        inquiry+=" "+selection["question"]
    steps=[procedures[test]]+[v for k,v in procedures.items() if k!=test]
    if f.reversal:
        steps.insert(0,"Investigate the change of balance side and inspect the entries that caused it.")
    if f.match!="Both":
        steps.insert(0,"Confirm account completeness and check the absent period before relying on the comparison.")
    return dict(source=source,risk=risk,assertions=assertions,inquiry=inquiry,procedures=" ".join(steps),
                evidence="Request "+docs+". Management explanation and corroboration remain outstanding.")
