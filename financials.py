"""Annual statement extraction and review. No trial balance is inferred from a PDF."""
import re
from collections import defaultdict
from decimal import Decimal
from io import BytesIO
import pandas as pd
import pdfplumber
from imports import key,amount,recognize,normalize,BOTH,NET,CLASSES,SKIP
from custom_analysis import balance

LABELS={
"Cash":"cash and cash equivalents|cash & equivalents|cash equivalents",
"Accounts receivable":"trade receivables|accounts receivable net|net accounts receivable|trade debtors",
"Inventory":"inventories|merchandise inventory|finished goods inventory",
"Current assets":"total current assets",
"Total assets":"assets",
"Current liabilities":"total current liabilities",
"Total liabilities":"liabilities",
"Equity":"total equity|shareholders equity|total shareholders equity|stockholders equity|total stockholders equity|owners equity",
"Revenue":"sales|total revenue|revenues|net sales|net revenue|total revenues|sales revenue",
"Cost of goods sold":"cost of sales|cogs|cost of revenue",
"Gross profit":"gross margin",
"Operating expenses":"total operating expenses",
"Operating income":"income from operations|operating profit",
"Interest expense":"finance costs",
"Income tax expense":"income taxes|tax expense",
"Net income":"profit for the year|net profit|net earnings|net income loss",
"Operating cash flow":"net cash from operating activities|cash flows from operating activities",
"Investing cash flow":"net cash from investing activities|cash flows from investing activities",
"Financing cash flow":"net cash from financing activities|cash flows from financing activities",
"Net change in cash":"net increase in cash|net decrease in cash|net increase decrease in cash and cash equivalents|net change in cash and cash equivalents",
"Beginning cash":"cash and cash equivalents at beginning of year|beginning cash balance",
"Ending cash":"cash and cash equivalents at end of year|ending cash balance",
"Net credit sales":"credit sales net",
"Interest-bearing debt":"total debt|interest bearing borrowings",
"Short-term investments":"marketable securities",
"Opening equity":"beginning equity|equity at beginning of year",
"Dividends":"dividends declared|dividends paid",
"Closing equity":"ending equity|equity at end of year",
"Total expenses":"expenses",
"Other operating income":"other operating gains",
"FX effect":"effect of exchange rates on cash",
}
for category in ("Operating","Investing","Financing"):
    LABELS[category+" cash flow"]+="|"+"|".join(
        "net cash "+v+" "+category.lower()+" activities" for v in
        ("provided by","used in","provided by used in","generated from","used for"))
INDEX={key(v):name for name,aliases in LABELS.items() for v in [name,*aliases.split("|")]}
YEAR=r"(?<![0-9])(?:19|20)[0-9]{2}(?![0-9])"
TOKEN=r"(?:[-–—]|\(?[-+]?[$€£]?(?:[0-9]+(?:,[0-9]{3})*)(?:[.][0-9]{1,2})?\)?)"


