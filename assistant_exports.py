"""Optional, clearly separate draft outputs. Never write into a verified worksheet."""
from io import BytesIO
from openpyxl import load_workbook
from openpyxl.worksheet.datavalidation import DataValidation
from workpapers import line,finish
from planning import LABEL,NOTICE,summary


def memo(case,plans):
    l=case.limits
    paragraphs=[f"Preliminary variance analysis memorandum\n{case.company} • {case.reference}\n{case.period}",
        "Purpose and scope\nIdentify account movements for preliminary follow-up. "
        f"Compared {case.count} account IDs. {len(case.facts)} met review rules.\nSources: {case.sources}\n{case.warnings}",
        f"Criteria ({l['currency']})\nCombined screens of {l['dollars']:,} and {l['percent']:g}%. "
        f"Independent investigation threshold {l['investigation']:,}. Planning materiality {l['planning']:,} is contextual. "
        "Reversals, movements from zero and faster gross receivables growth can trigger review independently.",
        "Account relationships\n"+case.relationship,
        "Significant movements and proposed follow-up"]
    for f in case.facts:
        p=plans[f.code]
        paragraphs.append(summary(f)+f"\nDraft basis: {p['source']}\nHypothesis: {p['risk']}\n"
            f"Assertions: {p['assertions']}\nManagement inquiry: {p['inquiry']}\n"
            f"Suggested procedures: {p['procedures']}\nOutstanding: {p['evidence']}")
    paragraphs.append("Limitations\nNo corroboration or completed procedures are implied. Review source mappings, exceptions and supporting records before use.")
    return "\n\n".join(paragraphs)


def memo_file(body):
    return (LABEL+"\n\n"+body+"\n\n"+NOTICE+"\n").encode("utf-8")


def extended(base,case,plans):
    book=load_workbook(BytesIO(base))
    title="AI-Assisted Audit Analysis"
    ws=book.create_sheet(title)
    from openpyxl.styles import Font,Alignment,PatternFill
    from openpyxl.utils import get_column_letter
    headers=["Account","Name","Prior","Current","Variance","Change %","Rule priority","Flag reason","Draft basis",
             "Hypothesis • unverified","Assertions","Proposed management inquiry","Suggested procedures","Evidence required","Auditor review status"]
    for i,width in enumerate([16,25,21,21,21,16,18,38,25,44,24,46,48,40,22],1):
        ws.column_dimensions[get_column_letter(i)].width=width
    for i,text in enumerate([LABEL,"WP-07   /   "+case.company+"   /   "+case.period,
                             "Python calculations and rules in A–H. Draft suggestions in I–N. Column O is for auditor review.",
                             "Review source balances and obtain independent evidence. No conclusion is expressed."],1):
        ws.merge_cells(start_row=i,end_row=i,start_column=1,end_column=len(headers))
        c=ws.cell(i,1,text)
        c.font=Font(name="Helvetica Neue",size=13 if i==1 else 11,bold=True,color="FFFFFF")
        c.fill=PatternFill("solid",fgColor="14334B")
        ws.row_dimensions[i].height=24
    ws.append(headers)
    for cell in ws[5]:
        cell.font=Font(bold=True,color="FFFFFF")
        cell.fill=PatternFill("solid",fgColor="006A65")
        cell.alignment=Alignment(wrap_text=True)
    ws.row_dimensions[5].height=40
    for f in case.facts:
        p=plans[f.code]
        line(ws,[f.code,f.name,f.prior,f.current,f.delta,f.pct,f.priority,f.reason,p["source"],
                 p["risk"],p["assertions"],p["inquiry"],p["procedures"],p["evidence"],"Not reviewed"],inputs=[15],alert=[7])
        for cell in ws[ws.max_row]:
            if cell.data_type=="f":
                cell.data_type="s"
        ws.row_dimensions[ws.max_row].height=min(400,ws.row_dimensions[ws.max_row].height)
    if not case.facts:
        line(ws,["No flags"]+[None]*14)
    ws.freeze_panes="C6"
    ws.print_title_rows="1:5"
    ws.page_setup.orientation="landscape"
    ws.page_setup.paperSize=ws.PAPERSIZE_A3
    ws.sheet_properties.pageSetUpPr.fitToPage=True
    ws.page_setup.fitToWidth=1
    ws.page_setup.fitToHeight=0
    finish(ws)
    dv=DataValidation(type="list",formula1='"Not reviewed,In progress,Reviewed"',showErrorMessage=True)
    ws.add_data_validation(dv)
    dv.add(f"O6:O{ws.max_row}")
    output=BytesIO()
    book.save(output)
    return output.getvalue()
