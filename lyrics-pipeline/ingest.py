"""
Load the source lyrics CSV into the SQLite `songs` table, filtered to a
maximum release year (default: pre-2021, i.e. year <= 2020).

Streams the CSV in chunks so a multi-GB file never has to fit in memory.

Default column names match the widely-mirrored Genius lyrics scrape
("5 Million Song Lyrics Dataset" on Kaggle / Genius-song-lyrics-cleaned on
Hugging Face): title, tag, artist, year, views, lyrics, id, language.
Override with --col-* flags if your copy uses different headers.
"""
import argparse
import sys

import pandas as pd

from db import connect


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv_path", help="Path to the source lyrics CSV")
    p.add_argument("--db", default="lyrics.db", help="SQLite db file to write to")
    p.add_argument("--max-year", type=int, default=2020,
                    help="Only keep songs with year <= this (default 2020, i.e. pre-2021)")
    p.add_argument("--chunksize", type=int, default=50_000,
                    help="Rows to read per CSV batch")
    p.add_argument("--col-id", default="id")
    p.add_argument("--col-title", default="title")
    p.add_argument("--col-artist", default="artist")
    p.add_argument("--col-year", default="year")
    p.add_argument("--col-genre", default="tag")
    p.add_argument("--col-language", default="language")
    p.add_argument("--col-views", default="views")
    p.add_argument("--col-lyrics", default="lyrics")
    return p.parse_args()


def main():
    args = parse_args()
    conn = connect(args.db)

    cols = {
        args.col_id: "source_id",
        args.col_title: "title",
        args.col_artist: "artist",
        args.col_year: "year",
        args.col_genre: "genre",
        args.col_language: "language",
        args.col_views: "views",
        args.col_lyrics: "lyrics",
    }

    total_read = 0
    total_kept = 0
    for batch in pd.read_csv(args.csv_path, chunksize=args.chunksize, usecols=list(cols),
                              dtype=str, on_bad_lines="skip"):
        total_read += len(batch)
        batch = batch.rename(columns=cols)
        batch["year"] = pd.to_numeric(batch["year"], errors="coerce")
        batch["views"] = pd.to_numeric(batch["views"], errors="coerce")
        batch = batch[batch["year"].notna() & (batch["year"] <= args.max_year)]
        batch = batch[batch["lyrics"].notna() & (batch["lyrics"].str.strip() != "")]

        rows = [
            (r.source_id, r.title, r.artist, int(r.year), r.genre, r.language,
             None if pd.isna(r.views) else int(r.views), r.lyrics)
            for r in batch.itertuples(index=False)
        ]
        conn.executemany(
            """INSERT OR IGNORE INTO songs
               (source_id, title, artist, year, genre, language, views, lyrics)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            rows,
        )
        conn.commit()
        total_kept += len(rows)
        print(f"  read {total_read:>10,}  kept so far {total_kept:>10,}", file=sys.stderr)

    print(f"Done. Read {total_read:,} rows, inserted {total_kept:,} pre-{args.max_year + 1} songs "
          f"into {args.db}")


if __name__ == "__main__":
    main()
