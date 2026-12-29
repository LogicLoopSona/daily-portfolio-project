"""Compare reference and current feature distributions. Standard library only."""
import argparse
import bisect
import csv
import json
import math
from collections import Counter
from pathlib import Path


def read_rows(path, required):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("Missing or duplicate CSV header")
        if not set(required) <= set(reader.fieldnames):
            raise ValueError("Missing configured feature")
        rows = list(reader)
        if not rows or any(None in r or any(v is None for v in r.values()) for r in rows):
            raise ValueError("Empty or malformed CSV")
        return rows


def bucket(value, edges):
    value = value.strip()
    if not value:
        return ("missing",)
    if edges is None:
        return ("category", value)
    try:
        number = float(value)
    except ValueError as exc:
        raise ValueError(f"Invalid numeric value: {value}") from exc
    if not math.isfinite(number):
        raise ValueError("Non-finite numeric value")
    return ("bin", bisect.bisect_right(edges, number))


def compare(reference, current, config, threshold=0.20):
    """Total variation distance on fixed bins; missing is a separate bucket."""
    if not reference or not current or not config or not 0 <= threshold <= 1:
        raise ValueError("Both datasets, features and a threshold in [0,1] are required")
    results = []
    for feature, edges in config.items():
        if edges is not None:
            if not isinstance(edges, list) or any(
                not isinstance(x, (int, float)) or not math.isfinite(x) for x in edges
            ) or edges != sorted(set(edges)):
                raise ValueError(f"Edges must be finite, increasing and unique: {feature}")
        a = Counter(bucket(row[feature], edges) for row in reference)
        b = Counter(bucket(row[feature], edges) for row in current)
        dist = 0.5 * sum(abs(a[k]/len(reference) - b[k]/len(current)) for k in a.keys() | b.keys())
        unseen = sorted(k[1] for k in b.keys() - a.keys() if k[0] == "category")
        results.append({
            "feature": feature,
            "total_variation": round(dist, 6),
            "flag": dist >= threshold,
            "reference_missing_rate": round(a[("missing",)] / len(reference), 6),
            "current_missing_rate": round(b[("missing",)] / len(current), 6),
            "unseen_categories": unseen,
        })
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference", default="reference.csv")
    p.add_argument("--current", default="current.csv")
    p.add_argument("--config", default="features.json")
    p.add_argument("--threshold", type=float, default=0.20)
    p.add_argument("--out", default="drift_report.json")
    args = p.parse_args()
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    rows = read_rows(args.reference, config)
    current = read_rows(args.current, config)
    result = {"reference_count": len(rows), "current_count": len(current),
              "threshold": args.threshold, "features": compare(rows, current, config, args.threshold)}
    Path(args.out).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
