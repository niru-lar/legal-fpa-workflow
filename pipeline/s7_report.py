"""
Step 7 - Monthly management pack.
Builds the charts and writes a partner-ready summary with commentary and actions.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .config import OUT, CHARTS, SERIES, UP, DOWN, TOTAL, TEXT, TEXT_2, GRID, CLOSE_DATE

k = lambda v: v / 1000


def _style(ax, title, sub, grid="y"):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=TEXT, pad=18)
    ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9, color=TEXT_2)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=TEXT_2, labelsize=9, length=0)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    fmt = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}")
    (ax.yaxis if grid == "y" else ax.xaxis).set_major_formatter(fmt)


def chart_bridge(bridge, ax):
    vals = bridge["value"].tolist()
    bottoms, colours, running = [], [], 0
    for i, v in enumerate(vals):
        if i in (0, len(vals) - 1):
            bottoms.append(0); colours.append(TOTAL); running = v if i == 0 else running
        else:
            bottoms.append(running if v >= 0 else running + v)
            colours.append(UP if v >= 0 else DOWN); running += v
    heights = [abs(v) if 0 < i < len(vals) - 1 else v for i, v in enumerate(vals)]
    ax.bar(bridge["step"], [k(h) for h in heights], bottom=[k(b) for b in bottoms],
           color=colours, width=0.6, edgecolor="white", linewidth=2)
    for i, (v, b, h) in enumerate(zip(vals, bottoms, heights)):
        label = f"£{k(v):,.0f}k" if i in (0, len(vals) - 1) else f"{'+' if v >= 0 else '−'}£{abs(k(v)):,.0f}k"
        ax.text(i, k(b + h) + k(max(vals)) * 0.004, label, ha="center", va="bottom", fontsize=8, color=TEXT)
    low = min(k(b) for b in bottoms[1:-1]) - k(max(vals)) * 0.06
    ax.set_ylim(low, k(max(vals)) * 1.05)
    ax.tick_params(axis="x", labelsize=8)
    _style(ax, "Net fees: budget to actual, YTD (£k)",
           "Blue adds to fees, orange takes away. Axis starts above zero to show the steps.")


def chart_monthly(monthly, cash, ax):
    m = monthly.copy()
    x = pd.PeriodIndex(m["month"], freq="M").strftime("%b")
    ax.plot(x, k(m["budget_net_fees"]), color=TEXT_2, linestyle="--", linewidth=2, label="Budget")
    act = m["actual_net_fees"].notna()
    ax.plot(x[act], k(m.loc[act, "actual_net_fees"]), color=SERIES[0], linewidth=2, marker="o",
            markersize=5, label="Actual")
    fx = list(x[act][-1:]) + list(pd.PeriodIndex(cash["month"], freq="M").strftime("%b"))
    fy = [k(m.loc[act, "actual_net_fees"].iloc[-1])] + list(k(cash["fees_worked"]))
    ax.plot(fx, fy, color=SERIES[0], linewidth=2, linestyle=":", label="Forecast")
    ax.set_ylim(0, None)
    _style(ax, "Monthly net fees (£k)", "Actual May–Nov, forecast Dec–Apr")
    ax.legend(frameon=False, fontsize=8, loc="lower left", ncol=3)


def chart_margin(by_practice, ax):
    d = by_practice.sort_values("margin_pct")
    ax.barh(d["practice"], d["margin_pct"] * 100, color=SERIES[0], height=0.55)
    for i, v in enumerate(d["margin_pct"]):
        ax.text(v * 100 + 0.8, i, f"{v:.0%}", va="center", fontsize=9, color=TEXT)
    ax.set_xlim(0, d["margin_pct"].max() * 100 * 1.2)
    _style(ax, "Margin by practice", "Net fees less cost of time, YTD", grid="x")


def chart_scenarios(sc, ax):
    import numpy as np
    y = np.arange(len(sc))
    ax.barh(y + 0.18, k(sc["net_fees_impact"]), height=0.34, color=SERIES[0], label="Net fees and margin")
    ax.barh(y - 0.18, k(sc["cash_impact_by_year_end"]), height=0.34, color=SERIES[1], label="Cash by year end")
    ax.set_yticks(y, sc["scenario"])
    ax.axvline(0, color=TEXT_2, linewidth=0.8)
    _style(ax, "Scenario impact vs forecast (£k)", "Rest of year to April", grid="x")
    ax.legend(frameon=False, fontsize=8, loc="lower right")


def build_charts(bridge, monthly, cash, by_practice, sc):
    CHARTS.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ax = plt.subplots(2, 2, figsize=(14, 9.5), dpi=130)
    chart_bridge(bridge, ax[0, 0]); chart_monthly(monthly, cash, ax[0, 1])
    chart_margin(by_practice, ax[1, 0]); chart_scenarios(sc, ax[1, 1])
    fig.suptitle("Monthly Management Pack  ·  Month 7 (Nov 2026)  ·  synthetic data",
                 x=0.02, ha="left", fontsize=15, fontweight="bold", color=TEXT)
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=3, w_pad=3)
    fig.savefig(CHARTS / "management_pack.png", facecolor="white")
    plt.close(fig)
    for fn, args, name in [(chart_bridge, (bridge,), "ytd_bridge"),
                           (chart_monthly, (monthly, cash), "monthly_trend"),
                           (chart_margin, (by_practice,), "margin_by_practice"),
                           (chart_scenarios, (sc,), "scenarios")]:
        fig, a = plt.subplots(figsize=(8, 4.8), dpi=130)
        fn(*args, a); fig.tight_layout(); fig.savefig(CHARTS / f"{name}.png", facecolor="white")
        plt.close(fig)


def write_pack(dq, recon, bridge, practice, by_client, util, outturn, cash, sc):
    gbp = lambda v: f"£{v/1e6:,.2f}m" if abs(v) >= 1e6 else f"£{v/1e3:,.0f}k"
    sgn = lambda v: ("+" if v >= 0 else "−") + gbp(abs(v))
    b = dict(zip(bridge["step"], bridge["value"]))
    var = b["Actual net fees"] - b["Budget net fees"]
    drivers = sorted([(s, b[s]) for s in ["Volume", "Mix", "Rate", "Realisation"]], key=lambda t: abs(t[1]), reverse=True)
    fy_out, fy_bud = outturn["full_year_outturn"].sum(), outturn["full_year_budget"].sum()
    worst_p = practice.sort_values("variance").iloc[0]
    best_p = practice.sort_values("variance").iloc[-1]
    low_m = by_client.sort_values("margin_pct").iloc[0]
    best_sc = sc.sort_values("net_fees_impact").iloc[-1]
    cash_sc = sc.sort_values("cash_impact_by_year_end").iloc[-1]

    L = [f"# Monthly Management Pack: Month 7 (to {CLOSE_DATE:%d %b %Y})", "",
         "*Synthetic data. Clients, partners and figures are invented.*", "",
         "![Management pack](charts/management_pack.png)", "",
         "## Headlines", "",
         f"- **Year-to-date net fees are {gbp(b['Actual net fees'])}, {sgn(var)} vs budget "
         f"({var / b['Budget net fees']:+.1%}).** The biggest driver is {drivers[0][0].lower()} "
         f"({sgn(drivers[0][1])}), followed by {drivers[1][0].lower()} ({sgn(drivers[1][1])}).",
         f"- **Full-year outturn is forecast at {gbp(fy_out)}, {sgn(fy_out - fy_bud)} vs budget "
         f"({(fy_out - fy_bud) / fy_bud:+.1%}).**",
         f"- **{worst_p['practice']}** is the largest shortfall ({sgn(worst_p['variance'])}, hours "
         f"{worst_p['hours_vs_budget_pct']:+.0%} vs budget). **{best_p['practice']}** is ahead "
         f"({sgn(best_p['variance'])}).",
         f"- **{low_m['client']}** has the lowest margin ({low_m['margin_pct']:.0%}), with "
         f"{gbp(low_m['discount_given'])} given away in rate discounts.",
         f"- **Biggest lever:** {best_sc['scenario'].lower()} adds {sgn(best_sc['net_fees_impact'])} to fees. "
         f"**{cash_sc['scenario']}** brings in the most cash ({sgn(cash_sc['cash_impact_by_year_end'])} by April).",
         "", "## 1. Budget to actual bridge (YTD)", "",
         "| Step | £k |", "|---|---:|"]
    L += [f"| {s} | {v/1e3:,.0f} |" for s, v in zip(bridge["step"], bridge["value"])]
    L += ["", "## 2. By practice (YTD)", "",
          "| Practice | Budget £k | Actual £k | Variance £k | Var % | Hours vs budget | Realisation |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for r in practice.itertuples():
        L.append(f"| {r.practice} | {r.budget_net_fees/1e3:,.0f} | {r.actual_net_fees/1e3:,.0f} | "
                 f"{r.variance/1e3:+,.0f} | {r.variance_pct:+.1%} | {r.hours_vs_budget_pct:+.0%} | {r.realisation:.0%} |")
    L += ["", "## 3. Client margin (YTD, lowest first)", "",
          "| Client | Net fees £k | Margin % | Discount given £k |", "|---|---:|---:|---:|"]
    for r in by_client.itertuples():
        L.append(f"| {r.client} | {r.net_fees/1e3:,.0f} | {r.margin_pct:.0%} | {r.discount_given/1e3:,.0f} |")
    L += ["", "## 4. Utilisation (YTD hours vs target)", "",
          "| Grade | Hours | Target | Utilisation |", "|---|---:|---:|---:|"]
    for r in util.itertuples():
        L.append(f"| {r.grade} | {r.hours:,.0f} | {r.target:,.0f} | {r.utilisation:.0%} |")
    L += ["", "## 5. Full-year outturn", "",
          "| Practice | YTD £k | Rest of year £k | Outturn £k | Budget £k | vs budget £k |",
          "|---|---:|---:|---:|---:|---:|"]
    for r in outturn.itertuples():
        L.append(f"| {r.practice} | {r.ytd_actual/1e3:,.0f} | {r.forecast_rest_of_year/1e3:,.0f} | "
                 f"{r.full_year_outturn/1e3:,.0f} | {r.full_year_budget/1e3:,.0f} | {r.vs_budget/1e3:+,.0f} |")
    L += ["", "## 6. Fees, billing and cash forecast", "",
          "| Month | Fees worked £k | Billing £k | Cash collected £k |", "|---|---:|---:|---:|"]
    for r in cash.itertuples():
        L.append(f"| {r.month} | {r.fees_worked/1e3:,.0f} | {r.billing/1e3:,.0f} | {r.cash_collected/1e3:,.0f} |")
    L += ["", "## 7. Scenarios (rest of year)", "",
          "| Scenario | Assumption | Fees and margin £k | Cash by April £k |", "|---|---|---:|---:|"]
    for r in sc.itertuples():
        L.append(f"| {r.scenario} | {r.assumption} | {r.net_fees_impact/1e3:+,.0f} | {r.cash_impact_by_year_end/1e3:+,.0f} |")
    L += ["", "## 8. Data quality", "",
          f"Raw extract: {recon['raw_rows']:,} rows, cleaned to {recon['clean_rows']:,}. "
          f"{recon['excluded_hours']:,.0f} hours removed or excluded (duplicates and bad entries); unexplained difference "
          f"{recon['unexplained_difference']:,.1f} hours.", "",
          "| Check | Rows | Hours | Action |", "|---|---:|---:|---|"]
    for r in dq.itertuples():
        L.append(f"| {r.rule} | {r.rows} | {r.hours:,.1f} | {r.action} |")
    L += ["", "## 9. Actions", "",
          f"1. {worst_p['practice']}: review pipeline and staffing with the practice head; hours are "
          f"{worst_p['hours_vs_budget_pct']:+.0%} vs budget.",
          f"2. {low_m['client']}: review agreed rates and discounts before the next rate review.",
          "3. Billing: move to monthly billing on large matters to bring cash forward.",
          "4. Data quality: return uncoded and queried time entries to fee earners before next close."]
    (OUT / "management_pack.md").write_text("\n".join(L) + "\n")
