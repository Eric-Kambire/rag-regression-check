# Offline Elasticsearch export

From the repository root, with Python 3.10 or later:

```sh
python3 examples/elasticsearch/export.py examples/elasticsearch/responses.json examples/elasticsearch/queries.json > /tmp/elasticsearch-rankings.json
python3 -c 'import json; from check import compare; rows = json.load(open("/tmp/elasticsearch-rankings.json", encoding="utf-8")); print(compare(rows, rows, 2))'
python3 -m unittest -v test_elasticsearch_example
```

Everything runs offline with the standard library. These are invented IDs and
saved response shapes, not a live search or real logs. The self-comparison checks
that the output meets `check.compare`'s input contract. For a regression check,
export baseline and candidate responses separately with the same query list.

`queries.json` is a separate relevance list: each query has an `id` and one or
more relevant document IDs. `responses.json` maps each query ID to its search
response. Include a response with `hits.hits: []` for a query with no results;
it stays in the output and scores zero. A missing query response is an error.

The exporter preserves the rank order of `hits.hits`. For chunk indices, map
`_source.document_id` to a stable document ID and return that field in `_source`.
Several chunks of the same document become one ID at the first chunk's rank.
For document indices without that field, `_id` is the document ID. Relevance IDs
must use the same mapping, including exact Unicode spelling. Scores and query
text are not needed. No scoring code is changed.
