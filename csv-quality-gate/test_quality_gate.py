import tempfile
import unittest
import json
from pathlib import Path
from quality_gate import audit, ROOT

SCHEMA = json.loads((ROOT / "schema.json").read_text())

class QualityTests(unittest.TestCase):
    def fixture(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.csv"
            path.write_text(text, encoding="utf-8")
            return audit(path, SCHEMA)

    def test_sample(self):
        result = audit(ROOT / "sample.csv", SCHEMA)
        self.assertEqual((result["total_rows"], result["clean_rows"], result["flagged_rows"], result["issues"]), (8, 2, 6, 6))

    def test_duplicate_whitespace(self):
        result = self.fixture("invoice_id,invoice_date,amount,vendor\nA,2026-12-01,1,V\n A ,2026-12-02,2,W\n")
        self.assertEqual(result["issue_counts"], {"duplicate_key": 2})

    def test_missing_header(self):
        with self.assertRaises(ValueError):
            self.fixture("invoice_id,amount\nA,1\n")

    def test_duplicate_header(self):
        with self.assertRaises(ValueError):
            self.fixture("invoice_id,invoice_date,amount,vendor,vendor\n")

    def test_wrong_field_count(self):
        result = self.fixture("invoice_id,invoice_date,amount,vendor\nA,2026-12-01,1\n")
        self.assertEqual(result["flagged_rows"], 1)
        self.assertEqual(result["issue_counts"], {"missing": 1, "wrong_column_count": 1})

    def test_leap_day(self):
        result = self.fixture("invoice_id,invoice_date,amount,vendor\nA,2024-02-29,0,V\n")
        self.assertEqual(result["clean_rows"], 1)

    def test_nonfinite_amounts(self):
        result = self.fixture("invoice_id,invoice_date,amount,vendor\nA,2026-12-01,NaN,V\nB,2026-12-01,Infinity,V\n")
        self.assertEqual(result["issue_counts"], {"invalid_nonnegative_decimal": 2})

    def test_empty_input_rows(self):
        result = self.fixture("invoice_id,invoice_date,amount,vendor\n")
        self.assertEqual(result["total_rows"], 0)

    def test_multiple_issues_one_row(self):
        result = self.fixture("invoice_id,invoice_date,amount,vendor\nA,bad,-5,\n")
        self.assertEqual((result["flagged_rows"], result["issues"]), (1, 3))

if __name__ == "__main__":
    unittest.main()
