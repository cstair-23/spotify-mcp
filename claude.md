# Spotify MCP Server Project

## Project Overview

An MCP (Model Context Protocol) server that connects Spotify accounts to Claude, enabling natural language conversations about music data and playlist management.

**Timeline:** 1 week
**Tech Stack:** TypeScript, Node.js, MCP SDK, Spotify Web API

## Architecture

### Core Components

1. **MCP Server** - Handles tool/resource requests from Claude
2. **Spotify OAuth Manager** - Manages authentication and token refresh
3. **Spotify API Client** - Wraps Spotify Web API calls
4. **Tool Handlers** - Implements MCP tools for music operations
5. **Resource Providers** - Exposes user data as MCP resources

### Authentication Flow

```
User → Spotify OAuth 2.0 (PKCE) → Token Storage → API Access
                                 ↓
                          Automatic Refresh
```

## Implementation Plan

### Phase 1: Foundation (Days 1-2)

#### Day 1: Setup & Architecture
- [ ] Initialize TypeScript/Node.js project
- [ ] Install dependencies:
  - `@modelcontextprotocol/sdk`
  - `spotify-web-api-node` or use native fetch
  - `dotenv` for environment variables
- [ ] Create Spotify Developer app at https://developer.spotify.com/dashboard
- [ ] Configure redirect URIs (likely `http://localhost:3000/callback`)
- [ ] Store credentials in `.env`:
  ```
  SPOTIFY_CLIENT_ID=your_client_id
  SPOTIFY_CLIENT_SECRET=your_client_secret
  SPOTIFY_REDIRECT_URI=http://localhost:3000/callback
  ```

#### Day 2: Authentication
- [ ] Implement OAuth 2.0 PKCE flow
- [ ] Create token storage mechanism (file-based or SQLite)
- [ ] Implement automatic token refresh
- [ ] Build MCP server scaffold
- [ ] Test basic server initialization

### Phase 2: Core Features (Days 3-5)

#### Day 3: User Data Tools

**MCP Tools to Implement:**
- `get_top_tracks` - Get user's top tracks
  - Parameters: `time_range` (short_term, medium_term, long_term), `limit`
  - Endpoint: `GET /v1/me/top/tracks`

- `get_top_artists` - Get user's top artists
  - Parameters: `time_range`, `limit`
  - Endpoint: `GET /v1/me/top/artists`

- `get_recently_played` - Get recently played tracks
  - Parameters: `limit`
  - Endpoint: `GET /v1/me/player/recently-played`

- `get_current_playback` - Get current playback state
  - Endpoint: `GET /v1/me/player`

- `get_saved_tracks` - Get user's saved tracks
  - Parameters: `limit`, `offset`
  - Endpoint: `GET /v1/me/tracks`

#### Day 4: Playlist Management

**MCP Tools to Implement:**
- `get_playlists` - List user's playlists
  - Endpoint: `GET /v1/me/playlists`

- `get_playlist_tracks` - Get tracks from a playlist
  - Parameters: `playlist_id`
  - Endpoint: `GET /v1/playlists/{playlist_id}/tracks`

- `create_playlist` - Create a new playlist
  - Parameters: `name`, `description`, `public`
  - Endpoint: `POST /v1/users/{user_id}/playlists`

- `add_to_playlist` - Add tracks to playlist
  - Parameters: `playlist_id`, `track_uris[]`
  - Endpoint: `POST /v1/playlists/{playlist_id}/tracks`

- `remove_from_playlist` - Remove tracks from playlist
  - Parameters: `playlist_id`, `track_uris[]`
  - Endpoint: `DELETE /v1/playlists/{playlist_id}/tracks`

- `update_playlist` - Update playlist details
  - Parameters: `playlist_id`, `name`, `description`, `public`
  - Endpoint: `PUT /v1/playlists/{playlist_id}`

#### Day 5: Search & Discovery

**MCP Tools to Implement:**
- `search` - Search for tracks, artists, albums, playlists
  - Parameters: `query`, `type[]`, `limit`
  - Endpoint: `GET /v1/search`

- `get_recommendations` - Get track recommendations
  - Parameters: `seed_tracks[]`, `seed_artists[]`, `seed_genres[]`, `limit`
  - Endpoint: `GET /v1/recommendations`

- `get_artist_details` - Get artist information
  - Parameters: `artist_id`
  - Endpoint: `GET /v1/artists/{id}`

- `get_album_details` - Get album information
  - Parameters: `album_id`
  - Endpoint: `GET /v1/albums/{id}`

- `get_track_details` - Get track information
  - Parameters: `track_id`
  - Endpoint: `GET /v1/tracks/{id}`

### Phase 3: Polish & Testing (Days 6-7)

