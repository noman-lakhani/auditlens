"""Compare only confirmed accounts. All internal monetary arithmetic uses cents."""
from dataclasses import dataclass
from decimal import Decimal
import pandas as pd
from imports import CREDIT, Result
from variance import growth, reasons, Limits
from review import priority


@dataclass
class Engagement:
    company: str
    industry: str
    period: str
    dates: tuple
    currency: str
    reference: str
    sources: tuple
    result: Result
    receivables: tuple = ()
    retained: str = ""

    def __post_init__(self):
        if self.result.critical:
            raise ValueError("Resolve critical errors before analysis.")
        if self.dates[0].year>=self.dates[1].year or any(
                self.result.metrics[i]["Year"]!=d.year for i,d in enumerate(self.dates)):
            raise ValueError("Check the reporting dates.")
        if not all(x.strip() for x in (self.company,self.industry,self.period,self.reference,self.currency)):
            raise ValueError("Complete the engagement information.")
        classes={r["Account"]:r["Class"] for rows in self.result.periods for r in rows}
        if any(classes.get(code)!="Assets" for code in self.receivables) or (
                self.retained and classes.get(self.retained)!="Equity"):
            raise ValueError("Check the account roles.")

    @property
    def years(self):
        return tuple(d.year for d in self.dates)

    def money(self,cents):
        return f"{self.currency} {Decimal(int(cents))/100:,.2f}"


def balance(r):
    return (r["Debit"]-r["Credit"])*(-1 if r["Class"] in CREDIT else 1)


def analyze(e, limits):
    old,new=({r["Account"]:r for r in rows} for rows in e.result.periods)
    rates=[]
    for index,codes in enumerate((set(e.receivables),{k for k,r in {**old,**new}.items() if r["Class"] in ("Revenue","Contra-revenue")})):
        a,b=[sum(side[k]["Credit"]-side[k]["Debit"] for k in codes if k in side) for side in (old,new)]
        if index==0:
            a,b=-a,-b
        # An absent component is not evidence of a zero ending balance.
        comparable=all(k in old and k in new for k in codes)
        rates.append(growth(a,b) if comparable and a>0 and b>=0 else None)
    risk=None not in rates and rates[0]>rates[1]
    scaled=Limits(limits.dollars*100,limits.percent,limits.investigation*100,limits.planning*100)
    output=[]
    for code,r in {**old,**new}.items():
        a=balance(old[code]) if code in old else 0
        b=balance(new[code]) if code in new else 0
        match="New" if code not in old else "Discontinued" if code not in new else "Both"
        flags=reasons(a,b,scaled)
        if risk and code in e.receivables:
            flags.append("AR outpaces revenue")
        delta=b-a
        pct=growth(a,b)
        reasons_text={
            "Investigation":f"Movement of {e.money(abs(delta))} meets {e.money(scaled.investigation)}.",
            "From zero":"Prior balance is zero. Growth is undefined.",
            "Sign reversal":"Balance switched sides. Inspect postings.",
            "Dollar + %":f"Meets both screens of {e.money(scaled.dollars)} and {limits.percent:g}%.",
            "AR outpaces revenue":"Combined gross receivables grew faster than net revenue."}
        reason=" ".join(reasons_text[x] for x in flags)
        if reason and match!="Both":
            reason+=f" {match} account. Missing side treated as zero for comparison only."
        question=""
        if flags:
            question=f"What explains the change of {e.money(delta)} in {r['Description']}? "
            if code in e.receivables:
                question+="Provide the aging and subsequent receipts."
            elif r["Class"] in ("Revenue","Contra-revenue"):
                question+="Provide invoices and credit notes supporting cutoff."
            else:
                question+="Reconcile entries to supporting records."
            if "Sign reversal" in flags:
                question+=" Which entries reversed the balance?"
        output.append(dict(Account=code,Description=r["Description"],Class=r["Class"],Match=match,
                           Prior=a,Current=b,Change=delta,Percent=pct,Priority=priority(flags),
                           Planning=abs(delta)>=scaled.planning,Reason=reason,Inquiry=question))
    return pd.DataFrame(output),rates,risk
