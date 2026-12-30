# Monthly Recurring Revenue Bridge

A small SQLite and Python project that reconciles changes between consecutive monthly snapshots of recurring subscription revenue. It demonstrates joins, UNION, a correlated EXISTS subquery, CTEs, CASE logic, and integer-cent accounting.

## Run

```bash
python bridge.py
python -m unittest -v
```

No external packages required. Optional input: `python bridge.py your_snapshot.csv`.

## Data contract

CSV columns: `month,customer,mrr_cents`. Input is a complete monthly snapshot of active customers; amounts are positive integer cents in one consistent currency. A customer not listed in an otherwise complete snapshot is treated as inactive. Each month/customer must be unique; at least two consecutive months with active rows are required. The included data is fictional and not actual company revenue.

## Example

| Month | Opening | New | Reactivated | Expanded | Contracted | Churned | Closing |
|---|---:|---:|---:|---:|---:|---:|---:|
| Feb 2026 | 360.00 | +80.00 | 0 | +50.00 | -100.00 | -60.00 | 330.00 |
| Mar 2026 | 330.00 | +50.00 | +90.00 | +40.00 | 0 | -100.00 | 410.00 |

The closing balance must equal the opening balance plus all movements. New means first observed activation in available history, not necessarily first lifetime purchase. Returned customer D is classified as reactivation in March. Output contains per-customer changes, category counts, and movement totals.

## Limitations

This is not billing or recognized-revenue accounting. It assumes complete, accurate, single-currency active-customer snapshots provided upstream; it cannot infer omitted records from an incomplete CSV. It does not represent a fully inactive month, prorating, taxes, churn causes, or currency conversion. Results are synthetic demonstrations. AI assistance was used in preparing the prototype and tests.
