# Spotify MCP Server

A Model Context Protocol (MCP) server that connects your Spotify account to Claude, enabling natural language conversations about your music data and playlist management.

## Features

- Access your Spotify listening data (top tracks, artists, recently played)
- Create and manage playlists through natural language
- Search and discover music
- Get personalized recommendations
- View current playback status

## Setup

### 1. Prerequisites

- Python 3.9 or higher
- A Spotify account
- Spotify Developer App credentials

### 2. Create Spotify Developer App

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new app
3. Note your `Client ID` and `Client Secret`
4. Add `http://localhost:8888/callback` to Redirect URIs in app settings

### 3. Install Dependencies

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your Spotify credentials
```

### 5. Run the Server

```bash
python src/server.py
```

### 6. Configure Claude Desktop

Add to your Claude Desktop config file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "spotify": {
      "command": "python",
      "args": ["/absolute/path/to/spotify-mcp/src/server.py"],
      "env": {
        "SPOTIFY_CLIENT_ID": "your_client_id",
        "SPOTIFY_CLIENT_SECRET": "your_client_secret",
        "SPOTIFY_REDIRECT_URI": "http://localhost:8888/callback"
      }
    }
  }
}
```

## Usage Examples

Once connected to Claude Desktop:

- "What are my top 5 songs this month?"
- "Create a playlist called 'Workout Mix' with my most energetic tracks"
- "Show me my recently played songs"
- "Find me some jazz recommendations"
- "What am I listening to right now?"

## Project Structure

```
spotify-mcp-server/
├── src/
│   ├── server.py           # Main MCP server
│   ├── auth/               # Authentication modules
│   ├── spotify/            # Spotify API client
│   ├── tools/              # MCP tool implementations
│   ├── resources/          # MCP resources
│   └── utils/              # Utilities
├── .env                    # Environment variables (not committed)
├── .env.example            # Example environment file
├── requirements.txt        # Python dependencies
└── README.md
```

## Development

Built with:
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Spotipy](https://github.com/plamere/spotipy)
- [Spotify Web API](https://developer.spotify.com/documentation/web-api)

## License

MIT
