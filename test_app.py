from streamlit.testing.v1 import AppTest
import pandas as pd

app = AppTest.from_file("app.py", default_timeout=30).run()
app.radio[0].set_value("Trial balance").run()
assert not app.exception
for year in [2025, 2024]:
    app.selectbox[0].select(year).run()
    assert not app.exception
    expected = pd.read_excel(f"data/trial_balance_{year}.xlsx", dtype={"Account": str})
    pd.testing.assert_frame_equal(app.dataframe[0].value, expected, check_dtype=False)
    assert len(expected) == expected.Account.nunique() == 30
    assert expected.Debit.sum() == expected.Credit.sum()
    assert app.metric[2].value == "$0" and app.success
    print(year, app.metric[0].value)
    if year == 2025:
        accounts = expected.iloc[:, :2]
    else:
        assert accounts.equals(expected.iloc[:, :2])
