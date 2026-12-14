"""Create fictional two-year trials for a later testing campaign."""
from pathlib import Path
import csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

ROOT=Path(__file__).parent/"Practice datasets"
HEADER=["GL Code","Description","DR","CR","Classification","Fiscal Year"]
CASES={
    "Manufacturing": ("Juniper Forge", "Finished goods inventory","Raw material purchases","Factory labor","Product sales",115,160,90,115),
    "Retail": ("Elm Market", "Merchandise inventory","Cost of goods sold","Store rent","Store sales",70,80,45,85),
    "Professional services": ("Fern Advisory","Prepaid insurance","Consultant payroll","Software subscriptions","Service revenue",12,16,85,140),
}


def records(industry,year,invalid):
    company,asset,cost,expense,sales,x,y,u,v=CASES[industry]
    lines=[("0100","Cash","Assets",0,0),("0110","Trade receivables","Assets",u,v),
           ("0120",asset,"Assets",x,y),("0130","Equipment","Assets",120,125),
           ("0135","Accumulated depreciation","Contra-assets",-20,-30),
           ("0200","Accounts payable","Liabilities",-55,-70),
           ("0250","Long-term debt","Liabilities",-120,-110),
           ("0300","Share capital","Equity",-130,-130),
           ("0310","Beginning retained earnings","Equity",-85,-150),
           ("0400",sales,"Revenue",-510,-575),("0410","Sales allowances","Contra-revenue",10,15),
           ("0500",cost,"Expenses",350,375),("0510",expense,"Expenses",75,85),
           ("0520","Depreciation expense","Expenses",10,10)]
    values=[row[year-2021]*1000 for row in lines]
    values[0]=-sum(values)
    assert values[0]>0
    data=[[code,name,max(0,val),max(0,-val),kind,year] for (code,name,kind,*_),val in zip(lines,values)]
    if invalid and year==2025:
        data[0][2]+=500
        if industry=="Manufacturing":
            data[2][0]="0110"
        elif industry=="Retail":
            data[6][3]="check amount"
            data[3][4]="Unassigned"
        else:
            data[1][1]=""
            data[5][4]="Assets"
            data[-1][0]=""
    return data


def generate():
    for industry in CASES:
        folder=ROOT/industry
        folder.mkdir(parents=True,exist_ok=True)
        for invalid in (False,True):
            name="INVALID" if invalid else "Valid"
            years={year:records(industry,year,invalid) for year in (2024,2025)}
            if industry=="Retail":
                with (folder/f"{name}.csv").open("w",newline="") as f:
                    writer=csv.writer(f)
                    writer.writerow(HEADER)
                    for rows in years.values():
                        writer.writerows(rows)
                continue
            book=Workbook()
            book.remove(book.active)
            for year,rows in years.items():
                ws=book.create_sheet(str(year))
                ws.append(HEADER[:-1])
                for row in rows:
                    ws.append(row[:-1])
                for col,width in zip("ABCDE",[17,34,20,20,24]):
                    ws.column_dimensions[col].width=width
                for c in ws[1]:
                    c.font=Font(color="FFFFFF",bold=True)
                    c.fill=PatternFill("solid",fgColor="14334B")
                ws.freeze_panes="B2"
                ws.auto_filter.ref=ws.dimensions
            book.save(folder/f"{name}.xlsx")


if __name__=="__main__":
    generate()
