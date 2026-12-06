"""
Step 2 - Clean and check.
Applies data-quality rules to the raw time extract, logs every exception,
and reconciles the cleaned hours back to the raw total so nothing goes missing silently.
"""
import pandas as pd

from .config import RAW, CLEAN, OUT


def run():
    CLEAN.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(RAW / "time_entries_raw.csv")
    tk = pd.read_csv(RAW / "timekeepers.csv")
    mt = pd.read_csv(RAW / "matters.csv")
    df, log = raw.copy(), []

    def record(rule, mask, action):
        log.append({"rule": rule, "rows": int(mask.sum()),
                    "hours": round(float(df.loc[mask, "hours"].clip(lower=0).sum()), 1),
                    "action": action})

    m = df.duplicated(keep="first")
    record("Exact duplicate entry", m, "Removed")
    df = df[~m]

    m = df["matter_id"].notna() & (df["matter_id"] != df["matter_id"].str.upper())
    record("Matter code in wrong case", m, "Fixed to upper case")
    df.loc[m, "matter_id"] = df.loc[m, "matter_id"].str.upper()

    m = df["matter_id"].isna()
    record("Missing matter code", m, "Excluded and sent to fee earners to recode")
    df = df[~m]

    m = ~df["matter_id"].isin(mt["matter_id"])
    record("Matter not in matter list", m, "Excluded")
    df = df[~m]

    m = (df["hours"] <= 0) | (df["hours"] > 24)
    record("Hours <= 0 or > 24 in one entry", m, "Excluded and queried")
    df = df[~m]

    m = df["rate"] <= 0
    record("Missing rate", m, "Repriced at timekeeper's agreed rate")
    if m.any():
        mt_disc = mt.set_index("matter_id")["agreed_discount"]
        std = tk.set_index("timekeeper_id")["standard_rate"]
        df.loc[m, "rate"] = (df.loc[m, "timekeeper_id"].map(std)
                             * (1 - df.loc[m, "matter_id"].map(mt_disc))).round(2)

    df = df.merge(tk, on="timekeeper_id", how="left").merge(
        mt[["matter_id", "client", "partner", "fee_type"]], on="matter_id", how="left")
    df["month"] = pd.to_datetime(df["entry_date"]).dt.to_period("M").astype(str)
    df["value_agreed"] = (df["hours"] * df["rate"]).round(2)
    df["value_standard"] = (df["hours"] * df["standard_rate"]).round(2)
    df["cost"] = (df["hours"] * df["cost_rate"]).round(2)
    df.to_csv(CLEAN / "time_entries.csv", index=False)

    log_df = pd.DataFrame(log)
    raw_hours = raw.loc[raw["hours"] > 0, "hours"].sum()
    excluded = log_df.loc[log_df["action"].str.startswith(("Removed", "Excluded")), "hours"].sum()
    recon = {"raw_rows": len(raw), "clean_rows": len(df),
             "raw_positive_hours": round(raw_hours, 1),
             "clean_hours": round(df["hours"].sum(), 1),
             "excluded_hours": round(excluded, 1),
             "unexplained_difference": round(raw_hours - excluded - df["hours"].sum(), 1)}
    OUT.mkdir(exist_ok=True)
    log_df.to_csv(OUT / "data_quality_log.csv", index=False)
    return log_df, recon
