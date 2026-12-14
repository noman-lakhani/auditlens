"""Independent synthetic release checks. No network credentials or live AI."""
import json
import unittest
from io import BytesIO
from collections import Counter
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from openpyxl import load_workbook
import financials
import journals
import ratios
import providers
from planning import prepare
from test_assistant import GOOD
from test_release import practice,engagement
from test_phase6 import ledger,parameters
from showcase import annual,EXAMPLES
from imports import read_upload,normalize,recognize,BOTH,check_currency
from engagement import build,load_frames,Limits
from workpapers import TITLES,export

class Candidate(unittest.TestCase):
    def test_planted_difference(self):
        r=practice("Manufacturing",True)
        m=r.metrics[1]
        self.assertEqual([m[k] for k in ["Records","Valid rows","Invalid amounts","Debits","Credits","Difference"]],
                         [14,12,0,1065500,1065000,500])
        self.assertEqual(r.critical,3)
        self.assertEqual([i["Row"] for i in r.issues if i["Action"].startswith("Duplicate")],[3,4])

    def test_currency_conflicts(self):
        df=read_upload("mix.csv","Account,Description,Debit,Credit\n001,Cash,€50,\n002,Sales,,$50".encode())["CSV"]
        with self.assertRaisesRegex(ValueError,"currency"):
            normalize(df,recognize(df.columns),BOTH,2025)
        df.loc[1,"Credit"]="50"
        rows=normalize(df,recognize(df.columns),BOTH,2025)
        self.assertEqual(rows[0]["Account"],"001")
        with self.assertRaisesRegex(ValueError,"currency"):
            check_currency(rows,"USD")
        check_currency(rows,"EUR")

    def test_currency_column_in_journals(self):
        path=EXAMPLES/"Journal_population.csv"
        df=read_upload(path.name,path.read_bytes())["CSV"]
        df["Currency"]="USD"
        df.loc[0,"Currency"]="GBP"
        with self.assertRaisesRegex(ValueError,"currency"):
            journals.parse(df,journals.guess(df.columns))

    def test_bad_mode_and_oversize(self):
        with self.assertRaises(ValueError):
            normalize(None,{},"unknown",2025)
        with self.assertRaises(ValueError):
            read_upload("big.csv",b"x"*10000001)

    def test_pdf_comparative_years(self):
        path=EXAMPLES/"Alder_Financial_Statements.pdf"
        rows,missing=financials.extract(path.read_bytes(),path.name)
        self.assertFalse(missing)
        self.assertEqual(Counter(r["Year"] for r in rows),{"2024":28,"2025":28})
        self.assertEqual(len({(r["Item"],r["Year"]) for r in rows}),56)
        self.assertEqual([(r["Year"],r["Amount"],r["Page"]) for r in rows if r["Item"]=="Cash"],
                         [("2025",90,1),("2024",70,1)])
        self.assertEqual(financials.confirm(rows,True)[0][2024]["Cash"],70000)

    def test_restatement_review(self):
        rows=financials.page_rows("USD in millions\n2025 2024\nCash 3 2\nCash 3 1","revised",1)
        self.assertEqual(len(rows),4)
        with self.assertRaisesRegex(ValueError,"duplicate"):
            financials.confirm(rows,True)
        rows[0]["Include"]=rows[1]["Include"]=False
        data,_,trace=financials.confirm(rows,True)
        self.assertEqual(data[2024]["Cash"],1000000)
        self.assertEqual(len(trace),2)

    def test_no_lost_cents(self):
        rows=financials.page_rows("USD in units\n2025\nCash 3","mock",1)
        rows[0]["Amount"]="999999999999999.99"
        with self.assertRaises(ValueError):
            financials.confirm(rows,True)

    def test_preclosing_and_cagr(self):
        data=annual()[0]
        self.assertEqual([data[2025][k] for k in ("Total assets","Total liabilities","Equity","Net income","Operating income")],
                         [800000,460000,340000,100000,150000])
        self.assertAlmostEqual(next(ratios.endpoints(data,["Revenue"],[2023,2024,2025]))["CAGR %"],22.4744871392)
        self.assertEqual(ratios.calculate(data)[0][2025]["Quick ratio"],1.25)

    def test_flag_count_and_workbook(self):
        s=build(load_frames())
        self.assertEqual(Counter(s.flagged.Priority),{"2 · Medium":7,"3 · Routine":2})
        b=load_workbook(BytesIO(export(s)))
        self.assertEqual(b.sheetnames,TITLES)
        self.assertIsNone(b.worksheets[-1]["B6"].value)
        self.assertEqual(b.worksheets[0]["B7"].value,9)
        self.assertEqual(set(s.flagged.Account.astype(str)),{"1010","1020","1500","1510","2010","2500","3100","4010","5010"})

    def test_indicator_units(self):
        entries,err=ledger("Journal_population")
        self.assertFalse(err)
        results=journals.test_entries(entries,dict(parameters(),holidays=[],pair=[]))
        self.assertEqual(journals.counts(results),dict(Entries=5,Lines=12,Debits=95050,Credits=95050,Flagged=3,Unbalanced=0))
        self.assertEqual([r["ID"] for r in results if r["Indicators"]],["J01","J03","J04"])
        counts=Counter(k for r in results for k in r["Indicators"].split(" | ") if k)
        self.assertEqual(counts,{"Potential duplicate":2,"Weekend":1,"Period-end":2,"Revenue cutoff":2,
                                 "Above threshold":2,"Round amount":2,"Manual":2})

    def test_provider_completion_claim(self):
        case=prepare(None,Limits())
        payload=providers.request_preview(case,case.facts[0])
        with self.assertRaises(ValueError):
            providers.validate(json.dumps(dict(GOOD,hypothesis="The movement could reflect completed testing of operating collections.")),payload)

    @patch("providers.post")
    def test_demo_discards_local_context(self,post):
        a=AppTest.from_file("portfolio.py",default_timeout=20)
        a.session_state["active"]=engagement("Retail")
        a.session_state["custom_limits"]=Limits()
        a.run()
        self.assertFalse(a.exception)
        self.assertNotIn("active",a.session_state)
        post.assert_not_called()

    def test_workflow_targets(self):
        a=AppTest.from_file("portfolio.py",default_timeout=20).run()
        for button,target in zip(["01   Import","02   Validate","03   Analyze","04   Review","05   Export"],
                                 ["Data Import & Validation","Data Import & Validation","Variance Analysis","AI Audit Assistant","Audit Workpapers"]):
            a.button(key="jump_"+button).click().run()
            self.assertFalse(a.exception)
            self.assertEqual(a.title[0].value,target)
            a.radio[0].set_value("Overview").run()
