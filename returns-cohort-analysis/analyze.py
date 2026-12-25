"""Return rates by shipment-month cohort and channel (standard library only)."""
import argparse
import csv
import sqlite3
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
QUERY = """
WITH eligible AS (
    SELECT order_id, channel, shipped_on, substr(shipped_on, 1, 7) AS cohort
    FROM orders
    WHERE date(shipped_on, 'start of month', '+1 month', '-1 day', '+30 days') <= :as_of
),
flags AS (
    SELECT e.*, EXISTS (
        SELECT 1 FROM returns r
        WHERE r.order_id = e.order_id
          AND r.returned_on BETWEEN e.shipped_on AND date(e.shipped_on, '+30 days')
          AND r.returned_on <= :as_of
    ) AS returned
    FROM eligible e
)
SELECT cohort, channel, count(*) AS shipped_orders,
       sum(returned) AS returned_orders,
       round(100.0 * sum(returned) / count(*), 2) AS return_rate_pct
FROM flags
GROUP BY cohort, channel
ORDER BY cohort, channel;
"""

def load_rows(path, required):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not set(required).issubset(reader.fieldnames):
            raise ValueError(f"{path}: missing required columns: {', '.join(required)}")
        for line, row in enumerate(reader, start=2):
            values = tuple((row.get(key) or "").strip() for key in required)
            if not all(values):
                raise ValueError(f"{path}:{line}: missing value")
            yield values

def iso_date(value):
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError(f"Expected YYYY-MM-DD: {value}")
    return value

def analyze(orders_path, returns_path, as_of):
    iso_date(as_of)
    orders = {}
    for oid, channel, shipped in load_rows(orders_path, ("order_id", "channel", "shipped_on")):
        if oid in orders:
            raise ValueError(f"Duplicate order ID: {oid}")
        orders[oid] = (channel, iso_date(shipped))
    events = set()
    for oid, returned in load_rows(returns_path, ("order_id", "returned_on")):
        if oid not in orders:
            raise ValueError(f"Return references unknown order: {oid}")
        iso_date(returned)
        if returned < orders[oid][1]:
            raise ValueError(f"Return precedes shipment: {oid}")
        events.add((oid, returned))
    with sqlite3.connect(":memory:") as db:
        db.executescript("""
        CREATE TABLE orders(order_id TEXT PRIMARY KEY, channel TEXT NOT NULL, shipped_on TEXT NOT NULL);
        CREATE TABLE returns(order_id TEXT NOT NULL, returned_on TEXT NOT NULL,
                             PRIMARY KEY(order_id, returned_on));
        """)
        db.executemany("INSERT INTO orders VALUES (?, ?, ?)",
                       [(oid, channel, shipped) for oid, (channel, shipped) in orders.items()])
        db.executemany("INSERT INTO returns VALUES (?, ?)", sorted(events))
        return db.execute(QUERY, {"as_of": as_of}).fetchall()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--orders", type=Path, default=ROOT / "orders.csv")
    parser.add_argument("--returns", type=Path, default=ROOT / "returns.csv")
    parser.add_argument("--as-of", default="2026-12-25", help="Observation date (YYYY-MM-DD)")
    parser.add_argument("--output", type=Path, default=ROOT / "cohort_report.csv")
    args = parser.parse_args()
    try:
        results = analyze(args.orders, args.returns, args.as_of)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    header = ("cohort", "channel", "shipped_orders", "returned_orders", "return_rate_pct")
    with open(args.output, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(results)
    print(" | ".join(header))
    for row in results:
        print(" | ".join(map(str, row)))
    if not results:
        print("No fully matured shipment-month cohorts.")
    print(f"Report: {args.output}")

if __name__ == "__main__":
    main()
