import unittest
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from variance import Limits, compare, growth, reasons

ROOT = Path(__file__).parent


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.old, self.new = [pd.read_excel(ROOT / "data" / f"trial_balance_{y}.xlsx")
                              for y in (2024, 2025)]

    def test_matching_and_normal_sides(self):
        rows, rates, risk = compare(self.old.iloc[::-1], self.new, Limits())
        self.assertEqual(len(rows), 30)
        rows = rows.set_index("Account")
        for code, delta in {"4010": 140000, "1510": 34000, "2500": -25000,
                            "1100": 18000, "4030": 2000}.items():
            self.assertEqual(rows.loc[code, "Change ($)"], delta)
        self.assertAlmostEqual(rows.loc["4010", "Change (%)"], 140/920*100)
        self.assertAlmostEqual(rates[0], 14.4)
        self.assertAlmostEqual(rates[1], 144/950*100)
        self.assertFalse(risk)
        self.assertEqual((rows.Review != "—").sum(), 9)
        self.assertTrue(((rows.Review != "—") == (rows.Inquiry != "")).all())

    def test_zero(self):
        self.assertIsNone(growth(0, 50))
        self.assertEqual(growth(0, 0), 0)
        self.assertEqual(growth(50, 0), -100)
        self.assertEqual(reasons(0, 50, Limits()), ["From zero"])
        self.assertFalse(reasons(0, 0, Limits(0, 0)))

    def test_reversal(self):
        self.assertEqual(growth(-100, 25), 125)
        self.assertEqual(growth(100, -25), -125)
        self.assertEqual(reasons(100, -25, Limits()), ["Sign reversal"])

    def test_inclusive_screens(self):
        limits = Limits(100, 10, 250, 50)
        self.assertEqual(reasons(1000, 900, limits), ["Dollar + %"])
        self.assertFalse(reasons(2000, 2100, limits))
        self.assertFalse(reasons(100, 190, limits))
        self.assertEqual(reasons(5000, 4750, limits), ["Investigation"])

    def test_ar_risk(self):
        self.new.loc[self.new.Account == 1100, "Debit"] = 160000
        self.new.loc[self.new.Account == 1010, "Debit"] -= 17000
        rows, _, risk = compare(self.old, self.new, Limits(999999, 100, 999999))
        self.assertTrue(risk)
        ar = rows.set_index("Account").loc["1100"]
        self.assertEqual(ar.Review, "AR outpaces revenue")
        self.assertIn("aging", ar.Inquiry)
        self.old.loc[self.old.Account == 1100, "Debit"] = 0
        self.assertFalse(compare(self.old, self.new, Limits())[2])

    def test_dashboard(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        app.radio[0].set_value("Variance analysis").run()
        self.assertFalse(app.exception)
        self.assertEqual([m.value for m in app.metric][:3], ["30", "9", "4"])
        app.number_input[3].set_value(200000).run()
        self.assertEqual([m.value for m in app.metric][1:3], ["9", "0"])
        app.checkbox[0].check().run()
        self.assertEqual(len(app.dataframe[0].value), 9)
        app.number_input[1].set_value(500.0).run()
        self.assertEqual(app.metric[1].value, "7")
        app.number_input[2].set_value(200000).run()
        self.assertEqual(app.metric[1].value, "0")
        app.radio[0].set_value("Trial balance").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[2].value, "$0")
