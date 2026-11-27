### Generated

- `scripts/seed_articles.py`: file creation. Table DDL (`CREATE TABLE IF NOT EXISTS articles`), server-side `INSERT ... SELECT FROM generate_series` to seed 1,000,000 rows, `published_at` spread 2016-01-01 to now, `created_at`/`updated_at` set to `published_at`, `deleted_at` NULL, `main()` with `--count`.
- `scripts/update_articles.py`: file creation. `UPDATE ... WHERE id IN (SELECT ... ORDER BY random() LIMIT %s)` to bump `updated_at` on 10 random non-deleted articles, `main()` with `--count`.
- `scripts/delete_articles.py`: file creation. Soft delete of 2 random non-deleted articles by setting `deleted_at` and `updated_at`, `main()` with `--count`.
- `scripts/insert_articles.py`: file creation. `INSERT ... SELECT FROM generate_series` for 10 new articles with `published_at`/`created_at`/`updated_at` = now, `deleted_at` NULL, `main()` with `--count`.
- `requirements.txt`: file creation. `psycopg[binary]` dependency for the scripts.

### Assisted

- `scripts/seed_articles.py`, `scripts/update_articles.py`, `scripts/delete_articles.py`, `scripts/insert_articles.py`: added `load_dotenv()` so `DATABASE_URL` is loaded from the local `.env` (existing environment variable still wins); updated usage docstrings.
- `requirements.txt`: added `python-dotenv`.