#### Day 6: Refinement
- [ ] Implement comprehensive error handling
- [ ] Add rate limiting (Spotify allows ~100 requests per user per 30 seconds)
- [ ] Implement retry logic with exponential backoff
- [ ] Add MCP resources:
  - `spotify://profile` - User profile data
  - `spotify://library/stats` - Library statistics
- [ ] Format responses for natural conversation
- [ ] Add input validation

#### Day 7: Integration & Documentation
- [ ] Test full integration with Claude Desktop
- [ ] Configure Claude Desktop `claude_desktop_config.json`:
  ```json
  {
    "mcpServers": {
      "spotify": {
        "command": "node",
        "args": ["/path/to/spotify-mcp-server/build/index.js"]
      }
    }
  }
  ```
- [ ] Write comprehensive README.md
- [ ] Add example conversations
- [ ] Create setup guide
- [ ] Handle edge cases

## Project Structure

```
spotify-mcp-server/
├── src/
│   ├── index.ts              # MCP server entry point
│   ├── auth/
│   │   ├── oauth.ts          # OAuth flow implementation
│   │   └── token-manager.ts  # Token storage and refresh
│   ├── spotify/
│   │   └── client.ts         # Spotify API client wrapper
│   ├── tools/
│   │   ├── user-data.ts      # User data tools
│   │   ├── playlists.ts      # Playlist management tools
│   │   └── search.ts         # Search and discovery tools
│   ├── resources/
│   │   └── profile.ts        # MCP resources
│   └── utils/
│       ├── rate-limiter.ts   # Rate limiting
│       └── error-handler.ts  # Error handling
├── .env                      # Environment variables
├── .gitignore
├── package.json
├── tsconfig.json
└── README.md
```

## Spotify API Reference

### Key Scopes Required

Request these OAuth scopes:
- `user-read-private` - User profile data
- `user-read-email` - User email
- `user-top-read` - Top tracks and artists
- `user-read-recently-played` - Recently played tracks
- `user-library-read` - Saved tracks/albums
- `user-read-playback-state` - Current playback
- `playlist-read-private` - Access private playlists
- `playlist-read-collaborative` - Access collaborative playlists
- `playlist-modify-public` - Modify public playlists
- `playlist-modify-private` - Modify private playlists

### Rate Limits

- ~100 requests per user per 30 seconds
- 429 status code when rate limited
- Respect `Retry-After` header

### Common Response Fields

```typescript
interface Track {
  id: string;
  name: string;
  artists: Artist[];
  album: Album;
  duration_ms: number;
  popularity: number;
  uri: string;
}

interface Artist {
  id: string;
  name: string;
  uri: string;
}

interface Playlist {
  id: string;
  name: string;
  description: string;
  public: boolean;
  tracks: {
    total: number;
    href: string;
  };
  uri: string;
}
```

## Example Usage

Once integrated with Claude Desktop, users can have natural conversations like:

**User:** "What are my top 5 songs this month?"
**Claude:** [Uses `get_top_tracks` tool with time_range=short_term, limit=5]

**User:** "Create a playlist called 'Workout Mix' with my top 10 most energetic tracks"
**Claude:** [Uses `get_top_tracks`, filters by energy, then `create_playlist` and `add_to_playlist`]

**User:** "Find me some indie rock recommendations based on my taste"
**Claude:** [Uses `get_top_artists` to get seeds, then `get_recommendations` with genre filter]

**User:** "What am I listening to right now?"
**Claude:** [Uses `get_current_playback`]

## Development Notes

### Testing Strategy

1. **Unit Tests** - Test individual tool functions
2. **Integration Tests** - Test with Spotify API sandbox/test account
3. **Manual Testing** - Test natural language flows with Claude Desktop

### Security Considerations

- Never commit `.env` file
- Store tokens securely (encrypted if possible)
- Validate all user inputs
- Handle token expiration gracefully
- Use HTTPS for OAuth callbacks in production

### Performance Optimization

- Cache frequently accessed data (user profile, playlists)
- Batch API requests when possible
- Implement smart rate limiting

## Resources

- [MCP Documentation](https://modelcontextprotocol.io)
- [MCP TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk)
- [Spotify Web API](https://developer.spotify.com/documentation/web-api)
- [Spotify Authorization Guide](https://developer.spotify.com/documentation/web-api/tutorials/code-flow)

## Success Criteria

- ✅ Successfully authenticate with Spotify
- ✅ Retrieve and display user's top tracks/artists
- ✅ Create and modify playlists via natural language
- ✅ Search and recommend music
- ✅ Handle errors gracefully
- ✅ Integrate smoothly with Claude Desktop
- ✅ Complete documentation for setup and usage
