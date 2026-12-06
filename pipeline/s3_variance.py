"""
Step 3 - Actuals vs budget, year to date.
Net fees = worked value at agreed rates x realisation.
The gap to budget is split into four drivers:
    Volume       more or fewer hours than budget, at the budget average rate
    Mix          a richer or leaner grade/office/practice mix than budget
    Rate         agreed rates above or below the budget rate for the same cell
    Realisation  more or less of the worked value actually billed
"""
import pandas as pd

from .config import RAW, CLEAN, OUT, ACTUAL_MONTHS, BUDGET_REALISATION

KEYS = ["practice", "office", "grade"]


def actual_realisation():
    bills = pd.read_csv(RAW / "bills.csv")
    mt = pd.read_csv(RAW / "matters.csv")[["matter_id", "practice"]]
    b = bills.merge(mt, on="matter_id")
    by_practice = b.groupby("practice")[["billed_amount", "wip_value"]].sum()
    return (by_practice["billed_amount"] / by_practice["wip_value"]).rename("realisation")


def run():
    te = pd.read_csv(CLEAN / "time_entries.csv")
    bud = pd.read_csv(RAW / "budget.csv")
    ytd = [str(m) for m in ACTUAL_MONTHS]
    bud_ytd = bud[bud["month"].isin(ytd)]
    real = actual_realisation()

    a = te.groupby(KEYS).agg(a_hours=("hours", "sum"), a_value=("value_agreed", "sum")).reset_index()
    b = bud_ytd.groupby(KEYS).agg(b_hours=("budget_hours", "sum"),
                                  b_rate=("budget_rate", "mean")).reset_index()
    cells = b.merge(a, on=KEYS, how="outer").fillna(0)
    cells["a_rate"] = (cells["a_value"] / cells["a_hours"]).where(cells["a_hours"] > 0, cells["b_rate"])
    cells["b_value"] = cells["b_hours"] * cells["b_rate"]

    AH, BH = cells["a_hours"].sum(), cells["b_hours"].sum()
    BW, AW = cells["b_value"].sum(), cells["a_value"].sum()
    br_avg = BW / BH
    br_at_actual_mix = (cells["a_hours"] * cells["b_rate"]).sum() / AH
    a_real = (cells["a_value"] * cells["practice"].map(real)).sum() / AW

    volume = (AH - BH) * br_avg * BUDGET_REALISATION
    mix = AH * (br_at_actual_mix - br_avg) * BUDGET_REALISATION
    rate = (cells["a_hours"] * (cells["a_rate"] - cells["b_rate"])).sum() * BUDGET_REALISATION
    realisation = AW * (a_real - BUDGET_REALISATION)
    budget_net, actual_net = BW * BUDGET_REALISATION, AW * a_real
    bridge = pd.DataFrame({
        "step": ["Budget net fees", "Volume", "Mix", "Rate", "Realisation", "Actual net fees"],
        "value": [budget_net, volume, mix, rate, realisation, actual_net]})
    assert abs(budget_net + volume + mix + rate + realisation - actual_net) < 1, "bridge does not tie"

    # practice view
    p = cells.groupby("practice")[["b_hours", "a_hours", "b_value", "a_value"]].sum()
    p["budget_net_fees"] = p["b_value"] * BUDGET_REALISATION
    p["actual_net_fees"] = p["a_value"] * p.index.map(real)
    p["variance"] = p["actual_net_fees"] - p["budget_net_fees"]
    p["variance_pct"] = p["variance"] / p["budget_net_fees"]
    p["hours_vs_budget_pct"] = p["a_hours"] / p["b_hours"] - 1
    p["realisation"] = p.index.map(real)
    practice = p[["budget_net_fees", "actual_net_fees", "variance", "variance_pct",
                  "hours_vs_budget_pct", "realisation"]].reset_index()

    # monthly trend
    te["net"] = te["value_agreed"] * te["practice"].map(real)
    monthly = pd.DataFrame({
        "budget_net_fees": bud.groupby("month")["budget_net_fees"].sum(),
        "actual_net_fees": te.groupby("month")["net"].sum()}).reset_index()

    bridge.round(0).to_csv(OUT / "ytd_bridge.csv", index=False)
    practice.round(3).to_csv(OUT / "ytd_by_practice.csv", index=False)
    monthly.round(0).to_csv(OUT / "monthly_actual_vs_budget.csv", index=False)
    return bridge, practice, monthly, real
