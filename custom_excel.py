"""Company-specific workpapers and validation reports, generated in memory."""
from datetime import date
from io import BytesIO
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from workpapers import sheet, line, finish, PCT, FIELDS, fill
from engagement import PENDING
from custom_analysis import analyze
from imports import CREDIT
import pandas as pd


def literal(cell,value):
    cell.value=value
    if isinstance(value,str):
        cell.data_type="s"


def save(book):
    data=BytesIO()
    book.save(data)
    return data.getvalue()


def validation_file(result, metadata):
    book=Workbook()
    book.remove(book.active)
    for name,rows in [
        ("Engagement",[{"Field":k,"Value":v} for k,v in metadata.items()]),
        ("Reconciliation",result.metrics),
        ("Exceptions",result.issues or [{"Result":"No exceptions"}]),
        ("Mappings",[{"Year":r["Year"],"Row":r["Row"],"Account":r["Account"],
                      "Description":r["Description"],"Source type":r["Source"],"Classification":r["Class"]}
                     for period in result.periods for r in period])]:
        ws=book.create_sheet(name)
        ws.append(list(rows[0]))
        for cell in ws[1]:
            cell.fill=fill("B8E1DB")
        for i,row in enumerate(rows,2):
            for j,value in enumerate(row.values(),1):
                literal(ws.cell(i,j),value)
        for j,k in enumerate(rows[0],1):
            ws.column_dimensions[get_column_letter(j)].width=min(100,max(18,max(len(str(r[k])) for r in rows)+3))
        for row in ws.iter_rows(min_row=2):
            for c in row:
                if ws.cell(1,c.column).value in ("Debits","Credits","Difference"):
                    c.number_format='#,##0.00;(#,##0.00);0.00'
        ws.freeze_panes="B2"
        ws.auto_filter.ref=ws.dimensions
    return save(book)


