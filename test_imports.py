"""Fictional data only, including leading zeros and a deliberate ID collision with demo sales."""
from datetime import date
from io import BytesIO
import unittest
from openpyxl import Workbook,load_workbook
from streamlit.testing.v1 import AppTest
from imports import read_upload,recognize,normalize,validate,NET,BOTH,REVERSE
from custom_analysis import Engagement,analyze
from custom_excel import custom_export,validation_file
from variance import Limits

HEADER="GL Code,Description,Net Balance,Account Type,Fiscal Year\n"
BEFORE="001,Trade debtors,100.25,Asset,2022\n4010,Cash,100.75,Assets,2022\nS,Sales,-201,Revenue,2022\n"
AFTER="001,Trade receivables,150.25,Asset,2023\n4010,Cash,70.75,Assets,2023\nS,Sales,-221,Revenue,2023\n"
CSV=(HEADER+BEFORE+AFTER).encode()
DATES=(date(2022,6,30),date(2023,6,30))


def excel():
    b=Workbook()
    for i,rows in enumerate((BEFORE,AFTER)):
        ws=b.active if not i else b.create_sheet()
        ws.title=["Prior","Current"][i]
        ws.append(["Account ID","Account name","DR","CR","Classification"])
        for record in rows.splitlines():
            code,name,amount,cls,_=record.split(",")
            v=float(amount)
            ws.append([code,name,max(v,0),max(-v,0),cls])
    stream=BytesIO()
    b.save(stream)
    return stream.getvalue()


def parse(data=CSV):
    f=read_upload("sample.csv",data)["CSV"]
    return [normalize(f,recognize(f.columns),NET,y) for y in (2022,2023)]


def company(result):
    return Engagement("Lake Demo","Services","Annual",DATES,"EUR","L-22",
                      ("books.xlsx / Prior","books.xlsx / Current"),result,("001",))


class Imports(unittest.TestCase):
    def test_excel_csv_combined(self):
        sheets=read_upload("books.xlsx",excel())
        self.assertEqual(list(sheets),["Prior","Current"])
        rows=[normalize(f,recognize(f.columns),BOTH,2022+i) for i,f in enumerate(sheets.values())]
        self.assertEqual(validate(rows).metrics,validate(parse()).metrics)
        self.assertEqual(rows[0][0]["Account"],"001")
        self.assertEqual(validate(rows).metrics[1]["Debits"],221)
        frame=read_upload("prior.csv",(HEADER+BEFORE).encode())["CSV"]
        self.assertEqual(len(normalize(frame,recognize(frame.columns),NET,2022)),3)
        self.assertEqual(normalize(frame,recognize(frame.columns),REVERSE,2022)[0]["Credit"],10025)

    def test_blockers(self):
        for bad in [b"oops",b"",b"2.999"]:
            result=validate(parse(CSV.replace(b"100.25",bad)))
            self.assertGreater(result.critical,0)
            self.assertEqual(result.metrics[0]["Invalid amounts"],1)
            with self.assertRaises(ValueError):
                company(result)
        for old,new in [(b"100.25",b"100.24"),(b"4010",b"001"),(b"001",b""),
                        (b"Trade debtors",b""),(b"2022",b""),(b"Asset,",b"unknown,"),
                        (b"Trade debtors,100.25,Asset",b"Trade debtors,100.25,Equity")]:
            self.assertGreater(validate(parse(CSV.replace(old,new,1))).critical,0)

    def test_manual_mapping(self):
        rows=parse(CSV.replace(b"Asset,",b"uncertain,"))
        self.assertTrue(validate(rows).critical)
        self.assertEqual(validate(rows,{(y,"001"):"Assets" for y in (2022,2023)}).critical,0)
        f=read_upload("test.csv",b"ZZ,Description,DR,CR\n100,Test,-10,0")["CSV"]
        mapping=recognize(f.columns)
        mapping["Account"]="ZZ"
        self.assertTrue(normalize(f,mapping,BOTH,2023)[0]["Invalid"])
        mapping["Account"]="Description"
        with self.assertRaises(ValueError):
            normalize(f,mapping,BOTH,2023)

    def test_bad_sources(self):
        for name,value in [("x.xlsx",b"abcd"),("x.csv",b""),("x.csv",b"DR,DR\n1,1"),("x.xls",b"x")]:
            with self.assertRaises(ValueError):
                read_upload(name,value)
        f=read_upload("test.csv",HEADER.encode())["CSV"]
        with self.assertRaises(ValueError):
            normalize(f,recognize(f.columns),NET,2023)

    def test_warnings_and_comparison(self):
        result=validate(parse(CSV.replace(b"4010,Cash,70",b"NEW,Cash,70")))
        self.assertEqual(result.unmatched,{"4010","NEW"})
        self.assertFalse(result.critical)
        rows,rates,risk=analyze(company(result),Limits())
        self.assertTrue(risk)
        self.assertAlmostEqual(rates[0],5000/10025*100)
        self.assertEqual(rows.Match.tolist(),["Both","Discontinued","Both","New"])
        self.assertEqual(rows.Change.tolist(),[5000,-10075,2000,7075])
        self.assertIn("Description changed",str(result.issues))
        rows=parse(CSV.replace(b"70.75",b"-70.75").replace(b"-221,",b"-79.50,"))
        self.assertIn("Sign reversal",str(validate(rows).issues))
        self.assertIn("Unexpected balance",str(validate(rows).issues))

    def test_dynamic_workbook(self):
        e=company(validate(parse()))
        book=load_workbook(BytesIO(custom_export(e,Limits(10,5,25,100))))
        self.assertEqual(len(book.worksheets),6)
        for ws in book:
            self.assertIn("Lake Demo",ws["A1"].value)
            self.assertIn("EUR",ws["A3"].value)
            self.assertNotIn("Harborline",str(list(ws.values)))
            self.assertNotIn("2025",str(list(ws.values)))
        self.assertEqual(book.worksheets[2]["D6"].value,100.25)
        self.assertEqual(book.worksheets[2]["F7"].value,-30)
        self.assertEqual(book.worksheets[3].max_row,8)
        self.assertIsNone(book.worksheets[-1]["C6"].value)
        self.assertIn("books.xlsx / Prior",str(list(book.worksheets[0].values)))
        wb=load_workbook(BytesIO(validation_file(e.result,{"Company":"=1+2"})))
        self.assertEqual(wb.active["B2"].data_type,"s")
        self.assertEqual(wb.worksheets[1]["I2"].value,0)

    def test_upload_workflow(self):
        app=AppTest.from_file("app.py",default_timeout=20).run()
        app.radio[0].set_value("Data Import & Validation").run()
        for widget,v in zip(app.text_input,("Lake Demo","Services","Annual","L-22","EUR")):
            widget.set_value(v)
        for w,d in zip(app.date_input,DATES):
            w.set_value(d)
        app.get("file_uploader")[0].upload("sample.csv",CSV,"text/csv").run()
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertEqual(len(app.checkbox),1)
        app.checkbox[0].check().run()
        app.button[-1].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["active"].company,"Lake Demo")
        for section in ["Trial balance","Variance analysis","Audit workpapers"]:
            app.radio[0].set_value(section).run()
            self.assertFalse(app.exception)
            if section=="Trial balance":
                self.assertEqual(app.metric[0].value,"EUR 221.00")
            else:
                self.assertEqual(app.get("download_button")[0].label,"Export Audit Workpapers")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value,"$1,896,000")

