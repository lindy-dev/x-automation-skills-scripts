#!/usr/bin/env python3
"""Format TweetClaw exports as Telegram-ready X/Twitter digests."""

import argparse
import csv
import json
import sys
from pathlib import Path

MAX_TWEETS = 50
TEXT_FIELDS = ("text", "tweet", "tweet_text", "full_text", "content", "body")
ID_FIELDS = ("id", "tweet_id", "tweetId", "rest_id", "conversation_id")
USERNAME_FIELDS = ("username", "user_name", "screen_name", "handle", "author_username")
AUTHOR_FIELDS = ("author", "author_name", "name", "display_name")
URL_FIELDS = ("url", "tweet_url", "link", "permalink")


def first_value(record, fields):
    for field in fields:
        value = record.get(field)
        if value is not None and str(value).strip():
            return str(value).strip()
    return ""


def iter_json_records(data):
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                yield item
        return

    if not isinstance(data, dict):
        return

    for key in ("tweets", "data", "items", "results", "records"):
        value = data.get(key)
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    yield item
            return

    if any(field in data for field in TEXT_FIELDS):
        yield data


def read_records(path):
    suffix = path.suffix.lower()

    if suffix == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as handle:
            yield from csv.DictReader(handle)
        return

    if suffix in {".jsonl", ".ndjson"}:
        with path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    value = json.loads(stripped)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"invalid JSON on line {line_number}: {exc}") from exc
                if isinstance(value, dict):
                    yield value
        return

    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    yield from iter_json_records(value)


def normalize_username(username):
    if not username:
        return "unknown"
    return username[1:] if username.startswith("@") else username


def tweet_link(record, username, tweet_id):
    explicit = first_value(record, URL_FIELDS)
    if explicit:
        return explicit
    if username != "unknown" and tweet_id:
        return f"https://x.com/{username}/status/{tweet_id}"
    return ""


def format_digest(records, title, limit):
    lines = [f"||{title}||\n"]
    count = 0

    for record in records:
        text = first_value(record, TEXT_FIELDS).replace("\n", " ").strip()
        if not text:
            continue

        username = normalize_username(first_value(record, USERNAME_FIELDS))
        author = first_value(record, AUTHOR_FIELDS)
        tweet_id = first_value(record, ID_FIELDS)
        link = tweet_link(record, username, tweet_id)

        count += 1
        label = f"@{username}" if username != "unknown" else author or "unknown"
        lines.append(f"{count}. {label}\n{text}")
        if link:
            lines.append(f"   {link}")
        lines.append("")

        if count >= limit:
            break

    if count == 0:
        return "[SILENT]"

    lines.append(f"||Total: {count} tweets||")
    return "\n".join(lines)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Format TweetClaw JSON, JSONL, NDJSON, or CSV exports for Telegram."
    )
    parser.add_argument("export_path", help="Path to a TweetClaw export file.")
    parser.add_argument("--title", default="📋 TweetClaw Digest", help="Digest title.")
    parser.add_argument("--limit", type=int, default=MAX_TWEETS, help="Maximum tweets.")
    return parser.parse_args()


def main():
    args = parse_args()
    export_path = Path(args.export_path)

    if args.limit <= 0:
        print("[SILENT]")
        return

    if not export_path.exists():
        print(f"Error: {export_path} does not exist.", file=sys.stderr)
        sys.exit(1)

    try:
        message = format_digest(read_records(export_path), args.title, args.limit)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print(message)


if __name__ == "__main__":
    main()
