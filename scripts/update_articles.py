#!/usr/bin/env python3
"""Touch `count` random, non-deleted articles by bumping updated_at.

DATABASE_URL is read from .env (or the environment).

Usage:
    python scripts/update_articles.py            # 10 articles
    python scripts/update_articles.py --count 5
"""
import argparse
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

UPDATE = """
UPDATE articles
SET updated_at = now()
WHERE id IN (
    SELECT id
    FROM articles
    WHERE deleted_at IS NULL
    ORDER BY random()
    LIMIT %s
)
RETURNING id, updated_at;
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=10)
    args = parser.parse_args()

    dsn = os.environ.get("DATABASE_URL")
    if not dsn:
        raise SystemExit("Set DATABASE_URL before running this script.")

    with psycopg.connect(dsn) as conn, conn.cursor() as cur:
        cur.execute(UPDATE, (args.count,))
        rows = cur.fetchall()

    for article_id, updated_at in rows:
        print(f"updated id={article_id} updated_at={updated_at.isoformat()}")
    print(f"Updated {len(rows)} article(s)")


if __name__ == "__main__":
    main()
