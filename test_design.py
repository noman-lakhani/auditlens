"""Regression coverage for the new landing page."""
import unittest
from streamlit.testing.v1 import AppTest
from test_release import engagement
from variance import Limits
from design import PAGES,TITLES
from overview import sample_counts


class Dashboard(unittest.TestCase):
    def test_demo_landing(self):
        a=AppTest.from_file("portfolio.py",default_timeout=20).run()
        self.assertFalse(a.exception)
        self.assertEqual(a.title[0].value,"Overview")
        self.assertEqual(a.radio[0].options,TITLES)
        self.assertEqual(len(PAGES),10)
        self.assertEqual(len(a.expander),6)
        self.assertIn("140,000",a.expander[1].label)
        self.assertFalse(a.get("file_uploader"))
        self.assertFalse(a.toggle)

    def test_active_company_overview(self):
        for sector in ("Retail","Manufacturing","Professional services"):
            a=AppTest.from_file("app.py",default_timeout=20)
            a.session_state["active"]=engagement(sector)
            a.session_state["custom_limits"]=Limits()
            a.run()
            self.assertFalse(a.exception)
            html=" ".join(x.proto.body for x in a.get("html"))
            self.assertIn(sector,html)
            self.assertIn("Both years balanced",html)
            self.assertNotIn("Harborline",html)
            self.assertNotIn("Alder Mill",html)

    def test_workflow(self):
        a=AppTest.from_file("portfolio.py",default_timeout=20).run()
        a.button(key="jump_03   Analyze").click().run()
        self.assertFalse(a.exception)
        self.assertEqual([m.value for m in a.metric],["30","9","4","$140,000"])
        a.number_input[3].set_value(200000).run()
        a.radio[0].set_value("Overview").run()
        html=" ".join(x.proto.body for x in a.get("html"))
        self.assertIn("At planning level<strong>0</strong>",html)
        self.assertIn("Flagged accounts<strong>9</strong>",html)

    def test_journal_summary(self):
        a=AppTest.from_file("portfolio.py",default_timeout=20).run()
        a.radio[0].set_value("Journal Entry Testing").run()
        self.assertFalse(a.exception)
        expected=sample_counts()
        for metric in a.metric:
            self.assertEqual(float(metric.value.replace(",","")),expected[metric.label])
        self.assertEqual(expected["Entries"],5)
