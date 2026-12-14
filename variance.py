"""Year-over-year analysis for Harborline's fictional chart of accounts."""
from dataclasses import dataclass

import pandas as pd

# Credit-normal accounts include both contra-assets. Sales returns are debit-normal.
CREDITS = {1110, 1510, 2010, 2020, 2030, 2040, 2500, 3010, 3100, 4010, 4020}


@dataclass(frozen=True)
class Limits:
    dollars: int = 10000
    percent: float = 15
    investigation: int = 25000
    planning: int = 50000


def balances(frame):
    indexed = frame.set_index("Account")
    if not indexed.index.is_unique:
        raise ValueError("Duplicate account numbers in the trial balance.")
    net = indexed.Debit - indexed.Credit
    return net.where(~net.index.isin(CREDITS), -net)


def growth(old, new):
    if old == 0:
        return None if new else 0.0
    return 100 * (new - old) / abs(old)


def reasons(old, new, limits):
    change = abs(new - old)
    pct = growth(old, new)
    flags = []
    if not change:
        return flags
    if change >= limits.investigation:
        flags.append("Investigation")
    if change >= limits.dollars and pct is not None and abs(pct) >= limits.percent:
        flags.append("Dollar + %")
    if old * new < 0:
        flags.append("Sign reversal")
    if old == 0:
        flags.append("From zero")
    return flags


def inquiry(code, name, change, flags):
    if not flags:
        return ""
    direction = "increase" if change > 0 else "decrease"
    question = f"What explains the ${abs(change):,.0f} {direction} in {name.lower()}?"
    if "Sign reversal" in flags:
        question += " Which entries reversed the balance, and were they classified correctly?"
    if "From zero" in flags:
        question += " What transaction first created this balance?"
    if code == 1100:
        return question + " Can you provide the aging schedule, payment terms and subsequent collections?"
    if code in (4010, 4020, 4030):
        return question + " Can you support year-end cutoff with invoices and credit notes?"
    if code == 1200:
        return question + " How do count records and unit costs reconcile to the ledger?"
    if code in (1500, 1510, 6090):
        return question + " Can you reconcile additions, disposals and depreciation to the asset register?"
    if code == 3100:
        return question + " Does it reconcile to prior earnings, distributions and adjustments?"
    return question + " Can you reconcile the main entries to supporting records?"


def compare(prior, current, limits):
    old, new = balances(prior), balances(current)
    if set(old.index) != set(new.index):
        raise ValueError("The two account lists differ. Check the workbooks.")
    def revenue(series):
        return series[4010] + series[4020] - series[4030]

    ar, sales = [(old[1100], new[1100]), (revenue(old), revenue(new))]
    # Growth comparisons require positive bases and nonnegative ending amounts.
    rates = tuple(growth(a, b) if a > 0 and b >= 0 else None for a, b in (ar, sales))
    risk = None not in rates and rates[0] > rates[1]
    rows = []
    for code, name in current[["Account", "Account name"]].itertuples(index=False):
        a, b = int(old[code]), int(new[code])
        delta = b - a
        flags = reasons(a, b, limits)
        if code == 1100 and risk:
            flags.append("AR outpaces revenue")
        rows.append({"Account": str(code), "Account name": name, "2024": a, "2025": b,
                     "Change ($)": delta, "Change (%)": growth(a, b),
                     "Review": ", ".join(flags) or "—",
                     "At planning level": abs(delta) >= limits.planning,
                     "Inquiry": inquiry(code, name, delta, flags)})
    return pd.DataFrame(rows), rates, risk
