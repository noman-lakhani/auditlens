"""One validated snapshot shared by the dashboard and downloadable workpapers."""
from dataclasses import dataclass
from pathlib import Path
from math import isfinite
import pandas as pd
from generate_data import ACCOUNTS
from variance import compare, Limits
from review import explain

DATA = Path(__file__).parent / "data"
PENDING = "Pending — Supporting Data Required"


@dataclass
class Snapshot:
    frames: tuple
    limits: Limits
    table: pd.DataFrame
    rates: tuple
    risk: bool

    @property
    def flagged(self):
        return self.table[self.table.Review != "—"].sort_values("Priority", kind="stable")


def validate(frame):
    fields = ["Account", "Account name", "Debit", "Credit"]
    if not set(fields).issubset(frame.columns) or frame[fields].isna().any().any():
        raise ValueError("A required column or balance is missing.")
    if len(frame) != len(ACCOUNTS) or dict(zip(frame.Account, frame["Account name"])) != {
            code: name for code, name, *_ in ACCOUNTS}:
        raise ValueError("Check for duplicate, missing or renamed accounts.")
    for field in fields[2:]:
        if any(type(x) not in (int, float) or not isfinite(x) or x < 0 or x != int(x)
               for x in frame[field].tolist()):
            raise ValueError("Enter nonnegative whole dollars in each debit and credit column.")
    if ((frame.Debit > 0) & (frame.Credit > 0)).any():
        raise ValueError("Use one balance side per account.")


def build(frames, limits=Limits()):
    if any(not isfinite(x) for x in vars(limits).values()) or min(limits.dollars, limits.percent) < 0 or min(limits.planning, limits.investigation) < 1:
        raise ValueError("Check the four threshold values.")
    for frame in frames:
        validate(frame)
    table, rates, risk = compare(*frames, limits)
    details = [explain(row, limits, rates) for _, row in table.iterrows()]
    priorities, explanations = zip(*details)
    table.insert(2, "Priority", priorities)
    table["Reason"] = explanations
    return Snapshot(frames, limits, table, rates, risk)


def load_frames():
    return tuple(pd.read_excel(DATA / f"trial_balance_{year}.xlsx", engine="openpyxl")
                 for year in (2024, 2025))
