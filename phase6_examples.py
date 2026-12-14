"""Fictional annual statement, trial balances and journal populations."""
from pathlib import Path
from reportlab.pdfgen import canvas
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill
import csv

ROOT=Path("Phase 6 examples")
ROOT.mkdir(exist_ok=True)


def statements():
    pdf=canvas.Canvas(str(ROOT/"Alder_Financial_Statements.pdf"),pagesize=(612,792))
    pdf.setTitle("Alder Mill • Illustrative annual statements")
    pages=[
        ("Balance sheet",[("Cash and cash equivalents",90,70),("Short-term investments",10,10),
          ("Accounts receivable",150,100),("Inventory",150,120),("Total current assets",400,300),
          ("Total assets",800,700),("Current liabilities",200,150),("Interest-bearing debt",250,200),
          ("Total liabilities",460,400),("Shareholders' equity",340,300)]),
        ("Income statement",[("Revenue",1200,1000),("Cost of goods sold",720,620),
          ("Gross profit",480,380),("Operating expenses",330,260),("Operating income",150,120),
          ("Interest expense",20,15),("Income tax expense",30,25),("Net income",100,80),
          ("Net credit sales",1000,850)]),
        ("Statement of cash flows",[("Operating cash flow",140,100),("Investing cash flow",-80,-50),
          ("Financing cash flow",-40,-30),("Net change in cash",20,20),("Beginning cash",70,50),("Ending cash",90,70)]),
        ("Changes in equity",[("Beginning equity",300,250),("Dividends declared",-60,-30),("Closing equity",340,300)])]
    for i,(name,rows) in enumerate(pages,1):
        pdf.setFillColorRGB(.06,.18,.29)
        pdf.rect(0,650,612,142,fill=1,stroke=0)
        pdf.setFillColorRGB(1,1,1)
        pdf.setFont("Helvetica-Bold",11)
        pdf.drawString(42,748,"ALDER MILL    /    FICTIONAL FINANCIAL REPORT")
        pdf.setFont("Helvetica-Bold",25)
        pdf.drawString(42,700,name)
        pdf.setFont("Helvetica",11)
        pdf.drawString(42,670,"USD in thousands     /     Fiscal year ended December 31")
        pdf.setFillColorRGB(0,.39,.37)
        pdf.setFont("Helvetica-Bold",12)
        for x,y in [(445,"2025"),(555,"2024")]:
            pdf.drawRightString(x,610,y)
        for j,(label,a,b) in enumerate(rows):
            h=575-j*36
            if j%2==0:
                pdf.setFillColorRGB(.93,.96,.98)
                pdf.rect(36,h-10,540,32,fill=1,stroke=0)
            pdf.setFillColorRGB(.07,.19,.28)
            pdf.setFont("Helvetica",12)
            pdf.drawString(45,h,label)
            for x,v in [(445,a),(555,b)]:
                pdf.drawRightString(x,h,f"({abs(v):,})" if v<0 else f"{v:,}")
        pdf.setFont("Helvetica",10)
        pdf.drawString(42,60,"Illustrative figures only    /    Selected lines for analytics training")
        pdf.drawRightString(562,60,f"{i}   /   4")
        pdf.showPage()
    pdf.save()


def trials():
    wb=Workbook()
    wb.remove(wb.active)
    for i,y in enumerate((2023,2024,2025)):
        ws=wb.create_sheet(str(y))
        ws.append(["Account ID","Account name","DR","CR","Classification"])
        lines=[("Cash","Assets",[50,70,90]),("Short-term investments","Assets",[10,10,10]),
               ("Accounts receivable","Assets",[80,100,150]),("Inventory","Assets",[100,120,150]),
               ("Equipment","Assets",[360,400,400]),("Current liabilities","Liabilities",[-120,-150,-200]),
               ("Interest-bearing debt","Liabilities",[-180,-200,-250]),("Other long-term liabilities","Liabilities",[-50,-50,-10]),
               ("Share capital","Equity",[-100,-100,-100]),("Retained earnings before current income","Equity",[-90,-120,-140]),
               ("Sales","Revenue",[-800,-1000,-1200]),("Cost of goods sold","Expenses",[480,620,720]),
               ("Operating expenses","Expenses",[230,260,330]),("Interest expense","Expenses",[10,15,20]),
               ("Income tax expense","Expenses",[20,25,30])]
        assert sum(v[i] for _,_,v in lines)==0
        for k,(name,kind,values) in enumerate(lines,1):
            v=values[i]*1000
            ws.append([f"A{k:02}",name,max(v,0),max(-v,0),kind])
        for c in ws[1]:
            c.font=Font(color="FFFFFF",bold=True)
            c.fill=PatternFill("solid",fgColor="14334B")
        for c,w in zip("ABCDE",[18,45,17,17,22]):
            ws.column_dimensions[c].width=w
        ws.freeze_panes="B2"
        ws.auto_filter.ref=ws.dimensions
    wb.save(ROOT/"Alder_Three_Years.xlsx")


def ledger():
    header=["Journal ID","Posting date","Transaction date","Account number","Account description","DR","CR","Preparer ID","Journal description","Source"]
    names={"100":"Cash","110":"Trade receivables","400":"Revenue","600":"Maintenance","200":"Payables"}
    def entry(code,date,lines,manual=False,user="staff"):
        return [[code,date,date,a,names[a],max(0,v),max(0,-v),user,"Practice entry "+code,"Manual" if manual else "System"] for a,v in lines]
    rows=entry("J01","2025-12-20",[("600",1250),("200",-1250)])
    rows+=entry("J02","2025-12-25",[("600",12500),("100",-12500)])
    for k in ("J03","J04"):
        rows+=entry(k,"2025-12-31",[("110",30000),("100",10000),("400",-40000)],True,"temp")
    rows+=entry("J05","2025-12-10",[("200",1300),("100",-1300)])
    history=[]
    for i in range(20):
        history+=entry(f"H{i:02}","2024-11-12",[("600",500+i),("200",-500-i)])
    for name,pop in [("Journal_population",rows),("Historical_baseline",history),
                     ("Journal_INVALID",rows+entry("J06","2025-12-15",[("100",700),("200",-600)])
                      +entry("J07","2025-12-17",[("600",321)]) )]:
        with (ROOT/(name+".csv")).open("w",newline="") as f:
            csv.writer(f).writerows([header,*pop])


if __name__=="__main__":
    statements()
    trials()
    ledger()
