"""
Step 1 - Extract.
Simulates the raw exports a finance team would pull from the practice
management system at month-end close. The time extract is deliberately
messy (duplicates, bad codes, impossible hours) so step 2 has real work to do.
"""
import numpy as np
import pandas as pd

from .config import (RAW, SEED, FY_MONTHS, ACTUAL_MONTHS, CLOSE_DATE, GRADES,
                     STANDARD_RATE, COST_RATE, OFFICES, PRACTICES, BUDGET_DISCOUNT,
                     BUDGET_REALISATION, TARGET_HOURS_PER_MONTH)

rng = np.random.default_rng(SEED)
# monthly phasing May..Apr: quiet August and December, busy before year end
SEASONALITY = np.array([1.0, 1.02, 1.0, 0.82, 0.90, 1.05, 1.08, 0.80, 1.0, 1.06, 1.1, 1.07])
SEASONALITY = SEASONALITY / SEASONALITY.mean()
CLIENTS = [f"Client {c}" for c in "ABCDEFGH"]
PARTNERS = [f"Partner {c}" for c in "ABCDEF"]
# client behaviour: (discount, realisation, days to pay)
CLIENT_PROFILE = {c: (round(rng.uniform(0.04, 0.16), 3), round(rng.uniform(0.86, 0.98), 3),
                      int(rng.integers(30, 95))) for c in CLIENTS}


