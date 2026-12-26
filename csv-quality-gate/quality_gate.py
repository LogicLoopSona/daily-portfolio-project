"""Schema-driven CSV quality audit; never modifies the source file."""
import argparse
import csv
import json
import re
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALLOWED = {"text", "date", "nonnegative_decimal"}

def audit(path, schema):
    rules = schema["columns"]
    key = schema["key"]
    if not isinstance(rules, dict) or key not in rules or any(
        rule not in ALLOWED for rule in rules.values()
    ):
        raise ValueError("Invalid schema column rules or primary key")
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle, strict=True)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)) or not set(rules) <= set(headers):
            raise ValueError("Missing or duplicate column headers")
        rows = [(index, row) for index, row in enumerate(reader, 1)]
    keys = Counter((row.get(key) or "").strip() for _, row in rows)
    findings = []
    bad_rows = set()
    def flag(row_num, column, issue):
        findings.append({"data_row": row_num, "column": column, "issue": issue})
        bad_rows.add(row_num)
    for index, row in rows:
        if None in row or any(value is None for value in row.values()):
            flag(index, "*", "wrong_column_count")
        for col, rule in rules.items():
            value = (row.get(col) or "").strip()
            if not value:
                flag(index, col, "missing")
                continue
            if col == key and keys[value] > 1:
                flag(index, col, "duplicate_key")
            if rule == "date":
                try:
                    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                        raise ValueError
                    date.fromisoformat(value)
                except ValueError:
                    flag(index, col, "invalid_iso_date")
            elif rule == "nonnegative_decimal":
                try:
                    parsed = Decimal(value)
                    if not re.fullmatch(r"[+-]?\d+(?:\.\d+)?", value) or not parsed.is_finite() or parsed < 0:
                        raise ValueError
                except (InvalidOperation, ValueError):
                    flag(index, col, "invalid_nonnegative_decimal")
    return {"total_rows": len(rows), "clean_rows": len(rows) - len(bad_rows),
            "flagged_rows": len(bad_rows), "issues": len(findings),
            "issue_counts": dict(sorted(Counter(f["issue"] for f in findings).items())),
            "findings": findings}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "sample.csv")
    parser.add_argument("--schema", type=Path, default=ROOT / "schema.json")
    parser.add_argument("--output", type=Path, default=ROOT / "quality_report.json")
    parser.add_argument("--fail-on-issues", action="store_true")
    args = parser.parse_args()
    try:
        if args.output.resolve() in {args.input.resolve(), args.schema.resolve()}:
            raise ValueError("Report must not overwrite source or schema")
        report = audit(args.input, json.loads(args.schema.read_text(encoding="utf-8")))
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as error:
        parser.error(str(error))
    print("Rows: {total_rows} | Clean: {clean_rows} | Flagged: {flagged_rows} | Issues: {issues}".format(**report))
    print("Report:", args.output)
    return 2 if args.fail_on_issues and report["issues"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
