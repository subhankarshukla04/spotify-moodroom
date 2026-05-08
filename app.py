"""Mood UI — click a mood, music plays on your active Spotify device."""
from flask import Flask, render_template, jsonify
from moods import MOODS, MOOD_LABELS, CONFIRMED, SAFE_SIDE, DISCOVERY_POOL
from spotify_player import play_mood, now_playing
import mood_state

app = Flask(__name__)


@app.route("/")
def index():
    counts = {}
    for k in MOOD_LABELS:
        eff_conf, eff_safe = mood_state.effective_pools(
            k, CONFIRMED.get(k, []), SAFE_SIDE.get(k, [])
        )
        legacy_n = len(MOODS.get(k, []))
        disc_n = len(mood_state.fresh_discoveries(k, DISCOVERY_POOL.get(k, [])))
        counts[k] = {
            "confirmed": len(eff_conf),
            "safe": len(eff_safe),
            "legacy": legacy_n,
            "discoveries": disc_n,
            "sampled": len(eff_conf) > 0 or len(eff_safe) > 0,
        }
    active = mood_state.get_active_mood()
    return render_template("index.html", moods=MOOD_LABELS, counts=counts, active=active)


@app.route("/play/<mood>", methods=["POST"])
def play(mood: str):
    return jsonify(play_mood(mood))


@app.route("/stop", methods=["POST"])
def stop():
    mood_state.set_active_mood(None)
    return jsonify({"ok": True, "active": None})


@app.route("/state")
def state():
    return jsonify(mood_state.load())


@app.route("/now")
def now():
    return jsonify(now_playing())


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=7777, debug=False)
