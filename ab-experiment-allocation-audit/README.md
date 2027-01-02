# A/B Experiment Allocation Audit

A small, dependency-free data analytics project that checks whether observed randomized assignments match an experiment's planned two-arm split before interpreting conversion or revenue. It reports sample ratio mismatch (SRM), an early warning of allocation or logging problems, using explicitly fictional aggregate counts.

## Run

Python 3.9+; no packages required.

```bash
python audit.py sample_counts.csv
python audit.py sample_counts.csv --control-share 0.5 --alpha 0.01 --output report.json
python -m unittest -v
```

The input CSV contains mutually exclusive segment labels, and counts of distinct randomized units in control and treatment. The included data is entirely synthetic.

## Method

For total N and planned control proportion r, expected counts are Nr and N(1-r). Compute Pearson's chi-square statistic as the sum of (observed - expected)^2/expected, with one degree of freedom. The p-value is the chi-square survival probability, calculated using the standard-library complementary error function. Avoid the approximation when either expected cell count is below five. The default global significance threshold is 0.01. Segment p-values are exploratory and Bonferroni-adjusted across all declared segments. Global and segment diagnostics must both be reviewed: opposite imbalances can cancel in aggregate.

## Example

| Segment | Control | Treatment |
|---|---:|---:|
| Mobile | 330 | 170 |
| Desktop | 230 | 270 |
| Total | 560 | 440 |

The planned allocation is 50/50, observed control share is 56%, and chi-square is 14.4 (p approximately 0.000148). The primary decision is **investigate_mismatch**. The mobile segment is flagged by the adjusted diagnostic; desktop is not. Check assignment instrumentation, filters, missing events, eligibility and logging before trusting outcome analysis.

## Limitations

- The counts must represent independent randomized units, not impressions or repeated events. This aggregate tool cannot deduplicate raw IDs or establish independence.
- The allocation ratio must be fixed and prespecified; distinct plans and ramp periods should be audited separately. No causal conclusion or source of mismatch is inferred.
- Not flagged does not prove randomization is valid. Sparse cells, multiple monitoring looks and post-treatment segmentation require careful design; the tool does not correct for repeated monitoring over time.
- Segment diagnostics do not replace an investigation. These illustrative counts are not findings about a real experiment.

AI-assisted implementation for learning and portfolio review; assumptions and tests are included.
