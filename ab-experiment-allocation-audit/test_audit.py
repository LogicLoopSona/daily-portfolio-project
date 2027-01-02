import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from audit import assess, audit, read_counts

HERE = Path(__file__).parent


class AuditTests(unittest.TestCase):
    def parse(self, content):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "counts.csv"
            path.write_text(content, encoding="utf-8")
            return read_counts(path)

    def test_balanced(self):
        result = assess(50, 50)
        self.assertEqual(result["chi_square"], 0)
        self.assertEqual(result["p_value"], 1)

    def test_known_statistic(self):
        result = assess(560, 440)
        self.assertAlmostEqual(result["chi_square"], 14.4)
        self.assertAlmostEqual(result["p_value"], 0.0001478023103, places=8)

    def test_unequal_planned_split(self):
        self.assertAlmostEqual(assess(80, 20, 0.8)["p_value"], 1)

    def test_sparse(self):
        self.assertIsNone(assess(3, 1)["p_value"])

    def test_zero_observed_arm(self):
        self.assertEqual(assess(20, 0)["chi_square"], 20)

    def test_count_errors(self):
        for pair in [(0, 0), (-1, 10), (10.5, 20), (True, 10)]:
            with self.assertRaises(ValueError):
                assess(*pair)

    def test_invalid_parameters(self):
        for share in [0, 1, math.nan]:
            with self.assertRaises(ValueError):
                assess(10, 10, share)
        with self.assertRaises(ValueError):
            audit({"all": (10, 10)}, alpha=0)

    def test_global_and_segment(self):
        report = audit({"mobile": (330, 170), "desktop": (230, 270)})
        self.assertEqual(report["primary_decision"], "investigate_mismatch")
        self.assertTrue(report["segments"]["mobile"]["diagnostic_flag"])
        self.assertFalse(report["segments"]["desktop"]["diagnostic_flag"])

    def test_global_cancellation(self):
        report = audit({"east": (70, 30), "west": (30, 70)})
        self.assertEqual(report["primary_decision"], "not_flagged")
        self.assertTrue(all(s["diagnostic_flag"] for s in report["segments"].values()))

    def test_small_sample_decision(self):
        self.assertEqual(audit({"small": (3, 2)})["primary_decision"], "insufficient_data")

    def test_parse_sample(self):
        self.assertEqual(read_counts(HERE / "sample_counts.csv"), {"mobile": (330, 170), "desktop": (230, 270)})

    def test_invalid_csv(self):
        for invalid in [
            "wrong,control,treatment\na,1,2\n",
            "segment,control,treatment\na,2,1\na,2,1\n",
            "segment,control,treatment\na,-1,2\n",
            "segment,control,treatment\na,1\n",
            "segment,control,treatment\na,1,2,3\n",
            "segment,control,treatment\na,1.2,2\n",
            "segment,control,treatment\n,1,2\n",
            "segment,control,treatment\n",
        ]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.parse(invalid)

    def test_cli_json_output(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "report.json"
            subprocess.run([sys.executable, str(HERE / "audit.py"), str(HERE / "sample_counts.csv"), "--output", str(out)], check=True)
            self.assertEqual(json.loads(out.read_text())["overall"]["total"], 1000)


if __name__ == "__main__":
    unittest.main()