class AdditionalCases(unittest.TestCase):
    def test_practice_account_classes_and_flags(self):
        from pathlib import Path
        source=Path("Practice_Trial_Balances.xlsx")
        sheets=read_upload(source.name,source.read_bytes())
        result=validate([normalize(f,recognize(f.columns),BOTH,int(y)) for y,f in sheets.items()])
        self.assertEqual(result.unmatched,{"0600"})
        self.assertEqual([m["Credits"] for m in result.metrics],[140000,166000])
        e=Engagement("Lake Demo","Services","Annual",(date(2024,12,31),date(2025,12,31)),
                     "USD","Practice-01",("2024","2025"),result,("0110",))
        table,rates,risk=analyze(e,Limits())
        self.assertTrue(risk)
        self.assertAlmostEqual(rates[0],60)
        self.assertAlmostEqual(rates[1],1900/98)
        self.assertEqual(table.set_index("Account").loc["0190","Change"],100000)
        self.assertEqual(table.set_index("Account").loc["0410","Change"],100000)
        book=load_workbook(BytesIO(custom_export(e,Limits())))
        self.assertIsNone(book.worksheets[1]["F14"].value)
        self.assertEqual(book.worksheets[2]["D14"].value,0)
        self.assertEqual(book.worksheets[2]["G14"].value,"N/A")

    def test_unbalanced_upload_cannot_activate(self):
        app=AppTest.from_file("app.py",default_timeout=15).run()
        app.radio[0].set_value("Data Import & Validation").run()
        app.get("file_uploader")[0].upload("bad.xlsx",excel(),"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.get("download_button")[0].label,"Download validation report")
        app.get("file_uploader")[0].clear().run()
        for w,d in zip(app.date_input,DATES):
            w.set_value(d)
        app.get("file_uploader")[0].upload("bad.csv",CSV.replace(b"100.25",b"100.26"),"text/csv").run()
        self.assertFalse(app.exception)
        self.assertTrue(app.error)
        self.assertNotIn("Analyze confirmed data",[b.label for b in app.button])
        self.assertEqual(app.get("download_button")[0].label,"Download validation report")
