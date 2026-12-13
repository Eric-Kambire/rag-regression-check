# RAG Regression Check

[![Tests](https://github.com/RizgarOzan/rag-regression-check/actions/workflows/test.yml/badge.svg)](https://github.com/RizgarOzan/rag-regression-check/actions/workflows/test.yml)

Did a change to your search index push the right document off the first page?
Compare two ranked result files in GitHub Actions. The check fails if nDCG,
recall or mean reciprocal rank drops more than you allow.

Bring results from any retriever. The action compares IDs, so it works across
languages without tokenizing text. It runs locally on the runner with the
Python standard library. It needs no API key, model or network call to score.

## Try it

[Marketplace](https://github.com/marketplace/actions/rag-regression-check) · [See a passing run](https://github.com/RizgarOzan/rag-regression-check/actions/runs/49139527747)

Save [baseline.json](https://github.com/RizgarOzan/rag-regression-check/blob/v1.0.0/examples/baseline.json) and [candidate.json](https://github.com/RizgarOzan/rag-regression-check/blob/v1.0.0/examples/candidate.json) under `examples/` in your repository.
Put this workflow in `.github/workflows/retrieval.yml` and run it from Actions.

```yaml
name: Check retrieval
on: [pull_request, workflow_dispatch]
permissions:
  contents: read
jobs:
  retrieval:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
        with:
          persist-credentials: false
      - uses: RizgarOzan/rag-regression-check@v1
        id: retrieval
        with:
          baseline: examples/baseline.json
          candidate: examples/candidate.json
          k: 2
          max-drop: '0.01'
```

The job summary shows the difference across three queries.

| Metric | Baseline | Candidate | Change |
|---|---:|---:|---:|
| nDCG@2 | 0.748026 | 1.000000 | +0.251974 |
| Recall@2 | 0.833333 | 1.000000 | +0.166667 |
| MRR@2 | 0.833333 | 1.000000 | +0.166667 |

Swap the paths to see the check fail. The examples test the integration.
For real pull requests, keep a reviewed baseline and generate the candidate
file from the proposed search code in a step before the check. Use the same
query set, corpus and document IDs for both runs. If you split documents into
chunks, map them back to stable document IDs and keep the first occurrence.

## Input format

Each UTF-8 JSON file holds a nonempty array. For example:

```json
[
  {"id":"東京","relevant":["地下鉄"],"retrieved":["バス","地下鉄"]},
  {"id":"İstanbul","relevant":["metro","tramvay"],"retrieved":[]}
]
```

Use unique, nonempty strings for IDs. Each query needs at least one relevant
document. List retrieved IDs best first, with no duplicates. An empty ranking
scores zero. Both files must contain the same query IDs and relevance sets.
Row order can differ. IDs match exactly, including case and Unicode spelling.
You can use opaque IDs to keep query text out of the files.

## Scoring and outputs

Each query has equal weight. At the first `k` positions (default 10), recall
counts the fraction of all relevant IDs found. MRR averages the reciprocal
rank of the first hit. nDCG uses binary relevance, a 1/log2(rank + 1)
discount and the ideal ranking for each query. These scores measure retrieval.
They cannot tell whether a generated answer is correct.

`max-drop` defaults to 0. A value of 0.01 allows one percentage point of
absolute loss on each metric. The check compares unrounded scores with a
1e-12 floating point tolerance. It reports `ndcg-delta`, `recall-delta`,
`mrr-delta` (candidate minus baseline) and `regressed` (true or false).
Invalid input fails the step before it reports scores.

## Contribute

Run `python3 -m unittest -v` from the checkout. A useful first contribution
is a small, reproducible export example for a search engine you use.
Include the engine version, a synthetic query and the expected ranking.
Keep private search logs out of issues and pull requests.

Tested on Ubuntu. The composite action needs Bash and Python 3.10+.
[MIT license](https://github.com/RizgarOzan/rag-regression-check/blob/v1.0.0/LICENSE).
