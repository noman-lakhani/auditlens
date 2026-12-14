"""Memory-only import, account normalization and period reconciliation."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from io import BytesIO
import csv
import re
from zipfile import ZipFile
from openpyxl import load_workbook
import pandas as pd

ALIASES = {
    "Account": "account|account number|account id|gl code|account no|gl account|acct no|number|code|account code",
    "Description": "description|account name|account description|name|acct name|gl description",
    "Debit": "debit|dr|debits|debit balance|debit amount",
    "Credit": "credit|cr|credits|credit balance|credit amount",
    "Net": "balance|net balance|net|net amount|ending balance",
    "Year": "year|fiscal year|fy|reporting year",
    "Class": "class|type|account type|classification|account classification|category"
}
CLASSES = ["Assets","Liabilities","Equity","Revenue","Expenses","Contra-assets","Contra-revenue"]
CREDIT = {"Liabilities","Equity","Revenue","Contra-assets"}
SKIP = "—"
BOTH = "Debit and credit"
NET = "Signed net • debit positive"
REVERSE = "Signed net • credit positive"


def clean(value):
    return "" if value is None or pd.isna(value) else str(value).strip()


def key(value):
    return re.sub("[^a-z0-9]", "", clean(value).lower())


def recognize(columns):
    return {field: next((c for c in columns if key(c) in {key(x) for x in aliases.split("|")}), SKIP)
            for field,aliases in ALIASES.items()}


def classify(value):
    lookup = {key(c): c for c in CLASSES}
    lookup.update(asset="Assets", liability="Liabilities", expense="Expenses",
                  contraasset="Contra-assets", revenues="Revenue", contrarevenues="Contra-revenue")
    return lookup.get(key(value), "")


def read_upload(name, data):
    if any(x in name for x in ("/","\\","\x00")) or len(name)>255:
        raise ValueError("Use a plain filename without directory components.")
    if not data or len(data)>10_000_000:
        raise ValueError("Choose a nonempty file under 10 MB.")
    def frame(rows):
        header = [clean(x) for x in next(rows, [])]
        if any(re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]",x) for x in header):
            raise ValueError("Use one row of plain-text headers.")
        if not header:
            return pd.DataFrame()
        if any(len(x)>120 or x.startswith("=") for x in header) or len(header)>100 or len(set(header))!=len(header) or not all(header) or SKIP in header:
            raise ValueError("Use one row of unique column names, with no blank headings.")
        records = []
        for line_number,row in enumerate(rows,1):
            if line_number>5000 or any(len(clean(v))>2048 for v in row):
                raise ValueError("Limit each sheet to 5,000 rows and each field to 2,048 characters.")
            if len(records)>=5000 or len(row)>len(header):
                raise ValueError("Check the column count or split sheets over 5,000 records.")
            if any(re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]",clean(v)) for v in row):
                raise ValueError("Use one plain-text table without control characters.")
            if any(clean(v) for v in row):
                if any(clean(v).startswith("=") for v in row):
                    raise ValueError("Use one values-only table. Convert formula cells to values.")
                records.append([clean(v) for v in row]+[""]*(len(header)-len(row)))
        return pd.DataFrame(records, columns=header)
    try:
        if name.lower().endswith(".csv"):
            text = data.decode("utf-8-sig")
            delim = ";" if text.splitlines()[0].count(";")>text.splitlines()[0].count(",") else ","
            return {"CSV":frame(csv.reader(text.splitlines(keepends=True),delimiter=delim,strict=True))}
        if not name.lower().endswith(".xlsx"):
            raise ValueError("Choose .csv or .xlsx.")
        with ZipFile(BytesIO(data)) as z:
            if len(z.infolist())>1000 or any(x.startswith("/") or ".." in x.split("/") for x in z.namelist()):
                raise ValueError("Choose a standard workbook with simple internal paths.")
            if sum(x.file_size for x in z.infolist())>50_000_000:
                raise ValueError("Workbook too large. Export smaller value-only worksheets.")
        book = load_workbook(BytesIO(data), read_only=True, data_only=False,keep_links=False)
        try:
            if len(book.worksheets)>20:
                raise ValueError("Choose a workbook with at most 20 sheets.")
            result = {}
            used_cells=0
            for ws in book:
                used_cells+=(ws.max_column or 0)*(ws.max_row or 0)
                if used_cells>600000:
                    raise ValueError("Limit each workbook to 600,000 cells.")
                if (ws.max_column or 0)>100 or (ws.max_row or 0)>5001:
                    raise ValueError("Limit each sheet to 100 columns and 5,000 rows.")
                try:
                    result[ws.title] = frame(ws.values)
                except ValueError as exc:
                    result[ws.title] = pd.DataFrame()
                    result[ws.title].attrs["problem"] = "Use unique nonblank headings and a rectangular table. Check the selected worksheet."
            if not result:
                raise ValueError("No worksheets found.")
            return result
        finally:
            book.close()
    except Exception as exc:
        if type(exc) is ValueError and str(exc).startswith(("Choose","Use one","Check the","Workbook too","Limit each","No worksheets")):
            raise
        raise ValueError("Cannot read this file. Export an unencrypted .xlsx or UTF-8 CSV with headers.") from None


def amount(value):
    text = clean(value)
    if not text:
        return None
    if text.startswith("(") and text.endswith(")"):
        text = "-"+text[1:-1]
    if not re.fullmatch(r"[+-]?[$€£]?(?:[0-9]{1,13}|[0-9]{1,3}(?:,[0-9]{3}){1,4})(?:[.][0-9]{1,2})?",text):
        raise ValueError
    number = Decimal(re.sub("[$€£,]","",text))
    if abs(number)>Decimal("999999999999.99"):
        raise ValueError
    return int(number*100)


def check_currency(rows, expected=None):
    """Reject contradictory evidence before stripping currency symbols."""
    codes={c for r in rows for c in r.get("Currency evidence",())}
    dollar="$" in codes
    codes.discard("$")
    if expected:
        codes.add(expected)
    if (len(codes)>1 or any(not re.fullmatch("[A-Z]{3}",c) for c in codes)
            or dollar and codes and not codes.intersection({"USD","CAD","AUD","NZD","HKD","SGD","MXN"})):
        raise ValueError("Conflicting currency codes or symbols. Use one currency and verify the source.")


def currency_evidence(row,amounts):
    found={clean(v).upper() for k,v in row.items() if key(k) in ("currency","currencycode","ccy") and clean(v)}
    found.update({"€":"EUR","£":"GBP","$":"$"}[s] for s in "$€£" if any(s in v for v in amounts))
    return tuple(sorted(found))


def normalize(df, mapping, mode, year):
    if mode not in (BOTH,NET,REVERSE):
        raise ValueError("Choose a recognized balance format.")
    if df.empty:
        raise ValueError("Empty worksheet. Select a sheet with account rows.")
    fields = ["Account","Description","Class","Year"] + (["Debit","Credit"] if mode==BOTH else ["Net"])
    chosen = [mapping.get(f,SKIP) for f in fields]
    used = [c for c in chosen if c!=SKIP]
    if len(used)!=len(set(used)) or any(c not in df for c in used):
        raise ValueError("Map each source column only once.")
    if any(mapping.get(f,SKIP)==SKIP for f in fields if f not in ("Class","Year")):
        raise ValueError("Map account, description and the selected balance columns.")
    records = []
    for i,row in enumerate(df.to_dict("records"),2):
        get = lambda f: clean(row.get(mapping.get(f,SKIP)))
        fy = re.sub(r"^FY\s*","",get("Year"),flags=re.I)
        issues = []
        if mapping.get("Year",SKIP)!=SKIP:
            if not re.fullmatch(r"[0-9]{4}",fy):
                issues.append("Missing or invalid fiscal year. Enter a four-digit year.")
            elif fy!=str(year):
                continue
        code,name = get("Account"),get("Description")
        if not code or len(code)>80 or code.startswith("="):
            issues.append("Supply a valid account ID as text.")
        if not name or len(name)>250 or name.startswith("="):
            issues.append("Supply a short account description as text.")
        d=c=0
        numeric_error=False
        try:
            if mode==BOTH:
                d,c=amount(get("Debit")),amount(get("Credit"))
                if d is None and c is None:
                    raise ValueError
                d,c=d or 0,c or 0
                if min(d,c)<0 or (d and c):
                    issues.append("Use one nonnegative side or choose signed net mode.")
                    numeric_error=True
            else:
                net=amount(get("Net"))
                if net is None:
                    raise ValueError
                net *= 1 if mode==NET else -1
                d,c=max(net,0),max(-net,0)
        except (ValueError,InvalidOperation):
            issues.append("Invalid amount. Enter a number with up to two decimals, without formulas.")
            numeric_error=True
            d=c=0
        records.append(dict(Year=year,Row=i,Account=code,Description=name,Source=get("Class"),
                            **{"Currency evidence":currency_evidence(row,[get(k) for k in fields[4:]])},
                            Class=classify(get("Class")),Debit=d,Credit=c,Errors=issues,Invalid=numeric_error))
    if not records:
        raise ValueError(f"No records for {year}. Check the selected year and worksheet.")
    check_currency(records)
    return records


@dataclass
class Result:
    periods: list
    metrics: list
    issues: list
    unmatched: set

    @property
    def critical(self):
        return sum(x["Severity"]=="Critical" for x in self.issues)


def validate(periods, overrides=None):
    from collections import Counter
    overrides = overrides or {}
    periods = [[dict(r,Class=overrides.get((r["Year"],r["Account"]),r["Class"])) for r in rows]
               for rows in periods]
    issues,metrics=[],[]
    bad=set()
    def note(r,message,critical=True):
        issues.append(dict(Severity="Critical" if critical else "Warning",Year=r["Year"],
                           Account=r.get("Account",""),Row=r.get("Row",""),Action=message))
        if critical:
            bad.add((r["Year"],r.get("Row")))
    for rows in periods:
        counts=Counter(r["Account"] for r in rows)
        for r in rows:
            for message in r["Errors"]:
                note(r,message)
            if counts[r["Account"]]>1:
                note(r,"Duplicate account ID. Consolidate or correct the source rows.")
            if r["Class"] not in CLASSES:
                note(r,"Unmapped account. Choose a standard classification.")
            elif (r["Credit"] if r["Class"] not in CREDIT else r["Debit"])>0:
                note(r,"Unexpected balance side. Check the sign and classification.",False)
            if r["Source"] and classify(r["Source"]) and r["Class"]!=classify(r["Source"]):
                note(r,"Classification overridden. Verify against the source.",False)
    old,new=({r["Account"]:r for r in rows} for rows in periods)
    unmatched=set(old)^set(new)
    for code in sorted(unmatched):
        note(new.get(code) or old[code],("New" if code in new else "Discontinued")+
             " account. Absent period treated as zero only for comparison. Verify completeness.",False)
    for code in sorted(set(old)&set(new)):
        a,b=old[code],new[code]
        if a["Class"]!=b["Class"]:
            note(b,"Inconsistent classifications. Resolve the mapping across years.")
        if a["Description"]!=b["Description"]:
            note(b,"Description changed. Confirm both descriptions refer to the same account.",False)
        if (a["Debit"]-a["Credit"])*(b["Debit"]-b["Credit"])<0:
            note(b,"Sign reversal. Review entries and classification.",False)
    for rows in periods:
        year=rows[0]["Year"]
        d,c=[sum(r[k] for r in rows if not r["Invalid"]) for k in ("Debit","Credit")]
        invalid=sum(r["Invalid"] for r in rows)
        if d!=c:
            note(dict(Year=year),"Out of balance. Reconcile debits and credits before analysis.")
        metrics.append({"Year":year,"Records":len(rows),"Valid rows":sum((year,r["Row"]) not in bad for r in rows),
                        "Accounts":len(set(r["Account"] for r in rows)-{""}),
                        "Unmapped":sum(r["Class"] not in CLASSES for r in rows),"Invalid amounts":invalid,
                        "Debits":d/100,"Credits":c/100,"Difference":(d-c)/100,
                        "Reconciliation":"Incomplete" if invalid else "Out of balance" if d!=c else "Balanced"})
    return Result(periods,metrics,issues,unmatched)
