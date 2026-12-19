# EV Charging Availability Gap Analyzer

A beginner-friendly Python data-analysis mini-project that compares installed and operational public EV charging stations across Indian states. It highlights the operational gap and the share of installed stations currently operational.

## Why this matters

India's public charging network is expanding. A Ministry of Heavy Industries update published by the Press Information Bureau on **21 July 2026** reported **52,718 public charging stations** nationally, including 16,561 with fast chargers for cars. Network size alone does not show whether installed stations are operational, so this project demonstrates a simple availability audit.

Source: [PIB / Ministry of Heavy Industries — Charging Stations for Electric Vehicles (21 July 2026)](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2287125&lang=1&reg=48)

## What's included

- `charging_stations.csv`: small **synthetic teaching dataset**; state figures are illustrative, not official observations.
- `analyze.py`: validates counts, calculates the non-operational gap and operational percentage, and sorts states by operational share.
- No third-party packages required (Python 3.9+).

## Run

From this folder:

```bash
python analyze.py
```

## Key calculations

- Gap = installed stations − operational stations
- Operational share = operational stations ÷ installed stations × 100

The national count in the source is context only; it is not combined with the synthetic state rows. Replace the sample CSV with a consistently dated official state-level extract before using the report for policy or investment decisions.

## Validation

The script rejects missing columns, non-integer counts, negative counts, operational counts above installed counts, and empty datasets.

## Data and AI note

The bundled state rows are synthetic. This project structure and code were prepared with AI assistance and should be reviewed before real-world use.
