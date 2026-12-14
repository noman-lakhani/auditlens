"""Presentation rules only. The original comparison determines all flags."""


def priority(flags):
    if "Sign reversal" in flags or "AR outpaces revenue" in flags:
        return "1 · High"
    if "Investigation" in flags:
        return "2 · Medium"
    return "3 · Routine" if flags else "—"


def explain(row, limits, rates):
    flags = row.Review.split(", ") if row.Review != "—" else []
    amount = abs(row["Change ($)"])
    direction = "increase" if row["Change ($)"] > 0 else "decrease"
    parts = []
    if "Sign reversal" in flags:
        parts.append(f"Balance switched sides from ${row['2024']:,} to ${row['2025']:,}.")
    if "AR outpaces revenue" in flags:
        parts.append(f"Receivables grew {rates[0]:.2f}% versus {rates[1]:.2f}% for net revenue.")
    if "Investigation" in flags:
        parts.append(f"The ${amount:,} {direction} meets the ${limits.investigation:,} investigation threshold.")
    if "From zero" in flags:
        parts.append(f"The balance moved from zero to ${row['2025']:,}. Percentage change is undefined.")
    if "Dollar + %" in flags:
        parts.append(f"The ${amount:,} {direction} ({abs(row['Change (%)']):.2f}%) meets both screens "
                     f"(${limits.dollars:,} and {limits.percent:g}%).")
    return priority(flags), " ".join(parts)
