"""Analyze product pair affinity using distinct baskets, not line-item counts."""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

def load_baskets(path):
    baskets = defaultdict(set)
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["basket_id", "sku"]:
            raise ValueError("Expected exactly basket_id,sku headers")
        for line, row in enumerate(reader, start=2):
            if None in row or any(v is None or not v.strip() for v in row.values()):
                raise ValueError(f"Invalid basket_id or sku at line {line}")
            baskets[row["basket_id"].strip()].add(row["sku"].strip())
    return dict(baskets)

def analyze(baskets, min_count=2, min_support=0.0):
    if type(min_count) is not int or min_count < 1:
        raise ValueError("min_count must be a positive integer")
    if not 0 <= min_support <= 1:
        raise ValueError("min_support must be between 0 and 1")
    normalized = [set(items) for items in baskets.values() if items]
    n = len(normalized)
    if not n:
        return []
    items = Counter()
    pairs = Counter()
    for basket in normalized:
        items.update(basket)
        pairs.update(combinations(sorted(basket), 2))
    rows = []
    for (a, b), count in pairs.items():
        support = count / n
        if count < min_count or support < min_support:
            continue
        rows.append({
            "item_a": a, "item_b": b, "basket_count": count,
            "support": support, "confidence_a_to_b": count / items[a],
            "confidence_b_to_a": count / items[b],
            "lift": count * n / (items[a] * items[b]),
        })
    return sorted(rows, key=lambda r: (-r["lift"], -r["basket_count"], r["item_a"], r["item_b"]))

FIELDS = ["item_a", "item_b", "basket_count", "support", "confidence_a_to_b", "confidence_b_to_a", "lift"]

def write_report(rows, path):
    with Path(path).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.4f}" if isinstance(v, float) else v for k, v in row.items()})

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", default="sample_transactions.csv")
    p.add_argument("--output", default="affinity_report.csv")
    p.add_argument("--min-count", type=int, default=2)
    p.add_argument("--min-support", type=float, default=0.0)
    a = p.parse_args()
    if Path(a.input).resolve() == Path(a.output).resolve():
        p.error("Input and output must be different files")
    try:
        baskets = load_baskets(a.input)
        rows = analyze(baskets, a.min_count, a.min_support)
        write_report(rows, a.output)
    except (ValueError, OSError) as e:
        p.error(str(e))
    print(f"Analyzed {len(baskets)} distinct baskets; wrote {len(rows)} pairs to {a.output}")

if __name__ == "__main__":
    main()
