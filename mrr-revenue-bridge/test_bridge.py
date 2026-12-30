import tempfile
import unittest
from pathlib import Path

from bridge import analyze, load_rows, month_index

HERE = Path(__file__).resolve().parent


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.results = analyze(HERE / "sample.csv")

    def test_open_close(self):
        self.assertEqual((self.results[0]["opening_cents"], self.results[0]["closing_cents"]), (36000, 33000))
        self.assertEqual(self.results[1]["closing_cents"], 41000)

    def test_first_movements(self):
        self.assertEqual(self.results[0]["movement_cents"],
                         {"new": 8000, "reactivation": 0, "expansion": 5000, "contraction": -10000, "churn": -6000, "unchanged": 0})

    def test_second_movements(self):
        self.assertEqual(self.results[1]["movement_cents"],
                         {"new": 5000, "reactivation": 9000, "expansion": 4000, "contraction": 0, "churn": -10000, "unchanged": 0})

    def test_counts_and_reconciliation(self):
        for r in self.results:
            self.assertEqual(r["opening_cents"] + sum(r["movement_cents"].values()), r["closing_cents"])
            self.assertEqual(sum(r["movement_counts"].values()), len(r["customers"]))
        self.assertEqual(self.results[1]["movement_counts"]["unchanged"], 1)

    def test_reactivation(self):
        d = next(r for r in self.results[1]["customers"] if r["customer"] == "D")
        self.assertEqual(d["movement"], "reactivation")
        self.assertEqual(d["delta"], 9000)

    def test_year_boundary(self):
        self.assertEqual(month_index("2027-01"), month_index("2026-12") + 1)

    def reject(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.csv"
            path.write_text("month,customer,mrr_cents\n" + text, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_rows(path)

    def test_duplicate(self):
        self.reject("2026-01,A,100\n2026-01,A,200\n2026-02,A,100\n")

    def test_missing_month(self):
        self.reject("2026-01,A,100\n2026-03,A,100\n")

    def test_invalid_month(self):
        self.reject("2026-13,A,100\n2027-01,A,100\n")

    def test_negative_and_zero(self):
        for value in ("-500", "0", "1.5"):
            self.reject(f"2026-01,A,{value}\n2026-02,A,100\n")

    def test_missing_customer(self):
        self.reject("2026-01,,100\n2026-02,A,100\n")

    def test_single_month(self):
        self.reject("2026-01,A,100\n")


if __name__ == "__main__":
    unittest.main()
