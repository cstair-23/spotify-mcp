"""
Spotify OAuth authentication manager using Spotipy.
"""
import os
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def get_spotify_oauth() -> SpotifyOAuth:
    """
    Create and return a Spotify OAuth manager with all required scopes.

    Returns:
        SpotifyOAuth: Configured OAuth manager for Spotify authentication
    """
    # Define all scopes needed for the MCP tools
    scopes = [
        # User data
        "user-read-private",
        "user-read-email",
        "user-top-read",
        "user-read-recently-played",
        "user-library-read",
        "user-read-playback-state",

        # Playlist access
        "playlist-read-private",
        "playlist-read-collaborative",
        "playlist-modify-public",
        "playlist-modify-private",
    ]

    return SpotifyOAuth(
        client_id=os.getenv("SPOTIFY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
        redirect_uri=os.getenv("SPOTIFY_REDIRECT_URI"),
        scope=" ".join(scopes),
        cache_path=os.getenv("SPOTIFY_CACHE_PATH", ".spotify_cache"),
        open_browser=True,  # Automatically open browser for auth
    )


def get_authenticated_client():
    """
    Get an authenticated Spotipy client.

    Returns:
        spotipy.Spotify: Authenticated Spotify client
    """
    import spotipy

    auth_manager = get_spotify_oauth()
    return spotipy.Spotify(auth_manager=auth_manager)
