# UPI payment reliability

**Which three members should a payments team investigate first?** Using NPCI’s August 2025 data, I compared two ways of choosing a review list. One prioritizes high technical decline rates. The other prioritizes the estimated number of affected payment attempts.

![Three remitters selected by count cover 51.4% of estimated technical declines versus 27.9% by rate. On the beneficiary side the figures are 41.7% and 28.9%.](results/coverage.svg)

[Download the interactive dashboard](https://github.com/Sanjayraja777/upi-payment-reliability/raw/refs/heads/main/dashboard.html) · [SQL](analysis.sql) · [Ranked members](results/ranked.csv) · [Source data](data/npci_2025_08.csv)

Save the HTML file and open it in a browser. Switch between sending and receiving members, choose how many members to review, and export a filtered table. The dashboard runs offline.

## What the numbers show

| August 2025 measure | Remitter (sending) | Beneficiary (receiving) |
|---|---:|---:|
| Members in each list | 50 | 50 |
| Reported volume, millions | 20,779.42 | 19,801.02 |
| Volume-weighted approval rate | 92.49% | 99.51% |
| Volume-weighted technical decline rate | 0.543% | 0.244% |
| Estimated technical declines, millions | 112.82 | 48.41 |
| Top three by estimated count | 51.4% | 41.7% |
| Top three by technical decline rate | 27.9% | 28.9% |

**Start with Bank of India, State Bank of India and Union Bank of India** if the goal is to examine the largest number of sending-side technical declines. Together they account for an estimated 57.94 million. This is the volume covered by an investigation, not a forecast of prevented declines.

The choice depends on the operational goal. State Bank of India had a technical decline rate of 0.42% across 5,368.74 million attempts. That gives about 22.55 million technical declines. Baroda U.P. Bank had a much higher rate of 7.63%, yet its smaller volume implies about 4.10 million. A second review list based on rates helps identify members where individual attempts are more likely to fail.

**Next investigation.** Request hourly volumes and technical response codes for the priority members. Compare incident windows with the same hours on comparable days. Check whether a few error codes account for the pattern before recommending a change.

## Method and checks

1. Python checks the schema, positive volumes, distinct members, complete source ranks and outcome totals. The tolerance is 0.015 percentage points for rounded inputs.
2. SQLite estimates technical declines in millions as reported volume in millions × technical decline percentage ÷ 100. Weighted rates use total volume as the denominator. Business declines remain separate.
3. SQL window functions rank the members within each side and compute cumulative shares. Source rank breaks ties. The dashboard compares lists of equal length. Ranking by count maximizes historical coverage by construction. The size of the gap is the useful result.
4. An inner join on exact member names pairs [46 members](results/paired.csv) across the two roles. The gap is the remitter rate minus the beneficiary rate in percentage points. An absent member has no reported observation in that list.

## Reproduce

Use Python 3.10+ with SQLite 3.25+ and the standard library. Run in the project directory.

```sh
python analyze.py
python -m unittest -v
```

The first command rebuilds [summary.csv](results/summary.csv), the two member tables, the chart and the standalone dashboard. The tests independently recalculate weighted rates and rankings, check all 50 possible list sizes on each side, and reject bad inputs.

## Source and scope

National Payments Corporation of India, [UPI Ecosystem Statistics](https://www.npci.org.in/what-we-do/upi/upi-ecosystem-statistics), August 2025, top 50 remitter and top 50 beneficiary tables. The included CSV preserves the published member labels and the volume, approval, business decline and technical decline fields. Percentages use a 0–100 scale. The NSDL beneficiary business decline rate retains the published precision of 0.963%.

These are 100 monthly member observations. Individual transaction records are unavailable. The two lists can overlap on a single payment, so their totals must stay separate. Rounded inputs limit precision and can affect close rankings. One month of aggregate data cannot establish an outage cause, current performance or achievable savings.

**Merugu Sanjay Raja** · Data analytics portfolio
