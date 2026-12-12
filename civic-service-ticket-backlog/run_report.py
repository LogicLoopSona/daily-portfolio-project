"""Load sample tickets into SQLite and print the category report."""

import csv
import sqlite3
from contextlib import closing
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent


def main():
    with (PROJECT_DIR / "tickets.csv").open(encoding="utf-8", newline="") as source:
        tickets = [
            (int(row["ticket_id"]), row["category"], row["opened_on"], row["closed_on"] or None)
            for row in csv.DictReader(source)
        ]

    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("""
            CREATE TABLE tickets (
                ticket_id INTEGER PRIMARY KEY,
                category TEXT NOT NULL,
                opened_on TEXT NOT NULL,
                closed_on TEXT
            )
        """)
        db.executemany("INSERT INTO tickets VALUES (?, ?, ?, ?)", tickets)
        report = db.execute((PROJECT_DIR / "report.sql").read_text(encoding="utf-8"))
        print(f"{'Category':<15} {'Tickets':>7} {'Open':>6} {'Avg close (days)':>17}")
        for category, total, opened, average in report:
            display_average = "N/A" if average is None else f"{average:.1f}"
            print(f"{category:<15} {total:>7} {opened:>6} {display_average:>17}")


if __name__ == "__main__":
    main()
