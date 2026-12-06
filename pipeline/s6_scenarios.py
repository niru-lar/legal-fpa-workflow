"""
Step 6 - Scenarios.
Each scenario changes one driver of the rest-of-year forecast and shows the
effect on net fees, margin and cash collected by year end.
Costs are treated as fixed for the rest of the year (salaries and overheads
do not move with a few points of hours or rate), so fee changes flow straight to margin.
"""
import pandas as pd

from .config import OUT, FORECAST_MONTHS
from .s5_forecast import BILL_LAG


def cash_in_year(fees_by_month, curve, lag=BILL_LAG):
    """Cash collected before year end from a stream of forecast fees."""
    fees = pd.Series(fees_by_month.values, index=pd.PeriodIndex(fees_by_month.index, freq="M"))
    cash = 0.0
    for m, v in fees.items():
        for l, ls in lag.items():
            for k, cs in curve.items():
                if m + l + int(k) <= FORECAST_MONTHS[-1]:
                    cash += v * ls * cs
    return cash


def run(fc, curve, realisation):
    base = fc.groupby("month")["forecast_net_fees"].sum()
    base_cash = cash_in_year(base, curve)
    avg_real = realisation.mean()
    from_jan = base.index >= "2027-01"

    def row(name, what, fees, lag=BILL_LAG):
        d_fees = fees.sum() - base.sum()
        return {"scenario": name, "assumption": what,
                "net_fees_impact": round(d_fees), "margin_impact": round(d_fees),
                "cash_impact_by_year_end": round(cash_in_year(fees, curve, lag) - base_cash)}

    rows = [
        row("Rate increase", "Agreed rates +3% from January", base.where(~from_jan, base * 1.03)),
        row("Better realisation", "Realisation +2 points on all forecast work",
            base * (avg_real + 0.02) / avg_real),
        row("Faster billing", "90% of work billed the next month (today 65%)", base,
            lag={1: 0.90, 2: 0.10}),
        row("Lower hours", "Hours 5% below current run-rate", base * 0.95),
    ]
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "scenarios.csv", index=False)
    return out