def page_rows(text,filename,page):
    years=[]
    heading=""
    period_hint=""
    currency=""
    unit=None
    output=[]
    for raw in text.splitlines():
        line=raw.strip().replace("−","-").replace("’","'")
        if not line or len(line)>800:
            continue
        line=re.sub(r"([$€£(])\s+(?=\d)",r"\1",line)
        dates=re.findall(YEAR,line)
        if re.search(r"\b(?:December|January|February|March|April|May|June|July|August|September|October|November)\s+[0-9]{1,2}\b",line,re.I):
            period_hint=line
        if re.search(r"\b(?:thousands|millions)\b",line,re.I) and "thousand" in line.lower() and "million" in line.lower():
            unit=None
            continue
        if not years or dates or re.search("thousands|millions|in units",line,re.I):
            codes=set(re.findall(r"\b(?:USD|CAD|AUD|EUR|GBP|JPY|INR|CHF|NZD|CNY)\b",line.upper()))
            if codes:
                currency=next(iter(codes)) if len(codes)==1 else ""
            elif not currency:
                currency=next((v for k,v in [("€","EUR"),("£","GBP"),("$","$")] if k in line),"")
            if re.search(r"\bmillions?\b",line,re.I):
                unit=1000000
            elif re.search(r"\bthousands?\b|000s",line,re.I):
                unit=1000
            elif re.search(r"in units|whole dollars|actual dollars",line,re.I):
                unit=1
        match=re.match(r"^(.*?[A-Za-z.)])\s+("+TOKEN+r"(?:\s+"+TOKEN+r")*)$",line)
        name=match[1].strip() if match else line
        item=INDEX.get(key(name))
        if dates and not item and (not match or not years or re.search("year|dec|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|as of",line,re.I)
                                   or re.fullmatch(r"[0-9 ,./|-]+",line)):
            years=dates if len(set(dates))==len(dates) and len(dates)<=10 else []
            heading=period_hint+" • "+line if period_hint and period_hint!=line else line
            continue
        if not item:
            continue
        values=match[2].split() if match else []
        if not years or len(values)!=len(years):
            values=[""]*max(1,len(years))
        for y,v in zip(years or [""],values):
            try:
                cents=amount(v)
            except ValueError:
                cents=None
            symbol=next((x for x in "$€£" if x in v),"")
            cc=currency or {"€":"EUR","£":"GBP"}.get(symbol,symbol)
            if (symbol=="€" and cc!="EUR") or (symbol=="£" and cc!="GBP") or (symbol=="$" and cc not in {"USD","CAD","AUD","NZD","$"}):
                cc="Conflict"
                cents=None
            output.append({"Include":cents is not None and bool(y),"Item":item,"Original label":name,
                           "Year":y,"Amount":None if cents is None else cents/100,"Currency":cc,
                           "Multiplier":unit,"File":filename,"Page":page,"Period header":heading,"Source text":raw,
                           "Status":"Missing or ambiguous" if cents is None else "Review required"})
    return output


def extract(data,filename):
    if len(data)>10_000_000 or not data.startswith(b"%PDF-"):
        raise ValueError("Choose a PDF under 10 MB.")
    rows,missing=[],[]
    try:
        with pdfplumber.open(BytesIO(data)) as doc:
            if len(doc.pages)>60:
                raise ValueError
            for i,p in enumerate(doc.pages,1):
                text=p.extract_text() or ""
                if len(text)>120000:
                    raise ValueError
                found=page_rows(text,filename,i)
                if not found:
                    missing.append(i)
                rows.extend(found)
                p.close()
                if len(rows)>1500:
                    raise ValueError
    except Exception:
        raise ValueError("Unable to read this PDF. Use an unlocked text report of at most 60 pages and 1,500 figures.") from None
    if not rows:
        raise ValueError("No reliable statement rows found. Scans and images require a text export. OCR is disabled.")
    return rows,missing


def confirm(rows,approved):
    if not approved:
        raise ValueError("Explicit confirmation is required.")
    result=defaultdict(dict)
    currencies=set()
    trace=[]
    for r in rows:
        if not r["Include"]:
            continue
        y=str(r["Year"]).strip()
        code=str(r["Currency"]).strip().upper()
        if not re.fullmatch(YEAR,y) or not re.fullmatch("[A-Z]{3}",code) or pd.isna(r["Multiplier"]) or r["Multiplier"] not in (1,1000,1000000):
            raise ValueError("Check each included year, three-letter currency and multiplier.")
        if pd.isna(r["Amount"]) or r["Item"] not in LABELS or r["Item"] in result[int(y)]:
            raise ValueError("Resolve missing or duplicate line items per year. Exclude any uncertain amounts.")
        try:
            value=Decimal(str(r["Amount"]))*int(r["Multiplier"])
            if not value.is_finite() or Decimal(str(float(value)))!=value or abs(value)>10**15 or value!=value.quantize(Decimal(".01")):
                raise ValueError
        except Exception:
            raise ValueError("Check the amount and scale of each included figure.") from None
        result[int(y)][r["Item"]]=float(value)
        currencies.add(code)
        trace.append({**r,"Normalized amount":float(value),"Review":"Confirmed by user"})
    if len(currencies)!=1:
        raise ValueError("Select figures from one currency only.")
    return dict(sorted(result.items())),currencies.pop(),trace


CHECKS=[
    ("Balance sheet","Total assets",{"Total liabilities":1,"Equity":1}),
    ("Gross profit","Gross profit",{"Revenue":1,"Cost of goods sold":-1}),
    ("Operating income","Operating income",{"Gross profit":1,"Operating expenses":-1}),
    ("Cash flow bridge","Net change in cash",{"Operating cash flow":1,"Investing cash flow":1,"Financing cash flow":1}),
    ("Closing cash","Ending cash",{"Beginning cash":1,"Net change in cash":1})]


