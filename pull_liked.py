"""Pull all Liked Songs into local SQLite. Resumable + idempotent."""
import json
import time
from auth import get_client
from db import connect


def pull_liked():
    sp = get_client()
    conn = connect()
    cur = conn.cursor()

    me = sp.current_user()
    print(f"Logged in as: {me['display_name']} ({me['id']})")

    first = sp.current_user_saved_tracks(limit=1)
    total = first["total"]
    print(f"Total liked songs: {total}")

    fetched = 0
    inserted = 0
    artist_seen: set[str] = set()

    offset = 0
    page_size = 50

    while offset < total:
        resp = sp.current_user_saved_tracks(limit=page_size, offset=offset)
        items = resp["items"]
        if not items:
            break

        for it in items:
            t = it.get("track")
            if t is None or t.get("id") is None:
                continue

            track_id = t["id"]
            cur.execute(
                """
                INSERT OR REPLACE INTO tracks
                (id, name, album_id, album_name, album_release, duration_ms,
                 popularity, explicit, preview_url, isrc, added_at, raw_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    track_id,
                    t.get("name"),
                    (t.get("album") or {}).get("id"),
                    (t.get("album") or {}).get("name"),
                    (t.get("album") or {}).get("release_date"),
                    t.get("duration_ms"),
                    t.get("popularity"),
                    1 if t.get("explicit") else 0,
                    t.get("preview_url"),
                    (t.get("external_ids") or {}).get("isrc"),
                    it.get("added_at"),
                    json.dumps(t),
                ),
            )
            inserted += 1

            for pos, a in enumerate(t.get("artists") or []):
                aid = a.get("id")
                if not aid:
                    continue
                if aid not in artist_seen:
                    cur.execute(
                        "INSERT OR IGNORE INTO artists (id, name) VALUES (?, ?)",
                        (aid, a.get("name")),
                    )
                    artist_seen.add(aid)
                cur.execute(
                    """
                    INSERT OR REPLACE INTO track_artists (track_id, artist_id, position)
                    VALUES (?, ?, ?)
                    """,
                    (track_id, aid, pos),
                )

        fetched += len(items)
        conn.commit()
        print(f"  pulled {fetched}/{total}  (offset {offset})")

        offset += page_size
        time.sleep(0.05)  # be polite to the API

    conn.close()
    print(f"\nDone. {inserted} tracks written to library.db")


if __name__ == "__main__":
    pull_liked()
