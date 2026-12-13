# Should title matches count more?

A customer types **refund**. The shipping article mentions a refund twice,
so it outranks the refund policy. SQLite FTS5 lets us change how much a
match in each column counts. This example tries a title weight of 5 instead
of 1 on the same five synthetic articles.

Run these commands from the repository root with Python 3.10+ and SQLite
FTS5. No database server or downloaded model is needed.

```bash
python3 examples/sqlite/export.py .rankings
python3 - <<'PY'
import json
from pathlib import Path
from check import compare

def load(name):
    return json.loads(Path(".rankings", name + ".json").read_text())

print(compare(load("baseline"), load("candidate"), k=1))
PY
```

| Query | Equal weights | Title weight 5 | Expected document |
|---|---|---|---|
| refund | delivery | refunds | refunds |
| password | accounts | passwords | passwords |
| kargo | kargo | kargo | kargo |

The right article ranks first for one of three queries before the change
and all three afterwards. These are deliberately small examples. To decide
on a production weight, repeat the comparison on a held-out set of real
queries, including queries where a useful answer occurs only in the body.

## Adapt it to another engine

1. In [export.py](export.py), replace the SQL query with a call to your search engine.
2. Keep the same labelled questions for each run. Export distinct document IDs
   in rank order, including an empty list when there are no hits.
3. In [the workflow](../../.github/workflows/sqlite.yml), change `uses: ./` to
   `uses: RizgarOzan/rag-regression-check@v1` when running outside this repository.
   Remove the final assertion, which checks this fixture's exact score.

To see a regression, reverse the two files. The check will exit with status 1.
