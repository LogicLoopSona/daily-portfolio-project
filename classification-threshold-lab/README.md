# Cost-Sensitive Classification Threshold Lab

A Python experiment showing why the usual 0.5 classification threshold may not be best when missed positive cases cost more than false alarms. The workflow assumes prediction scores already exist; it does not train a model. All records are fictional.

## Run

Python 3, no third-party dependencies.

```bash
python evaluate.py
python evaluate.py --fp-cost 2 --fn-cost 10
python -m unittest -v
```

## Method

1. Validate the unique record IDs, labels, scores and explicit validation/test splits.
2. Evaluate thresholds 0.00–1.00 (step 0.05) on validation only, flagging a score at or above the threshold.
3. Choose the minimum cost: false-positive count × FP cost + false-negative count × FN cost (defaults 1 and 5). Ties favor fewer missed positives, then the higher threshold.
4. Evaluate the selected threshold and the fixed 0.5 baseline on the untouched test split. Show confusion matrix counts, accuracy, precision, recall, F1 and total cost. Undefined metrics are null.

The included 20 synthetic predictions demonstrate a validation-selected threshold of 0.30. On the ten test records it yields 4 true positives, 3 false positives, 1 false negative and 2 true negatives (cost 8); the default threshold yields 2 true positives, 1 false positive, 3 false negatives and 4 true negatives (cost 16).

## Limitations

Tiny constructed data, arbitrary cost units, finite threshold grid and no fit/calibration of a classifier. This is a demonstration of a decision rule, not proof of real-world improvement. Real evaluation needs representative independent splits (grouped or chronological when appropriate), calibrated scores, domain-approved cost estimates and uncertainty analysis. Do not tune thresholds on the final test set.

AI-assisted portfolio learning project.
