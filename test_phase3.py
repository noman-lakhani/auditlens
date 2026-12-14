"""Run with python -m unittest discover from the AuditLens folder."""
from io import BytesIO
from pathlib import Path
import subprocess
import sys
import time
import unittest
from urllib.request import urlopen
from unittest.mock import patch

from openpyxl import load_workbook
from streamlit.testing.v1 import AppTest

from engagement import build, Limits, load_frames, PENDING
from workpapers import export


def workbook(snapshot, **kwargs):
    return load_workbook(BytesIO(export(snapshot, **kwargs)))


class Workpapers(unittest.TestCase):
    def setUp(self):
        self.frames = load_frames()
        self.snapshot = build(self.frames)
        self.book = workbook(self.snapshot)

    def test_format_and_structure(self):
        self.assertEqual(self.book.sheetnames, ["Audit Summary", "Trial Balance Reconciliation",
            "Variance Analysis", "Flagged Accounts", "Audit Inquiries", "Equity Rollforward Check"])
        for i, ws in enumerate(self.book, 1):
            self.assertIn(f"WP-{i:02}", ws["A1"].value)
            self.assertTrue(ws.print_area and ws.auto_filter.ref)
            self.assertEqual(ws.freeze_panes, "B6")
            self.assertEqual(ws.page_setup.fitToWidth, 1)
            self.assertEqual(ws["A5"].fill.patternType, "solid")
            self.assertFalse(any(c.data_type == "e" for row in ws for c in row))
        self.assertIn("%", self.book.worksheets[2]["F6"].number_format)
        self.assertIn("$", self.book.worksheets[2]["E6"].number_format)

    def test_independent_source_tie_out(self):
        tb, variance = self.book.worksheets[1:3]
        raw = []
        for year, total in [(2024,1625000),(2025,1896000)]:
            src = load_workbook(Path("data") / f"trial_balance_{year}.xlsx", read_only=True)
            records = {code:(debit,credit) for code,_,debit,credit in list(src.active.values)[1:]}
            src.close()
            self.assertEqual(len(records), 30)
            for side in (0,1):
                self.assertEqual(sum(v[side] for v in records.values()), total)
            raw.append(records)
        self.assertEqual(tb["D36"].value, "=SUM(D6:D35)")
        self.assertEqual(tb["F37"].value, "=F36-G36")
        self.assertEqual(variance.max_row,35)
        for index in range(6,36):
            code = tb.cell(index,1).value
            amounts = [*raw[0][code], *raw[1][code]]
            self.assertEqual([c.value for c in tb[index][3:]], amounts)
            # Independent check using account ranges instead of the app's normal-side map.
            sign = -1 if 2000 <= code < 4030 or code in (1110,1510) else 1
            a, b = [(d-c)*sign for d,c in (raw[0][code], raw[1][code])]
            row = [c.value for c in variance[index]]
            self.assertEqual(row[0], str(code))
            self.assertEqual(row[2:5],[a,b,b-a])
            self.assertAlmostEqual(row[5], (b-a)/abs(a))
            self.assertIn("SUMIF", row[9])
        self.assertAlmostEqual(self.book.worksheets[0]["B13"].value, 18/125)
        self.assertAlmostEqual(self.book.worksheets[0]["B14"].value, 144/950)

    def test_thresholds_and_flags(self):
        for limits, count in [(Limits(),9),(Limits(500000,200,90000,1),2),
                              (Limits(500000,200,900000,1),0)]:
            snapshot = build(self.frames, limits)
            summary, _, _, flags, inquiries, _ = workbook(snapshot).worksheets
            self.assertEqual([summary.cell(i,2).value for i in range(7,12)],
                [count,limits.dollars,limits.percent/100,limits.investigation,limits.planning])
            codes = [r[0] for r in list(flags.values)[5:] if r[0]!="None"]
            self.assertEqual(codes, snapshot.flagged.Account.tolist())
            for n, (_, row) in enumerate(snapshot.flagged.iterrows(),6):
                self.assertEqual(flags.cell(n,7).value, row.Priority)
                self.assertEqual(flags.cell(n,9).value, row.Reason)
                self.assertEqual(inquiries.cell(n,4).value, row.Inquiry)
                self.assertEqual([c.value for c in inquiries[n][4:]], [None]*4+["Not started"])

    def test_equity_never_assumes_a_close(self):
        self.assertEqual(self.book.worksheets[-1]["D6"].value, PENDING)
        self.assertIsNone(self.book.worksheets[-1]["B6"].value)
        for closing, expected in [(190000,"Agrees"),(0,"Difference — investigate")]:
            self.assertEqual(workbook(self.snapshot,closing=closing).worksheets[-1]["D6"].value,expected)

    def test_zero_reversal_and_unbalanced_input(self):
        prior, current = self.frames
        prior.loc[prior.Account == 1020,"Debit"] = 0
        current.loc[current.Account == 1010,["Debit","Credit"]] = [0,30000]
        book = workbook(build((prior,current)))
        sheet = book.worksheets[2]
        self.assertEqual(sheet["F7"].value,"N/A")
        self.assertEqual(sheet["F6"].value,-1.25)
        self.assertEqual(sheet["G6"].value,"1 · High")
        self.assertEqual(book.worksheets[0]["B19"].value,-50000)
        self.assertEqual(book.worksheets[0]["B20"].value,-207000)

    def test_input_validation(self):
        a,b = self.frames
        for invalid in [a.iloc[:-1],a.drop(columns="Debit"),a.assign(Debit=-1),
                        a.assign(Credit=None),a.assign(Account=1010),a.assign(Debit=1.5),
                        a.assign(Credit="missing"),a.assign(Debit=1,Credit=1)]:
            with self.assertRaises(ValueError):
                build((invalid,b))
        for limits in [Limits(percent=-1),Limits(planning=0),Limits(investigation=0),
                       Limits(percent=float("nan"))]:
            with self.assertRaises(ValueError):
                build(self.frames,limits)


