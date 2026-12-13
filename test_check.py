import math
import unittest

import check


class CompareTests(unittest.TestCase):
    def setUp(self):
        self.row = {"id": "İstanbul", "relevant": ["東京", "القاهرة"], "retrieved": ["東京"]}

    def test_macro_average_with_reordered_queries_and_labels(self):
        second = {"id": "北京", "relevant": ["B"], "retrieved": []}
        before = [self.row, second]
        after = [
            dict(second, retrieved=["A", "B"]),
            dict(self.row, relevant=["القاهرة", "東京"], retrieved=["東京", "القاهرة"]),
        ]
        scores = check.compare(before, after, 2)
        discount = 1 / math.log2(3)
        self.assertAlmostEqual(scores["ndcg"][0], 0.5 / (1 + discount))
        self.assertAlmostEqual(scores["ndcg"][1], (1 + discount) / 2)
        self.assertEqual(scores["recall"], (0.25, 1.0))
        self.assertEqual(scores["mrr"], (0.5, 0.75))

    def test_cutoff_applies_to_hits_and_ideal_ranking(self):
        after = dict(self.row, retrieved=["X", "東京", "القاهرة"])
        scores = check.compare([self.row], [after], 1)
        self.assertEqual(scores["ndcg"], (1.0, 0.0))
        self.assertEqual(scores["recall"], (0.5, 0.0))
        self.assertEqual(scores["mrr"], (1.0, 0.0))

    def test_different_queries_or_relevance_are_not_comparable(self):
        base = [self.row]
        other = dict(self.row, id="another")
        for rows in ([other], [self.row, other], [dict(self.row, relevant=["東京"])]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                check.compare(base, rows, 5)

    def test_invalid_rows_on_either_side(self):
        for bad in (
            [None], [{}], [self.row, self.row], [dict(self.row, id=42)],
            [dict(self.row, relevant=[])], [dict(self.row, relevant=["東京", "東京"])],
            [dict(self.row, retrieved=["a", "b", "b"])],
            [dict(self.row, retrieved="東京")], [dict(self.row, retrieved=[None])],
        ):
            for left, right in ((bad, [self.row]), ([self.row], bad)):
                with self.subTest(left=left, right=right), self.assertRaises(ValueError):
                    check.compare(left, right, 1)

    def test_empty_inputs_and_nonpositive_cutoff(self):
        with self.assertRaises(ValueError):
            check.compare([], [], 1)
        for k in (0, -1):
            with self.subTest(k=k), self.assertRaises(ValueError):
                check.compare([self.row], [self.row], k)


if __name__ == "__main__":
    unittest.main()
