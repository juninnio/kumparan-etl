#!/usr/bin/env python3
"""Insert `count` brand-new articles published now.

DATABASE_URL is read from .env (or the environment).

Usage:
    python scripts/insert_articles.py            # 10 articles
    python scripts/insert_articles.py --count 3
"""
import argparse
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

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
    now(),
    1 + mod(g * 7919, 1000),
    now(),
    now(),
    NULL
FROM generate_series(1::bigint, %s) AS g
RETURNING id, created_at;
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=10)
    args = parser.parse_args()

    dsn = os.environ.get("DATABASE_URL")
    if not dsn:
        raise SystemExit("Set DATABASE_URL before running this script.")

    with psycopg.connect(dsn) as conn, conn.cursor() as cur:
        cur.execute(INSERT, (args.count,))
        rows = cur.fetchall()

    for article_id, created_at in rows:
        print(f"inserted id={article_id} created_at={created_at.isoformat()}")
    print(f"Inserted {len(rows)} article(s)")


if __name__ == "__main__":
    main()
