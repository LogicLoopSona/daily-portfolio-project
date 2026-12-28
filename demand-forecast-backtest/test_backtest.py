import csv
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from backtest import evaluate, read_series

def series(values):
    return [(date(2026, 1, 1)+timedelta(days=i), v) for i,v in enumerate(values)]

class BacktestTests(unittest.TestCase):
    def test_weekly_pattern(self):
        report = evaluate(series([10,20,30,40,50,60,70]*3), 7)
        self.assertEqual(report["best_by_mae"], "weekly_naive")
        self.assertEqual(report["metrics"]["weekly_naive"]["mae_units"], 0)

    def test_prediction_uses_past_only(self):
        a = evaluate(series([1]*7+[100, 200]),2)
        b = evaluate(series([1]*7+[999, 200]),2)
        self.assertEqual(a["daily_predictions"][0]["mean_7"], b["daily_predictions"][0]["mean_7"])
        self.assertNotEqual(a["daily_predictions"][1]["last_day"],b["daily_predictions"][1]["last_day"])

    def test_metrics_exact(self):
        result = evaluate(series([2]*7+[4]),1)
        self.assertEqual(result["metrics"]["last_day"], {"mae_units":2.0,"rmse_units":2.0,"wape_percent":50.0})

    def test_zero_actuals(self):
        result = evaluate(series([5]*7+[0,0]),2)
        self.assertIsNone(result["metrics"]["last_day"]["wape_percent"])

    def test_insufficient_history(self):
        with self.assertRaises(ValueError):
            evaluate(series([1]*7),1)

    def test_invalid_holdout(self):
        with self.assertRaises(ValueError):
            evaluate(series([1]*14),0)

    def csv_file(self, rows):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name)/"demand.csv"
        with path.open("w",newline="",encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["date","units"])
            writer.writerows(rows)
        return path

    def test_sorted_input(self):
        self.assertEqual(read_series(self.csv_file([["2026-01-02",3],["2026-01-01",2]]))[0][1],2)

    def test_duplicate_dates(self):
        with self.assertRaises(ValueError):
            read_series(self.csv_file([["2026-01-01",2],["2026-01-01",3]]))

    def test_missing_dates(self):
        with self.assertRaises(ValueError):
            read_series(self.csv_file([["2026-01-01",2],["2026-01-03",3]]))

    def test_negative_units(self):
        with self.assertRaises(ValueError):
            read_series(self.csv_file([["2026-01-01",-2]]))

    def test_non_integer_units(self):
        with self.assertRaises(ValueError):
            read_series(self.csv_file([["2026-01-01","1.2"]]))

if __name__ == "__main__":
    unittest.main()
