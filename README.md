# spotify-moodroom

A personal Spotify mood player. Click a vibe — music auto-queues, learns from your skips, and surfaces fresh tracks against a curated taste.

Not a Spotify recommender. Spotify's algorithm is a collaborative filter that pushes you toward the centroid of people who listen like you. This pulls in the opposite direction: a hand-curated lane (built conversationally with an LLM that knows your taste), mined against your existing library, then sampled with weighted randomness so each click is fresh.

---

## What's in the box

Three calibrated **moods**, each its own visual lane:

| Mood             | Vibe                                | Pool size        |
|------------------|-------------------------------------|------------------|
| Late Night       | OVO atmospheric / hook-driven       | 65 saved · 25 pool · 23 fresh |
| Throwback Pop    | 2010 Canadian radio / dance-pop     | 0 saved · 47 pool · 26 fresh  |
| House            | Keinemusik / afro-melodic           | 0 saved · 0 pool · 10 fresh   |

Click one. Music starts. Tab can be closed.

---

## What makes it different from a playlist

A static Spotify playlist on shuffle gets you ~80% of the way here. The remaining 20% is what makes it interesting:

- **Skip = demote.** Skip a track in <30 seconds and it auto-moves from the `CONFIRMED` pool to `SAFE_SIDE`, or from `SAFE_SIDE` to `removed`. Skip again, gone forever. The system learns from playing, not from conversation.
- **Discovery slot.** Each batch of 10 reserves 1 slot for a brand-new track from the `DISCOVERY_POOL` (curated picks not yet in the active pools). Survive a full play → auto-promotes to `SAFE_SIDE`. Skip → never seen again. The pool grows itself.
- **Auto-queue.** When a song completes, the background loop fires `add_to_queue` with 1 fresh track. Queue stays continuously alive. No more reaching for the laptop when the playlist runs out.
- **Library mining.** On Late Night, 45 of the 65 `CONFIRMED` tracks were mined from the user's existing 246 likes — an LLM scanned the library and pulled in-lane matches. Spotify's algorithm wouldn't bias a vibe playlist toward "stuff you already own".
- **Cinematic UI.** Three distinct mood palettes. Animated aurora gradients drift in the background. Album art fades in behind the manifest. JetBrains Mono telemetry with a live event ticker.

---

## Architecture

```
┌─ user clicks mood ─────────────────────────────────────────────┐
│                                                                 │
│  app.py /play/<mood>  →  spotify_player.play_mood()             │
│                              │                                   │
│                              ├─ sample_batch()                  │
│                              │     5 confirmed + 4 safe + 1 disc │
│                              │     (filtered through state.json) │
│                              │                                   │
│                              ├─ resolve picks → Spotify search   │
│                              │                                   │
│                              ├─ start_playback(track 1)          │
│                              ├─ add_to_queue(tracks 2-10)        │
│                              │                                   │
│                              └─ set active_mood, start loop      │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘

┌─ background loop (daemon thread) ──────────────────────────────┐
│                                                                 │
│  every 6s:                                                      │
│    poll current_playback()                                      │
│    if track_id changed since last poll:                         │
│      ├─ classify previous track (skip / natural completion)     │
│      │     skip <30s    → mood_state.record_skip()              │
│      │     natural end  → if discovery, promote_discovery()     │
│      │                                                          │
│      └─ add_to_queue(1 new track)  ← sole top-up trigger        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Data layout

**`moods.py`** — seed data. Three dicts: `CONFIRMED`, `SAFE_SIDE`, `DISCOVERY_POOL`, plus a v1 fallback `MOODS` for uncalibrated lanes.

**`state.json`** — runtime overlay. Tracks `skip_counts`, `demoted`, `removed`, `promoted_safe`, `active_mood`, and a ring buffer of `events` for the UI ticker. Mutations land here, never in `moods.py`. The seed stays clean.

**`mood_state.effective_pools(mood, ...)`** — applies the overlay: subtract removals, move demoted from confirmed → safe, append promoted discoveries. Sampler always operates on the effective pools.

### The sampler (`sample_batch`)

```python
batch = (
    5 from CONFIRMED  +    # validated hits
    4 from SAFE_SIDE  +    # curated unverified
    1 from DISCOVERY       # fresh pick, not yet in pools
)  shuffle → return 10
```

Pools that fall short backfill from each other. Discovery pool runs down as picks get promoted or removed.

---

## Stack

- **Backend** — Flask + Spotipy (Python 3.10+)
- **Frontend** — Tailwind via CDN, vanilla JS, HTMX-free (just `fetch`)
- **Storage** — SQLite for the 246-track library snapshot, JSON for runtime state
- **Auth** — Spotify OAuth via Spotipy (`SpotifyOAuth`, scopes for playback + library read)
- **Fonts** — Fraunces (display serif), Geist (body), JetBrains Mono (telemetry)

No build step. No bundler. Just `python app.py`.

---

## Setup

### 1. Spotify app credentials

Create a Spotify app at https://developer.spotify.com/dashboard. Add `http://127.0.0.1:8888/callback` as a redirect URI.

### 2. Local config

```bash
git clone https://github.com/subhankarshukla04/spotify-moodroom.git
cd spotify-moodroom
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Create `.env`:

```
SPOTIPY_CLIENT_ID=your_client_id
SPOTIPY_CLIENT_SECRET=your_client_secret
SPOTIPY_REDIRECT_URI=http://127.0.0.1:8888/callback
```

### 3. Pull your library (one time)

```bash
python pull_liked.py
```

This pulls all your liked tracks into `library.db` so the LLM-curated lanes can be mined against your actual taste.

### 4. Run

```bash
python app.py
```

Open `http://127.0.0.1:7777`. Spotify must be open and active on a device (laptop, phone, etc.) — the player uses Spotify Connect to control playback there.

---

## Calibration

The pools in `moods.py` are seeded for one user (Subhankar). To make this yours, you'd:

1. Replace `CONFIRMED`, `SAFE_SIDE`, `DISCOVERY_POOL`, and `MOOD_LABELS` with your own lanes.
2. Click play on a mood. Skip whatever doesn't fit. The system auto-demotes / removes them via `state.json`.
3. Fresh discoveries that survive a full play auto-promote into `SAFE_SIDE`.
4. After a few sessions, your `state.json` becomes the authoritative taste model — `moods.py` is just the seed.

Or rip the whole calibration system out and just use it as a styled three-button auto-queue UI. Up to you.

---

## Endpoints

| Route               | Method | Purpose                                                |
|---------------------|--------|--------------------------------------------------------|
| `/`                 | GET    | The UI                                                 |
| `/play/<mood>`      | POST   | Resolve 10 tracks, start playback, register active mood |
| `/now`              | GET    | Currently playing track + album art + upcoming queue    |
| `/state`            | GET    | Full `state.json` — overlay + events                   |
| `/stop`             | POST   | Clear active mood, halt the auto-queue loop            |

---

## Notes / known things

- **Port 7777**, not 5000 or 5050 — macOS AirPlay hijacks both of those.
- **Spotify queue API is unreliable**, intentionally not used as a top-up signal. Track-change events drive everything; queue endpoint is for display only.
- **Premium required.** Spotify Connect playback control is a Premium-only API.
- **Audio Features API and Recommendations API** — both deprecated by Spotify (Nov 2024). This project intentionally doesn't use them. Curation is LLM-knowledge + library mining, not algorithmic.

---

## License

MIT. Built for personal use; do whatever you want with it.
