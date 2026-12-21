"""Audit freight invoices against agreed base rates and approved accessorials."""
import argparse
import csv
from collections import Counter
from pathlib import Path

REQUIRED = {"invoice_id", "shipment_id", "carrier", "base_rate", "billed_base", "fuel_surcharge", "accessorial_code", "accessorial_billed", "accessorial_approved"}

def audit_rows(rows, tolerance=1.0):
    rows = list(rows)
    counts = Counter(row["invoice_id"].strip() for row in rows)
    results = []
    for row in rows:
        missing = REQUIRED.difference(row)
        if missing:
            raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
        try:
            base, billed, fuel, access, approved = (float(row[k]) for k in ("base_rate", "billed_base", "fuel_surcharge", "accessorial_billed", "accessorial_approved"))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid amount for invoice {row['invoice_id']}") from exc
        if min(base, billed, fuel, access, approved) < 0:
            raise ValueError(f"Negative amount for invoice {row['invoice_id']}")
        flags = []
        if counts[row["invoice_id"].strip()] > 1:
            flags.append("DUPLICATE_INVOICE_ID")
        if billed - base > tolerance:
            flags.append("BASE_RATE_OVERCHARGE")
        if access - approved > tolerance:
            flags.append("UNAPPROVED_ACCESSORIAL")
        results.append({**row, "expected_total": round(base + fuel + approved, 2), "billed_total": round(billed + fuel + access, 2), "variance": round((billed-base)+(access-approved), 2), "flags": "|".join(flags) if flags else "OK"})
    return results

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default=str(Path(__file__).with_name("sample_invoices.csv")))
    parser.add_argument("--output", default="audit_results.csv")
    parser.add_argument("--tolerance", type=float, default=1.0)
    args = parser.parse_args()
    with open(args.input, newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        missing = REQUIRED.difference(reader.fieldnames or [])
        if missing:
            raise SystemExit("Missing columns: " + ", ".join(sorted(missing)))
        results = audit_rows(reader, args.tolerance)
    if results:
        with open(args.output, "w", newline="", encoding="utf-8") as target:
            writer = csv.DictWriter(target, fieldnames=list(results[0]))
            writer.writeheader()
            writer.writerows(results)
    flagged = sum(item["flags"] != "OK" for item in results)
    variance = round(sum(item["variance"] for item in results), 2)
    print(f"Audited {len(results)} invoice rows; {flagged} flagged; net variance $"+format(variance, ",.2f")+".")
    print(f"Detailed results: {args.output}")

if __name__ == "__main__":
    main()
