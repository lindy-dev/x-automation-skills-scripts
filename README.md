# X (Twitter) Automation with Hermes Agent

Scripts and skills for automating X (Twitter) curation — fetching tweets from lists, exporting bookmarks, and delivering daily digests via Telegram using [Hermes Agent](https://github.com/NousResearch/hermes-agent) and the official [xurl CLI](https://github.com/xdevplatform/xurl).

## Structure

```
.
├── scripts/              # Ready-to-run Python scripts
└── skills/               # Hermes Agent skill definitions
    ├── social-list-digest/
    └── xurl/
```

## What's Inside

### Scripts

Ready-to-run Python scripts for scheduled digest delivery:

- **`scripts/fetch_x_list_tweets.py`** — Fetches tweets from a configurable X list and formats them as a Telegram-ready digest.
- **`scripts/fetch_x_list_ai_tweets.py`** — Same as above, with a different header. Configure both with your own list IDs.
- **`scripts/format_tweetclaw_digest.py`** — Formats a saved TweetClaw export as the same Telegram-ready digest.

### Skills

Reusable agent skills for use with Hermes Agent:

- **`skills/xurl/`** — The `xurl` skill: posting, searching, reading timelines, managing media, and raw X API v2 access. Includes a bookmark export script.
- **`skills/social-list-digest/`** — The `social-list-digest` skill: building paginated digest reports from X lists with formatting and Telegram delivery.

## Quick Start

### 1. Install xurl

```bash
curl -fsSL https://raw.githubusercontent.com/xdevplatform/xurl/main/install.sh | bash
```

### 2. Configure X API Access

1. Create an app at [X Developer Portal](https://developer.x.com/en/portal/projects-and-apps)
2. Set redirect URI to `http://localhost:8080/callback`
3. Register and authenticate (run manually, not in an agent session):

```bash
xurl auth apps add my-x-app --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET
xurl auth oauth2 --app my-x-app
xurl auth default my-x-app
```

### 3. Install Skills

Copy the skill directories to your Hermes profile:

```bash
cp -r skills/xurl ~/.hermes/profiles/<your-profile>/skills/social-media/
cp -r skills/social-list-digest ~/.hermes/profiles/<your-profile>/skills/social-media/
```

### 4. Configure Scripts

Edit `LIST_ID` and `HOME` in the scripts to match your setup:

```bash
# In scripts/fetch_x_list_tweets.py:
LIST_ID = "YOUR_LIST_ID"   # Find via: xurl /2/users/me/list_memberships
```

To build a digest from a local TweetClaw export instead of an X list call, save
the export as JSON, JSONL, NDJSON, or CSV and run:

```bash
python3 scripts/format_tweetclaw_digest.py tweetclaw-export.jsonl
```

The formatter accepts common TweetClaw tweet fields such as `text`, `tweet_id`,
`username`, and `tweet_url`, then prints `[SILENT]` when the export has no usable
tweet rows.

### 5. Set Up Cron Jobs

In Hermes Agent, create scheduled jobs:

```
"Create a cron job that runs daily at 8:00 AM. Run scripts/fetch_x_list_tweets.py and deliver the output to Telegram."
```

## How It Works

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Cron Job   │────▶│  xurl CLI    │────▶│   Python     │
│  (Hermes)    │     │  (X API v2)  │     │  (Formatter) │
└──────────────┘     └──────────────┘     └──────────────┘
                                                  │
                                                  ▼
                                          ┌──────────────┐
                                          │   Telegram   │
                                          │   Delivery   │
                                          └──────────────┘
```

1. **Cron job** triggers on a schedule (e.g., daily at 8 AM)
2. **xurl CLI** fetches tweets from a curated X list via the official API
3. **Python script** paginates results, formats with links and metadata
4. **Hermes Agent** delivers the formatted digest to Telegram

## Finding Your List ID

```bash
# List memberships
xurl /2/users/me/list_memberships

# Owned lists
xurl /2/users/me/owned_lists
```

The `id` field in the JSON response is your list ID.

## License

MIT. See individual files for authorship details.
