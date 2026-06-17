# Complete Social List Digest Workflow

Full working example. Fetches tweets from an X list with pagination, formats as numbered digest with URLs, splits for Telegram delivery (~4000 char limit).

## The Task

Fetch tweets from an X list with pagination, format as numbered digest with URLs, split for Telegram delivery.

## Working Commands

```bash
# Step 1: Fetch first batch (always use HOME= prefix for cron/agent contexts)
HOME=<YOUR_HOME_DIR> xurl "/2/lists/<YOUR_LIST_ID>/tweets?max_results=25" > /tmp/batch1.json

# Step 2: Extract next_token and fetch second batch
# From batch1.json meta.next_token: <TOKEN_FROM_BATCH1>
HOME=<YOUR_HOME_DIR> xurl "/2/lists/<YOUR_LIST_ID>/tweets?max_results=25&pagination_token=<TOKEN_FROM_BATCH1>" > /tmp/batch2.json
```

## Processing Script

```python
import json
import re
from datetime import datetime, timezone, timedelta

# Read batch files
with open('/tmp/batch1.json') as f:
    batch1 = json.load(f)['data']

with open('/tmp/batch2.json') as f:
    batch2 = json.load(f)['data']

all_tweets = batch1 + batch2

def extract_urls(text):
    """Extract t.co URLs from tweet text"""
    urls = re.findall(r'https://t\.co/\w+', text)
    return urls

def clean_text(text):
    """Replace newlines with spaces and trim to 280 chars"""
    text_clean = text.replace('\n', ' ').replace('  ', ' ').strip()
    if len(text_clean) > 280:
        text_clean = text_clean[:277] + "..."
    return text_clean

# Format all tweets
formatted_tweets = []
for i, tweet in enumerate(all_tweets, 1):
    text = tweet['text']
    urls = extract_urls(text)
    clean_tweet_text = clean_text(text)
    
    entry = f"{i}. {clean_tweet_text}"
    if urls:
        entry += f"\n   {urls[0]}"
    
    formatted_tweets.append(entry)

# Calculate date in your timezone
now = datetime.now(timezone.utc)
local_date = now.strftime("%Y-%m-%d %H:%M UTC")

# Telegram message limit ~4000 chars, use conservative 3800
MAX_LEN = 3800

# Calculate how many messages needed
messages = []
current_tweets = []

for tweet_entry in formatted_tweets:
    test_content = "\n\n".join(current_tweets + [tweet_entry])
    header = f"X List Digest - {local_date}\n\n"
    
    if len(header + test_content) > MAX_LEN and current_tweets:
        messages.append({
            'header': header,
            'content': "\n\n".join(current_tweets)
        })
        current_tweets = [tweet_entry]
    else:
        current_tweets.append(tweet_entry)

# Add final batch
if current_tweets:
    header = f"X List Digest - {local_date}\n\n"
    messages.append({
        'header': header,
        'content': "\n\n".join(current_tweets)
    })

# Add part numbers if multiple messages
final_messages = []
for i, msg in enumerate(messages):
    if len(messages) > 1:
        header = f"X List Digest - {local_date} (Part {i+1}/{len(messages)})\n\n"
    else:
        header = f"X List Digest - {local_date}\n\n"
    final_messages.append(header + msg['content'])

# Output or send messages
for i, msg in enumerate(final_messages):
    print(f"Message {i+1}: {len(msg)} chars")
    # Send to Telegram here
```

## Key Lessons

1. **Always save API response to file first** - JSON with smart quotes, Unicode escapes, and newlines breaks when embedded directly in Python code.

2. **HOME prefix is mandatory for cron** - Every xurl command needs `HOME=<YOUR_HOME_DIR>` prefix when running as scheduled job.

3. **Telegram splitting at tweet boundaries** - Don't break individual tweets across messages. Check length including header before adding next tweet.

4. **Extract URLs before cleaning text** - URLs are removed during text cleaning (to replace newlines), so extract them first.

5. **Result count may vary** - Requested 25 tweets, may get fewer in each batch. Check `meta.result_count` not array length.

## Sample Output Format

```
X List Digest - 2026-05-30 08:08 UTC (Part 1/3)

1. Our founding mathematician just got inducted today. What an achievement! https://t.co/abc123
   https://t.co/abc123

2. AI research update: new paper on attention mechanisms...
   https://t.co/def456
```

## Result

Successfully processed tweets into multiple Telegram messages, each under the 4000 char limit.
