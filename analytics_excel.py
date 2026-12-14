"""Plain-text source cells prevent imported labels from becoming spreadsheet formulas."""
from io import BytesIO
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Alignment,Font,PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties
from journals import counts,population,RULES


def fields(values):
    return [{"Field":k,"Value":str(v)} for k,v in values.items()]


def report(tabs):
    wb=Workbook()
    wb.remove(wb.active)
    for i,(title,rows) in enumerate(tabs.items(),1):
        rows=rows or [{"Status":"No matching records"}]
        ws=wb.create_sheet(title)
        ws.sheet_view.showGridLines=False
        keys=list(rows[0])
        ws.merge_cells(start_row=1,end_row=1,start_column=1,end_column=max(2,len(keys)))
        ws["A1"]=f"AL-{i:02}   /   {title}   /   {date.today()}   /   Preliminary review only"
        ws["A1"].font=Font(color="FFFFFF",bold=True,size=13)
        ws["A1"].fill=PatternFill("solid",fgColor="17324A")
        ws.row_dimensions[1].height=30
        ws.append(keys)
        for c in ws[2]:
            c.font=Font(color="FFFFFF",bold=True)
            c.fill=PatternFill("solid",fgColor="006A65")
        for j,k in enumerate(keys,1):
            ws.column_dimensions[get_column_letter(j)].width=min(68,max(19,len(k)+5,max(len(str(r.get(k,""))) for r in rows)+4))
        for n,r in enumerate(rows,3):
            height=25
            for j,k in enumerate(keys,1):
                v=r.get(k)
                c=ws.cell(n,j,v)
                if isinstance(v,str):
                    c.data_type="s"
                    height=max(height,17*(len(v)//50+1)+7)
                if isinstance(v,float) and k in ("Value","Prior","Change","YoY %","Growth %","CAGR %"):
                    c.number_format='#,##0.0000;(#,##0.0000);0.0000'
                elif isinstance(v,float):
                    c.number_format='#,##0.00;(#,##0.00);0.00'
                c.alignment=Alignment(wrap_text=True,vertical="center")
                human=k in ("Evidence reference","Preparer conclusion","Reviewer comments","Review status")
                flag=k in ("Indicators","Reasons","Screen","Result","Status") and v not in ("","Balanced","Agrees","Within screen")
                c.fill=PatternFill("solid",fgColor="DEECFF" if human else "FFE8BC" if flag else "F0F6F8" if n%2 else "FFFFFF")
            ws.row_dimensions[n].height=min(400,height)
        ws.freeze_panes="B3"
        ws.auto_filter.ref=f"A2:{get_column_letter(len(keys))}{ws.max_row}"
        ws.print_title_rows="1:2"
        ws.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True)
        ws.page_setup.orientation="landscape"
        ws.page_setup.paperSize=ws.PAPERSIZE_A3
        ws.page_setup.fitToWidth=1
        ws.page_setup.fitToHeight=0
    stream=BytesIO()
    wb.save(stream)
    return stream.getvalue()


def journal_report(entries,results,params,sources):
    flagged=[{**r,"Evidence reference":None,"Preparer conclusion":None,"Reviewer comments":None,
              "Review status":"Not reviewed"} for r in results if r["Indicators"]]
    breakdown={k:sum(k in r["Indicators"].split(" | ") for r in results) for k in params["enabled"]}
    return report({"Testing summary":fields({**counts(results),**{"Flag count • "+k:v for k,v in breakdown.items()},"Scope":"Full uploaded population, including unbalanced IDs. Filters affect screen only.",
                   "Amount":"Larger of gross debit and credit. Automated indicators require follow-up."}),
                   "Source information":fields(sources),"Test parameters":fields(params),
                   "Population":population(entries),"Entry reconciliation":results,"Flagged entries":flagged,
                   "Rule procedures":fields(RULES)})
