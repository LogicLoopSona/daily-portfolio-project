"""Explainable SaaS spend anomaly monitor using only the Python standard library."""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "sample_spend.csv"
OUTPUT = ROOT / "anomaly_report.csv"
THRESHOLD_PERCENT = 20.0
BASELINE_MONTHS = 3
REQUIRED = {"month", "service", "category", "owner", "spend_usd", "usage_units"}


def load_rows(path: Path = INPUT) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not REQUIRED.issubset(reader.fieldnames):
            raise ValueError(f"CSV must contain columns: {', '.join(sorted(REQUIRED))}")
        rows = []
        seen = set()
        for line, raw in enumerate(reader, start=2):
            try:
                month, service = raw["month"].strip(), raw["service"].strip()
                spend, usage = float(raw["spend_usd"]), float(raw["usage_units"])
            except (AttributeError, TypeError, ValueError) as exc:
                raise ValueError(f"Invalid value on CSV line {line}") from exc
            if not month or not service or spend < 0 or usage < 0:
                raise ValueError(f"Blank identifiers or negative values on CSV line {line}")
            key = (month, service)
            if key in seen:
                raise ValueError(f"Duplicate month/service pair on CSV line {line}: {key}")
            seen.add(key)
            rows.append({**raw, "month": month, "service": service,
                         "spend_usd": spend, "usage_units": usage})
    if not rows:
        raise ValueError("CSV contains no data rows")
    return rows


def build_report(rows: list[dict], threshold: float = THRESHOLD_PERCENT) -> list[dict]:
    grouped = defaultdict(dict)
    metadata = {}
    for row in rows:
        grouped[row["service"]][row["month"]] = row
        metadata[row["service"]] = row

    report = []
    for service, months in sorted(grouped.items()):
        ordered = sorted(months)
        if len(ordered) < BASELINE_MONTHS + 1:
            continue
        latest_month = ordered[-1]
        baseline_period = ordered[-(BASELINE_MONTHS + 1):-1]
        baseline = sum(months[m]["spend_usd"] for m in baseline_period) / len(baseline_period)
        latest = months[latest_month]
        variance = ((latest["spend_usd"] - baseline) / baseline * 100) if baseline else 0.0
        usage = latest["usage_units"]
        report.append({
            "month": latest_month,
            "service": service,
            "category": latest["category"],
            "owner": latest["owner"],
            "latest_spend_usd": round(latest["spend_usd"], 2),
            "prior_3_month_average_usd": round(baseline, 2),
            "variance_percent": round(variance, 2),
            "latest_usage_units": round(usage, 2),
            "cost_per_1000_units_usd": round(latest["spend_usd"] / usage * 1000, 4) if usage else "",
            "status": "ANOMALY" if variance > threshold else "OK",
        })
    return sorted(report, key=lambda item: item["variance_percent"], reverse=True)


def write_report(report: list[dict], path: Path = OUTPUT) -> None:
    if not report:
        raise ValueError("No services have enough months to calculate a baseline")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(report[0]))
        writer.writeheader()
        writer.writerows(report)


def main() -> None:
    report = build_report(load_rows())
    write_report(report)
    flagged = [row for row in report if row["status"] == "ANOMALY"]
    print(f"Analysed {len(report)} services; flagged {len(flagged)} anomaly/anomalies.")
    for row in report:
        print(f'{row["status"]:8} {row["service"]}: {row["variance_percent"]:+.1f}% vs prior 3-month average')
    print(f"Report saved to {OUTPUT.name}")


if __name__ == "__main__":
    main()
