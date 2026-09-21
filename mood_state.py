"""Runtime overlay on top of moods.py.

Tracks skip counts, demotions, removals, discovery promotions, and active mood.
moods.py stays untouched; mutations land in state.json.
"""
import json
import os
import threading
import time as _time
from pathlib import Path

DATA_DIR = Path(os.environ.get("DATA_DIR", Path(__file__).parent))
STATE_PATH = DATA_DIR / "state.json"
_lock = threading.Lock()


def _default() -> dict:
    return {
        "skip_counts": {},      # "mood::name::artist" -> int
        "demoted": {},          # mood -> [[name, artist], ...]  confirmed→safe
        "removed": {},          # mood -> [[name, artist], ...]  gone from all pools
        "promoted_safe": {},    # mood -> [[name, artist], ...]  discoveries that survived
        "active_mood": None,
        "events": [],           # ring buffer of recent mutations for the UI ticker
    }


def _add_event(state: dict, kind: str, mood: str, name: str, artist: str, **extra) -> None:
    evt = {"kind": kind, "mood": mood, "name": name, "artist": artist, "ts": _time.time()}
    evt.update(extra)
    state.setdefault("events", []).append(evt)
    state["events"] = state["events"][-20:]


def load() -> dict:
    if not STATE_PATH.exists():
        return _default()
    try:
        data = json.loads(STATE_PATH.read_text())
    except Exception:
        return _default()
    for k, v in _default().items():
        data.setdefault(k, v)
    return data


def save(state: dict) -> None:
    with _lock:
        STATE_PATH.write_text(json.dumps(state, indent=2))


def _key(mood: str, name: str, artist: str) -> str:
    return f"{mood}::{name}::{artist}"


def record_skip(mood: str, name: str, artist: str, bucket: str,
                at_ms: int = 0, dur_ms: int = 0) -> str:
    """bucket: 'confirmed' | 'safe' | 'discovery'. Returns 'demoted' | 'removed'."""
    state = load()
    k = _key(mood, name, artist)
    state["skip_counts"][k] = state["skip_counts"].get(k, 0) + 1
    n = state["skip_counts"][k]
    pair = [name, artist]

    if bucket in ("discovery", "safe"):
        state["removed"].setdefault(mood, [])
        if pair not in state["removed"][mood]:
            state["removed"][mood].append(pair)
        action = "removed"
        to_state = "removed"
    elif n == 1:
        state["demoted"].setdefault(mood, [])
        if pair not in state["demoted"][mood]:
            state["demoted"][mood].append(pair)
        action = "demoted"
        to_state = "safe_side"
    else:
        state["removed"].setdefault(mood, [])
        if pair not in state["removed"][mood]:
            state["removed"][mood].append(pair)
        action = "removed"
        to_state = "removed"
    _add_event(
        state, action, mood, name, artist,
        at_ms=int(at_ms), dur_ms=int(dur_ms),
        from_bucket=bucket, skip_count=n, to_state=to_state,
    )
    save(state)
    return action


def skip_count_for(mood: str, name: str, artist: str) -> int:
    """How many fast-skips this track has accrued in this mood."""
    state = load()
    return state["skip_counts"].get(_key(mood, name, artist), 0)


def promote_discovery(mood: str, name: str, artist: str) -> None:
    state = load()
    state["promoted_safe"].setdefault(mood, [])
    pair = [name, artist]
    if pair not in state["promoted_safe"][mood]:
        state["promoted_safe"][mood].append(pair)
        _add_event(state, "promoted", mood, name, artist)
        save(state)


def get_active_mood() -> str | None:
    return load()["active_mood"]


def set_active_mood(mood: str | None) -> None:
    state = load()
    state["active_mood"] = mood
    save(state)


def effective_pools(mood: str, confirmed: list, safe: list) -> tuple[list, list]:
    state = load()
    demoted = {tuple(p) for p in state["demoted"].get(mood, [])}
    removed = {tuple(p) for p in state["removed"].get(mood, [])}
    promoted = [tuple(p) for p in state["promoted_safe"].get(mood, [])]

    eff_confirmed = [t for t in confirmed if t not in demoted and t not in removed]
    eff_safe = [t for t in safe if t not in removed]
    seen = set(eff_safe)
    for t in demoted:
        if t not in removed and t not in seen:
            eff_safe.append(t); seen.add(t)
    for t in promoted:
        if t not in removed and t not in seen:
            eff_safe.append(t); seen.add(t)
    return eff_confirmed, eff_safe


def fresh_discoveries(mood: str, pool: list) -> list:
    state = load()
    used = {tuple(p) for p in state["promoted_safe"].get(mood, [])}
    used.update({tuple(p) for p in state["removed"].get(mood, [])})
    return [t for t in pool if t not in used]