def custom_export(e,limits):
    table,rates,risk=analyze(e,limits)
    flags=table[table.Reason!=""].sort_values("Priority",kind="stable")
    y,z=e.years
    book=Workbook()
    book.remove(book.active)
    fmt=f'"{e.currency} "#,##0.00;("{e.currency} "#,##0.00);"-"'
    def page(n,note,headers,widths):
        ws=sheet(book,n,note,headers,widths)
        literal(ws["A1"],f"AuditLens    /    WP-{n:02}    /    {e.company}    /    {e.reference}")
        literal(ws["A3"],f"{e.dates[0]} and {e.dates[1]}   •   {e.currency}   •   Prepared {date.today()}")
        ws.row_dimensions[1].height=42
        return ws

    def add(values,money=(),formulas=(),**kwargs):
        line(ws,values,money=money,**kwargs)
        for cell in ws[ws.max_row]:
            if cell.column in money:
                cell.number_format=fmt
            if cell.data_type=="f" and cell.column not in formulas:
                cell.data_type="s"

    ws=page(1,"Snapshot of the confirmed import. Review all warnings. No evidence or conclusions are inferred.",
            ["Item","Result","Context"],[30,50,68])
    add(["Company",e.company,e.industry])
    add(["Engagement",e.reference,e.period])
    for i,m in enumerate(e.result.metrics):
        add([str(m["Year"]),e.sources[i],f"{m['Records']} records • {m['Valid rows']} valid • {m['Reconciliation']}"])
        add(["Debit less credit",m["Difference"],f"{m['Unmapped']} unmapped • {m['Invalid amounts']} invalid amounts"],[2])
    add(["Validation","0 critical errors",f"{len(e.result.issues)} warnings • {len(e.result.unmatched)} unmatched IDs"])
    add(["Accounts",len(table),f"{len(flags)} flagged • {int(table.Planning.sum())} at planning level"])
    add(["Dollar screen",limits.dollars,"Both screens must be met."],[2])
    add(["Percentage screen",limits.percent/100,"Absolute movement before rounding."],pct=[2])
    add(["Investigation",limits.investigation,"Independent review threshold."],[2])
    add(["Planning materiality",limits.planning,"Context only."],[2])
    for label,rate in zip(("Gross receivables","Net revenue"),rates):
        add([label,rate/100 if rate is not None else "Unavailable","Year-over-year growth"],pct=[2])
    add(["Receivables indicator","Unavailable" if None in rates else "Review" if risk else "No trigger",
         "Selected IDs: "+(", ".join(e.receivables) or "None")])
    for item in e.result.issues:
        add([f"Warning • {item['Year']}",item["Account"],item["Action"]],alert=[1])
    finish(ws)
    old,new=({r["Account"]:r for r in rows} for rows in e.result.periods)
    ws=page(2,"Blank amounts indicate an absent account. WP-03 uses zero only for the absent side of the comparison.",
            ["Account",f"{y} description",f"{z} description","Class","Normal side",f"{y} debit",f"{y} credit",f"{z} debit",f"{z} credit","Match"],
            [18,28,28,21,16,22,22,22,22,18])
    for r in table.itertuples():
        code=r.Account
        add([code,old.get(code,{}).get("Description"),new.get(code,{}).get("Description"),r.Class,
             "Credit" if r.Class in CREDIT else "Debit",
             *[side[code][k]/100 if code in side else None for side in (old,new) for k in ("Debit","Credit")],r.Match],
            range(6,10),alert=[10] if r.Match!="Both" else [])
    last=ws.max_row
    add(["Totals",None,None,None,None,*[f"=SUM({c}6:{c}{last})" for c in "FGHI"],None],range(6,10),range(6,10),total=True)
    t=last+1
    add(["Difference",None,None,None,None,f"=ROUND(F{t}-G{t},2)",None,f"=ROUND(H{t}-I{t},2)",None,None],
        [6,8],[6,8],total=True)
    finish(ws,last)
    for n,items in [(3,table),(4,flags)]:
        ws=page(n,"Positive means normal side. New or discontinued accounts use zero for the missing period. N/A means growth from zero.",
                ["Account","Description","Match",str(y),str(z),"Change","Change %","Priority","Planning met","Reason","Change check"],
                [17,28,16,22,22,22,15,17,14,46,15])
        for r in items.itertuples():
            i=ws.max_row+1
            add([r.Account,r.Description,r.Match,r.Prior/100,r.Current/100,r.Change/100,
                 "N/A" if pd.isna(r.Percent) else r.Percent/100,r.Priority,"Yes" if r.Planning else "No",r.Reason,
                 f'=IF(ROUND(E{i}-D{i}-F{i},2)=0,"OK","Check")'],[4,5,6],[11],pct=[7],alert=[8] if r.Reason else [])
        if items.empty:
            add(["None","No flags"]+[None]*9)
        finish(ws)
    ws=page(5,"Preliminary questions only. Complete blue cells after review.",
            ["Account","Description","Priority","Inquiry",*FIELDS],[17,28,16,48,26,20,26,26,20])
    for r in flags.itertuples():
        add([r.Account,r.Description,r.Priority,r.Inquiry,None,None,None,None,"Not started"],inputs=range(5,10))
    if flags.empty:
        add(["None","No flags"]+[None]*7)
    finish(ws)
    ws=page(6,"Only a confirmed beginning retained earnings account is shown. Obtain verified prior closing records before comparing.",
            ["Opening ID",f"{y} closing",f"{z} opening","Observation",*FIELDS],[20,22,22,32,24,20,24,24,20])
    opening=table.loc[table.Account==e.retained,"Current"]
    add([e.retained or "Unmapped",None,int(opening.iloc[0])/100 if e.retained in new else None,PENDING,
         None,None,None,None,"Not started"],[2,3],alert=[4],inputs=range(5,10))
    finish(ws)
    return save(book)
