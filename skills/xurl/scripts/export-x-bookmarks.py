#!/usr/bin/env python3
"""Export all X/Twitter bookmarks as formatted markdown files into a local directory."""

import subprocess
import json
import os
import re
import html
import time
import sys

# CONFIGURE THESE:
# Get your USER_ID via: xurl /2/users/me (look for "id" in the response)
USER_ID = "<YOUR_USER_ID>"
# Directory where bookmark markdown files will be saved
OUTPUT_DIR = "./x-bookmarks-export"
MAX_RESULTS = 50
SLEEP_BETWEEN = 2

os.makedirs(OUTPUT_DIR, exist_ok=True)

total = 0
page = 0
pagination_token = None

while True:
    page += 1
    url = (
        f"/2/users/{USER_ID}/bookmarks?max_results={MAX_RESULTS}"
        f"&tweet.fields=created_at,author_id,text,public_metrics,note_tweet,source"
        f"&expansions=author_id,attachments.media_keys"
        f"&media.fields=url,type"
        f"&user.fields=username,name,verified"
    )
    if pagination_token:
        url += f"&pagination_token={pagination_token}"

    env = os.environ.copy()
    env["HOME"] = os.path.expanduser("~")

    result = subprocess.run(
        ["xurl", url],
        capture_output=True, text=True, env=env, timeout=30
    )

    if result.returncode != 0:
        print(f"Error on page {page}: stdout={result.stdout[:200]} stderr={result.stderr[:200]}", file=sys.stderr)
        print(f"Exit code: {result.returncode}", file=sys.stderr)
        break

    data = json.loads(result.stdout)
    if "errors" in data:
        print(f"API error on page {page}: {data['errors']}", file=sys.stderr)
        break

    tweets = data.get("data", [])
    includes = data.get("includes", {})
    users_map = {u["id"]: u for u in includes.get("users", [])}
    media_map = {m["media_key"]: m for m in includes.get("media", [])}
    meta = data.get("meta", {})

    if not tweets:
        print("No more tweets.", file=sys.stderr)
        break

    for t in tweets:
        tweet_id = t["id"]
        text = t.get("note_tweet", {}).get("text", t.get("text", ""))
        text = html.unescape(text)

        # Expand t.co URLs
        for url_ent in t.get("entities", {}).get("urls", []):
            short = url_ent["url"]
            expanded = url_ent.get("expanded_url", short)
            text = text.replace(short, f"[{expanded}]({expanded})")

        author = users_map.get(t.get("author_id"), {})
        username = author.get("username", "unknown")
        display_name = author.get("name", "")
        verified = author.get("verified", False)
        metrics = t.get("public_metrics", {})
        created_at = t.get("created_at", "")
        source = t.get("source", "")

        # Media
        media_section = ""
        for mk in t.get("attachments", {}).get("media_keys", []):
            m = media_map.get(mk, {})
            murl = m.get("url", "")
            mtype = m.get("type", "photo")
            if mtype == "photo" and murl:
                media_section += f"![media]({murl})\n"
            else:
                media_section += f"- Media: `{mk}` ({mtype})\n"

        # Filename
        safe_date = created_at[:10].replace("-", "") if created_at else "00000000"
        safe_name = re.sub(r"[^a-zA-Z0-9_-]", "", username)[:20] or "user"
        filename = f"{safe_date}_{tweet_id}_{safe_name}.md"
        filepath = os.path.join(OUTPUT_DIR, filename)

        # Markdown
        md = f"# [{display_name}](@{username}) — {created_at}\n\n"
        md += "| | |\n|---|---|\n"
        md += f"| **Author** | [{display_name}](https://x.com/{username}) "
        if verified:
            md += "✓ "
        md += f"[@{username}](https://x.com/{username}) |\n"
        md += f"| **Link** | [Open on X](https://x.com/{username}/status/{tweet_id}) |\n"
        if source:
            md += f"| **Source** | {html.escape(source)} |\n"
        md += (
            f"| **Stats** | "
            f"👁 {metrics.get('impression_count', '?')}  "
            f"❤ {metrics.get('like_count', '?')}  "
            f"🔁 {metrics.get('retweet_count', '?')}  "
            f"💬 {metrics.get('reply_count', '?')} |\n"
        )
        md += "\n---\n\n"
        md += f"{text}\n"
        if media_section:
            md += f"\n{media_section}"
        md += f"\n```\ntweet_id: {tweet_id}\ncreated_at: {created_at}\n```"

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md)

        total += 1

    pagination_token = meta.get("next_token")
    if not pagination_token:
        print("No more pages.", file=sys.stderr)
        break

    print(f"Page {page}: {total} bookmarks so far...", file=sys.stderr)
    time.sleep(SLEEP_BETWEEN)

print(f"Done. {total} bookmarks saved to {OUTPUT_DIR}")