def reconcile(data):
    checks=[]
    for y,d in data.items():
        for label,target,terms in CHECKS:
            terms=terms.copy()
            if label=="Operating income" and "Other operating income" in d:
                terms["Other operating income"]=1
            if label=="Cash flow bridge" and "FX effect" in d:
                terms["FX effect"]=1
            missing=sorted(({target}|set(terms))-set(d))
            diff=None if missing else float(Decimal(str(d[target]))-sum(Decimal(str(d[k]))*v for k,v in terms.items()))
            checks.append({"Year":y,"Check":label,"Difference":diff,"Result":"Missing inputs" if missing else "Failed" if diff else "Agrees",
                           "Missing":", ".join(missing)})
    return checks


def trial_rows(files):
    periods={}
    classes={}
    for source,df,assigned,mode in files:
        m=recognize(df.columns)
        if m["Year"]==SKIP:
            years=[assigned]
        else:
            years=sorted(set(re.sub("^FY *","",str(x).upper()) for x in df[m["Year"]]))
        for year in years:
            if not re.fullmatch(YEAR,str(year)) or int(year) in periods:
                raise ValueError("Use distinct four-digit years, with one trial balance per year.")
            rows=normalize(df,m,mode,int(year))
            if len(rows)>1000 or len({r["Account"] for r in rows})!=len(rows):
                raise ValueError("Check duplicate accounts or the 1,000-account trend limit.")
            for r in rows:
                code=r["Account"]
                if r["Errors"] or r["Class"] not in CLASSES or classes.setdefault(code,r["Class"])!=r["Class"]:
                    raise ValueError("Correct IDs, amounts, descriptions or inconsistent classifications in the source.")
                r["File"]=source
            if sum(r["Debit"]-r["Credit"] for r in rows):
                raise ValueError(f"{year} trial balance is out of balance.")
            periods[int(year)]=rows
    if not 2<=len(periods)<=10:
        raise ValueError("Provide between two and ten annual balances.")
    if len(classes)>1000:
        raise ValueError("Limit the combined chart of accounts to 1,000 unique IDs.")
    from imports import check_currency
    check_currency([r for rows in periods.values() for r in rows])
    return dict(sorted(periods.items()))


def trial_data(periods,mapping,preclosing=False,current_ids=()):
    data,trace={},[]
    for y,rows in periods.items():
        d=defaultdict(int)
        for r in rows:
            code=r["Account"]
            value=balance(r)
            d["GL "+code]=value
            target=mapping.get(code,SKIP)
            if target!=SKIP:
                d[target]+=value*(-1 if r["Class"] in ("Contra-revenue","Contra-assets") else 1)
            trace.append({k:r[k] for k in ("Year","File","Row","Account","Description","Class")}|
                         {"Debit":r["Debit"]/100,"Credit":r["Credit"]/100,"Target":target,
                          "Current asset":code in current_ids,"Normal balance":value/100})
        if current_ids and set(current_ids).issubset({r["Account"] for r in rows}):
            d["Current assets"]=sum(r["Debit"]-r["Credit"] for r in rows if r["Account"] in current_ids)
        if preclosing:
            # Each source row contributes exactly once to its class total.
            sums=defaultdict(int)
            for r in rows:
                sums[r["Class"]]+=r["Debit"]-r["Credit"]
            if "Assets" in sums:
                d["Total assets"]=sums["Assets"]+sums["Contra-assets"]
            if "Liabilities" in sums:
                d["Total liabilities"]=-sums["Liabilities"]
            if "Expenses" in sums:
                d["Total expenses"]=sums["Expenses"]
            if "Revenue" in sums and "Expenses" in sums:
                d["Revenue"]=-sums["Revenue"]-sums["Contra-revenue"]
                d["Net income"]=d["Revenue"]-d["Total expenses"]
                if "Equity" in sums:
                    d["Equity"]=-sums["Equity"]+d["Net income"]
                if "Cost of goods sold" in d:
                    d["Gross profit"]=d["Revenue"]-d["Cost of goods sold"]
                    if "Operating expenses" in d and "Other operating income" not in d:
                        d["Operating income"]=d["Gross profit"]-d["Operating expenses"]
        data[y]={k:v/100 for k,v in d.items()}
    return data,trace
