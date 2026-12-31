"""Pick a cost-sensitive binary classifier threshold on validation only."""
import argparse
import csv
import json
import math
from pathlib import Path

THRESHOLDS = tuple(i / 20 for i in range(0, 21))


def load_predictions(path):
    rows = {"validation": [], "test": []}
    seen = set()
    with open(path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        needed = {"id", "split", "actual", "score"}
        if not needed.issubset(reader.fieldnames or []):
            raise ValueError("Required columns: id, split, actual, score")
        for line, row in enumerate(reader, 2):
            ident = (row["id"] or "").strip()
            split = row["split"]
            if not ident or ident in seen or split not in rows:
                raise ValueError(f"Invalid or duplicate ID/split at line {line}")
            try:
                actual = int(row["actual"])
                score = float(row["score"])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Invalid label/score at line {line}") from exc
            if actual not in (0, 1) or not math.isfinite(score) or not 0 <= score <= 1:
                raise ValueError(f"Invalid label/score at line {line}")
            seen.add(ident)
            rows[split].append((actual, score))
    if not all(rows.values()):
        raise ValueError("Validation and test splits must both be nonempty")
    return rows


def metrics(rows, threshold, fp_cost=1, fn_cost=5):
    if not rows or not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("Nonempty rows and threshold in [0,1] required")
    if any(not math.isfinite(c) or c < 0 for c in (fp_cost, fn_cost)):
        raise ValueError("Costs must be finite and nonnegative")
    tp = tn = fp = fn = 0
    for actual, score in rows:
        predicted = score >= threshold
        if actual == 1:
            tp += predicted
            fn += not predicted
        else:
            fp += predicted
            tn += not predicted
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None
    return dict(threshold=threshold, tp=tp, tn=tn, fp=fp, fn=fn,
                precision=precision, recall=recall, f1=f1,
                accuracy=(tp + tn) / len(rows),
                cost=fp_cost * fp + fn_cost * fn)


def choose_threshold(validation, fp_cost=1, fn_cost=5):
    candidates = [metrics(validation, t, fp_cost, fn_cost) for t in THRESHOLDS]
    # Fixed deterministic rule: least cost, then fewer missed positives,
    # then higher threshold (fewer scores flagged when ties persist).
    return min(candidates, key=lambda m: (m["cost"], m["fn"], -m["threshold"]))


def evaluate(rows, fp_cost=1, fn_cost=5):
    selected = choose_threshold(rows["validation"], fp_cost, fn_cost)
    return {"selected_validation": selected,
            "test_selected": metrics(rows["test"], selected["threshold"], fp_cost, fn_cost),
            "test_default": metrics(rows["test"], .5, fp_cost, fn_cost)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", default=Path(__file__).with_name("predictions.csv"))
    parser.add_argument("--fp-cost", type=float, default=1)
    parser.add_argument("--fn-cost", type=float, default=5)
    args = parser.parse_args()
    print(json.dumps(evaluate(load_predictions(args.csv), args.fp_cost, args.fn_cost), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
