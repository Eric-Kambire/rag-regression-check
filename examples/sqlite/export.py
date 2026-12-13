"""Rank a tiny help centre with and without a title boost. No external services."""
import json
import sqlite3
import sys
from pathlib import Path

ARTICLES = [
    ("refunds", "Refund policy", "Return an unwanted item within thirty days."),
    ("delivery", "Shipping delays", "A refund may take time. Track your refund here."),
    ("passwords", "Reset password", "Follow the link sent to your email address."),
    ("accounts", "Account security", "Use a strong password. Keep your password private."),
    ("kargo", "Kargo takibi", "Paketinizin nerede olduğunu buradan öğrenin."),
]
QUERIES = [
    ("returns", "refund", "refunds"),
    ("sign-in", "password", "passwords"),
    ("paket", "kargo", "kargo"),
]


def rankings(db, title_weight):
    rows = []
    for qid, query, gold in QUERIES:
        hits = db.execute(
            "SELECT doc FROM articles WHERE articles MATCH ? "
            "ORDER BY bm25(articles, 0.0, ?, 1.0), doc LIMIT 5",
            (query, title_weight),
        )
        rows.append({"id": qid, "relevant": [gold], "retrieved": [doc for doc, in hits]})
    return rows


def export(folder):
    folder.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE VIRTUAL TABLE articles USING fts5(doc UNINDEXED, title, body)")
        db.executemany("INSERT INTO articles VALUES (?, ?, ?)", ARTICLES)
        for name, weight in (("baseline", 1.0), ("candidate", 5.0)):
            rows = rankings(db, weight)
            (folder / f"{name}.json").write_text(json.dumps(rows, indent=2), encoding="utf8")
    finally:
        db.close()


if __name__ == "__main__":
    export(Path(sys.argv[1]))
