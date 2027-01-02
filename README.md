# Sona Gupta | Daily Portfolio Projects

A collection of 19 practical, reproducible Python and SQL projects covering data analytics, operational decisions, payments, logistics, education, and cost monitoring. Each project tackles a specific problem, includes sample data and run instructions, and explains its assumptions.

## Start here: featured projects

| Project | Tools | What it demonstrates |
| --- | --- | --- |
| [A/B Experiment Allocation Audit](ab-experiment-allocation-audit/) | Python, CSV | Checks sample ratio mismatch with a primary chi-square test and adjusted segment diagnostics; 13 tests. |
| [SQL Join Cardinality Audit](sql-join-cardinality-audit/) | Python, SQLite | Predicts join row counts and catches duplicate-key fan-out before aggregation; 15 tests. |
| [Cost-Sensitive Classification Threshold Lab](classification-threshold-lab/) | Python, CSV | Selects a threshold on validation data, compares an untouched test set to 0.5; 12 tests. |
| [Monthly Recurring Revenue Bridge](mrr-revenue-bridge/) | Python, SQLite | Reconciles opening and closing MRR via joins, UNION, subquery and six movement classes; 12 tests. |
| [Feature Distribution Drift Audit](feature-drift-audit/) | Python, JSON | Compares fixed-bin feature distributions, missingness and unseen categories; 12 tests. |
| [Daily Demand Forecast Backtest](demand-forecast-backtest/) | Python, CSV | Compares three one-day-ahead demand baselines using leakage-safe rolling evaluation and 11 tests. |
| [Retail Basket Affinity](retail-basket-affinity/) | Python, CSV | Finds product-pair support, confidence and lift using distinct synthetic baskets; nine tests. |
| [CSV Quality Gate](csv-quality-gate/) | Python, JSON | Audits CSV schemas, duplicates, missing values, dates and amounts before analysis; nine tests. |
| [Returns Rate by Cohort](returns-cohort-analysis/) | Python, SQLite | Measures 30-day return rates by mature shipment-month cohort and channel, with synthetic data and eight tests. |
| [India UPI Monthly Trends Explorer](india-upi-monthly-trends/) | Python | Compares monthly volume with calendar-day averages. Using a dated NPCI snapshot, November 2026 volume fell 2.95% while average daily volume rose 0.28%. |
| [Freight Invoice Audit](freight-invoice-audit/) | Python | Checks billed rates, approved fees and duplicate invoices; includes synthetic sample data, CSV output, and unit tests. |
| [SaaS Spend Anomaly Monitor](saas-spend-anomaly-monitor/) | Python | Flags spending above a three-observation baseline and validates sample billing data. |
| [Newsletter Signup Funnel](newsletter-signup-funnel/) | Python, SQLite | Measures conversion by marketing channel and counts duplicate signups only once per visitor and channel. |

## Project library

| Project | Tools | What it demonstrates |
| --- | --- | --- |
| [Bus Headway Audit](bus-headway-audit/) | Python | Compares gaps between bus departures and identifies irregular headways. |
| [Warehouse Reorder Planner](warehouse-reorder-planner/) | Python | Uses demand, supplier lead time, and safety stock to identify replenishment needs. |
| [Film Festival Schedule Planner](film-festival-schedule-planner/) | Python | Finds a schedule of non-overlapping screenings using earliest-finish scheduling. |
| [Civic Service Ticket Backlog](civic-service-ticket-backlog/) | Python, SQLite | Compares open tickets and resolution times by service category. |
| [EV Charging Availability Gap Analyzer](india-ev-charging-gap/) | Python | Compares installed and operational chargers using illustrative state-level data. |
| [Quiz Question Audit](quiz-question-audit/) | Python | Finds low-accuracy questions and distinguishes explicit skipped answers from missing responses. |

## Quick demo

Open the UPI Trends Explorer for a real-data example, or run the bus audit with its included fictional data:

```bash
cd bus-headway-audit
python audit.py
```

The Python demo needs no extra packages. Each folder's README has its own instructions, data notes, and limitations. Some projects were prepared with AI assistance; the source code and documented assumptions are available for review. Synthetic datasets are labeled and should not be interpreted as real-world performance.

## Connect

- [GitHub profile](https://github.com/LogicLoopSona)
- [LinkedIn](https://www.linkedin.com/in/sona-gupta-260170338/)

Feedback and suggestions for future technical projects are welcome.