def timekeepers():
    rows, n = [], 1
    mix = {"Partner": 2, "Counsel": 1, "Senior Associate": 2, "Associate": 3, "Trainee": 1}
    for office in OFFICES:
        for practice in PRACTICES:
            for grade, count in mix.items():
                for _ in range(count if office == "London" else max(1, count // 2)):
                    rows.append({"timekeeper_id": f"TK{n:03d}", "grade": grade,
                                 "office": office, "practice": practice,
                                 "standard_rate": round(STANDARD_RATE[grade] * OFFICES[office]),
                                 "cost_rate": round(COST_RATE[grade] * OFFICES[office])})
                    n += 1
    return pd.DataFrame(rows)


def matters():
    rows = []
    for i in range(1, 71):
        client = CLIENTS[rng.integers(0, len(CLIENTS))]
        rows.append({"matter_id": f"M{i:04d}", "client": client,
                     "practice": PRACTICES[rng.integers(0, len(PRACTICES))],
                     "office": list(OFFICES)[rng.choice(3, p=[0.6, 0.15, 0.25])],
                     "partner": PARTNERS[rng.integers(0, len(PARTNERS))],
                     "fee_type": rng.choice(["Hourly", "Capped", "Fixed"], p=[0.65, 0.2, 0.15]),
                     "agreed_discount": CLIENT_PROFILE[client][0]})
    return pd.DataFrame(rows)


def budget(tk):
    """Annual budget phased by month: hours, rate and net fees by practice and grade."""
    seasonality = SEASONALITY
    heads = tk.groupby(["practice", "office", "grade"]).size().rename("heads").reset_index()
    rows = []
    for r in heads.itertuples():
        rate = STANDARD_RATE[r.grade] * OFFICES[r.office] * (1 - BUDGET_DISCOUNT)
        for m, s in zip(FY_MONTHS, seasonality):
            hrs = r.heads * TARGET_HOURS_PER_MONTH[r.grade] * s
            rows.append({"month": str(m), "practice": r.practice, "office": r.office,
                         "grade": r.grade, "budget_hours": round(hrs, 1),
                         "budget_rate": round(rate, 2),
                         "budget_net_fees": round(hrs * rate * BUDGET_REALISATION, 2)})
    return pd.DataFrame(rows)


def time_entries(tk, mt):
    """Weekly time entries for the actual months, with realistic data-quality problems."""
    rows = []
    days = pd.bdate_range(ACTUAL_MONTHS[0].start_time, CLOSE_DATE)
    season = dict(zip([str(m) for m in FY_MONTHS], SEASONALITY))
    # the year is running slightly behind budget in Corporate and ahead in Disputes
    practice_drift = {"Corporate": 0.92, "Disputes": 1.07, "Finance": 0.99, "Regulatory": 1.03}
    for t in tk.itertuples():
        own = mt[mt["practice"] == t.practice]
        own = own[own["office"] == t.office] if (own["office"] == t.office).any() else own
        pool = own.sample(min(4, len(own)), random_state=int(t.timekeeper_id[2:]))
        daily = TARGET_HOURS_PER_MONTH[t.grade] * 12 / 252 * practice_drift[t.practice]
        for d in days:
            if rng.random() < 0.05:      # holiday / sick day
                continue
            total = daily * season[str(d.to_period("M"))] * rng.uniform(0.85, 1.25)
            picks = pool.sample(int(rng.integers(1, min(3, len(pool)) + 1)), random_state=int(rng.integers(1e9)))
            split = rng.dirichlet(np.ones(len(picks)))
            for m, share in zip(picks.itertuples(), split):
                hrs = round(total * share, 1)
                if hrs < 0.2:
                    continue
                agreed = t.standard_rate * (1 - m.agreed_discount)
                rows.append({"entry_date": d.date(), "timekeeper_id": t.timekeeper_id,
                             "matter_id": m.matter_id, "hours": hrs,
                             "rate": round(agreed, 2)})
    df = pd.DataFrame(rows)

    # --- inject the problems a real extract has ---
    n = len(df)
    dup = df.sample(int(n * 0.01), random_state=1)                       # duplicated rows
    bad_case = df.sample(int(n * 0.005), random_state=2).index           # lower-case codes
    df.loc[bad_case, "matter_id"] = df.loc[bad_case, "matter_id"].str.lower()
    missing = df.sample(int(n * 0.004), random_state=3).index            # missing matter
    df.loc[missing, "matter_id"] = None
    silly = df.sample(8, random_state=4).index                           # impossible hours
    df.loc[silly, "hours"] = [-2.0, 0.0, 26.0, 31.5, -0.5, 40.0, 0.0, 25.0]
    zero_rate = df.sample(5, random_state=5).index                       # missing rate
    df.loc[zero_rate, "rate"] = 0.0
    return pd.concat([df, dup]).sample(frac=1, random_state=6).reset_index(drop=True)


def billing_and_cash(entries, mt):
    """Bills raised one to two months after the work, then paid on each client's terms."""
    e = entries.dropna(subset=["matter_id"]).copy()
    e = e[(e["hours"] > 0) & (e["hours"] <= 24) & (e["rate"] > 0)].drop_duplicates()
    e["matter_id"] = e["matter_id"].str.upper()
    e["month"] = pd.to_datetime(e["entry_date"]).dt.to_period("M")
    e["value"] = e["hours"] * e["rate"]
    wip = e.groupby(["matter_id", "month"], as_index=False)["value"].sum()
    wip = wip.merge(mt[["matter_id", "client", "fee_type"]], on="matter_id")
    bills, cash, n = [], [], 1
    for r in wip.itertuples():
        bill_month = r.month + int(rng.choice([1, 2], p=[0.65, 0.35]))
        if bill_month > ACTUAL_MONTHS[-1]:
            continue
        real = CLIENT_PROFILE[r.client][1] - (0.06 if r.fee_type != "Hourly" else 0)
        real = min(max(real + rng.normal(0, 0.03), 0.6), 1.0)
        bill_date = bill_month.start_time + pd.Timedelta(days=int(rng.integers(3, 25)))
        billed = round(r.value * real, 2)
        bills.append({"bill_id": f"B{n:05d}", "matter_id": r.matter_id, "client": r.client,
                      "work_month": str(r.month), "bill_date": bill_date.date(),
                      "wip_value": round(r.value, 2), "billed_amount": billed})
        days = max(int(rng.normal(CLIENT_PROFILE[r.client][2], 12)), 7)
        pay = bill_date + pd.Timedelta(days=days)
        if pay <= CLOSE_DATE:
            cash.append({"bill_id": f"B{n:05d}", "client": r.client,
                         "receipt_date": pay.date(), "amount": billed})
        n += 1
    return pd.DataFrame(bills), pd.DataFrame(cash)


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    tk, mt = timekeepers(), matters()
    bud = budget(tk)
    te = time_entries(tk, mt)
    bills, cash = billing_and_cash(te, mt)
    for name, df in [("timekeepers", tk), ("matters", mt), ("budget", bud),
                     ("time_entries_raw", te), ("bills", bills), ("receipts", cash)]:
        df.to_csv(RAW / f"{name}.csv", index=False)
    return {"timekeepers": len(tk), "matters": len(mt), "time_entries": len(te),
            "bills": len(bills), "receipts": len(cash)}
