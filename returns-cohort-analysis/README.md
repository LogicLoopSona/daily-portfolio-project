# Returns Rate by Cohort | Python + SQLite

**Business question:** Are product return rates different by sales channel and shipment month, after giving every cohort a full 30-day observation window?

This mini-project uses Python's built-in CSV and SQLite libraries. It treats a shipment as returned if at least one return event occurs from shipment day through day 30 (inclusive). Multiple return events for the same order count only once. Every shipped order in a mature cohort remains in the denominator, including orders never returned.

## Run

Python 3.10+; no third-party packages.

```bash
python analyze.py --as-of 2026-12-25
python -m unittest -v
```

On Windows, use `py` if needed. For other observation dates/data:

```bash
python analyze.py --orders orders.csv --returns returns.csv --as-of 2026-12-25 --output cohort_report.csv
```

## Example output (synthetic data)

| Shipped cohort | Channel | Shipped | Returned within 30 days | Rate |
| --- | --- | ---: | ---: | ---: |
| 2026-09 | marketplace | 2 | 1 | 50.00% |
| 2026-09 | web | 3 | 1 | 33.33% |
| 2026-10 | marketplace | 2 | 1 | 50.00% |
| 2026-10 | web | 3 | 1 | 33.33% |

November is excluded as its calendar month ended November 30 and a full 30-day return window completes December 30. The sample is too small for any meaningful channel comparison.

## Design and assumptions

- Shipment-month cohorts are reported only when the final calendar day of that month plus 30 days is on or before the observation date.
- Each order is a unique shipped-order ID; each return event records a known order and a valid date.
- Duplicate order IDs and return events predating shipment are rejected. Duplicate return events are de-duplicated and the SQL `EXISTS` check prevents double counting.
- A return on day 30 counts; day 31 does not. Missing return events count as non-returns; completeness of source systems must be checked before applying this to real records.
- Rates are per order, not per unit or refund value. Cancellations and partially returned items require separate definitions.

## Files

- `analyze.py`: CSV validation, SQL cohort analysis and report export.
- `orders.csv`, `returns.csv`: fictional teaching data only.
- `test_analyze.py`: eight unit tests for maturity, dates, de-duplication and invalid input.
- `cohort_report.csv`: generated locally when the script runs.

AI assistance was used to develop this learning project. Data and results are illustrative, not evidence about real companies.
