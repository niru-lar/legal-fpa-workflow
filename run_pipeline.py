"""
Runs the full month-end workflow in order:
extract -> clean -> variance -> profitability -> forecast -> scenarios -> report
"""
import pandas as pd

from pipeline import (s1_extract, s2_clean, s3_variance, s4_profitability,
                      s5_forecast, s6_scenarios, s7_report)


def main():
    print("1. Extract       ", s1_extract.run())
    dq, recon = s2_clean.run()
    print("2. Clean         ", recon)
    bridge, practice, monthly, realisation = s3_variance.run()
    print("3. Variance       YTD net fees vs budget:",
          f"{bridge['value'].iloc[-1] - bridge['value'].iloc[0]:,.0f}")
    by_practice, by_client, by_office, util = s4_profitability.run(realisation)
    print("4. Profitability  lowest-margin client:", by_client.iloc[0]["client"])
    outturn, cash, run_rate, fc, curve = s5_forecast.run(realisation)
    print("5. Forecast       full-year outturn:", f"{outturn['full_year_outturn'].sum():,.0f}",
          "budget:", f"{outturn['full_year_budget'].sum():,.0f}")
    sc = s6_scenarios.run(fc, curve, realisation)
    print("6. Scenarios     ", len(sc), "scenarios")
    s7_report.build_charts(bridge, monthly, cash, by_practice, sc)
    s7_report.write_pack(dq, recon, bridge, practice, by_client, util, outturn, cash, sc)
    print("7. Report         outputs/management_pack.md")


if __name__ == "__main__":
    main()
