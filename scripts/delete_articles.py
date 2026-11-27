#!/usr/bin/env python3
"""Soft-delete `count` random, non-deleted articles.

DATABASE_URL is read from .env (or the environment).

Usage:
    python scripts/delete_articles.py            # 2 articles
    python scripts/delete_articles.py --count 1
"""
import argparse
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

# updated_at is bumped too so an incremental sync keyed on it also sees the delete.
DELETE = """
UPDATE articles
SET deleted_at = now(),
    updated_at = now()
WHERE id IN (
    SELECT id
    FROM articles
    WHERE deleted_at IS NULL
    ORDER BY random()
    LIMIT %s
)
RETURNING id, deleted_at;
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=2)
    args = parser.parse_args()

    dsn = os.environ.get("DATABASE_URL")
    if not dsn:
        raise SystemExit("Set DATABASE_URL before running this script.")

    with psycopg.connect(dsn) as conn, conn.cursor() as cur:
        cur.execute(DELETE, (args.count,))
        rows = cur.fetchall()

    for article_id, deleted_at in rows:
        print(f"deleted id={article_id} deleted_at={deleted_at.isoformat()}")
    print(f"Deleted {len(rows)} article(s)")


if __name__ == "__main__":
    main()
