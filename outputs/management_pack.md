# Monthly Management Pack: Month 7 (to 30 Nov 2026)

*Synthetic data. Clients, partners and figures are invented.*

![Management pack](charts/management_pack.png)

## Headlines

- **Year-to-date net fees are £49.43m, −£442k vs budget (-0.9%).** The biggest driver is volume (+£1.45m), followed by realisation (−£1.26m).
- **Full-year outturn is forecast at £85.39m, −£999k vs budget (-1.2%).**
- **Corporate** is the largest shortfall (−£998k, hours -6% vs budget). **Disputes** is ahead (+£484k).
- **Client C** has the lowest margin (46%), with £1.63m given away in rate discounts.
- **Biggest lever:** rate increase adds +£907k to fees. **Faster billing** brings in the most cash (+£1.68m by April).

## 1. Budget to actual bridge (YTD)

| Step | £k |
|---|---:|
| Budget net fees | 49,875 |
| Volume | 1,446 |
| Mix | -22 |
| Rate | -603 |
| Realisation | -1,263 |
| Actual net fees | 49,433 |

## 2. By practice (YTD)

| Practice | Budget £k | Actual £k | Variance £k | Var % | Hours vs budget | Realisation |
|---|---:|---:|---:|---:|---:|---:|
| Corporate | 12,469 | 11,470 | -998 | -8.0% | -6% | 90% |
| Disputes | 12,469 | 12,952 | +484 | +3.9% | +10% | 89% |
| Finance | 12,469 | 12,187 | -281 | -2.3% | +2% | 89% |
| Regulatory | 12,469 | 12,823 | +354 | +2.8% | +5% | 91% |

## 3. Client margin (YTD, lowest first)

| Client | Net fees £k | Margin % | Discount given £k |
|---|---:|---:|---:|
| Client C | 8,566 | 46% | 1,628 |
| Client D | 7,262 | 47% | 1,276 |
| Client A | 3,084 | 49% | 446 |
| Client H | 7,229 | 49% | 1,043 |
| Client G | 5,889 | 49% | 776 |
| Client F | 6,083 | 50% | 694 |
| Client E | 6,665 | 50% | 613 |
| Client B | 4,654 | 51% | 371 |

## 4. Utilisation (YTD hours vs target)

| Grade | Hours | Target | Utilisation |
|---|---:|---:|---:|
| Associate | 19,873 | 19,600 | 101% |
| Counsel | 10,680 | 10,500 | 102% |
| Partner | 13,690 | 13,440 | 102% |
| Senior Associate | 15,416 | 15,120 | 102% |
| Trainee | 10,774 | 10,500 | 103% |

## 5. Full-year outturn

| Practice | YTD £k | Rest of year £k | Outturn £k | Budget £k | vs budget £k |
|---|---:|---:|---:|---:|---:|
| Corporate | 11,470 | 8,320 | 19,790 | 21,597 | -1,807 |
| Disputes | 12,952 | 9,468 | 22,420 | 21,597 | +823 |
| Finance | 12,187 | 8,832 | 21,019 | 21,597 | -578 |
| Regulatory | 12,823 | 9,337 | 22,160 | 21,597 | +563 |

## 6. Fees, billing and cash forecast

| Month | Fees worked £k | Billing £k | Cash collected £k |
|---|---:|---:|---:|
| 2026-12 | 5,719 | 5,920 | 7,702 |
| 2027-01 | 7,148 | 6,336 | 6,895 |
| 2027-02 | 7,577 | 6,648 | 6,366 |
| 2027-03 | 7,863 | 7,427 | 6,272 |
| 2027-04 | 7,649 | 7,763 | 6,667 |

## 7. Scenarios (rest of year)

| Scenario | Assumption | Fees and margin £k | Cash by April £k |
|---|---|---:|---:|
| Rate increase | Agreed rates +3% from January | +907 | +131 |
| Better realisation | Realisation +2 points on all forecast work | +801 | +211 |
| Faster billing | 90% of work billed the next month (today 65%) | +0 | +1,681 |
| Lower hours | Hours 5% below current run-rate | -1,798 | -473 |

## 8. Data quality

Raw extract: 20,202 rows, cleaned to 19,914. 1,138 hours removed or excluded (duplicates and bad entries); unexplained difference 0.0 hours.

| Check | Rows | Hours | Action |
|---|---:|---:|---|
| Exact duplicate entry | 200 | 706.9 | Removed |
| Matter code in wrong case | 100 | 352.8 | Fixed to upper case |
| Missing matter code | 80 | 309.1 | Excluded and sent to fee earners to recode |
| Matter not in matter list | 0 | 0.0 | Excluded |
| Hours <= 0 or > 24 in one entry | 8 | 122.5 | Excluded and queried |
| Missing rate | 5 | 12.7 | Repriced at timekeeper's agreed rate |

## 9. Actions

1. Corporate: review pipeline and staffing with the practice head; hours are -6% vs budget.
2. Client C: review agreed rates and discounts before the next rate review.
3. Billing: move to monthly billing on large matters to bring cash forward.
4. Data quality: return uncoded and queried time entries to fee earners before next close.
