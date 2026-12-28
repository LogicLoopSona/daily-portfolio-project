# Daily Demand Forecast Backtest

Small, reproducible Python experiment comparing three interpretable one-day-ahead demand forecasts. It demonstrates time-aware validation before choosing a forecasting baseline for replenishment planning.

## Run

Python 3.9+; standard library only.

```bash
python backtest.py
python -m unittest -v
```

Optional: `python backtest.py sample_demand.csv --holdout 7`. The CSV schema is exactly `date,units` (ISO calendar date and nonnegative integer units). Records are sorted and must cover consecutive unique dates; missing dates are not silently filled.

## Method

The 28-day synthetic series has a weekly pattern, small deterministic variation and gradual growth. The last 14 days are evaluation dates; the first 14 constitute initial history. At each evaluation date, a prediction uses only the preceding seven observed days, then the new actual becomes available for the next forecast. The models are previous day, same weekday last week, and trailing seven-day mean. This is rolling one-step validation, not a fixed 14-day forecast.

## Reproduced sample result

| Baseline | MAE (units) | RMSE (units) | WAPE (%) |
| --- | ---: | ---: | ---: |
| Previous day | 8.643 | 11.279 | 17.690 |
| Weekly naive | 2.286 | 2.777 | 4.678 |
| Seven-day mean | 8.878 | 10.322 | 18.170 |

Weekly naive is the lowest-MAE baseline **on this fictional sample only**. WAPE is total absolute error divided by total actual demand; if total actual demand is zero, it is undefined and returned as JSON null. Model selection is based on unrounded MAE. The CLI emits per-date forecasts and summary metrics as JSON.

## Limits and next steps

The sample intentionally contains weekly seasonality; this does not demonstrate real-world forecasting performance. Validate on longer, independently collected periods, including holidays, stockouts, and promotions. Do not interpret sales as unconstrained demand when stock was unavailable. This is an evaluation project, not an automated ordering system. Prepared with AI coding assistance; 11 automated unit tests check leakage, metrics, and input validation.
