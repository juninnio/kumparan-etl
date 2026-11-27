#!/usr/bin/env python3
"""Seed the articles table with a large, backdated dataset.

DATABASE_URL is read from .env (or the environment).

Usage:
    python scripts/seed_articles.py                 # 1,000,000 articles
    python scripts/seed_articles.py --count 10000   # smaller run

published_at is spread uniformly from 2016-01-01 to now.
created_at = updated_at = published_at, deleted_at = NULL.
"""
import argparse
import os
import time

import psycopg
from dotenv import load_dotenv

load_dotenv()

DDL = """
CREATE TABLE IF NOT EXISTS articles (
    id           bigserial   PRIMARY KEY,
    title        text        NOT NULL,
    content      text        NOT NULL,
    published_at timestamptz NOT NULL,
    author_id    bigint      NOT NULL,
    created_at   timestamptz NOT NULL,
    updated_at   timestamptz NOT NULL,
    deleted_at   timestamptz
);
"""

# Rows are generated server-side, so 1M rows never travel over the network.
INSERT = """
INSERT INTO articles (
    title, content, published_at, author_id, created_at, updated_at, deleted_at
)
SELECT
    (ARRAY[
        'Pemerintah Umumkan Kebijakan Baru',
        'Harga Pangan Naik Jelang Ramadan',
        'Timnas Indonesia Menang Dramatis',
        'Startup Lokal Raih Pendanaan Seri B',
        'Cuaca Ekstrem Melanda Jakarta',
        'Ekonomi Digital Tumbuh Pesat',
        'Wisata Bahari Jadi Primadona',
        'Pendidikan Vokasi Semakin Diminati',
        'Transportasi Umum Terus Dibangun',
        'Kesehatan Mental Jadi Perhatian'
    ])[1 + mod(g, 10)] || ' #' || g,
    (ARRAY[
        'Pemerintah mengumumkan kebijakan baru yang berdampak luas bagi masyarakat.',
        'Kenaikan harga sejumlah komoditas mulai dirasakan di pasar tradisional.',
        'Pertandingan berlangsung ketat hingga menit akhir dan berakhir dramatis.',
        'Perusahaan rintisan dalam negeri berhasil menarik investor asing.',
        'Badan meteorologi mengimbau warga untuk waspada terhadap cuaca ekstrem.',
        'Sektor ekonomi digital menunjukkan pertumbuhan yang konsisten.',
        'Destinasi wisata bahari mencatat lonjakan kunjungan wisatawan.',
        'Program pendidikan vokasi mendapat respons positif dari industri.'
    ])[1 + mod(g, 8)] || ' ' ||
        md5(g::text) || md5((g * 2)::text) ||
        md5((g * 3)::text) || md5((g * 4)::text),
    backdated.published_at,
    1 + mod(g * 7919, 1000),
    backdated.published_at,
    backdated.published_at,
    NULL
FROM (
    SELECT g,
           timestamptz '2016-01-01 00:00:00+00'
               + random() * (now() - timestamptz '2016-01-01 00:00:00+00')
               AS published_at
    FROM generate_series(1::bigint, %s) AS g
) AS backdated;
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=1_000_000)
    args = parser.parse_args()

    dsn = os.getenv("DATABASE_URL")
    if not dsn:
        raise SystemExit("Set DATABASE_URL before running this script.")

    started = time.perf_counter()
    with psycopg.connect(dsn) as conn, conn.cursor() as cur:
        cur.execute(DDL)
        cur.execute(INSERT, (args.count,))
        inserted = cur.rowcount

    print(f"Seeded {inserted:,} articles in {time.perf_counter() - started:.1f}s")


if __name__ == "__main__":
    main()
