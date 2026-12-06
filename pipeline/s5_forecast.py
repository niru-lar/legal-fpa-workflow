"""
Step 5 - Rolling forecast to year end.
Fees:  each practice's last-three-month performance against budget is applied
       to the remaining budget months (keeps seasonality, reflects current run-rate).
Bills: work is billed one or two months later, using the observed billing lag.
Cash:  bills are collected using the firm's own historical collection curve.
"""
import numpy as np
import pandas as pd

from .config import RAW, CLEAN, OUT, ACTUAL_MONTHS, FORECAST_MONTHS, CLOSE_DATE

BILL_LAG = {1: 0.65, 2: 0.35}


def collection_curve(bills, receipts):
    paid = receipts.merge(bills[["bill_id", "bill_date"]], on="bill_id")
    lag = (pd.to_datetime(paid["receipt_date"]).dt.to_period("M")
           - pd.to_datetime(paid["bill_date"]).dt.to_period("M")).apply(lambda x: x.n)
    curve = paid.groupby(lag)["amount"].sum()
    curve = (curve / curve.sum()).reindex(range(0, 7), fill_value=0)
    return curve


def run(realisation):
    te = pd.read_csv(CLEAN / "time_entries.csv")
    bud = pd.read_csv(RAW / "budget.csv")
    bills = pd.read_csv(RAW / "bills.csv")
    receipts = pd.read_csv(RAW / "receipts.csv")
    te["net"] = te["value_agreed"] * te["practice"].map(realisation)

    # ---- fees ----
    last3 = [str(m) for m in ACTUAL_MONTHS[-3:]]
    act = te[te["month"].isin(last3)].groupby("practice")["net"].sum()
    bud3 = bud[bud["month"].isin(last3)].groupby("practice")["budget_net_fees"].sum()
    run_rate = (act / bud3).rename("run_rate_vs_budget")
    fc = bud[bud["month"].isin([str(m) for m in FORECAST_MONTHS])]
    fc = fc.groupby(["month", "practice"], as_index=False)["budget_net_fees"].sum()
    fc["forecast_net_fees"] = fc["budget_net_fees"] * fc["practice"].map(run_rate)

    ytd = te.groupby("practice")["net"].sum()
    fy_budget = bud.groupby("practice")["budget_net_fees"].sum()
    outturn = pd.DataFrame({"ytd_actual": ytd,
                            "forecast_rest_of_year": fc.groupby("practice")["forecast_net_fees"].sum(),
                            "full_year_budget": fy_budget, "run_rate_vs_budget": run_rate})
    outturn["full_year_outturn"] = outturn["ytd_actual"] + outturn["forecast_rest_of_year"]
    outturn["vs_budget"] = outturn["full_year_outturn"] - outturn["full_year_budget"]
    outturn = outturn.reset_index()

    # ---- billing ----
    worked = te.groupby(["matter_id", "month"], as_index=False)["net"].sum()
    billed_keys = set(zip(bills["matter_id"], bills["work_month"]))
    unbilled = worked[[(m, w) not in billed_keys for m, w in zip(worked["matter_id"], worked["month"])]]
    source = pd.concat([
        unbilled.groupby("month")["net"].sum(),
        fc.groupby("month")["forecast_net_fees"].sum()])
    source.index = pd.PeriodIndex(source.index, freq="M")
    source = source.groupby(level=0).sum()
    bill_fc = pd.Series(0.0, index=FORECAST_MONTHS)
    for m, v in source.items():
        for lag, share in BILL_LAG.items():
            if m + lag in bill_fc.index:
                bill_fc[m + lag] += v * share

    # ---- cash ----
    curve = collection_curve(bills, receipts)
    cash_fc = pd.Series(0.0, index=FORECAST_MONTHS)
    close_m = CLOSE_DATE.to_period("M")
    open_bills = bills[~bills["bill_id"].isin(receipts["bill_id"])]
    for b in open_bills.itertuples():
        age = (close_m - pd.Timestamp(b.bill_date).to_period("M")).n
        rest = curve.iloc[age + 1:]
        rest = rest / rest.sum() if rest.sum() > 0 else pd.Series({age + 1: 1.0})
        for k, share in rest.items():
            m = pd.Timestamp(b.bill_date).to_period("M") + int(k)
            if m in cash_fc.index:
                cash_fc[m] += b.billed_amount * share
    for m, v in bill_fc.items():
        for k, share in curve.items():
            if m + int(k) in cash_fc.index:
                cash_fc[m + int(k)] += v * share

    cash = pd.DataFrame({"month": [str(m) for m in FORECAST_MONTHS],
                         "fees_worked": fc.groupby("month")["forecast_net_fees"].sum().values,
                         "billing": bill_fc.values, "cash_collected": cash_fc.values})
    outturn.round(0).to_csv(OUT / "full_year_outturn.csv", index=False)
    cash.round(0).to_csv(OUT / "forecast_fees_billing_cash.csv", index=False)
    return outturn, cash, run_rate, fc, curve
