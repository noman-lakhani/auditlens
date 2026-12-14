"""Create two fictional, pre-closing trial balances in whole US dollars."""
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill

DATA = Path(__file__).parent / "data"
# Amounts in thousands. Positive balances are debits, negative balances are credits.
ACCOUNTS = [
    (1010, "Operating cash", 0, 0),
    (1020, "Savings", 50, 65),
    (1100, "Accounts receivable", 125, 143),
    (1110, "Allowance for credit losses", -5, -7),
    (1200, "Inventory", 180, 201),
    (1300, "Prepaid insurance", 12, 14),
    (1400, "Security deposits", 8, 8),
    (1500, "Equipment", 260, 300),
    (1510, "Accumulated depreciation", -80, -114),
    (2010, "Accounts payable", -93, -107),
    (2020, "Accrued wages", -15, -17),
    (2030, "Sales tax payable", -8, -9),
    (2040, "Customer deposits", -24, -31),
    (2500, "Long-term debt", -140, -115),
    (3010, "Common stock", -200, -200),
    (3100, "Beginning retained earnings", -100, -190),
    (4010, "Product sales", -920, -1060),
    (4020, "Service revenue", -40, -46),
    (4030, "Sales returns", 10, 12),
    (5010, "Cost of goods sold", 510, 582),
    (6010, "Wages", 160, 178),
    (6020, "Rent", 48, 51),
    (6030, "Marketing", 22, 26),
    (6040, "Utilities", 18, 20),
    (6050, "Insurance", 12, 14),
    (6060, "Freight out", 15, 17),
    (6070, "Office supplies", 9, 11),
    (6080, "Interest expense", 6, 5),
    (6090, "Depreciation", 30, 34),
    (6100, "Income tax expense", 30, 38),
]

def generate(year, index):
    balances = [row[index] * 1000 for row in ACCOUNTS]
    # Derive fictional operating cash from all the other synthetic amounts.
    balances[0] = -sum(balances[1:])
    assert balances[0] > 0
    rows = [(code, name, max(value, 0), max(-value, 0))
            for (code, name, *_), value in zip(ACCOUNTS, balances)]
    frame = pd.DataFrame(rows, columns=["Account", "Account name", "Debit", "Credit"])
    assert len(frame) == frame.Account.nunique() == 30
    assert frame.Debit.sum() == frame.Credit.sum()
    with pd.ExcelWriter(DATA / f"trial_balance_{year}.xlsx", engine="openpyxl") as writer:
        frame.to_excel(writer, index=False, sheet_name=str(year))
        sheet = writer.sheets[str(year)]
        sheet.freeze_panes = "A2"
        for col, width in zip("ABCD", [14, 34, 18, 18]):
            sheet.column_dimensions[col].width = width
        for cell in sheet[1]:
            cell.fill = PatternFill("solid", fgColor="153451")
            cell.font = Font(color="FFFFFF", bold=True)
        for row in sheet.iter_rows(min_row=2, min_col=3):
            for cell in row:
                cell.number_format = '#,##0;[Red](#,##0);"-"'

if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    generate(2024, 2)
    generate(2025, 3)
