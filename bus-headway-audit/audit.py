import argparse
import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import median


def main():
    parser = argparse.ArgumentParser(description="Audit same-day bus departures.")
    parser.add_argument("csv_file", nargs="?", type=Path,
                        default=Path(__file__).with_name("departures.csv"))
    parser.add_argument("--threshold", type=int, default=15,
                        help="Flag gaps above this many minutes (default: 15).")
    args = parser.parse_args()
    if args.threshold <= 0:
        parser.error("--threshold must be a positive number of minutes")

    departures = defaultdict(list)
    with args.csv_file.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            clock = datetime.strptime(row["departure"], "%H:%M")
            departures[row["route"]].append(60 * clock.hour + clock.minute)

    print(f"Route  Departures  Median gap  Longest gap  Gaps > {args.threshold} min")
    for route, minutes in sorted(departures.items()):
        ordered = sorted(minutes)
        gaps = [second - first for first, second in zip(ordered, ordered[1:])]
        if gaps:
            middle = f"{median(gaps):g} min"
            longest = f"{max(gaps)} min"
            flagged = str(sum(gap > args.threshold for gap in gaps))
        else:
            middle = longest = flagged = "N/A"
        print(f"{route:<6} {len(minutes):>10}  {middle:>10}  {longest:>11}  {flagged:>13}")


if __name__ == "__main__":
    main()
