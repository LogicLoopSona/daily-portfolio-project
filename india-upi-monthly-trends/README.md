# India UPI Monthly Trends Explorer

Compare monthly UPI transaction volume with the average volume per calendar day. The two measures help analysts distinguish a change in monthly totals from a change in the daily pace.

## Run

In this folder, run `py explore.py` on Windows or `python3 explore.py` on macOS or Linux. Python 3.8 or later is sufficient. No extra packages are required.

## Features

- Reads and sorts monthly totals from `upi_monthly.csv`.
- Divides each total by the number of calendar days in that month.
- Reports month-over-month changes for both measures. The first month and comparisons across missing months display N/A.

November 2026 volume fell 2.95% from October, while average volume per day rose 0.28%. October had 31 days and November had 30.

## Data source

[National Payments Corporation of India, UPI Product Statistics](https://www.npci.org.in/product/upi/product-statistics?financialYear=2026-27), FY 2026–27 monthly table, accessed 18 December 2026. The CSV contains public national aggregates for April through November 2026, in millions of transactions. Per-day figures are averages calculated from monthly totals.
