"""Summarise EV public charging station availability by state.

The bundled CSV is synthetic teaching data, not an official state ranking.
"""
import csv
from pathlib import Path

DATA = Path(__file__).with_name("charging_stations.csv")
REQUIRED = {"state", "installed", "operational"}

def load_rows(path=DATA):
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if not REQUIRED.issubset(reader.fieldnames or []):
            raise ValueError(f"CSV must contain: {', '.join(sorted(REQUIRED))}")
        rows = []
        for line, item in enumerate(reader, start=2):
            try:
                installed = int(item["installed"])
                operational = int(item["operational"])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Invalid station count on line {line}") from exc
            if installed < 0 or operational < 0 or operational > installed:
                raise ValueError(f"Impossible station counts on line {line}")
            rows.append((item["state"], installed, operational))
    if not rows:
        raise ValueError("No state rows found")
    return rows

def build_report(rows):
    total_installed = sum(row[1] for row in rows)
    total_operational = sum(row[2] for row in rows)
    print("EV CHARGING STATION AVAILABILITY")
    print("-" * 64)
    print(f"{'State':20} {'Installed':>10} {'Operational':>12} {'Gap':>8} {'Live %':>8}")
    for state, installed, operational in sorted(rows, key=lambda row: row[2] / row[1] if row[1] else 0):
        gap = installed - operational
        rate = operational / installed * 100 if installed else 0
        print(f"{state:20} {installed:10,d} {operational:12,d} {gap:8,d} {rate:7.1f}%")
    gap = total_installed - total_operational
    rate = total_operational / total_installed * 100 if total_installed else 0
    print("-" * 64)
    print(f"TOTAL                {total_installed:10,d} {total_operational:12,d} {gap:8,d} {rate:7.1f}%")
    return {"installed": total_installed, "operational": total_operational, "gap": gap, "rate": rate}

if __name__ == "__main__":
    build_report(load_rows())
