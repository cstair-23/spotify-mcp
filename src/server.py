#!/usr/bin/env python3
"""
Spotify MCP Server

A Model Context Protocol server that connects Spotify accounts to Claude,
enabling natural language conversations about music data and playlist management.
"""
import os
import sys
from typing import Any

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import auth
from auth.spotify_auth import get_authenticated_client

# Initialize FastMCP server
mcp = FastMCP("Spotify MCP Server")

# Global Spotify client (will be initialized on first use)
_spotify_client = None


def get_spotify_client():
    """Get or create the Spotify client singleton."""
    global _spotify_client
    if _spotify_client is None:
        _spotify_client = get_authenticated_client()
    return _spotify_client


# ============================================================================
# TOOLS: User Data
# ============================================================================

@mcp.tool()
def get_top_tracks(
    time_range: str = "medium_term",
    limit: int = 10
) -> dict[str, Any]:
    """
    Get user's top tracks.

    Args:
        time_range: Time period - "short_term" (4 weeks), "medium_term" (6 months),
                   "long_term" (all time). Default: "medium_term"
        limit: Number of tracks to return (1-50). Default: 10

    Returns:
        Dictionary containing top tracks with artist, album, and popularity info
    """
    sp = get_spotify_client()
    results = sp.current_user_top_tracks(time_range=time_range, limit=limit)

    tracks = []
    for item in results['items']:
        tracks.append({
            'name': item['name'],
            'artists': [artist['name'] for artist in item['artists']],
            'album': item['album']['name'],
            'popularity': item['popularity'],
            'uri': item['uri'],
            'id': item['id']
        })

    return {
        'time_range': time_range,
        'total': len(tracks),
        'tracks': tracks
    }


@mcp.tool()
def get_top_artists(
    time_range: str = "medium_term",
    limit: int = 10
) -> dict[str, Any]:
    """
    Get user's top artists.

    Args:
        time_range: Time period - "short_term" (4 weeks), "medium_term" (6 months),
                   "long_term" (all time). Default: "medium_term"
        limit: Number of artists to return (1-50). Default: 10

    Returns:
        Dictionary containing top artists with genres and popularity info
    """
    sp = get_spotify_client()
    results = sp.current_user_top_artists(time_range=time_range, limit=limit)

    artists = []
    for item in results['items']:
        artists.append({
            'name': item['name'],
            'genres': item['genres'],
            'popularity': item['popularity'],
            'uri': item['uri'],
            'id': item['id']
        })

    return {
        'time_range': time_range,
        'total': len(artists),
        'artists': artists
    }


@mcp.tool()
def get_recently_played(limit: int = 20) -> dict[str, Any]:
    """
    Get user's recently played tracks.

    Args:
        limit: Number of tracks to return (1-50). Default: 20

    Returns:
        Dictionary containing recently played tracks with play timestamps
    """
    sp = get_spotify_client()
    results = sp.current_user_recently_played(limit=limit)

    tracks = []
    for item in results['items']:
        track = item['track']
        tracks.append({
            'name': track['name'],
            'artists': [artist['name'] for artist in track['artists']],
            'album': track['album']['name'],
            'played_at': item['played_at'],
            'uri': track['uri'],
            'id': track['id']
        })

    return {
        'total': len(tracks),
        'tracks': tracks
    }


@mcp.tool()
def get_current_playback() -> dict[str, Any]:
    """
    Get current playback state and currently playing track.

    Returns:
        Dictionary containing current playback info (track, device, progress, etc.)
        or None if nothing is playing
    """
    sp = get_spotify_client()
    playback = sp.current_playback()

    if not playback or not playback.get('item'):
        return {'playing': False, 'message': 'Nothing currently playing'}

    track = playback['item']
    return {
        'playing': playback['is_playing'],
        'track': {
            'name': track['name'],
            'artists': [artist['name'] for artist in track['artists']],
            'album': track['album']['name'],
            'uri': track['uri'],
            'id': track['id']
        },
        'progress_ms': playback['progress_ms'],
        'duration_ms': track['duration_ms'],
        'device': {
            'name': playback['device']['name'],
            'type': playback['device']['type'],
            'volume': playback['device']['volume_percent']
        },
        'shuffle': playback['shuffle_state'],
        'repeat': playback['repeat_state']
    }


