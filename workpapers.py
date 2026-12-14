"""Excel snapshot. Calculated values remain readable without an Excel formula engine."""
from datetime import date
from io import BytesIO
from textwrap import wrap
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as col
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.properties import PageSetupProperties
from engagement import PENDING
from variance import CREDITS

TITLES = ["Audit Summary", "Trial Balance Reconciliation", "Variance Analysis",
          "Flagged Accounts", "Audit Inquiries", "Equity Rollforward Check"]
NAVY, TEAL, INK = "122F49", "006A65", "17324A"
MONEY = '"$"#,##0;("$"#,##0);"-"'
PCT = '0.00%;(0.00%);0.00%'
FIELDS = ["Management explanation", "Evidence reference", "Preparer conclusion",
          "Reviewer comments", "Review status"]


def fill(color):
    return PatternFill("solid", fgColor=color)


def sheet(book, number, note, headers, widths):
    ws = book.create_sheet(TITLES[number-1])
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.sheet_properties.tabColor = TEAL if number in (1,4,5) else NAVY
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.print_title_rows = "1:5"
    ws.oddFooter.center.text = "AuditLens    /    Fictional training file    /    &P of &N"
    ws.freeze_panes = "B6"
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[col(i)].width = width
    for i, text in enumerate((
        f"AUDITLENS     /     WP-{number:02}     /     Harborline Supply Co. (fictional)",
        ws.title,
        f"Years ended December 31, 2024 and 2025    •    USD    •    Prepared {date.today():%d %b %Y}",
        note), 1):
        ws.merge_cells(start_row=i, end_row=i, start_column=1, end_column=len(headers))
        cell = ws.cell(i, 1, text)
        cell.font = Font(name="Helvetica Neue", size=15 if i == 2 else 10, bold=i<=2,
                         color="FFFFFF" if i<=2 else NAVY)
        cell.fill = fill(NAVY if i<=2 else "E8F4F2")
        cell.alignment = Alignment(vertical="center", indent=1, wrap_text=True)
        ws.row_dimensions[i].height = [22,31,22,38][i-1]
    ws.append(headers)
    for cell in ws[5]:
        cell.fill = fill(TEAL)
        cell.font = Font(name="Helvetica Neue", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[5].height = 36
    return ws


def line(ws, values, money=(), pct=(), alert=(), inputs=(), total=False):
    ws.append(values)
    n = ws.max_row
    height = 26
    for i, cell in enumerate(ws[n], 1):
        editable = i in inputs
        bg = "DBEAFB" if editable else "FFE8BC" if i in alert else "D8EEEA" if total else ("F1F5F9" if n%2 else "FFFFFF")
        cell.fill = fill(bg)
        cell.font = Font(name="Helvetica Neue", size=10, bold=total or i in alert,
                         color="124C8D" if editable else INK)
        cell.alignment = Alignment(wrap_text=True, vertical="center", indent=1,
                                   horizontal="right" if i in money or i in pct else "left")
        if i in money or i in pct:
            cell.number_format = MONEY if i in money else PCT
        if isinstance(cell.value, str) and cell.data_type != "f":
            width = int(ws.column_dimensions[col(i)].width * .82)-3
            height = max(height, 16*len(wrap(cell.value, width))+10)
    ws.row_dimensions[n].height = max(height, 60 if inputs else 0)


def finish(ws, last=None):
    end = col(ws.max_column)
    ws.auto_filter.ref = f"A5:{end}{last or ws.max_row}"
    ws.print_area = f"A1:{end}{ws.max_row}"
    if ws.cell(5,ws.max_column).value == "Review status":
        dv = DataValidation(type="list", formula1='"Not started,In progress,Ready for review,Reviewed"', showErrorMessage=True)
        ws.add_data_validation(dv)
        dv.add(f"{end}6:{end}{ws.max_row}")


def equity_status(opening, closing=None):
    if closing is None or pd.isna(closing):
        return PENDING
    return "Agrees" if opening == closing else "Difference — investigate"


def export(snapshot, closing=None):
    book = Workbook()
    book.remove(book.active)
    book.calculation.fullCalcOnLoad = True
    table, flags, limits = snapshot.table, snapshot.flagged, snapshot.limits
    prior, current = [f.set_index("Account") for f in snapshot.frames]
    opening = int(table.loc[table.Account == "3100","2025"].iloc[0])
    status = equity_status(opening, closing)
    ws = sheet(book,1,"Automated screening only. Review WP-04, document responses in WP-05 and obtain closing records for WP-06.",
               ["Measure","Snapshot","Interpretation / source"],[34,36,70])
    for label, value, detail, fmt in [
        ("Accounts compared",len(table),"WP-02 matches the two fictional pre-closing trial balances.",""),
        ("Flagged accounts",len(flags),"WP-04 lists movements for follow-up. Flags do not establish errors.",""),
        ("Dollar screen",limits.dollars,"Both screens must be met in absolute terms.","$"),
        ("Percentage screen",limits.percent/100,"Applied before rounding. New balances and reversals trigger separate flags.","%"),
        ("Investigation threshold",limits.investigation,"Independently triggers review for a movement at or above this amount.","$"),
        ("Planning materiality",limits.planning,"Context only. Does not trigger a flag or determine priority.","$"),
        ("At planning level",int(table["At planning level"].sum()),"Movements meeting the planning benchmark.",""),
        ("Gross receivables growth",snapshot.rates[0],"Account 1100 before the allowance.","rate"),
        ("Net revenue growth",snapshot.rates[1],"Product and service sales less returns.","rate"),
        ("Receivables indicator","Unavailable" if None in snapshot.rates else "Review" if snapshot.risk else "No trigger","Review if receivables growth exceeds net revenue growth.",""),
        ("Equity check",status,"WP-06 requires confirmed prior closing retained earnings.",""),
        ("Review order","High → Medium → Routine","High for reversals or faster receivables growth, then Medium for investigation amounts, then Routine for other flags.",""),
        ("Documentation","WP-05","Blue cells are for human input. Save completed copies separately. Re-export to change thresholds.","")]:
        if fmt == "rate":
            value = "Unavailable" if value is None else value/100
        line(ws,[label,value,detail],money=[2] if fmt=="$" else [],pct=[2] if fmt in ("%","rate") else [],
             alert=[2] if value in (PENDING,"Review","Unavailable","Difference — investigate") else [])
    for y, frame in zip((2024,2025),(prior,current)):
        diff = int(frame.Debit.sum()-frame.Credit.sum())
        line(ws,[f"{y} debit less credit",diff,"Out of balance" if diff else "Balanced • see WP-02 for independent SUM checks."],money=[2],alert=[2,3] if diff else [])
    finish(ws)
    ws = sheet(book,2,"Source files: trial_balance_2024.xlsx and trial_balance_2025.xlsx. Debit and credit columns are unsigned. Normal-side balances appear in WP-03.",
               ["Account","Account name","Normal side","2024 debit","2024 credit","2025 debit","2025 credit"],[15,36,17,20,20,20,20])
    for code in current.index:
        line(ws,[code,current.at[code,"Account name"],"Credit" if code in CREDITS else "Debit",
                 *[int(f.at[code,k]) for f in (prior,current) for k in ("Debit","Credit")]],money=range(4,8))
    last = ws.max_row
    line(ws,["Total","All accounts",None,*[f"=SUM({c}6:{c}{last})" for c in "DEFG"]],money=range(4,8),total=True)
    t = last+1
    line(ws,["Check","Debit less credit",None,f"=D{t}-E{t}",None,f"=F{t}-G{t}",None],money=[4,6],total=True)
    for c in "DF":
        ws.conditional_formatting.add(f"{c}{t+1}",CellIsRule(operator="notEqual",formula=["0"],fill=fill("FFD4BC")))
    finish(ws,last)
    for number, rows in ((3,table),(4,flags)):
        headers = ["Account","Account name","2024","2025","Change ($)","Change (%)","Priority","Planning level met","Reason for review"]
        widths = [14,30,16,16,17,16,17,15,57]
        if number == 3:
            headers += ["Source check"]
            widths += [16]
        ws = sheet(book,number,"Normal side is positive. N/A means growth from zero. Source check compares both years and the change to WP-02. Filtered views do not change totals." if number==3 else "Ordered by preliminary review priority. Follow up in WP-05. Planning materiality is a separate benchmark.",
                   headers,widths)
        for _, r in rows.iterrows():
            pct = r["Change (%)"]
            values = [r.Account,r["Account name"],r["2024"],r["2025"],r["Change ($)"],
                      "N/A" if pd.isna(pct) else pct/100,r.Priority,"Yes" if r["At planning level"] else "No",r.Reason]
            if number == 3:
                n = ws.max_row+1
                source = "'Trial Balance Reconciliation'!"
                def amount(a,b):
                    return f'SUMIF({source}$A$6:$A${last},VALUE(A{n}),{source}${a}$6:${a}${last})-SUMIF({source}$A$6:$A${last},VALUE(A{n}),{source}${b}$6:${b}${last})'
                sign = -1 if int(r.Account) in CREDITS else 1
                values.append(f'=IF(AND(C{n}={sign}*({amount("D","E")}),D{n}={sign}*({amount("F","G")}),E{n}=D{n}-C{n}),"OK","Check")')
            line(ws,values,money=[3,4,5],pct=[6],alert=[7] if r.Reason else [])
        if rows.empty:
            line(ws,["None","No flags under the selected rules."])
        if number==3:
            ws.conditional_formatting.add(f"J6:J{last}",CellIsRule(operator="equal",formula=['"Check"'],fill=fill("FFD4BC")))
        finish(ws)
    ws = sheet(book,5,"Automated questions only. Complete the blue fields after obtaining evidence. Empty cells indicate no documentation provided.",
               ["Account","Account name","Priority","Preliminary inquiry",*FIELDS],[14,26,16,48,26,20,26,26,20])
    for _,r in flags.iterrows():
        line(ws,[r.Account,r["Account name"],r.Priority,r.Inquiry,None,None,None,None,"Not started"],alert=[3],inputs=range(5,10))
    if flags.empty:
        line(ws,["None","No inquiries required by current rules."]+[None]*7)
    finish(ws)
    ws = sheet(book,6,"Account 3100 • Obtain the final 2024 closing ledger and evidence for distributions or adjustments before concluding.",
               ["Procedure","2024 ending","2025 beginning","Automated observation",*FIELDS],[26,18,18,32,24,20,24,24,20])
    line(ws,["Compare retained earnings",closing,opening,status,None,None,None,None,"Not started"],money=[2,3],
         alert=[4] if status!="Agrees" else [],inputs=range(5,10))
    finish(ws)
    output = BytesIO()
    book.save(output)
    return output.getvalue()
