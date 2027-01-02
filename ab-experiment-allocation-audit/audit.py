"""Audit sample ratio mismatch for a two-arm experiment."""
import argparse
import csv
import json
import math
from pathlib import Path


def read_counts(path):
    """Read mutually exclusive segment counts for unique randomized units."""
    rows = {}
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["segment", "control", "treatment"]:
            raise ValueError("Expected headers: segment,control,treatment")
        for line, row in enumerate(reader, start=2):
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f"Malformed CSV row {line}")
            label = row["segment"].strip()
            if not label or label in rows:
                raise ValueError(f"Blank or duplicate segment on line {line}")
            try:
                a, b = int(row["control"]), int(row["treatment"])
            except ValueError as exc:
                raise ValueError(f"Invalid count on line {line}") from exc
            if min(a, b) < 0 or a + b == 0:
                raise ValueError(f"Negative or empty segment on line {line}")
            rows[label] = (a, b)
    if not rows:
        raise ValueError("At least one segment is required")
    return rows


def assess(control, treatment, control_share=0.5):
    """Pearson chi-square, one degree of freedom; no test for sparse cells."""
    if not (0 < control_share < 1):
        raise ValueError("Expected control share must be between 0 and 1")
    if any(type(x) is not int or x < 0 for x in (control, treatment)):
        raise ValueError("Counts must be nonnegative integers")
    n = control + treatment
    if n == 0:
        raise ValueError("At least one assignment is required")
    expected_a = n * control_share
    expected_b = n * (1 - control_share)
    result = {
        "total": n,
        "control": control,
        "treatment": treatment,
        "observed_control_share": control / n,
        "expected_control_share": control_share,
        "control_share_gap_pp": 100 * (control / n - control_share),
        "chi_square": None,
        "p_value": None,
    }
    if min(expected_a, expected_b) < 5:
        return result | {"status": "insufficient_expected_counts"}
    chi = (control - expected_a) ** 2 / expected_a + (treatment - expected_b) ** 2 / expected_b
    # Survival function of a chi-square with one degree of freedom.
    return result | {"chi_square": chi, "p_value": math.erfc(math.sqrt(chi / 2)), "status": "tested"}


def audit(rows, control_share=0.5, alpha=0.01):
    if not rows:
        raise ValueError("At least one segment is required")
    if not 0 < alpha < 1:
        raise ValueError("Alpha must be between 0 and 1")
    segments = {name: assess(*counts, control_share) for name, counts in rows.items()}
    total = assess(sum(x[0] for x in rows.values()), sum(x[1] for x in rows.values()), control_share)
    p = total["p_value"]
    decision = "insufficient_data" if p is None else ("investigate_mismatch" if p < alpha else "not_flagged")
    # Keep the global test primary. Segment tests are exploratory; correct for
    # multiple comparisons using the prespecified number of segments.
    for segment in segments.values():
        p_segment = segment["p_value"]
        segment["bonferroni_p_value"] = None if p_segment is None else min(1.0, p_segment * len(segments))
        segment["diagnostic_flag"] = None if p_segment is None else segment["bonferroni_p_value"] < alpha
    return {"alpha": alpha, "primary_decision": decision, "overall": total, "segments": segments}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", default="sample_counts.csv")
    parser.add_argument("--control-share", type=float, default=0.5)
    parser.add_argument("--alpha", type=float, default=0.01)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        report = audit(read_counts(args.csv), args.control_share, args.alpha)
        rendered = json.dumps(report, indent=2, allow_nan=False) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
