#!/usr/bin/env python3
"""Fetch tweets from the AI/ML X list and format them for Telegram delivery."""

import json
import subprocess
import sys

# CONFIGURE: Replace with your AI/ML list ID
# Find via: xurl /2/users/me/list_memberships
LIST_ID = "<YOUR_AI_LIST_ID>"
MAX_TWEETS = 50

def fetch_tweets():
    all_tweets = []
    includes_users = {}
    params = (
        f"/2/lists/{LIST_ID}/tweets"
        f"?max_results={MAX_TWEETS}"
        f"&expansions=author_id"
        f"&tweet.fields=created_at,text,id"
        f"&user.fields=username,name"
    )

    next_token = None
    pages = 0

    while len(all_tweets) < MAX_TWEETS and pages < 5:
        cmd_parts = [f"HOME=$HOME xurl", f'"{params}"']
        if next_token:
            cmd_parts.append(f'"&pagination_token={next_token}"')

        cmd = " ".join(cmd_parts)
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)

        if result.returncode != 0:
            print(f"Error: {result.stdout}", file=sys.stderr)
            sys.exit(1)

        data = json.loads(result.stdout)
        tweets = data.get("data", [])
        all_tweets.extend(tweets)

        for user in data.get("includes", {}).get("users", []):
            includes_users[user["id"]] = user["username"]

        meta = data.get("meta", {})
        next_token = meta.get("next_token")
        pages += 1

        if not next_token or len(all_tweets) >= MAX_TWEETS:
            break

    return all_tweets[:MAX_TWEETS], includes_users


def format_message(tweets, users):
    lines = ["||🤖 AI/ML List Digest||\n"]

    for i, tweet in enumerate(tweets, 1):
        uid = tweet.get("author_id", "")
        username = users.get(uid, "unknown")
        text = tweet.get("text", "")
        tid = tweet.get("id", "")

        link = f"https://x.com/{username}/status/{tid}"
        lines.append(f"{i}. @{username}\n{text}")
        lines.append(f"   {link}\n")

    lines.append(f"||Total: {len(tweets)} tweets||")
    return "\n".join(lines)


def main():
    tweets, users = fetch_tweets()
    if not tweets:
        print("No tweets fetched.")
        sys.exit(0)
    message = format_message(tweets, users)
    print(message)


if __name__ == "__main__":
    main()
