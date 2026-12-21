# Freight Invoice Audit & Accessorial Fee Detector

A beginner-friendly Python project that helps a logistics or finance team spot freight invoice exceptions before payment. It compares billed line items with agreed base rates and approved accessorial charges, then exports a review file.

## Why this problem matters
The World Trade Organization's *Goods Trade Barometer*, released **11 December 2026**, described resilient goods trade through Q4 2026, supported in part by rising export orders and resurgent container shipping. More shipment activity makes repeatable freight-bill controls useful. This project is an educational workflow example, not an estimate of industry-wide invoice error rates.

Source: [WTO — Barometer signals resilient goods trade through the end of 2026](https://www.wto.org/english/news_e/news26_e/wtoi_11dec26_584_e.htm) (11 December 2026).

## Features
- Compares billed base rate with the agreed base rate.
- Checks billed accessorial fees against approved amounts.
- Flags duplicate invoice IDs, base-rate overcharges, and unapproved accessorials.
- Calculates expected total, billed total, and net variance.
- Exports row-level results to CSV.
- Includes synthetic sample invoices and unit tests.

## Data note
`sample_invoices.csv` contains **entirely synthetic demonstration data**. Carrier names, invoice IDs, shipments, and amounts are fictional. Fuel surcharge is displayed in totals but is not independently validated because the sample has no fuel-surcharge contract rule.

## Run
Requires Python 3.9+; no third-party packages are needed.

```bash
python audit.py
python -m unittest -v
```

Use another file or output path:
```bash
python audit.py --input my_invoices.csv --output results.csv --tolerance 1.00
```
The tolerance is the allowed dollar difference before an exception is flagged (default: $1.00).

## Input columns
`invoice_id`, `shipment_id`, `carrier`, `base_rate`, `billed_base`, `fuel_surcharge`, `accessorial_code`, `accessorial_billed`, `accessorial_approved`.

## Interpretation
A row marked `OK` has no exception under the configured checks. A flagged row should be reviewed against the carrier contract and supporting shipment documents; the script does not approve or reject payment automatically.

## AI assistance
AI assistance was used to help draft and structure the project. The rules and tests are explicit and reviewable; validate them against actual contracts before operational use.
