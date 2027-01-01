import csv
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from audit import audit, read_keys

HERE = Path(__file__).resolve().parent

class JoinAuditTests(unittest.TestCase):
    def test_sample_counts(self):
        r = audit(read_keys(HERE / "orders.csv", "customer_id"),
                  read_keys(HERE / "customers.csv", "customer_id"))
        self.assertEqual((r["left_rows"], r["right_rows"]), (6, 5))
        self.assertEqual((r["predicted_inner_join_rows"], r["predicted_left_join_rows"]), (5, 8))
        self.assertEqual(r["extra_left_rows_from_fanout"], 2)

    def test_many_to_many_violation(self):
        r = audit(["a", "a"], ["a", "a"])
        self.assertFalse(r["contract_passed"])
        self.assertEqual(r["many_to_many_keys"], ["a"])
        self.assertEqual(r["violations"], [{"key":"a", "left_count":2, "right_count":2}])

    def test_many_to_one_succeeds(self):
        self.assertTrue(audit(["a","a"], ["a"])["contract_passed"])

    def test_one_to_many_succeeds(self):
        self.assertTrue(audit(["a"], ["a","a"], "one-to-many")["contract_passed"])

    def test_one_to_one_unmatched_duplicate(self):
        self.assertFalse(audit(["a","a"], ["b"], "one-to-one")["contract_passed"])

    def test_many_to_many_contract(self):
        self.assertTrue(audit(["a","a"], ["a","a"], "many-to-many")["contract_passed"])

    def test_sql_nulls_never_match(self):
        r = audit([None, "a"], [None, "b"])
        self.assertEqual(r["predicted_inner_join_rows"], 0)
        self.assertEqual(r["predicted_left_join_rows"], 2)
        self.assertEqual((r["left_unmatched_rows"],r["right_unmatched_rows"]), (2,2))
        self.assertEqual((r["left_blank_key_rows"],r["right_blank_key_rows"]), (1,1))

    def test_matches_actual_sql(self):
        left = ["x","x","y",None,"z"]
        right = ["x","x","x","y",None,"q"]
        result = audit(left, right)
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE l(k TEXT)")
            db.execute("CREATE TABLE r(k TEXT)")
            db.executemany("INSERT INTO l VALUES (?)", [(k,) for k in left])
            db.executemany("INSERT INTO r VALUES (?)", [(k,) for k in right])
            for sql, key in [
                ("SELECT COUNT(*) FROM l JOIN r USING(k)", "predicted_inner_join_rows"),
                ("SELECT COUNT(*) FROM l LEFT JOIN r USING(k)", "predicted_left_join_rows")
            ]:
                self.assertEqual(db.execute(sql).fetchone()[0], result[key])

    def test_empty_input(self):
        r = audit([], ["a"])
        self.assertEqual((r["predicted_inner_join_rows"], r["predicted_left_join_rows"]), (0,0))
        self.assertEqual(r["right_unmatched_rows"], 1)

    def test_exact_text_equality(self):
        self.assertEqual(audit(["01","A","x "],["1","a","x"])["predicted_inner_join_rows"], 0)

    def test_csv_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"bad.csv"
            for content in ["wrong\na\n", "id,id\na,b\n", "id,value\na\n", "id\na,extra\n"]:
                p.write_text(content)
                with self.subTest(content=content), self.assertRaises(ValueError):
                    read_keys(p,"id")

    def test_blank_and_leading_zeroes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"keys.csv"
            p.write_text("id,value\n001,x\n   ,y\n01,z\n")
            self.assertEqual(read_keys(p,"id"),["001",None,"01"])

    def test_bad_contract(self):
        with self.assertRaises(ValueError):
            audit([],[], "invalid")

    def test_cli_reports_failure(self):
        process = subprocess.run([sys.executable, str(HERE/"audit.py"),
                                  str(HERE/"orders.csv"),str(HERE/"customers.csv")],
                                 text=True, capture_output=True)
        self.assertEqual(process.returncode, 2, process.stderr)
        self.assertEqual(json.loads(process.stdout)["predicted_left_join_rows"], 8)

    def test_cli_passes_valid_contract(self):
        process = subprocess.run([sys.executable, str(HERE/"audit.py"),
                                  str(HERE/"orders.csv"),str(HERE/"customers.csv"),
                                  "--expect","many-to-many"],text=True,capture_output=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertTrue(json.loads(process.stdout)["contract_passed"])

if __name__ == "__main__":
    unittest.main()
