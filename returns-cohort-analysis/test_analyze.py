import csv
import tempfile
import unittest
from pathlib import Path
from analyze import analyze, ROOT

class CohortTests(unittest.TestCase):
    def test_sample(self):
        self.assertEqual(analyze(ROOT / "orders.csv", ROOT / "returns.csv", "2026-12-25"), [
            ("2026-09", "marketplace", 2, 1, 50.0),
            ("2026-09", "web", 3, 1, 33.33),
            ("2026-10", "marketplace", 2, 1, 50.0),
            ("2026-10", "web", 3, 1, 33.33),
        ])

    def test_cohort_maturity(self):
        self.assertFalse(any(row[0] == "2026-11" for row in
                             analyze(ROOT / "orders.csv", ROOT / "returns.csv", "2026-12-29")))
        self.assertTrue(any(row[0] == "2026-11" for row in
                            analyze(ROOT / "orders.csv", ROOT / "returns.csv", "2026-12-30")))

    def fixture(self, orders, returns, as_of="2026-03-02"):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder) / name for name in ("o.csv", "r.csv")]
            for path, header, rows in (
                (paths[0], ("order_id", "channel", "shipped_on"), orders),
                (paths[1], ("order_id", "returned_on"), returns),
            ):
                with path.open("w", newline="", encoding="utf-8") as handle:
                    csv.writer(handle).writerows([header, *rows])
            return analyze(*paths, as_of)

    def test_return_on_day_30_and_after(self):
        orders = [("1", "web", "2026-01-01"), ("2", "web", "2026-01-01"), ("3", "web", "2026-01-01")]
        result = self.fixture(orders, [("1", "2026-01-31"), ("2", "2026-02-01")])
        self.assertEqual(result, [("2026-01", "web", 3, 1, 33.33)])

    def test_multiple_events_count_order_once(self):
        self.assertEqual(self.fixture([("1", "web", "2026-01-01")],
                                      [("1", "2026-01-02"), ("1", "2026-01-02"), ("1", "2026-01-03")]),
                         [("2026-01", "web", 1, 1, 100.0)])

    def test_unknown_order(self):
        with self.assertRaisesRegex(ValueError, "unknown order"):
            self.fixture([("1", "web", "2026-01-01")], [("2", "2026-01-02")])

    def test_invalid_return_date(self):
        with self.assertRaisesRegex(ValueError, "precedes"):
            self.fixture([("1", "web", "2026-01-02")], [("1", "2026-01-01")])

    def test_duplicate_order(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.fixture([("1", "web", "2026-01-01"), ("1", "web", "2026-01-02")], [])

    def test_no_mature_cohort(self):
        self.assertEqual(self.fixture([("1", "web", "2026-01-01")], [], "2026-02-15"), [])

if __name__ == "__main__":
    unittest.main()
