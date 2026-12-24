# Spotify Moodroom

I wanted to press one button for a mood and have the right songs play, without building a playlist each time. Moodroom is a small page with six moods on it. You click one, it queues 10 songs on your Spotify and keeps adding more as you listen, and it learns from what you skip.

The six moods are Late Night, Throwback, House, Rage, Throwback Rap and After Hours.

There's a page about it with pictures here: [spotify-moodroom-site](https://github.com/subhankarshukla04/spotify-moodroom-site)

## How it picks songs

Each mood has three lists: songs I know I like, songs that are probably fine, and new ones to try. A click plays 5 from the first list, 4 from the second and 1 from the third, shuffled. After that it adds one song every time the track changes, and it won't repeat anything from the last 15 it queued.

It learns like this:

- If you skip a song you like in the first 30 seconds, it moves down to "probably fine". Skip it again and it's gone.
- If you skip a "probably fine" or new song that early, it's gone straight away.
- If you play a new song to the end, it moves up to "probably fine".

This is saved in `state.json`, so it remembers next time.

## Run it

You need Spotify Premium, because Spotify doesn't let apps control playback on free accounts.

1. Make an app at https://developer.spotify.com/dashboard and add `http://127.0.0.1:8888/callback` as a redirect URI.

2. Get the code:

```bash
git clone https://github.com/subhankarshukla04/spotify-moodroom.git
cd spotify-moodroom
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

3. Make a file called `.env` with the details from your Spotify app:

```
SPOTIPY_CLIENT_ID=your_client_id
SPOTIPY_CLIENT_SECRET=your_client_secret
SPOTIPY_REDIRECT_URI=http://127.0.0.1:8888/callback
```

4. Start it, with Spotify already open on your phone or laptop:

```bash
python app.py
```

Then open http://127.0.0.1:7777. If it says "no Spotify device active", play any song in Spotify for a second and try again.

## Make it yours

The songs in `moods.py` are my taste. Swap in your own songs for each mood and then just use it, because the skips do the rest. `python pull_liked.py` saves all your liked songs into `library.db`, which helps when you're choosing.

## Good to know

- It's built for one person. Anyone who can open the page controls your Spotify, so don't put it online without adding a login.
- It checks Spotify every 6 seconds, so a very quick skip can be missed.
- The `Dockerfile` and `fly.toml` are there if you want to run it on Fly.io.

## License

MIT