class Views(unittest.TestCase):
    def test_download_navigation_and_filters(self):
        captured = []
        def capture(snapshot):
            payload = export(snapshot)
            captured.append(load_workbook(BytesIO(payload)))
            return payload
        with patch("interface.export", side_effect=capture):
            app = AppTest.from_file("app.py",default_timeout=20).run()
            app.radio[0].set_value("Trial balance").run()
            app.text_input[0].set_value("1100").run()
            self.assertEqual(len(app.dataframe[0].value),1)
            app.radio[0].set_value("Variance analysis").run()
            app.number_input[2].set_value(90000).run()
            app.number_input[1].set_value(200.0).run()
            self.assertEqual(app.metric[1].value,"2")
            app.checkbox[0].check().run()
            codes = app.dataframe[0].value.Account.tolist()
            app.radio[0].set_value("Audit workpapers").run()
            self.assertEqual(app.get("download_button")[0].label,"Export Audit Workpapers")
            self.assertEqual(captured[-1].worksheets[0]["B10"].value,90000)
            self.assertEqual([r[0] for r in list(captured[-1].worksheets[3].values)[5:]],codes)
            app.radio[0].set_value("Methodology & help").run()
            self.assertFalse(app.exception)
            app.radio[0].set_value("Variance analysis").run()
            self.assertEqual(app.metric[1].value,"2")

    def test_missing_file_message(self):
        with patch("engagement.load_frames",side_effect=FileNotFoundError("Missing input")):
            app = AppTest.from_file("app.py",default_timeout=20).run()
            self.assertTrue(app.error)
            self.assertFalse(app.exception)

    def test_local_launch(self):
        import socket
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port = sock.getsockname()[1]
        process = subprocess.Popen([sys.executable,"-m","streamlit","run","app.py",
            "--server.headless=true","--browser.gatherUsageStats=false",
            "--server.address=127.0.0.1",f"--server.port={port}"],stdout=subprocess.DEVNULL)
        try:
            base = f"http://127.0.0.1:{port}"
            for _ in range(60):
                self.assertIsNone(process.poll())
                try:
                    with urlopen(base+"/_stcore/health",timeout=1) as response:
                        self.assertEqual(response.read(),b"ok")
                    break
                except OSError:
                    time.sleep(.15)
            else:
                self.fail("Local server did not start")
            for _ in range(3):
                with urlopen(base, timeout=2) as response:
                    self.assertEqual(response.status,200)
        finally:
            process.terminate()
            process.wait(timeout=10)
