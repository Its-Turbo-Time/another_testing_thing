"""
Split each song's lyrics into ordered text chunks and store them in
`lyric_chunks`, ready for classification.

Chunks are built by packing whole lines (stanza breaks preferred) up to
--max-chars, so a chunk never cuts a line in half.
"""
import argparse

from db import connect


def chunk_lyrics(text: str, max_chars: int = 1000) -> list[str]:
    lines = text.splitlines()
    chunks = []
    current: list[str] = []
    current_len = 0

    for line in lines:
        line_len = len(line) + 1  # +1 for the newline we'll rejoin with
        if current and current_len + line_len > max_chars:
            chunks.append("\n".join(current).strip())
            current = []
            current_len = 0
        current.append(line)
        current_len += line_len

    if current:
        chunks.append("\n".join(current).strip())

    return [c for c in chunks if c]


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", default="lyrics.db")
    p.add_argument("--max-chars", type=int, default=1000)
    return p.parse_args()


def main():
    args = parse_args()
    conn = connect(args.db)

    song_ids = [row[0] for row in conn.execute(
        """SELECT s.id FROM songs s
           WHERE NOT EXISTS (SELECT 1 FROM lyric_chunks c WHERE c.song_id = s.id)"""
    )]

    print(f"Chunking {len(song_ids):,} songs that have no chunks yet...")
    total_chunks = 0
    for song_id in song_ids:
        (lyrics,) = conn.execute("SELECT lyrics FROM songs WHERE id = ?", (song_id,)).fetchone()
        pieces = chunk_lyrics(lyrics, args.max_chars)
        conn.executemany(
            "INSERT OR IGNORE INTO lyric_chunks (song_id, chunk_index, chunk_text) VALUES (?, ?, ?)",
            [(song_id, i, piece) for i, piece in enumerate(pieces)],
        )
        total_chunks += len(pieces)

    conn.commit()
    print(f"Done. Created {total_chunks:,} chunks.")


if __name__ == "__main__":
    main()
