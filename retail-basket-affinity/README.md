# Retail Basket Affinity

A dependency-free Python mini-project for retail analytics: find items that tend to appear in the same basket. This can suggest merchandising or cross-sell hypotheses, not proven sales uplift.

## Run

From this folder (Python 3.10+):

```bash
python affinity.py --input sample_transactions.csv --output affinity_report.csv --min-count 2
python -m unittest -v
```

Add `--min-support 0.2` to keep only pairs present in at least 20% of baskets.

## Data and metrics

`sample_transactions.csv` contains eight explicitly fictional baskets; every row is a basket ID and product name. Duplicate basket–item rows are counted once, because quantity is not measured here. Invalid rows fail validation rather than silently disappearing. The output contains one row per unordered pair with both directional confidence values.

- Support = pair basket count / total distinct nonempty baskets.
- Confidence A → B = pair basket count / baskets containing A.
- Lift = pair support / (support(A) × support(B)). Above 1 means co-occurrence exceeds the independent baseline.

In the sample, Biscuits and Tea occur together in 3 of 8 baskets: support 37.5%, confidence 75% in either direction, lift 1.5. These figures describe only the synthetic dataset. A lift greater than 1 can occur by chance; use sufficient sample counts and validate on held-out transactions before changing pricing, stock, or recommendations. The pair enumeration cost grows quadratically with basket size, so large datasets need a scalable approach.

AI-assisted development; code, reproducible sample, and test cases are provided for review.
