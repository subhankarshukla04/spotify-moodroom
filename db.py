"""SQLite schema for the local music DB."""
import os
import sqlite3
from pathlib import Path

DATA_DIR = Path(os.environ.get("DATA_DIR", Path(__file__).parent))
DB_PATH = DATA_DIR / "library.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS tracks (
    id              TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    album_id        TEXT,
    album_name      TEXT,
    album_release   TEXT,
    duration_ms     INTEGER,
    popularity      INTEGER,
    explicit        INTEGER,
    preview_url     TEXT,
    isrc            TEXT,
    added_at        TEXT,
    raw_json        TEXT
);

CREATE TABLE IF NOT EXISTS artists (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    genres      TEXT,           -- JSON array, populated later
    popularity  INTEGER,
    followers   INTEGER,
    fetched_at  TEXT
);

CREATE TABLE IF NOT EXISTS track_artists (
    track_id    TEXT NOT NULL,
    artist_id   TEXT NOT NULL,
    position    INTEGER NOT NULL,
    PRIMARY KEY (track_id, artist_id),
    FOREIGN KEY (track_id) REFERENCES tracks(id),
    FOREIGN KEY (artist_id) REFERENCES artists(id)
);

CREATE INDEX IF NOT EXISTS idx_tracks_added_at ON tracks(added_at);
CREATE INDEX IF NOT EXISTS idx_track_artists_artist ON track_artists(artist_id);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


if __name__ == "__main__":
    conn = connect()
    print(f"DB ready at: {DB_PATH}")
    for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'"):
        print(f"  table: {row['name']}")
    conn.close()
