"""Search + playback + auto-queue background loop.

Three jobs:
1. play_mood() — initial 10-track batch via start_playback.
2. Background loop — polls Spotify every 8s, tops up queue when low,
   detects skips (<30s) and promotes/demotes/removes via mood_state.
3. Discovery slot — 1 of every 10 picks is a fresh DISCOVERY_POOL track;
   surviving a full play auto-promotes it to SAFE_SIDE.
"""
import random
import threading
import time
from collections import deque
from typing import Optional

from auth import get_client
from moods import CONFIRMED, SAFE_SIDE, MOODS, DISCOVERY_POOL
import mood_state


# track_id -> {name, artist, mood, bucket}.  Maps Spotify IDs back to our pool entries.
_queued: dict[str, dict] = {}
_queued_lock = threading.Lock()

# Rolling window of recently-queued (name, artist) tuples.  Used to prevent
# the sampler from picking a track that just played or that's currently in the
# upcoming queue.  Maxlen 15 = roughly one batch deep.
_recent_queued: deque = deque(maxlen=15)
_recent_lock = threading.Lock()

_loop_started = False
_last_poll = {"track_id": None, "progress_ms": 0, "duration_ms": 0}


def _remember_queued(name: str, artist: str) -> None:
    with _recent_lock:
        _recent_queued.append((name, artist))


def _recent_set() -> set:
    with _recent_lock:
        return set(_recent_queued)


def find_active_device(sp) -> Optional[dict]:
    devices = sp.devices().get("devices", [])
    if not devices:
        return None
    for d in devices:
        if d.get("is_active"):
            return d
    return devices[0]


def search_track(sp, name: str, artist: str) -> Optional[dict]:
    q = f'track:"{name}" artist:"{artist}"'
    res = sp.search(q=q, type="track", limit=1)
    items = res.get("tracks", {}).get("items", [])
    if items:
        return items[0]
    res = sp.search(q=f"{name} {artist}", type="track", limit=5)
    items = res.get("tracks", {}).get("items", [])
    return items[0] if items else None


def sample_batch(mood: str, k: int = 10, n_confirmed: int = 5, n_discovery: int = 1,
                 exclude: Optional[set] = None) -> list[tuple[str, str, str]]:
    """Returns [(name, artist, bucket)] where bucket ∈ {'confirmed', 'safe', 'discovery'}.

    `exclude`: set of (name, artist) tuples to filter out. Used by the top-up
    loop to prevent immediate repeats of tracks that just played or are in the
    upcoming queue.
    """
    exclude = exclude or set()
    confirmed_static = CONFIRMED.get(mood, [])
    safe_static = SAFE_SIDE.get(mood, [])
    confirmed, safe = mood_state.effective_pools(mood, confirmed_static, safe_static)
    discoveries = mood_state.fresh_discoveries(mood, DISCOVERY_POOL.get(mood, []))

    if exclude:
        confirmed = [t for t in confirmed if t not in exclude]
        safe = [t for t in safe if t not in exclude]
        discoveries = [t for t in discoveries if t not in exclude]

    take_disc = min(n_discovery, len(discoveries))
    take_conf = min(n_confirmed, len(confirmed))
    take_safe = min(k - take_disc - take_conf, len(safe))

    short = k - take_disc - take_conf - take_safe
    if short > 0:
        extra = min(short, len(confirmed) - take_conf)
        take_conf += extra
        short -= extra
    if short > 0:
        extra = min(short, len(safe) - take_safe)
        take_safe += extra
        short -= extra

    picks: list[tuple[str, str, str]] = []
    if take_conf:
        picks += [(n, a, "confirmed") for n, a in random.sample(confirmed, take_conf)]
    if take_safe:
        picks += [(n, a, "safe") for n, a in random.sample(safe, take_safe)]
    if take_disc:
        picks += [(n, a, "discovery") for n, a in random.sample(discoveries, take_disc)]
    random.shuffle(picks)
    return picks


