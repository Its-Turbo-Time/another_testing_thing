"""
Roll chunk-level flags up to the song level: a song is flagged true for a
theme if ANY of its chunks are. Marks songs flags_complete once every one
of their chunks has been classified.
"""
import argparse

from db import connect


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", default="lyrics.db")
    return p.parse_args()


def main():
    args = parse_args()
    conn = connect(args.db)

    conn.execute(
        """
        UPDATE songs
        SET cremation_theme = COALESCE((
                SELECT MAX(c.cremation_theme) FROM lyric_chunks c
                WHERE c.song_id = songs.id AND c.classified_at IS NOT NULL
            ), cremation_theme),
            aggression_theme = COALESCE((
                SELECT MAX(c.aggression_theme) FROM lyric_chunks c
                WHERE c.song_id = songs.id AND c.classified_at IS NOT NULL
            ), aggression_theme),
            flags_complete = (
                SELECT COUNT(*) FROM lyric_chunks c WHERE c.song_id = songs.id AND c.classified_at IS NULL
            ) = 0
        WHERE EXISTS (SELECT 1 FROM lyric_chunks c WHERE c.song_id = songs.id AND c.classified_at IS NOT NULL)
        """
    )
    conn.commit()

    total, complete, cremation, aggression = conn.execute(
        """SELECT COUNT(*),
                  SUM(flags_complete),
                  SUM(cremation_theme),
                  SUM(aggression_theme)
           FROM songs"""
    ).fetchone()
    print(f"Songs: {total:,}  complete: {complete or 0:,}  "
          f"cremation_theme=true: {cremation or 0:,}  aggression_theme=true: {aggression or 0:,}")


if __name__ == "__main__":
    main()