@mcp.tool()
def get_saved_tracks(limit: int = 20, offset: int = 0) -> dict[str, Any]:
    """
    Get user's saved (liked) tracks.

    Args:
        limit: Number of tracks to return (1-50). Default: 20
        offset: Index of first track to return. Default: 0

    Returns:
        Dictionary containing saved tracks with added timestamps
    """
    sp = get_spotify_client()
    results = sp.current_user_saved_tracks(limit=limit, offset=offset)

    tracks = []
    for item in results['items']:
        track = item['track']
        tracks.append({
            'name': track['name'],
            'artists': [artist['name'] for artist in track['artists']],
            'album': track['album']['name'],
            'added_at': item['added_at'],
            'uri': track['uri'],
            'id': track['id']
        })

    return {
        'total': results['total'],
        'limit': limit,
        'offset': offset,
        'tracks': tracks
    }


# ============================================================================
# TOOLS: Playlist Management
# ============================================================================

@mcp.tool()
def get_playlists(limit: int = 20, offset: int = 0) -> dict[str, Any]:
    """
    Get user's playlists.

    Args:
        limit: Number of playlists to return (1-50). Default: 20
        offset: Index of first playlist to return. Default: 0

    Returns:
        Dictionary containing user's playlists
    """
    sp = get_spotify_client()
    results = sp.current_user_playlists(limit=limit, offset=offset)

    playlists = []
    for item in results['items']:
        playlists.append({
            'name': item['name'],
            'description': item['description'],
            'public': item['public'],
            'tracks_total': item['tracks']['total'],
            'uri': item['uri'],
            'id': item['id']
        })

    return {
        'total': results['total'],
        'limit': limit,
        'offset': offset,
        'playlists': playlists
    }


@mcp.tool()
def get_playlist_tracks(playlist_id: str, limit: int = 100) -> dict[str, Any]:
    """
    Get tracks from a specific playlist.

    Args:
        playlist_id: Spotify playlist ID or URI
        limit: Number of tracks to return (1-100). Default: 100

    Returns:
        Dictionary containing playlist info and tracks
    """
    sp = get_spotify_client()

    # Get playlist info
    playlist = sp.playlist(playlist_id)

    # Get tracks
    results = sp.playlist_tracks(playlist_id, limit=limit)

    tracks = []
    for item in results['items']:
        if item['track']:  # Some tracks might be None
            track = item['track']
            tracks.append({
                'name': track['name'],
                'artists': [artist['name'] for artist in track['artists']],
                'album': track['album']['name'],
                'added_at': item['added_at'],
                'uri': track['uri'],
                'id': track['id']
            })

    return {
        'playlist': {
            'name': playlist['name'],
            'description': playlist['description'],
            'owner': playlist['owner']['display_name'],
            'public': playlist['public'],
            'id': playlist['id']
        },
        'total_tracks': playlist['tracks']['total'],
        'tracks': tracks
    }


@mcp.tool()
def create_playlist(
    name: str,
    description: str = "",
    public: bool = True
) -> dict[str, Any]:
    """
    Create a new playlist for the user.

    Args:
        name: Name of the playlist
        description: Description of the playlist. Default: ""
        public: Whether the playlist is public. Default: True

    Returns:
        Dictionary containing the created playlist info
    """
    sp = get_spotify_client()
    user_id = sp.current_user()['id']

    playlist = sp.user_playlist_create(
        user=user_id,
        name=name,
        public=public,
        description=description
    )

    return {
        'success': True,
        'playlist': {
            'name': playlist['name'],
            'description': playlist['description'],
            'public': playlist['public'],
            'uri': playlist['uri'],
            'id': playlist['id'],
            'url': playlist['external_urls']['spotify']
        }
    }


@mcp.tool()
def add_to_playlist(playlist_id: str, track_uris: list[str]) -> dict[str, Any]:
    """
    Add tracks to a playlist.

    Args:
        playlist_id: Spotify playlist ID or URI
        track_uris: List of Spotify track URIs to add

    Returns:
        Dictionary containing success status and snapshot ID
    """
    sp = get_spotify_client()

    result = sp.playlist_add_items(playlist_id, track_uris)

    return {
        'success': True,
        'tracks_added': len(track_uris),
        'snapshot_id': result['snapshot_id']
    }


