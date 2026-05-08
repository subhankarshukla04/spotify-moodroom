import os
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


def get_client() -> Spotify:
    return Spotify(
        auth_manager=SpotifyOAuth(
            scope=SCOPES,
            cache_path=".cache",
            open_browser=True,
        )
    )
