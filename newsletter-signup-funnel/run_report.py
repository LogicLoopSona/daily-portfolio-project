import csv
import sqlite3
from contextlib import closing
from pathlib import Path

PROJECT = Path(__file__).resolve().parent


def main():
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE events (visitor TEXT, channel TEXT, event TEXT, occurred_at TEXT)")
        with (PROJECT / "events.csv").open(encoding="utf-8", newline="") as source:
            db.executemany("INSERT INTO events VALUES (?, ?, ?, ?)", read_events(source))

        query = (PROJECT / "funnel.sql").read_text(encoding="utf-8")
        print(f"{'Channel':<12} {'Visitors':>8} {'Signups':>8} {'Rate':>8}")
        for channel, visitors, signups, rate in db.execute(query):
            print(f"{channel:<12} {visitors:>8} {signups:>8} {rate:>7.1f}%")


def read_events(source):
    rows = csv.DictReader(source)
    for row in rows:
        yield row["visitor"], row["channel"], row["event"], row["occurred_at"]


if __name__ == "__main__":
    main()
