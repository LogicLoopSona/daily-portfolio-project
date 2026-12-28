"""Walk-forward one-day-ahead forecasting on daily nonnegative unit demand."""
import argparse
import csv
import json
import math
from datetime import date, timedelta
from statistics import mean

MODELS = {
    "last_day": lambda history: history[-1],
    "weekly_naive": lambda history: history[-7],
    "mean_7": lambda history: mean(history[-7:]),
}

def read_series(path):
    with open(path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != ["date", "units"]:
            raise ValueError("Expected columns date,units")
        records = []
        for row in reader:
            try:
                day = date.fromisoformat(row["date"])
                units = int(row["units"])
            except (ValueError, TypeError) as exc:
                raise ValueError("Invalid date or integer units") from exc
            if units < 0:
                raise ValueError("Demand must be nonnegative")
            records.append((day, units))
    records.sort()
    for (previous, _), (current, _) in zip(records, records[1:]):
        if current - previous != timedelta(days=1):
            raise ValueError("Dates must be unique and consecutive")
    return records

def evaluate(records, holdout=14):
    if not isinstance(holdout, int) or holdout < 1 or len(records) - holdout < 7:
        raise ValueError("Need at least 7 training days and a positive holdout")
    actuals = [units for _, units in records[-holdout:]]
    forecasts = {name: [] for name in MODELS}
    rows = []
    for index in range(len(records) - holdout, len(records)):
        history = [units for _, units in records[index-7:index]]
        day, actual = records[index]
        row = {"date": day.isoformat(), "actual": actual}
        for name, predict in MODELS.items():
            prediction = predict(history)
            forecasts[name].append(prediction)
            row[name] = round(prediction, 3)
        rows.append(row)
    metrics = {}
    for name, predictions in forecasts.items():
        errors = [abs(s - p) for s, p in zip(actuals, predictions)]
        metrics[name] = {
            "mae_units": round(mean(errors), 3),
            "rmse_units": round(math.sqrt(mean(e**2 for e in errors)), 3),
            "wape_percent": round(100 * sum(errors) / sum(actuals), 3) if sum(actuals) else None,
        }
    # Rank on unrounded MAE; ties retain declaration order.
    winner = min(MODELS, key=lambda name: mean(abs(a-p) for a,p in zip(actuals, forecasts[name])))
    return {"training_days": len(records)-holdout, "evaluation_days": holdout,
            "best_by_mae": winner, "metrics": metrics, "daily_predictions": rows}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", nargs="?", default="sample_demand.csv")
    parser.add_argument("--holdout", type=int, default=14)
    args = parser.parse_args()
    try:
        result = evaluate(read_series(args.csv_path), args.holdout)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