def _resolve_picks(sp, picks: list[tuple[str, str, str]], mood: str) -> tuple[list[dict], list[str]]:
    tracks: list[dict] = []
    buckets: list[str] = []
    for name, artist, bucket in picks:
        t = search_track(sp, name, artist)
        if not t:
            continue
        tracks.append(t)
        buckets.append(bucket)
        with _queued_lock:
            _queued[t["id"]] = {"name": name, "artist": artist, "mood": mood, "bucket": bucket}
        _remember_queued(name, artist)
    return tracks, buckets


def play_mood(mood_key: str) -> dict:
    sp = get_client()

    if CONFIRMED.get(mood_key) or SAFE_SIDE.get(mood_key):
        picks = sample_batch(mood_key, k=10, n_confirmed=5, n_discovery=1)
    else:
        legacy = MOODS.get(mood_key, [])
        if not legacy:
            return {"ok": False, "error": f"unknown mood: {mood_key}"}
        picks = [(n, a, "safe") for n, a in legacy]

    device = find_active_device(sp)
    if not device:
        return {"ok": False, "error": "no Spotify device active — open Spotify on your laptop/phone"}

    tracks, buckets = _resolve_picks(sp, picks, mood_key)
    if not tracks:
        return {"ok": False, "error": "no tracks resolved"}

    # Start track 1, then queue the rest. Avoids the dead-end at last-uri and
    # makes sp.queue() report upcoming reliably for the background loop.
    sp.start_playback(device_id=device["id"], uris=[tracks[0]["uri"]])
    for t in tracks[1:]:
        try:
            sp.add_to_queue(uri=t["uri"], device_id=device["id"])
        except Exception as e:
            print(f"[play_mood] add_to_queue failed for {t.get('name')}: {e}")

    mood_state.set_active_mood(mood_key)
    _ensure_loop_running()

    return {
        "ok": True,
        "device": device["name"],
        "mood": mood_key,
        "tracks": [
            {
                "name": t["name"],
                "artist": ", ".join(a["name"] for a in t["artists"]),
                "popularity": t.get("popularity"),
                "url": t["external_urls"]["spotify"],
                "is_discovery": (b == "discovery"),
            }
            for t, b in zip(tracks, buckets)
        ],
    }


