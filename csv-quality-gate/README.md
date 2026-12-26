# CSV Quality Gate | Python

A reusable pre-analysis audit for data teams: define a primary key and column types in JSON, then detect data quality issues before importing a spreadsheet export into a dashboard or database. The input remains untouched, and the report identifies rows and issue types without repeating sensitive field values.

## Run

Python 3.10+; standard library only.

```bash
python quality_gate.py
python -m unittest -v
python quality_gate.py --input sample.csv --schema schema.json --output quality_report.json --fail-on-issues
```

The optional flag exits with code 2 when findings exist, so a pipeline can stop before import. It still writes the report. Structural input errors also return nonzero.

## Example (synthetic data)

| Metric | Count |
| --- | ---: |
| Input rows | 8 |
| Clean | 2 |
| Flagged | 6 |
| Findings | 6 |

Two duplicate-key rows, two invalid dates, one missing field and one negative amount. Duplicate checks flag all occurrences, not just later occurrences; a row with multiple findings counts only once in flagged rows.

## Design notes

- Configure the fields and key in `schema.json`. Supported rules: required text, strict ISO calendar date, nonnegative decimal written without currency symbols or separators.
- Required values are trimmed, keys are case-sensitive, and extra named columns are allowed. Missing/duplicate headers are rejected; wrong-width data rows are flagged.
- Row numbers refer to logical CSV data records (first row after header = 1), not physical line positions for multiline records.
- No automatic correction, personal data, currency conversion, or inference of business validity. A clean result means only that the configured checks passed. Large files are loaded in memory; adapt for scale.
- Sample data is fictional. AI assistance was used to develop this learning project; review code and assumptions before real use.
