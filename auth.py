import os
from pathlib import Path
from dotenv import load_dotenv
from spotipy import Spotify
from spotipy.oauth2 import SpotifyOAuth

load_dotenv()

SCOPES = " ".join([
    "user-library-read",
    "user-top-read",
    "user-read-recently-played",
    "playlist-read-private",
    "playlist-read-collaborative",
    "user-read-playback-state",
    "user-modify-playback-state",
    "user-read-currently-playing",
])

DATA_DIR = Path(os.environ.get("DATA_DIR", Path(__file__).parent))
CACHE_PATH = str(DATA_DIR / ".cache")


def make_oauth(open_browser: bool = False) -> SpotifyOAuth:
    return SpotifyOAuth(
        scope=SCOPES,
        cache_path=CACHE_PATH,
        open_browser=open_browser,
    )


def get_client() -> Spotify:
    return Spotify(auth_manager=make_oauth(open_browser=True))


def has_cached_token() -> bool:
    """True if a refresh-eligible token is cached on disk."""
    if not Path(CACHE_PATH).exists():
        return False
    try:
        oauth = make_oauth(open_browser=False)
        token = oauth.get_cached_token()
        return token is not None
    except Exception:
        return False
