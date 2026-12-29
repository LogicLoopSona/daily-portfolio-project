# Feature Distribution Drift Audit

A small, dependency-free Python tool for checking whether incoming model or analytics inputs differ from a reference dataset. It compares feature distributions rather than model predictions.

## Run

```bash
python drift.py
python -m unittest -v
```

The command writes a JSON report and prints it. Supply `--reference`, `--current`, `--config`, `--threshold` and `--out` to use your own datasets. The config maps numeric features to fixed increasing bin edges and categorical features to null. Use the same predefined edges for reference and current data; intervals are left-inclusive, and null/blank cells get a separate bucket.

## Method

Total variation distance = 0.5 × sum of absolute differences in relative frequencies across the union of buckets. It ranges from 0 (identical distributions) to 1 (disjoint). The default illustrative alert threshold is 0.20, not a significance test. The report also shows missing-value rates and previously unseen categories.

## Example

All included data are fictional retail records, not actual customer information. The reference and current CSVs each have 10 rows. The order amount distribution shifts towards higher values, and the partner channel is new. Run the CLI to reproduce the exact results.

## Limitations

Small samples are noisy, feature bins can obscure changes, and a fixed threshold needs validation for each use case. Drift flags are diagnostic only, not proof of degraded model accuracy or a reason to automatically retrain. No personal data, model training or external API is required. AI-assisted portfolio example.
