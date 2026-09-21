"""Mood UI — click a mood, music plays on your active Spotify device."""
import os
from flask import Flask, render_template, jsonify, redirect, request

from moods import MOODS, MOOD_LABELS, CONFIRMED, SAFE_SIDE, DISCOVERY_POOL
from spotify_player import play_mood, now_playing
from auth import has_cached_token, make_oauth
import mood_state

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.jinja_env.auto_reload = True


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
    authed = has_cached_token()
    return render_template(
        "index.html",
        moods=MOOD_LABELS,
        counts=counts,
        active=active,
        authed=authed,
    )


@app.route("/login")
def login():
    """Kick off Spotify OAuth — first-time setup on any deployment."""
    oauth = make_oauth(open_browser=False)
    return redirect(oauth.get_authorize_url())


@app.route("/callback")
def callback():
    """Spotify redirects here with ?code=… — exchange for token, cache it."""
    code = request.args.get("code")
    if not code:
        return "missing code", 400
    oauth = make_oauth(open_browser=False)
    oauth.get_access_token(code, as_dict=False, check_cache=False)
    return redirect("/")


@app.route("/play/<mood>", methods=["POST"])
def play(mood: str):
    if not has_cached_token():
        return jsonify({"ok": False, "error": "not logged in — visit /login"}), 401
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
    if not has_cached_token():
        return jsonify({"playing": False, "queue": [], "authed": False})
    return jsonify(now_playing())


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7777))
    host = os.environ.get("HOST", "127.0.0.1")
    app.run(host=host, port=port, debug=False)