@mcp.tool()
def remove_from_playlist(playlist_id: str, track_uris: list[str]) -> dict[str, Any]:
    """
    Remove tracks from a playlist.

    Args:
        playlist_id: Spotify playlist ID or URI
        track_uris: List of Spotify track URIs to remove

    Returns:
        Dictionary containing success status and snapshot ID
    """
    sp = get_spotify_client()

    result = sp.playlist_remove_all_occurrences_of_items(playlist_id, track_uris)

    return {
        'success': True,
        'tracks_removed': len(track_uris),
        'snapshot_id': result['snapshot_id']
    }


@mcp.tool()
def update_playlist(
    playlist_id: str,
    name: str | None = None,
    description: str | None = None,
    public: bool | None = None
) -> dict[str, Any]:
    """
    Update playlist details.

    Args:
        playlist_id: Spotify playlist ID or URI
        name: New name for the playlist (optional)
        description: New description for the playlist (optional)
        public: New public/private status (optional)

    Returns:
        Dictionary containing success status
    """
    sp = get_spotify_client()

    # Build update parameters
    params = {}
    if name is not None:
        params['name'] = name
    if description is not None:
        params['description'] = description
    if public is not None:
        params['public'] = public

    sp.playlist_change_details(playlist_id, **params)

    return {
        'success': True,
        'playlist_id': playlist_id,
        'updated_fields': list(params.keys())
    }


# ============================================================================
# TOOLS: Search & Discovery
# ============================================================================

@mcp.tool()
def search(
    query: str,
    search_type: str = "track",
    limit: int = 10
) -> dict[str, Any]:
    """
    Search for tracks, artists, albums, or playlists.

    Args:
        query: Search query string
        search_type: Type to search for - "track", "artist", "album", or "playlist".
                    Can be comma-separated for multiple types. Default: "track"
        limit: Number of results to return per type (1-50). Default: 10

    Returns:
        Dictionary containing search results organized by type
    """
    sp = get_spotify_client()
    results = sp.search(q=query, type=search_type, limit=limit)

    output = {'query': query, 'results': {}}

    if 'tracks' in results:
        output['results']['tracks'] = [
            {
                'name': t['name'],
                'artists': [a['name'] for a in t['artists']],
                'album': t['album']['name'],
                'uri': t['uri'],
                'id': t['id']
            }
            for t in results['tracks']['items']
        ]

    if 'artists' in results:
        output['results']['artists'] = [
            {
                'name': a['name'],
                'genres': a['genres'],
                'popularity': a['popularity'],
                'uri': a['uri'],
                'id': a['id']
            }
            for a in results['artists']['items']
        ]

    if 'albums' in results:
        output['results']['albums'] = [
            {
                'name': a['name'],
                'artists': [artist['name'] for artist in a['artists']],
                'release_date': a['release_date'],
                'total_tracks': a['total_tracks'],
                'uri': a['uri'],
                'id': a['id']
            }
            for a in results['albums']['items']
        ]

    if 'playlists' in results:
        output['results']['playlists'] = [
            {
                'name': p['name'],
                'description': p['description'],
                'owner': p['owner']['display_name'],
                'tracks_total': p['tracks']['total'],
                'uri': p['uri'],
                'id': p['id']
            }
            for p in results['playlists']['items']
        ]

    return output


