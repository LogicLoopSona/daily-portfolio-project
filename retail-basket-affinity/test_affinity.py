import math
import tempfile
import unittest
from pathlib import Path
from affinity import load_baskets, analyze, write_report

class AffinityTests(unittest.TestCase):
    def test_metrics(self):
        baskets = load_baskets(Path(__file__).with_name("sample_transactions.csv"))
        self.assertEqual(len(baskets), 8)
        row = next(r for r in analyze(baskets) if (r["item_a"], r["item_b"]) == ("Biscuits", "Tea"))
        self.assertEqual(row["basket_count"], 3)
        self.assertAlmostEqual(row["support"], 0.375)
        self.assertAlmostEqual(row["confidence_a_to_b"], 0.75)
        self.assertAlmostEqual(row["confidence_b_to_a"], 0.75)
        self.assertAlmostEqual(row["lift"], 1.5)

    def test_duplicates(self):
        self.assertEqual(analyze({"1": ["A", "A", "B"]}, 1)[0]["basket_count"], 1)

    def test_directional_confidence(self):
        r = analyze({"1": {"A", "B"}, "2": {"A"}, "3": {"A"}}, 1)[0]
        self.assertAlmostEqual(r["confidence_a_to_b"], 1/3)
        self.assertEqual(r["confidence_b_to_a"], 1)

    def test_count_filter(self):
        self.assertEqual(analyze({"1": {"A", "B"}}, 2), [])

    def test_support_filter(self):
        self.assertEqual(analyze({"1": {"A", "B"}, "2": {"C"}}, 1, .6), [])

    def test_no_pairs(self):
        self.assertEqual(analyze({"1": {"A"}, "2": {"B"}}, 1), [])
        self.assertEqual(analyze({}), [])

    def test_invalid_thresholds(self):
        with self.assertRaises(ValueError): analyze({}, 0)
        with self.assertRaises(ValueError): analyze({}, 1, float("nan"))
        with self.assertRaises(ValueError): analyze({}, 1, 1.1)

    def test_bad_csv(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "x.csv"
            for data in ("wrong,sku\nA,B\n", "basket_id,sku\nA,\n", "basket_id,sku\nA,B,C\n"):
                p.write_text(data)
                with self.subTest(data=data), self.assertRaises(ValueError):
                    load_baskets(p)

    def test_report(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "report.csv"
            write_report(analyze({"1": {"A", "B"}}, 1), p)
            self.assertIn("A,B,1,1.0000,1.0000,1.0000,1.0000", p.read_text())
            write_report([], p)
            self.assertEqual(len(p.read_text().splitlines()), 1)

if __name__ == "__main__":
    unittest.main()
