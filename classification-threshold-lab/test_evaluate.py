import tempfile
import unittest
from pathlib import Path
from evaluate import load_predictions, metrics, choose_threshold, evaluate


class ThresholdTests(unittest.TestCase):
    def parse(self, contents):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.csv"
            path.write_text(contents, encoding="utf-8")
            return load_predictions(path)

    def test_confusion(self):
        m = metrics([(1, .9), (0, .8), (1, .2), (0, .1)], .5)
        self.assertEqual((m["tp"], m["fp"], m["fn"], m["tn"]), (1, 1, 1, 1))
        self.assertEqual(m["cost"], 6)
        self.assertEqual(m["f1"], .5)

    def test_boundary_inclusive(self):
        self.assertEqual(metrics([(1, .5)], .5)["tp"], 1)

    def test_undefined_metrics(self):
        m = metrics([(0, .1)], .5)
        self.assertIsNone(m["precision"])
        self.assertIsNone(m["recall"])
        self.assertIsNone(m["f1"])

    def test_cost_sensitive_selection(self):
        rows = [(1, .4), (0, .45), (0, .1)]
        self.assertEqual(choose_threshold(rows)["threshold"], .4)

    def test_cost_changes_selection(self):
        rows = [(1, .4), (0, .45), (0, .1)]
        self.assertEqual(choose_threshold(rows, fp_cost=6, fn_cost=1)["threshold"], 1.0)

    def test_no_test_leakage(self):
        val = [(1, .4), (0, .45), (0, .1)]
        a = evaluate({"validation": val, "test": [(1, .01)]})
        b = evaluate({"validation": val, "test": [(0, .99)]})
        self.assertEqual(a["selected_validation"], b["selected_validation"])

    def test_sample_splits(self):
        rows = load_predictions(Path(__file__).with_name("predictions.csv"))
        self.assertEqual([len(rows[s]) for s in ("validation", "test")], [10, 10])
        result = evaluate(rows)
        self.assertEqual(result["selected_validation"]["threshold"], .3)
        self.assertEqual(result["test_selected"]["cost"], 8)
        self.assertEqual(result["test_default"]["cost"], 16)

    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):
            self.parse("id,split,actual,score\nx,validation,1,.8\nx,test,0,.2\n")

    def test_invalid_score(self):
        for score in ("nan", "inf", "-.1", "1.1"):
            with self.subTest(score=score), self.assertRaises(ValueError):
                self.parse(f"id,split,actual,score\nx,validation,1,{score}\ny,test,0,.2\n")

    def test_invalid_label(self):
        with self.assertRaises(ValueError):
            self.parse("id,split,actual,score\nx,validation,2,.8\ny,test,0,.2\n")

    def test_empty_split(self):
        with self.assertRaises(ValueError):
            self.parse("id,split,actual,score\nx,validation,1,.8\n")

    def test_invalid_cost(self):
        with self.assertRaises(ValueError):
            metrics([(1, .8)], .5, fn_cost=-1)


if __name__ == "__main__":
    unittest.main()
