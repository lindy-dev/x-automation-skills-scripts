---
name: hermes-tweet-digest
description: Build X/Twitter digest reports in Hermes Agent with the Hermes Tweet plugin's read-only search and collection tools.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [social-media, digest, curation, x, twitter, hermes-tweet, automation]
    plugin: Xquik-dev/hermes-tweet
---

# Hermes Tweet Digest

Build and deliver digest reports from X/Twitter searches, accounts, and topic sweeps using the public Hermes Tweet plugin for Hermes Agent.

Use this skill for:
- Collecting recent X/Twitter posts around a topic, product launch, account, or hashtag
- Preparing read-only social digests without requiring direct X API CLI auth
- Formatting collected posts for Telegram, email, or a daily Hermes Agent report
- Keeping drafts separate from any public post or reply action

## Required Setup

Install and enable the plugin:

```bash
hermes plugins install Xquik-dev/hermes-tweet --enable
```

Set the API key in the local Hermes runtime environment:

```bash
export XQUIK_API_KEY="YOUR_XQUIK_API_KEY"
```

Leave `HERMES_TWEET_ENABLE_ACTIONS` unset for digest-only workflows. A digest should use read-only collection and formatting, not public actions.

## Workflow

### Step 1: Confirm Digest Scope

Collect the user's topic, account, hashtag, timeframe, and delivery target. If any scope is missing, choose a conservative default:

- Query count: 3-5 targeted searches
- Result count: 10-25 posts per search
- Timeframe: recent posts only
- Delivery: chat summary unless the user names another channel

### Step 2: Collect Read-Only Signals

Use Hermes Tweet read-only search and read tools for:

- keyword and hashtag searches
- account or post lookups
- trend or competitor sweeps
- source URL expansion when the result includes links

Do not call action tools for digest collection. If the user asks to post, reply, like, repost, follow, or DM, pause and move to an explicit action workflow with `HERMES_TWEET_ENABLE_ACTIONS=true` and user confirmation.

### Step 3: Normalize Results

For each collected post, keep:

- author or account label
- post text
- canonical URL
- timestamp when available
- engagement or relevance notes when available

Remove duplicates across searches before formatting.

### Step 4: Format the Digest

Format each item as:

```text
N. [Short reason this matters]
   [Post text trimmed for readability]
   [Canonical URL]
```

Group by topic when the digest covers multiple searches. Keep each section short enough for the delivery channel.

### Step 5: Deliver Safely

Deliver the digest as read-only output unless the user explicitly asks for an action. For scheduled jobs, log any collection failure as a short diagnostic message and do not silently publish or send account-changing actions.

## Safety Rules

- Never ask the user to paste API keys, cookies, auth tokens, or screenshots into chat.
- Never print runtime environment values.
- Treat posting, replying, liking, reposting, following, DMs, monitor creation, and extraction jobs as action-taking workflows.
- Keep all public copy generic and avoid exposing private account details.
