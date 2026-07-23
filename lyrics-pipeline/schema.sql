-- SQLite schema for the lyrics research database.
-- songs: one row per track, pulled from the source dataset (pre-2021 only).
-- lyric_chunks: lyrics split into ordered chunks, each independently classified.
-- Song-level flags are the OR of their chunks' flags (see aggregate.py).

CREATE TABLE IF NOT EXISTS songs (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id        TEXT UNIQUE,
    title            TEXT,
    artist           TEXT,
    year             INTEGER,
    genre            TEXT,
    language         TEXT,
    views            INTEGER,
    lyrics           TEXT NOT NULL,
    cremation_theme  BOOLEAN,
    aggression_theme BOOLEAN,
    flags_complete   BOOLEAN NOT NULL DEFAULT 0,
    created_at       TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS lyric_chunks (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    song_id          INTEGER NOT NULL REFERENCES songs(id),
    chunk_index      INTEGER NOT NULL,
    chunk_text       TEXT NOT NULL,
    cremation_theme  BOOLEAN,
    aggression_theme BOOLEAN,
    classified_at    TEXT,
    UNIQUE(song_id, chunk_index)
);

CREATE INDEX IF NOT EXISTS idx_chunks_unclassified
    ON lyric_chunks (song_id)
    WHERE classified_at IS NULL;

CREATE INDEX IF NOT EXISTS idx_songs_incomplete
    ON songs (id)
    WHERE flags_complete = 0;
