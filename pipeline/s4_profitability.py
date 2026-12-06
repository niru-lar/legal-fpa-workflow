"""
Step 4 - Profitability and utilisation.
Margin = net fees - cost of time (hours x cost rate, which includes salary and overhead).
"""
import pandas as pd

from .config import CLEAN, RAW, OUT, ACTUAL_MONTHS, TARGET_HOURS_PER_MONTH


def run(realisation):
    te = pd.read_csv(CLEAN / "time_entries.csv")
    te["net_fees"] = te["value_agreed"] * te["practice"].map(realisation)

    def margin(by):
        g = te.groupby(by)[["hours", "value_standard", "net_fees", "cost"]].sum()
        g["margin"] = g["net_fees"] - g["cost"]
        g["margin_pct"] = g["margin"] / g["net_fees"]
        g["discount_given"] = g["value_standard"] - te.groupby(by)["value_agreed"].sum()
        return g.drop(columns="value_standard").sort_values("margin_pct").reset_index()

    by_practice, by_client, by_office = margin("practice"), margin("client"), margin("office")

    tk = pd.read_csv(RAW / "timekeepers.csv")
    hrs = te.groupby("timekeeper_id")["hours"].sum()
    tk["hours"] = tk["timekeeper_id"].map(hrs).fillna(0)
    tk["target"] = tk["grade"].map(TARGET_HOURS_PER_MONTH) * len(ACTUAL_MONTHS)
    util = tk.groupby("grade")[["hours", "target"]].sum()
    util["utilisation"] = util["hours"] / util["target"]
    util = util.reset_index()

    for name, df in [("margin_by_practice", by_practice), ("margin_by_client", by_client),
                     ("margin_by_office", by_office), ("utilisation_by_grade", util)]:
        df.round(3).to_csv(OUT / f"{name}.csv", index=False)
    return by_practice, by_client, by_office, util
