"""Audit the cardinality and row-count effects of an equijoin before running it."""
import argparse
import csv
import json
import sqlite3
from pathlib import Path

CONTRACTS = ("one-to-one", "one-to-many", "many-to-one", "many-to-many")

def read_keys(path, key_column):
    """Read a single text key; whitespace-only fields map to SQL NULL."""
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        fields = reader.fieldnames
        if not fields or len(fields) != len(set(fields)) or key_column not in fields:
            raise ValueError(f"{path}: expected one unique '{key_column}' header")
        keys = []
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{path}: malformed row near line {reader.line_num}")
            value = row[key_column]
            keys.append(value if value.strip() else None)
        return keys

def audit(left, right, expected="many-to-one"):
    """Return exact predicted row counts and key-level contract violations."""
    if expected not in CONTRACTS:
        raise ValueError(f"unknown cardinality: {expected}")
    # SQL equality matches only non-NULL keys. TEXT preserves leading zeroes
    # and the default BINARY collation makes equality case-sensitive.
    left, right = list(left), list(right)
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE l(k TEXT)")
        db.execute("CREATE TABLE r(k TEXT)")
        db.executemany("INSERT INTO l VALUES (?)", ((k,) for k in left))
        db.executemany("INSERT INTO r VALUES (?)", ((k,) for k in right))
        rows = db.execute("""
            WITH lc AS (SELECT k, COUNT(*) AS n FROM l WHERE k IS NOT NULL GROUP BY k),
                 rc AS (SELECT k, COUNT(*) AS n FROM r WHERE k IS NOT NULL GROUP BY k),
                 keys AS (SELECT k FROM lc UNION SELECT k FROM rc)
            SELECT keys.k, COALESCE(lc.n, 0), COALESCE(rc.n, 0)
            FROM keys LEFT JOIN lc USING(k) LEFT JOIN rc USING(k)
            ORDER BY keys.k
        """).fetchall()
    left_blank = left.count(None)
    right_blank = right.count(None)
    matched_left = sum(l for _, l, r in rows if r)
    matched_right = sum(r for _, l, r in rows if l)
    inner_rows = sum(l * r for _, l, r in rows)
    left_unmatched = len(left) - matched_left
    right_unmatched = len(right) - matched_right
    left_unique_required = expected in ("one-to-one", "one-to-many")
    right_unique_required = expected in ("one-to-one", "many-to-one")
    violations = [
        {"key": key, "left_count": l, "right_count": r}
        for key, l, r in rows
        if (left_unique_required and l > 1) or (right_unique_required and r > 1)
    ]
    return {
        "expected_cardinality": expected,
        "contract_passed": not violations,
        "left_rows": len(left),
        "right_rows": len(right),
        "left_blank_key_rows": left_blank,
        "right_blank_key_rows": right_blank,
        "left_unmatched_rows": left_unmatched,
        "right_unmatched_rows": right_unmatched,
        "matched_left_rows": matched_left,
        "predicted_inner_join_rows": inner_rows,
        "predicted_left_join_rows": inner_rows + left_unmatched,
        "extra_left_rows_from_fanout": inner_rows - matched_left,
        "many_to_many_keys": [key for key, l, r in rows if l > 1 and r > 1],
        "violations": violations,
        "key_counts": [{"key": key, "left_count": l, "right_count": r,
                        "inner_rows": l * r} for key, l, r in rows],
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left_csv")
    parser.add_argument("right_csv")
    parser.add_argument("--left-key", default="customer_id")
    parser.add_argument("--right-key", default="customer_id")
    parser.add_argument("--expect", choices=CONTRACTS, default="many-to-one")
    args = parser.parse_args()
    try:
        result = audit(read_keys(args.left_csv, args.left_key),
                       read_keys(args.right_csv, args.right_key), args.expect)
    except (OSError, csv.Error, UnicodeError, ValueError) as exc:
        parser.exit(1, f"Input error: {exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["contract_passed"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
