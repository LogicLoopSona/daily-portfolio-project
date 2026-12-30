"""Reconcile changes in synthetic monthly recurring revenue with SQLite."""
import argparse
import csv
import json
import re
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATEGORY = ("new", "reactivation", "expansion", "contraction", "churn", "unchanged")


def month_index(value):
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", value) or value.startswith("0000"):
        raise ValueError(f"Invalid month: {value!r}")
    year, month = map(int, value.split("-"))
    return year * 12 + month - 1


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["month", "customer", "mrr_cents"]:
            raise ValueError("Required columns: month,customer,mrr_cents")
        result = []
        seen = set()
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError("Malformed row")
            month = row["month"]
            month_index(month)
            customer = row["customer"].strip()
            amount = row["mrr_cents"]
            if not customer or not re.fullmatch(r"[1-9][0-9]*", amount):
                raise ValueError("Customer and positive integer mrr_cents required")
            cents = int(amount)
            if cents > 10**12:
                raise ValueError("MRR amount exceeds supported bound")
            key = (month, customer)
            if key in seen:
                raise ValueError(f"Duplicate month/customer: {key}")
            seen.add(key)
            result.append((month, customer, cents))
    months = sorted({r[0] for r in result})
    if len(months) < 2:
        raise ValueError("At least two complete monthly snapshots required")
    if any(month_index(b) != month_index(a) + 1 for a, b in zip(months, months[1:])):
        raise ValueError("Missing snapshot month")
    return result, months


def analyze(path):
    rows, months = load_rows(path)
    sql = (HERE / "bridge.sql").read_text(encoding="utf-8")
    output = []
    with sqlite3.connect(":memory:") as con:
        con.row_factory = sqlite3.Row
        con.execute("CREATE TABLE snapshots (month TEXT NOT NULL, customer TEXT NOT NULL, mrr_cents INTEGER NOT NULL CHECK(mrr_cents > 0), PRIMARY KEY(month, customer))")
        con.executemany("INSERT INTO snapshots VALUES (?, ?, ?)", rows)
        for previous, current in zip(months, months[1:]):
            details = [dict(r) for r in con.execute(sql, {"previous": previous, "current": current})]
            opening = sum(r["opening"] for r in details)
            closing = sum(r["closing"] for r in details)
            changes = {k: sum(r["delta"] for r in details if r["movement"] == k) for k in CATEGORY}
            counts = {k: sum(r["movement"] == k for r in details) for k in CATEGORY}
            if opening + sum(changes.values()) != closing:
                raise RuntimeError("MRR reconciliation failed")
            output.append({"previous": previous, "current": current, "opening_cents": opening,
                           "closing_cents": closing, "movement_cents": changes,
                           "movement_counts": counts, "customers": details})
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", default=HERE / "sample.csv")
    args = parser.parse_args()
    print(json.dumps(analyze(args.csv), indent=2))


if __name__ == "__main__":
    main()
