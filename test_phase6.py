"""Small synthetic arithmetic and workflow checks, independent of AI."""
from datetime import date
from io import BytesIO
from pathlib import Path
import unittest

from openpyxl import load_workbook
from streamlit.testing.v1 import AppTest

import financials as fs
import journals as je
from imports import read_upload,BOTH
from analytics_excel import journal_report
from ratios import calculate,endpoints,movements

ROOT=Path(__file__).parent/"Phase 6 examples"
PDF="Alder_Financial_Statements.pdf"


def ledger(name):
    f=ROOT/(name+".csv")
    df=read_upload(f.name,f.read_bytes())["CSV"]
    return je.parse(df,je.guess(df.columns))


def parameters():
    return dict(enabled=list(je.RULES),end=date(2025,12,31),window=3,threshold=25000,
                round_min=10000,multiple=1000,holidays=[date(2025,12,25)],revenue=["400"],
                pair=["100","400"],minimum=20,rare=1)


class PhaseSix(unittest.TestCase):
    def test_review_and_ratios(self):
        rows,missing=fs.extract((ROOT/PDF).read_bytes(),PDF)
        self.assertEqual((len(rows),missing),(56,[]))
        with self.assertRaises(ValueError):
            fs.confirm(rows,False)
        data,cc,trace=fs.confirm(rows,True)
        self.assertEqual(cc,"USD")
        self.assertEqual(data[2025]["Investing cash flow"],-80000)
        self.assertTrue(all(r["Result"]=="Agrees" for r in fs.reconcile(data)))
        ratios,_=calculate(data)
        self.assertEqual(len(ratios[2025]),15)
        for name,value in {"Current ratio":2,"Quick ratio":1.25,"Cash ratio":.45,
             "Gross profit margin":40,"Operating profit margin":12.5,"Net profit margin":100/12,
             "Return on assets":100/750*100,"Return on equity":31.25,"Interest coverage":7.5,
             "Receivables turnover":8,"Days sales outstanding":45.625,"Inventory turnover":720/135,
             "Days inventory outstanding":365*135/720,"Debt to equity":250/340,"Debt to assets":31.25}.items():
            self.assertAlmostEqual(ratios[2025][name],value)
        self.assertNotIn("Return on assets",ratios[2024])
        data[2025]["Revenue"]=0
        del data[2024]["Net change in cash"]
        self.assertNotIn("Net profit margin",calculate(data)[0][2025])
        self.assertEqual({r["Result"] for r in fs.reconcile(data)},{"Agrees","Missing inputs","Failed"})

    def test_ambiguous_pdf(self):
        rows=fs.page_rows("USD in millions\n2025 2024\nRevenue 12\nInventory (4) -","fiction.pdf",2)
        self.assertFalse(rows[0]["Include"])
        self.assertFalse(rows[1]["Include"])
        self.assertEqual(rows[2]["Amount"],-4)
        self.assertFalse(rows[3]["Include"])
        with self.assertRaises(ValueError):
            fs.extract(b"not a pdf","invalid.pdf")

    def test_three_years(self):
        path=ROOT/"Alder_Three_Years.xlsx"
        tabs=read_upload(path.name,path.read_bytes())
        periods=fs.trial_rows([(path.name+" / "+y,df,y,BOTH) for y,df in tabs.items()])
        data,trace=fs.trial_data(periods,{"A12":"Cost of goods sold","A13":"Operating expenses"},True,["A01","A02","A03","A04"])
        self.assertEqual(data[2025]["Net income"],100000)
        self.assertEqual(data[2025]["Current assets"],400000)
        self.assertEqual(data[2025]["Equity"],340000)
        self.assertEqual(len(trace),45)
        self.assertAlmostEqual(next(endpoints(data,["Revenue"],[2023,2025]))["CAGR %"],22.474487139)
        rows=movements(data,["Revenue"],list(data),20)
        self.assertEqual([r["YoY %"] for r in rows],[None,25,20])
        self.assertEqual(rows[-1]["Screen"],"Threshold met")

    def test_journal_population(self):
        entries,invalid=ledger("Journal_population")
        self.assertFalse(invalid)
        history,_=ledger("Historical_baseline")
        p=parameters()
        result=je.test_entries(entries,p,history)
        self.assertEqual(je.counts(result),dict(Entries=5,Lines=12,Debits=95050,Credits=95050,Flagged=5,Unbalanced=0))
        self.assertEqual(sum("Potential duplicate" in r["Indicators"] for r in result),2)
        self.assertTrue("Holiday" in result[1]["Indicators"])
        self.assertTrue("Weekend" in result[0]["Indicators"])
        self.assertTrue("Revenue cutoff" in result[2]["Indicators"])
        self.assertTrue("Unusual preparer" in result[2]["Indicators"])
        book=load_workbook(BytesIO(journal_report(entries,result,p,{"Source":"Fictional"})))
        self.assertEqual(book["Population"].max_row,14)
        self.assertEqual(book["Flagged entries"].max_row,7)
        invalid,_=ledger("Journal_INVALID")
        bad=je.test_entries(invalid,p)
        self.assertEqual(je.counts(bad)["Unbalanced"],2)
        self.assertEqual([r["Difference"] for r in bad[-2:]],[100,321])
        p["enabled"]=[]
        self.assertEqual(je.counts(je.test_entries(invalid,p))["Flagged"],0)

    def test_ui_gate(self):
        app=AppTest.from_file("app.py",default_timeout=20).run()
        app.radio[0].set_value("Financial Statement Analysis").run()
        app.get("file_uploader")[0].upload(PDF,(ROOT/PDF).read_bytes(),"application/pdf").run()
        self.assertFalse(app.exception)
        self.assertFalse(app.get("download_button"))
        self.assertNotIn("financial_source",app.session_state)
        app.checkbox[0].check().run()
        app.button[-1].click().run()
        app.radio[0].set_value("Financial Ratios & Trends").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.get("download_button")[0].label,"Export trend analysis")
        app.radio[0].set_value("AI Audit Assistant").run()
        app.radio[1].set_value("Ratio movements").run()
        self.assertFalse(app.exception)
