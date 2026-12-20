# SaaS Spend Anomaly Monitor

A beginner-friendly Python project that helps a small FinOps or engineering team spot unusual month-over-month SaaS and AI-tool spend before invoice review.

## Why this problem matters

The FinOps Foundation's **State of FinOps 2026** reports that 90% of surveyed practices manage or plan to manage SaaS spend, while AI cost management is the most desired skillset. The report is based on the Foundation's annual community survey. Source: [State of FinOps 2026](https://data.finops.org/) (accessed 20 December 2026).

This project translates that trend into a small, explainable monitoring workflow. It is an educational example, not a production billing integration.

## What it does

- Reads monthly service spend from a CSV file.
- Calculates each service's latest monthly spend against its average for the previous three months.
- Flags an anomaly when spend is more than 20% above that baseline.
- Calculates cost per 1,000 usage units where usage is available.
- Writes a sortable CSV report with baseline, variance, and status.
- Validates missing, malformed, duplicate, and negative input values.

## Project structure

```text
saas-spend-anomaly-monitor/
├── README.md
├── monitor.py
├── sample_spend.csv
└── test_monitor.py
```

## Run

Requires Python 3.9+ and no third-party packages.

```bash
python monitor.py
python -m unittest -v
```

The script writes `anomaly_report.csv` in the project folder.

## Sample data and interpretation

`sample_spend.csv` is **synthetic demonstration data**, not actual company invoices or vendor prices. The latest month in the sample is November 2026. Thresholds are intentionally simple and configurable in `monitor.py`; real teams should account for seasonality, contract changes, currency, credits, and allocation rules before acting on an alert.

## Example output

The report includes service, latest spend, prior-three-month average, percentage variance, latest usage, cost per 1,000 usage units, and an `ANOMALY` / `OK` status. A flagged row is a prompt to investigate, not proof of waste.

## Trend reference

- FinOps Foundation, *State of FinOps 2026*: https://data.finops.org/ (accessed 20 December 2026).
- FinOps Foundation, *What is FinOps?*: https://www.finops.org/introduction/what-is-finops/ (accessed 20 December 2026).
