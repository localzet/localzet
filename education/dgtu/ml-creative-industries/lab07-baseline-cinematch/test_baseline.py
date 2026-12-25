import unittest
from baseline import split, grade, dcg, evaluate

class BaselineTests(unittest.TestCase):
    def test_labels(self):
        self.assertEqual([grade(i) for i in [2.5, 3, 3.5, 4, 5]], [0, 1, 1, 2, 2])

    def test_temporal_split_keeps_equal_timestamps_together(self):
        rows = [(1, 1, 5, 1), (1, 2, 4, 1), (1, 3, 3, 2),
                (1, 4, 5, 3), (1, 5, 4, 4), (1, 6, 2, 5)]
        parts = split(rows)
        self.assertEqual(len(parts["train"]), 4)
        self.assertEqual(len(parts["validation"]), 1)
        self.assertEqual(len(parts["test"]), 1)
        self.assertEqual({r[3] for r in parts["train"]}, {1, 2, 3})

    def test_dcg_uses_graded_gain_and_log_discount(self):
        self.assertAlmostEqual(dcg([2, 1]), 3 + 1 / 1.584962500721156)

    def test_evaluate_ranks_train_only_and_excludes_seen(self):
        parts = {
            "train": [(1, 1, 5, 1), (1, 2, 4, 2), (2, 2, 5, 1)],
            "validation": [(1, 3, 5, 3), (1, 4, 3, 4), (2, 1, 5, 2)],
            "test": [(1, 99, 5, 9)],
        }
        metrics, detail = evaluate(parts)
        self.assertAlmostEqual(metrics["NDCG@10"], 0.5)
        self.assertAlmostEqual(metrics["HitRate@10"], 0.5)
        self.assertEqual(metrics["NDCG_denominator"], 2)
        self.assertEqual(metrics["HitRate_denominator"], 2)
        by_user = {row["userId"]: row for row in detail}
        self.assertEqual(by_user[1]["recommended_movie_ids"], [])
        self.assertEqual(by_user[2]["recommended_movie_ids"], [1])
        self.assertEqual(by_user[2]["Hit@10"], 1)

    def test_undefined_user_metrics_are_excluded(self):
        parts = {
            "train": [(1, 1, 5, 1), (1, 2, 4, 2), (2, 2, 5, 1)],
            "validation": [(1, 3, 2, 3), (2, 1, 5, 2)],
            "test": [],
        }
        metrics, detail = evaluate(parts)
        self.assertIsNone(next(row for row in detail if row["userId"] == 1)["NDCG@10"])
        self.assertIsNone(next(row for row in detail if row["userId"] == 1)["Hit@10"])
        self.assertEqual(metrics["NDCG_denominator"], 1)
        self.assertEqual(metrics["HitRate_denominator"], 1)
        self.assertEqual(metrics["NDCG@10"], 1.0)
        self.assertEqual(metrics["HitRate@10"], 1.0)

    def test_no_defined_metrics_returns_null_not_division_error(self):
        parts = {"train": [(1, 1, 5, 1)], "validation": [(1, 2, 2, 2)], "test": []}
        metrics, _ = evaluate(parts)
        self.assertIsNone(metrics["NDCG@10"])
        self.assertIsNone(metrics["HitRate@10"])
        self.assertEqual(metrics["NDCG_denominator"], 0)
        self.assertEqual(metrics["HitRate_denominator"], 0)

if __name__ == "__main__":
    unittest.main()
