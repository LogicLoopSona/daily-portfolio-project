import tempfile
import unittest
from pathlib import Path
from drift import compare, bucket, read_rows


def rows(*values):
    return [{"x": v} for v in values]


class DriftTests(unittest.TestCase):
    def test_identical(self):
        self.assertEqual(compare(rows("1", "2"), rows("1", "2"), {"x": [2]})[0]["total_variation"], 0)
    def test_disjoint_distribution(self):
        self.assertEqual(compare(rows("1", "1"), rows("3", "3"), {"x": [2]})[0]["total_variation"], 1)
    def test_missing_bucket(self):
        r = compare(rows("a", "a"), rows("a", ""), {"x": None})[0]
        self.assertEqual(r["total_variation"], 0.5)
        self.assertEqual(r["current_missing_rate"], 0.5)
    def test_unseen_category(self):
        self.assertEqual(compare(rows("a"), rows("b"), {"x": None})[0]["unseen_categories"], ["b"])
    def test_literal_missing_not_confused_with_blank(self):
        self.assertNotEqual(bucket("missing", None), bucket("", None))
    def test_boundary(self):
        self.assertEqual(bucket("10", [10]), ("bin", 1))
    def test_invalid_number(self):
        for val in ("NaN", "inf", "abc"):
            with self.assertRaises(ValueError):
                bucket(val, [10])
    def test_bad_edges(self):
        for edges in ([2, 1], [1, 1], [float("inf")]):
            with self.assertRaises(ValueError):
                compare(rows("1"), rows("2"), {"x": edges})
    def test_unequal_sample_sizes(self):
        self.assertEqual(compare(rows("a", "b"), rows("a", "a", "b", "b"), {"x": None})[0]["total_variation"], 0)
    def test_threshold(self):
        self.assertTrue(compare(rows("a", "a"), rows("a", "b"), {"x": None}, 0.5)[0]["flag"])
    def test_malformed_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.csv"
            p.write_text("x,y\n1\n")
            with self.assertRaises(ValueError):
                read_rows(p, ["x"])
    def test_empty_dataset(self):
        with self.assertRaises(ValueError):
            compare([], rows("a"), {"x": None})


if __name__ == "__main__":
    unittest.main()
