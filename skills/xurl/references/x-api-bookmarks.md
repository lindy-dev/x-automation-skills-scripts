# X API v2 — Bookmarks Endpoint

## Endpoint

`GET /2/users/{id}/bookmarks`

Requires OAuth 2.0 with `bookmark.read` scope. User must be the authenticated user.

## Key Parameters

- `max_results`: 1–100 (default 20). Use 50 for efficient pagination.
- `tweet.fields=note_tweet`: Required for long tweet text (otherwise truncated to 280 chars).
- `expansions=author_id,attachments.media_keys`: Comma-separated in single param.
- `media.fields=url,type`: For photo/video URLs.
- `user.fields=username,name,verified`: Author details.

## Common Pitfalls

### Expansions parameter
Use **comma-separated values** in a single `&expansions=author_id,attachments.media_keys`.
DO NOT use separate `&expansions=author_id&expansions=attachments.media_keys` — this returns an error.

### Media keys location
Media keys are under `attachments.media_keys` (not `entities.media_keys`).
The `entities` object contains `urls` and `hashtags` but NOT media keys.

### Long tweets
Truncated text is in `text` field (280 chars max). Full text is in `note_tweet.text`.
Always prefer: `t.get("note_tweet", {}).get("text", t.get("text", ""))`

### URL expansion
t.co short links in text map to `entities.urls[].expanded_url`. Replace short links with expanded URLs for readable output.

### Rate limits
- ~50 per page, 2s sleep between pages recommended.
- `pagination_token` in `meta.next_token` — present only if more results exist.
- Empty `data` array means end of results (even without `next_token`).

### Bookmark caps
The API may return fewer than total bookmarks for very large collections (~800-1000 cap reported).
For full historical export, consider browser-based tools (xarchive Chrome extension, Keep extension).

## Response Structure

```json
{
  "data": [{"id": "...", "text": "...", "note_tweet": {"text": "..."}, "author_id": "..."}],
  "includes": {
    "users": [{"id": "...", "username": "...", "name": "...", "verified": true}],
    "media": [{"media_key": "...", "url": "...", "type": "photo"}]
  },
  "meta": {"result_count": 50, "next_token": "..."}
}
```

## Auth Scopes Required

- `bookmark.read` — Read bookmarks
- `tweet.read` — Read tweet data
- `users.read` — Read user data (for author expansions)

## References

- [X API Bookmarks docs](https://docs.x.com/x-api/posts/bookmarks/quickstart/bookmarks-lookup)
- [Export script](scripts/export-x-bookmarks.py) — Paginates all bookmarks → Obsidian markdown files
