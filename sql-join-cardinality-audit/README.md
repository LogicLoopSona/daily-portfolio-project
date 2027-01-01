# SQL Join Cardinality Audit

Detect accidental row multiplication before an analytics join. For example, a fact table joined to a customer lookup may unexpectedly duplicate order rows and inflate revenue when the lookup has non-unique keys.

## Run

Python 3 (standard library only, including SQLite).

```bash
python audit.py orders.csv customers.csv --expect many-to-one
python -m unittest -v
```

The sample intentionally violates the many-to-one contract: exit code **2** means cardinality violation, **0** means the uniqueness contract passes, and **1** means invalid input. Use `--left-key` / `--right-key` for different key column names or `--expect one-to-one|one-to-many|many-to-one|many-to-many` to change the expected relationship.

## Demonstration (synthetic data)

| Metric | Result |
|---|---:|
| Orders (left) | 6 |
| Customer rows (right) | 5 |
| Predicted inner join rows | 5 |
| Predicted left join rows | 8 |
| Extra left rows caused by fan-out | 2 |
| Unmatched left rows (including blank) | 3 |
| Unmatched right rows (including blank) | 2 |

Customer C001 has two orders and two lookup records, so it contributes four joined rows instead of two. Investigate the two lookup records before trusting any aggregate; the program does not arbitrarily delete duplicates.

## How it works

SQLite common table expressions group each key on either side, then a UNION identifies the full non-null key set. LEFT JOINs combine the counts rather than expanding raw records. For each matching key, inner-join row count = left count × right count. A left join adds unmatched left rows; blank keys never match. The output includes key counts, unmatched row counts, many-to-many keys and uniqueness violations. Contract rules apply to all non-null keys, even unmatched ones.

## Assumptions and limitations

- Included CSV rows are fictional and are not production customer or financial records.
- Checks a single case-sensitive text key using exact equality (leading zeroes and nonblank spaces preserved); empty and whitespace-only fields are treated as SQL NULL.
- Uniqueness and completeness are separate: a passing cardinality contract does NOT establish referential integrity or data quality. Review unmatched and blank counts.
- No automatic deduplication, business-meaning verification, composite keys, other join predicates, or production database integration. Inputs are loaded into in-memory SQLite, so use a database-side approach for very large inputs.
- AI-assisted portfolio implementation; assumptions and tests are provided for independent review.

The 15 automated tests include comparison against actual SQLite joins, CSV input validation, boundary cases, and CLI exit codes.
