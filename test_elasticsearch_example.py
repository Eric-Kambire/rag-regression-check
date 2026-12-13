"""Contract tests for the offline Elasticsearch example."""
import json
import unittest
from pathlib import Path

from check import compare
from examples.elasticsearch.export import rankings


class ElasticsearchExampleTests(unittest.TestCase):
    def setUp(self):
        directory = Path(__file__).parent / "examples" / "elasticsearch"
        self.queries = json.loads((directory / "queries.json").read_text(encoding="utf-8"))
        self.responses = json.loads((directory / "responses.json").read_text(encoding="utf-8"))
        self.rows = rankings(self.queries, self.responses)

    def test_repeated_chunks_keep_first_document_rank(self):
        self.assertEqual(self.rows[0]["retrieved"], ["document-b", "document-a", "document-c"])

    def test_empty_hits_keep_query_and_relevance(self):
        self.assertEqual(self.rows[1], {
            "id": "query-empty", "relevant": ["document-missing"], "retrieved": [],
        })

    def test_document_hits_fall_back_to_unicode_id(self):
        self.assertEqual(self.rows[2]["retrieved"], ["文書-一"])

    def test_output_is_accepted_by_compare(self):
        scores = compare(self.rows, self.rows, 2)
        for baseline, candidate in scores.values():
            self.assertAlmostEqual(baseline, 2 / 3)
            self.assertEqual(baseline, candidate)

    def test_missing_response_is_not_silently_dropped(self):
        del self.responses["query-empty"]
        with self.assertRaises(KeyError):
            rankings(self.queries, self.responses)
