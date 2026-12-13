# Check search quality on every pull request

Use this recipe when your application can rank a small, labelled query set
without calling a private service. It needs two files in your repository.

1. Write `eval/export.py` to run your search code and print a JSON array
   to stdout. Send logs to stderr. Use the [input format](../../README.md#input-format).
   For an existing index, start with the [SQLite](../sqlite/export.py)
   or [Elasticsearch](../elasticsearch/export.py) mapping.
2. On a known good revision, run `python3 eval/export.py > eval/baseline.json`.
   Review the rankings and commit both files to the default branch before
   enabling the workflow. Use stable, opaque IDs and synthetic or public data.
3. Save [retrieval.yml](retrieval.yml) as `.github/workflows/retrieval.yml`.
   Add your project's install step before the exporter if needed. Start a
   manual run on the default branch, then open a PR that changes the ranking.

The default PR checkout is a merge commit. Its first parent is the base.
Fetching two commits of history lets the job read the old baseline even
when the PR edits that file. A manual run reads the selected revision.
Keep the default checkout if you use this recipe.

## Decide when to block a change

The example allows an absolute drop of 0.01 per metric at five results.
Start with a non-required check. Look at the job summaries on typical PRs
and try one known regression. A one-query miss changes average recall by
0.02 on 50 single-answer queries. Use your own query count and acceptable
loss to pick the tolerance. Make the check required only after testing it.
If you limit runs with path filters, account for skipped checks before
enabling branch protection.

## Update the reference deliberately

When an improvement lands, regenerate the baseline from that accepted
revision in a separate review. Otherwise future changes can lose the gain
without falling below the old reference. A change to the corpus or labels
needs a new baseline from the previous code on the updated data.

To avoid keeping reference files altogether, see the
[two-revision workflow](https://github.com/RizgarOzan/turkish-rag-eval/blob/f7bee16/.github/workflows/article-retrieval.yml).
It runs the same exporter twice using a shared corpus and dependencies.
That costs an extra run of the retriever but catches a slide from a recently
improved base. The [manual run](https://github.com/RizgarOzan/turkish-rag-eval/actions/runs/49151227842)
keeps the fixed reference for longer-term comparisons.