@mcp.tool()
def get_recommendations(
    seed_tracks: list[str] | None = None,
    seed_artists: list[str] | None = None,
    seed_genres: list[str] | None = None,
    limit: int = 20
) -> dict[str, Any]:
    """
    Get track recommendations based on seeds.

    Args:
        seed_tracks: List of track IDs for seeds (max 5 total seeds)
        seed_artists: List of artist IDs for seeds (max 5 total seeds)
        seed_genres: List of genre names for seeds (max 5 total seeds)
        limit: Number of recommendations to return (1-100). Default: 20

    Returns:
        Dictionary containing recommended tracks

    Note: Total seeds (tracks + artists + genres) must be 1-5
    """
    sp = get_spotify_client()

    # Ensure we have at least one seed
    if not any([seed_tracks, seed_artists, seed_genres]):
        return {'error': 'At least one seed (track, artist, or genre) is required'}

    results = sp.recommendations(
        seed_tracks=seed_tracks or [],
        seed_artists=seed_artists or [],
        seed_genres=seed_genres or [],
        limit=limit
    )

    tracks = []
    for track in results['tracks']:
        tracks.append({
            'name': track['name'],
            'artists': [artist['name'] for artist in track['artists']],
            'album': track['album']['name'],
            'popularity': track['popularity'],
            'uri': track['uri'],
            'id': track['id']
        })

    return {
        'total': len(tracks),
        'seeds_used': {
            'tracks': seed_tracks or [],
            'artists': seed_artists or [],
            'genres': seed_genres or []
        },
        'recommendations': tracks
    }


@mcp.tool()
def get_artist_details(artist_id: str) -> dict[str, Any]:
    """
    Get detailed information about an artist.

    Args:
        artist_id: Spotify artist ID or URI

    Returns:
        Dictionary containing detailed artist information
    """
    sp = get_spotify_client()
    artist = sp.artist(artist_id)

    return {
        'name': artist['name'],
        'genres': artist['genres'],
        'popularity': artist['popularity'],
        'followers': artist['followers']['total'],
        'uri': artist['uri'],
        'id': artist['id'],
        'url': artist['external_urls']['spotify']
    }


@mcp.tool()
def get_album_details(album_id: str) -> dict[str, Any]:
    """
    Get detailed information about an album.

    Args:
        album_id: Spotify album ID or URI

    Returns:
        Dictionary containing detailed album information including tracks
    """
    sp = get_spotify_client()
    album = sp.album(album_id)

    tracks = []
    for track in album['tracks']['items']:
        tracks.append({
            'name': track['name'],
            'track_number': track['track_number'],
            'duration_ms': track['duration_ms'],
            'uri': track['uri'],
            'id': track['id']
        })

    return {
        'name': album['name'],
        'artists': [artist['name'] for artist in album['artists']],
        'release_date': album['release_date'],
        'total_tracks': album['total_tracks'],
        'genres': album.get('genres', []),
        'popularity': album['popularity'],
        'label': album['label'],
        'uri': album['uri'],
        'id': album['id'],
        'url': album['external_urls']['spotify'],
        'tracks': tracks
    }


@mcp.tool()
def get_track_details(track_id: str) -> dict[str, Any]:
    """
    Get detailed information about a track.

    Args:
        track_id: Spotify track ID or URI

    Returns:
        Dictionary containing detailed track information
    """
    sp = get_spotify_client()
    track = sp.track(track_id)

    return {
        'name': track['name'],
        'artists': [artist['name'] for artist in track['artists']],
        'album': track['album']['name'],
        'duration_ms': track['duration_ms'],
        'popularity': track['popularity'],
        'explicit': track['explicit'],
        'track_number': track['track_number'],
        'disc_number': track['disc_number'],
        'uri': track['uri'],
        'id': track['id'],
        'url': track['external_urls']['spotify']
    }


# ============================================================================
# RESOURCES
# ============================================================================

@mcp.resource("spotify://profile")
def get_user_profile() -> str:
    """Get the current user's Spotify profile information."""
    sp = get_spotify_client()
    user = sp.current_user()

    profile_info = f"""Spotify User Profile:
- Display Name: {user.get('display_name', 'N/A')}
- Email: {user.get('email', 'N/A')}
- Country: {user.get('country', 'N/A')}
- Followers: {user.get('followers', {}).get('total', 0)}
- Account Type: {user.get('product', 'N/A')}
- User ID: {user['id']}
- Profile URL: {user['external_urls']['spotify']}
"""
    return profile_info


@mcp.resource("spotify://library/stats")
def get_library_stats() -> str:
    """Get statistics about the user's Spotify library."""
    sp = get_spotify_client()

    # Get counts
    saved_tracks = sp.current_user_saved_tracks(limit=1)
    playlists = sp.current_user_playlists(limit=1)

    stats = f"""Spotify Library Statistics:
- Total Saved Tracks: {saved_tracks['total']}
- Total Playlists: {playlists['total']}
"""
    return stats


# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
