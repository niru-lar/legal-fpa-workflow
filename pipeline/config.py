"""Shared settings for the pipeline. Everything here is invented."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, CLEAN, OUT = ROOT / "data" / "raw", ROOT / "data" / "clean", ROOT / "outputs"
CHARTS = OUT / "charts"

SEED = 7
FY_MONTHS = pd.period_range("2026-05", "2027-04", freq="M")   # law-firm year, May to April
ACTUAL_MONTHS = pd.period_range("2026-05", "2026-11", freq="M")  # month 7 close
FORECAST_MONTHS = pd.period_range("2026-12", "2027-04", freq="M")
CLOSE_DATE = pd.Timestamp("2026-11-30")

GRADES = ["Partner", "Counsel", "Senior Associate", "Associate", "Trainee"]
STANDARD_RATE = {"Partner": 1300, "Counsel": 1050, "Senior Associate": 900,
                 "Associate": 700, "Trainee": 420}
COST_RATE = {"Partner": 520, "Counsel": 430, "Senior Associate": 360,   # salary + overhead per hour
             "Associate": 290, "Trainee": 190}
OFFICES = {"London": 1.00, "Frankfurt": 0.92, "New York": 1.12}         # rate multipliers
PRACTICES = ["Corporate", "Disputes", "Finance", "Regulatory"]

BUDGET_DISCOUNT = 0.10      # budget assumes agreed rates 10% below standard
BUDGET_REALISATION = 0.92   # budget assumes 92% of worked value is billed
TARGET_HOURS_PER_MONTH = {"Partner": 120, "Counsel": 125, "Senior Associate": 135,
                          "Associate": 140, "Trainee": 125}

# categorical colours in fixed order (validated palette), plus ramp/greys
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
UP, DOWN, TOTAL = "#257de0", "#f47230", "#4d4d4d"
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e6e6e6"
