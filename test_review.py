import unittest
from streamlit.testing.v1 import AppTest
from review import priority


class ReviewTests(unittest.TestCase):
    def test_precedence(self):
        for flag in ("Sign reversal", "AR outpaces revenue"):
            self.assertEqual(priority(["Investigation", flag]), "1 · High")
        self.assertEqual(priority(["From zero"]), "3 · Routine")
        self.assertEqual(priority([]), "—")

    def test_review_details(self):
        app = AppTest.from_file("app.py", default_timeout=30).run()
        app.radio[0].set_value("Variance analysis").run()
        self.assertEqual(app.metric[3].value, "$140,000")
        rows = app.dataframe[0].value
        self.assertEqual(rows.Priority.value_counts().to_dict(),
                         {"—": 21, "2 · Medium": 7, "3 · Routine": 2})
        self.assertTrue(((rows.Priority != "—") == (rows.Reason != "")).all())
        self.assertIn("$25,000", rows.Reason.iloc[0])
        app.number_input[3].set_value(1).run()
        self.assertTrue(rows.Priority.equals(app.dataframe[0].value.Priority))
        app.number_input[2].set_value(60000).run()
        self.assertEqual(app.dataframe[0].value.Priority.iloc[0], "3 · Routine")