def _topup_queue(sp, mood: str, device_id: str, n: int = 10) -> int:
    # Exclude anything we've queued in the last 15 picks (incl. current track).
    # Prevents back-to-back repeats when sampler RNG would otherwise re-pick.
    exclude = _recent_set()
    picks = sample_batch(
        mood, k=n,
        n_confirmed=max(1, n // 2),
        n_discovery=1 if n >= 5 else 0,
        exclude=exclude,
    )
    added = 0
    for name, artist, bucket in picks:
        t = search_track(sp, name, artist)
        if not t:
            continue
        try:
            sp.add_to_queue(uri=t["uri"], device_id=device_id)
            with _queued_lock:
                _queued[t["id"]] = {"name": name, "artist": artist, "mood": mood, "bucket": bucket}
            _remember_queued(name, artist)
            added += 1
        except Exception as e:
            print(f"[topup] add_to_queue failed for {name} — {artist}: {e}")
    return added


def _on_track_change(prev_id: str, prev_progress: int, prev_duration: int) -> None:
    with _queued_lock:
        info = _queued.get(prev_id)
    if not info:
        return  # not one of ours — Spotify autoplay or manual track

    natural = prev_duration > 0 and prev_progress >= prev_duration - 8000
    fast_skip = prev_progress < 30000 and not natural

    if fast_skip:
        action = mood_state.record_skip(
            info["mood"], info["name"], info["artist"], info["bucket"],
            at_ms=prev_progress, dur_ms=prev_duration,
        )
        print(f"[skip] {info['name']} — {info['artist']} ({info['bucket']}) at {prev_progress}ms → {action}")
    elif natural and info["bucket"] == "discovery":
        mood_state.promote_discovery(info["mood"], info["name"], info["artist"])
        print(f"[promote] discovery → safe: {info['name']} — {info['artist']}")


def _background_loop() -> None:
    """Top-up is purely event-driven: only fires when a song completes.

    Polls current_playback every 6s to *detect* track changes. The poll itself
    is not a trigger — it's a state check. Only a different track_id from the
    last poll fires the top-up. Tracks are 2-4 min, so we get 20-40 polls per
    track; a change can't be missed.
    """
    print("[loop] started", flush=True)
    sp = get_client()
    while True:
        try:
            mood = mood_state.get_active_mood()
            if not mood:
                time.sleep(6)
                continue

            playback = sp.current_playback()
            device_id = None
            track_changed = False

            if playback:
                item = playback.get("item") or {}
                track_id = item.get("id")
                progress_ms = playback.get("progress_ms") or 0
                duration_ms = item.get("duration_ms") or 0
                device_id = (playback.get("device") or {}).get("id")

                if _last_poll["track_id"] and track_id and track_id != _last_poll["track_id"]:
                    _on_track_change(_last_poll["track_id"], _last_poll["progress_ms"], _last_poll["duration_ms"])
                    track_changed = True
                if track_id:
                    _last_poll["track_id"] = track_id
                    _last_poll["progress_ms"] = progress_ms
                    _last_poll["duration_ms"] = duration_ms

            if not device_id:
                d = find_active_device(sp)
                device_id = d["id"] if d else None

            # Sole trigger: a song just completed. Top up so the queue stays alive.
            if track_changed and device_id:
                added = _topup_queue(sp, mood, device_id, n=1)
                print(f"[topup] song-complete → added {added} ({mood})", flush=True)

            time.sleep(6)
        except Exception as e:
            print(f"[loop] error: {e}", flush=True)
            time.sleep(12)


def _ensure_loop_running() -> None:
    global _loop_started
    if _loop_started:
        return
    t = threading.Thread(target=_background_loop, daemon=True)
    t.start()
    _loop_started = True


def now_playing() -> dict:
    sp = get_client()
    pb = sp.current_playback()
    if not pb or not pb.get("item"):
        return {"playing": False, "queue": []}
    item = pb["item"]
    images = (item.get("album") or {}).get("images") or []
    track_id = item.get("id")

    active_mood = mood_state.get_active_mood()

    queue_items: list[dict] = []
    try:
        q = sp.queue()
        upcoming = (q.get("queue") or [])[:15]
        with _queued_lock:
            for t in upcoming:
                tid = t.get("id")
                info = _queued.get(tid, {})
                queue_items.append({
                    "id": tid,
                    "name": t.get("name"),
                    "artist": ", ".join(a["name"] for a in t.get("artists", [])),
                    "url": (t.get("external_urls") or {}).get("spotify"),
                    "bucket": info.get("bucket"),  # 'confirmed' | 'safe' | 'discovery' | None (not from us)
                    "is_discovery": info.get("bucket") == "discovery",
                })
    except Exception as e:
        print(f"[now_playing] queue fetch failed: {e}", flush=True)

    with _queued_lock:
        cur_info = _queued.get(track_id, {})

    cur_bucket = cur_info.get("bucket")
    cur_skip_count = 0
    next_skip_action = None  # what would happen if user skips before 30s
    if cur_bucket and active_mood:
        cur_skip_count = mood_state.skip_count_for(active_mood, cur_info.get("name", ""), cur_info.get("artist", ""))
        if cur_bucket in ("safe", "discovery"):
            next_skip_action = "removed"
        elif cur_bucket == "confirmed":
            next_skip_action = "demoted" if cur_skip_count == 0 else "removed"

    return {
        "playing": pb.get("is_playing", False),
        "track_id": track_id,
        "name": item.get("name"),
        "artist": ", ".join(a["name"] for a in item.get("artists", [])),
        "album_image": images[0]["url"] if images else None,
        "progress_ms": pb.get("progress_ms"),
        "duration_ms": item.get("duration_ms"),
        "device": (pb.get("device") or {}).get("name"),
        "is_discovery": cur_bucket == "discovery",
        "bucket": cur_bucket,
        "skip_count": cur_skip_count,
        "next_skip_action": next_skip_action,
        "skip_threshold_ms": 30000,
        "queue": queue_items,
    }


# Auto-resume the loop if Flask restarted mid-session and active_mood is set.
if mood_state.get_active_mood():
    _ensure_loop_running()
