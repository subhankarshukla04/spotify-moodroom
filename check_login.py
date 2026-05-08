"""First-run sanity check: opens browser, confirms OAuth works, counts library size."""
from auth import get_client


def main():
    sp = get_client()
    me = sp.current_user()
    print(f"Logged in as: {me['display_name']} ({me['id']})")
    print(f"Country: {me.get('country')}  |  Followers: {me['followers']['total']}")

    saved = sp.current_user_saved_tracks(limit=1)
    total_saved = saved["total"]
    print(f"\nSaved tracks (Liked Songs): {total_saved}")

    playlists = sp.current_user_playlists(limit=50)
    print(f"Playlists (first page): {len(playlists['items'])} of {playlists['total']}")

    print("\nOAuth working. Ready to pull library.")


if __name__ == "__main__":
    main()
