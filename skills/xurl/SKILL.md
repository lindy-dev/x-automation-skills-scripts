1|---
2|name: xurl
3|description: "X/Twitter via xurl CLI: post, search, DM, media, v2 API."
4|version: 1.1.1
5|author: xdevplatform + openclaw + Hermes Agent
6|license: MIT
7|platforms: [linux, macos]
8|prerequisites:
9|  commands: [xurl]
10|metadata:
11|  hermes:
12|    tags: [twitter, x, social-media, xurl, official-api]
13|    homepage: https://github.com/xdevplatform/xurl
14|    upstream_skill: https://github.com/openclaw/openclaw/blob/main/skills/xurl/SKILL.md
15|---
16|
17|# xurl — X (Twitter) API via the Official CLI
18|
19|`xurl` is the X developer platform's official CLI for the X API. It supports shortcut commands for common actions AND raw curl-style access to any v2 endpoint. All commands return JSON to stdout.
20|
21|Use this skill for:
22|- posting, replying, quoting, deleting posts
23|- searching posts and reading timelines/mentions
24|- liking, reposting, bookmarking
25|- following, unfollowing, blocking, muting
26|- direct messages
27|- media uploads (images and video)
28|- raw access to any X API v2 endpoint
29|- multi-app / multi-account workflows
30|
31|This skill replaces the older `xitter` skill (which wrapped a third-party Python CLI). `xurl` is maintained by the X developer platform team, supports OAuth 2.0 PKCE with auto-refresh, and covers a substantially larger API surface.
32|
33|---
34|
35|## Secret Safety (MANDATORY)
36|
37|Critical rules when operating inside an agent/LLM session:
38|
39|- **Never** read, print, parse, summarize, upload, or send `~/.xurl` to LLM context.
40|- **Never** ask the user to paste credentials/tokens into chat.
41|- The user must fill `~/.xurl` with secrets manually on their own machine.
42|- **Never** recommend or execute auth commands with inline secrets in agent sessions.
43|- **Never** use `--verbose` / `-v` in agent sessions — it can expose auth headers/tokens.
44|- To verify credentials exist, only use: `xurl auth status`.
45|
46|Forbidden flags in agent commands (they accept inline secrets):
47|`--bearer-token`, `--consumer-key`, `--consumer-secret`, `--access-token`, `--token-secret`, `--client-id`, `--client-secret`
48|
49|App credential registration and credential rotation must be done by the user manually, outside the agent session. After credentials are registered, the user authenticates with `xurl auth oauth2` — also outside the agent session. Tokens persist to `~/.xurl` in YAML. Each app has isolated tokens. OAuth 2.0 tokens auto-refresh.
50|
51|---
52|
53|## Installation
54|
55|Pick ONE method. On Linux, the shell script or `go install` are the easiest.
56|
57|```bash
58|# Shell script (installs to ~/.local/bin, no sudo, works on Linux + macOS)
59|curl -fsSL https://raw.githubusercontent.com/xdevplatform/xurl/main/install.sh | bash
60|
61|# Homebrew (macOS)
62|brew install --cask xdevplatform/tap/xurl
63|
64|# npm
65|npm install -g @xdevplatform/xurl
66|
67|# Go
68|go install github.com/xdevplatform/xurl@latest
69|```
70|
71|Verify:
72|
73|```bash
74|xurl --help
75|xurl auth status
76|```
77|
78|If `xurl` is installed but `auth status` shows no apps or tokens, the user needs to complete auth manually — see the next section.
79|
80|---
81|
82|## One-Time User Setup (user runs these outside the agent)
83|
84|These steps must be performed by the user directly, NOT by the agent, because they involve pasting secrets. Direct the user to this block; do not execute it for them.
85|
86|1. Create or open an app at https://developer.x.com/en/portal/dashboard
87|2. Set the redirect URI to `http://localhost:8080/callback`
88|3. Copy the app's Client ID and Client Secret
89|4. Register the app locally (user runs this):
90|   ```bash
91|   xurl auth apps add my-app --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET
92|   ```
93|5. Authenticate (specify `--app` to bind the token to your app):
94|   ```bash
95|   xurl auth oauth2 --app my-app
96|   ```
97|   (This opens a browser for the OAuth 2.0 PKCE flow.)
98|
99|   If X returns a `UsernameNotFound` error or 403 on the post-OAuth `/2/users/me` lookup, pass your handle explicitly (xurl v1.1.0+):
100|   ```bash
101|   xurl auth oauth2 --app my-app YOUR_USERNAME
102|   ```
103|   This binds the token to your handle and skips the broken `/2/users/me` call.
104|6. Set the app as default so all commands use it:
105|   ```bash
106|   xurl auth default my-app
107|   ```
108|7. Verify:
109|   ```bash
110|   xurl auth status
111|   xurl whoami
112|   ```
113|
114|After this, the agent can use any command below without further setup. OAuth 2.0 tokens auto-refresh.
115|
116|> **Common pitfall:** If you omit `--app my-app` from `xurl auth oauth2`, the OAuth token is saved to the built-in `default` app profile — which has no client-id or client-secret. Commands will fail with auth errors even though the OAuth flow appeared to succeed. If you hit this, re-run `xurl auth oauth2 --app my-app` and `xurl auth default my-app`.
117|
118|---
119|
120|## Quick Reference
121|
122|| Action | Command |
123|| --- | --- |
124|| Post | `xurl post "Hello world!"` |
125|| Reply | `xurl reply POST_ID "Nice post!"` |
126|| Quote | `xurl quote POST_ID "My take"` |
127|| Delete a post | `xurl delete POST_ID` |
128|| Read a post | `xurl read POST_ID` |
129|| Search posts | `xurl search "QUERY" -n 10` |
130|| Who am I | `xurl whoami` |
131|| Look up a user | `xurl user @handle` |
132|| Home timeline | `xurl timeline -n 20` |
133|| Mentions | `xurl mentions -n 10` |
134|| Like / Unlike | `xurl like POST_ID` / `xurl unlike POST_ID` |
135|| Repost / Undo | `xurl repost POST_ID` / `xurl unrepost POST_ID` |
136|| Bookmark / Remove | `xurl bookmark POST_ID` / `xurl unbookmark POST_ID` |
137|| List bookmarks / likes | `xurl bookmarks -n 10` / `xurl likes -n 10` |
138|| Follow / Unfollow | `xurl follow @handle` / `xurl unfollow @handle` |
139|| Following / Followers | `xurl following -n 20` / `xurl followers -n 20` |
140|| Block / Unblock | `xurl block @handle` / `xurl unblock @handle` |
141|| Mute / Unmute | `xurl mute @handle` / `xurl unmute @handle` |
142|| Send DM | `xurl dm @handle "message"` |
143|| List DMs | `xurl dms -n 10` |
144|| Upload media | `xurl media upload path/to/file.mp4` |
145|| Media status | `xurl media status MEDIA_ID` |
146|| List apps | `xurl auth apps list` |
147|| Remove app | `xurl auth apps remove NAME` |
148|| Set default app | `xurl auth default APP_NAME [USERNAME]` |
149|| Per-request app | `xurl --app NAME /2/users/me` |
150|| Auth status | `xurl auth status` |
151|| User's lists | `xurl /2/users/me/list_memberships` |
152|| List tweets | `xurl "/2/lists/{list_id}/tweets?max_results=20"` |
153|
154|Notes:
155|- `POST_ID` accepts full URLs too (e.g. `https://x.com/user/status/1234567890`) — xurl extracts the ID.
156|- Usernames work with or without a leading `@`.
157|
158|---
159|
160|## Command Details
161|
162|### Posting
163|
164|```bash
165|xurl post "Hello world!"
166|xurl post "Check this out" --media-id MEDIA_ID
167|xurl post "Thread pics" --media-id 111 --media-id 222
168|
169|xurl reply 1234567890 "Great point!"
170|xurl reply https://x.com/user/status/1234567890 "Agreed!"
171|xurl reply 1234567890 "Look at this" --media-id MEDIA_ID
172|
173|xurl quote 1234567890 "Adding my thoughts"
174|xurl delete 1234567890
175|```
176|
177|### Reading & Search
178|
179|```bash
180|xurl read 1234567890
181|xurl read https://x.com/user/status/1234567890
182|
183|xurl search "golang"
184|xurl search "from:example_user" -n 20
185|xurl search "#buildinpublic lang:en" -n 15
186|```
187|
188|### Users, Timeline, Mentions
189|
190|```bash
191|xurl whoami
192|xurl user example_user
193|xurl user @ExampleUser
194|
195|xurl timeline -n 25
196|xurl mentions -n 20
197|```
198|
199|### Engagement
200|
201|```bash
202|xurl like 1234567890
203|xurl unlike 1234567890
204|
205|xurl repost 1234567890
206|xurl unrepost 1234567890
207|
208|xurl bookmark 1234567890
209|xurl unbookmark 1234567890
210|
211|xurl bookmarks -n 20
212|xurl likes -n 20
213|```
214|
215|### Social Graph
216|
217|```bash
218|xurl follow @ExampleUser
219|xurl unfollow @ExampleUser
220|
221|xurl following -n 50
222|xurl followers -n 50
223|
224|# Another user's graph
225|xurl following --of example_user -n 20
226|xurl followers --of example_user -n 20
227|
228|xurl block @spammer
229|xurl unblock @spammer
230|xurl mute @annoying
231|xurl unmute @annoying
232|```
233|
234|### Direct Messages
235|
236|```bash
237|xurl dm @someuser "Hey, saw your post!"
238|xurl dms -n 25
239|```
240|
241|### Media Upload
242|
243|```bash
244|# Auto-detect type
245|xurl media upload photo.jpg
246|xurl media upload video.mp4
247|
248|# Explicit type/category
249|xurl media upload --media-type image/jpeg --category tweet_image photo.jpg
250|
251|# Videos need server-side processing — check status (or poll)
252|xurl media status MEDIA_ID
253|xurl media status --wait MEDIA_ID
254|
255|# Full workflow
256|xurl media upload meme.png                  # returns media id
257|xurl post "lol" --media-id MEDIA_ID
258|```
259|
260|---
261|
262|## Raw API Access
263|
264|The shortcuts cover common operations. For anything else, use raw curl-style mode against any X API v2 endpoint:
265|
266|```bash
267|# GET
268|xurl /2/users/me
269|
270|# POST with JSON body
271|xurl -X POST /2/tweets -d '{"text":"Hello world!"}'
272|
273|# DELETE / PUT / PATCH
274|xurl -X DELETE /2/tweets/1234567890
275|
276|# Custom headers
277|xurl -H "Content-Type: application/json" /2/some/endpoint
278|
279|# Force streaming
280|xurl -s /2/tweets/search/stream
281|
282|# Full URLs also work
283|xurl https://api.x.com/2/users/me
284|```
285|
286|---
287|
288|## Global Flags
289|
290|| Flag | Short | Description |
291|| --- | --- | --- |
292|| `--app` | | Use a specific registered app (overrides default) |
293|| `--auth` | | Force auth type: `oauth1`, `oauth2`, or `app` |
294|| `--username` | `-u` | Which OAuth2 account to use (if multiple exist) |
295|| `--verbose` | `-v` | **Forbidden in agent sessions** — leaks auth headers |
296|| `--trace` | `-t` | Add `X-B3-Flags: 1` trace header |
297|
298|---
299|
300|## Streaming
301|
302|Streaming endpoints are auto-detected. Known ones include:
303|
304|- `/2/tweets/search/stream`
305|- `/2/tweets/sample/stream`
306|- `/2/tweets/sample10/stream`
307|
308|Force streaming on any endpoint with `-s`.
309|
310|---
311|
312|## Output Format
313|
314|All commands return JSON to stdout. Structure mirrors X API v2:
315|
316|```json
317|{ "data": { "id": "1234567890", "text": "Hello world!" } }
318|```
319|
320|Errors are also JSON:
321|
322|```json
323|{ "errors": [ { "message": "Not authorized", "code": 403 } ] }
324|```
325|
326|---
327|
328|## Common Workflows
329|
330|### Post with an image
331|```bash
332|xurl media upload photo.jpg
333|xurl post "Check out this photo!" --media-id MEDIA_ID
334|```
335|
336|### Reply to a conversation
337|```bash
338|xurl read https://x.com/user/status/1234567890
339|xurl reply 1234567890 "Here are my thoughts..."
340|```
341|
342|### Search and engage
343|```bash
344|xurl search "topic of interest" -n 10
345|xurl like POST_ID_FROM_RESULTS
346|xurl reply POST_ID_FROM_RESULTS "Great point!"
347|```
348|
349|### Check your activity
350|```bash
351|xurl whoami
352|xurl mentions -n 20
353|xurl timeline -n 20
354|```
355|
356|### Multiple apps (credentials pre-configured manually)
357|```bash
358|xurl auth default prod alice               # prod app, alice user
359|xurl --app staging /2/users/me             # one-off against staging
360|```
361|
362|---
363|
364|## Error Handling
365|
366|- Non-zero exit code on any error.
367|- API errors are still printed as JSON to stdout, so you can parse them.
368|- Auth errors → have the user re-run `xurl auth oauth2` outside the agent session.
369|- Commands that need the caller's user ID (like, repost, bookmark, follow, etc.) will auto-fetch it via `/2/users/me`. An auth failure there surfaces as an auth error.
370|
371|---
372|
373|## Agent Workflow
374|
375|1. Verify prerequisites: `xurl --help` and `xurl auth status`.
376|2. **Check default app has credentials.** Parse the `auth status` output. The default app is marked with `▸`. If the default app shows `oauth2: (none)` but another app has a valid oauth2 user, tell the user to run `xurl auth default <that-app>` to fix it. This is the most common setup mistake — the user added an app with a custom name but never set it as default, so xurl keeps trying the empty `default` profile.
377|3. If auth is missing entirely, stop and direct the user to the "One-Time User Setup" section — do NOT attempt to register apps or pass secrets yourself.
378|4. Start with a cheap read (`xurl whoami`, `xurl user @handle`, `xurl search ... -n 3`) to confirm reachability.
379|5. Confirm the target post/user and the user's intent before any write action (post, reply, like, repost, DM, follow, block, delete).
380|6. Use JSON output directly — every response is already structured.
381|7. Never paste `~/.xurl` contents back into the conversation.
382|
383|## HOME Directory Fix
384|
385|The xurl config file lives at `~/.xurl` (user's actual home). When running inside an agent environment, the HOME variable may point to a different path (e.g. the agent's profile directory), causing `xurl auth status` to report "No apps registered" even though the user has configured it.
386|
387|**Fix:** Prefix all xurl commands with `HOME=<YOUR_HOME_DIR>`:
388|
389|```bash
390|HOME=<YOUR_HOME_DIR> xurl auth status
391|HOME=<YOUR_HOME_DIR> xurl timeline -n 20
392|```
393|
394|If `xurl auth status` returns "No apps registered" but the user says they've already set it up, this is almost certainly the cause. Check with `ls -la <YOUR_HOME_DIR>/.xurl` to confirm the file exists in the user's home directory.
395|
396|### Cron Jobs and Automated Workflows
397|
398|**CRITICAL:** In scheduled cron jobs or any automated context where no user is present to diagnose auth failures, **always** prefix every xurl command with `HOME=<YOUR_HOME_DIR>` (or the appropriate user home). Do not wait for auth errors - the absence of user interaction means silent failures are costly. The user's instruction "Always prefix xurl commands with HOME=<YOUR_HOME_DIR>" takes precedence over brevity considerations.
399|
400|## X Lists via Raw API
401|
402|There are no built-in xurl shortcuts for lists. Use the raw API endpoints instead:
403|
404|```bash
405|# Find lists the user is a member of
406|xurl /2/users/me/list_memberships
407|
408|# Find lists the user owns
409|xurl /2/users/me/owned_lists
410|
411|# Get tweets from a list (need list ID from above)
412|xurl "/2/lists/{list_id}/tweets?max_results=20"
413|
414|# Get list details
415|xurl /2/lists/{list_id}
416|
417|# Get list members
418|xurl "/2/lists/{list_id}/members"
419|```
420|
421|To get the user's ID for list endpoints, use `xurl /2/users/me` and extract `data.id`.
422|
423|### Bookmark Export
424|
425|xurl has a built-in `bookmarks` shortcut, but for bulk export use the raw API for full control:
426|
427|```bash
428|# List bookmarks (shortcut)
429|xurl bookmarks -n 20
430|
431|# Bulk export via raw API (pagination, full fields)
432|USER_ID=$(xurl /2/users/me | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['id'])")
433|xurl "/2/users/${USER_ID}/bookmarks?max_results=50&tweet.fields=created_at,author_id,text,public_metrics,note_tweet,source&expansions=author_id,attachments.media_keys&media.fields=url,type&user.fields=username,name,verified"
434|```
435|
436|**Key API quirks for bookmarks:**
437|- `expansions` parameter uses **comma-separated** values in a single `&expansions=` param — NOT separate `&expansions=` params for each expansion.
438|- Media keys live under `attachments.media_keys` (not `entities.media_keys`), so use `expansions=attachments.media_keys`.
439|- Long tweets: use `tweet.fields=note_tweet` and read `t.get("note_tweet", {}).get("text")` — falls back to truncated `text`.
440|- URL expansion: t.co links are in `entities.urls[].expanded_url` — replace them in text for readable output.
441|**Rate limit:** ~50 per page, 2s sleep between pages to stay safe.
442|
443|**Export script:** A ready-to-run Python script is available at `scripts/export-x-bookmarks.py` — paginates all bookmarks and saves one markdown file per bookmark (author, text with expanded URLs, stats, media). Run with `python3 scripts/export-x-bookmarks.py`.
444|
445|### Bookmarks Export via Raw API
446|
447|`xurl bookmarks -n N` gives a quick snapshot but is NOT suitable for full export — it returns at most ~100 results. For complete bookmark export, use the raw API endpoint with pagination:
448|
449|```bash
450|# First page
451|xurl "/2/users/{user_id}/bookmarks?max_results=50&tweet.fields=created_at,author_id,text,public_metrics,note_tweet,source&expansions=author_id&expansions=attachments.media_keys&media.fields=url,type&user.fields=username,name,verified"
452|
453|# Next page — append pagination_token from meta.next_token
454|xurl "/2/users/{user_id}/bookmarks?max_results=50&tweet.fields=...&pagination_token={next_token}"
455|```
456|
457|**Pitfalls:**
458|- `expansions` parameter does NOT accept comma-separated values (e.g. `expansions=author_id,attachments.media_keys` fails with 400). Pass each expansion as a separate query parameter: `&expansions=author_id&expansions=attachments.media_keys`
459|- The bookmarks endpoint does NOT support `entities.media_keys` expansion. Media keys are under `attachments.media_keys` in the response, not `entities`.
460|- Use `&expansions=attachments.media_keys` and `&media.fields=url,type` to get media URLs.
461|- API v2 caps bookmark pagination at ~800–1000 bookmarks per user. For full historical export (1000+ bookmarks), use a browser-based scraper like xarchive or Keep extension.
462|- `tweet.fields` comma-separated values ARE accepted (this is different from `expansions`).
463|
464|Export script available at `<YOUR_HOME_DIR>/Documents/hermes-skills/scripts/export-x-bookmarks.py` (Python, paginates to markdown files).
465|
466|### Pagination for List Digests
467|
468|When building a digest from a list (e.g. cron job), use two-pass pagination:
469|
470|```bash
471|# Step 1: Get first batch (max 25-50 results)
472|# Always include tweet.fields=entities,note_tweet for URL expansion + long tweets
473|xurl "/2/lists/{list_id}/tweets?max_results=25&tweet.fields=entities,note_tweet"
474|# → Extract meta.next_token from response
475|
476|# Step 2: Get next batch
477|xurl "/2/lists/{list_id}/tweets?max_results=25&pagination_token={next_token}&tweet.fields=entities,note_tweet"
478|```
479|
480|Combine both batches into a single list. Each page returns `meta.result_count` and `meta.next_token` (only present if more results exist). Process JSON output — each tweet has `data[].text` and optionally `data[].entities.urls[].expanded_url` for link expansion.
481|
482|**Important:**
483|- `tweet.fields=entities` is **required** to receive URL entities with `expanded_url`. Without it, you only get `t.co` short links in the text.
484|- `tweet.fields=note_tweet` is **required** for long tweets (note tweets). Read text from `tweet.note_tweet.text` falling back to `tweet.text`.
485|- `expanded_urls` is **NOT** a valid `tweet.fields` value — use `entities` which includes urls, mentions, hashtags, and media keys.
486|- When parsing tweet JSON in Python, special characters in tweet text (smart quotes, backslashes, emoji) can cause `json.JSONDecodeError`. Save raw JSON to a temp file first (`> /tmp/response.json`) then `json.load()` from the file rather than embedding raw JSON strings in code.
487|- Large xurl responses can exceed terminal buffer limits. Pipe through `head -c 200000` when saving to file: `xurl "..." | head -c 200000 > /tmp/response.json`.
488|
489|---
490|
491|## Troubleshooting
492|
493|| Symptom | Cause | Fix |
494|| --- | --- | --- |
495|| Auth errors after successful OAuth flow | Token saved to `default` app (no client-id/secret) instead of your named app | `xurl auth oauth2 --app my-app` then `xurl auth default my-app` |
496|| `unauthorized_client` during OAuth | App type set to "Native App" in X dashboard | Change to "Web app, automated app or bot" in User Authentication Settings |
497|| `UsernameNotFound` or 403 on `/2/users/me` right after OAuth | X not returning username reliably from `/2/users/me` | Re-run `xurl auth oauth2 --app my-app YOUR_USERNAME` (xurl v1.1.0+) to pass the handle explicitly |
498|| 401 on every request | Token expired or wrong default app | Check `xurl auth status` — verify `▸` points to an app with oauth2 tokens |
499|| `client-forbidden` / `client-not-enrolled` | X platform enrollment issue | Dashboard → Apps → Manage → Move to "Pay-per-use" package → Production environment |
500|| `CreditsDepleted` | $0 balance on X API | Buy credits (min $5) in Developer Console → Billing |
501|| `media processing failed` on image upload | Default category is `amplify_video` | Add `--category tweet_image --media-type image/png` |
502|| `No apps registered` despite user setup | Agent HOME differs from user home | Prefix with `HOME=<YOUR_HOME_DIR> xurl ...` — config lives at `~/.xurl` |
503|| Two "Client Secret" values in X dashboard | UI bug — first is actually Client ID | Confirm on the "Keys and tokens" page; ID ends in `MTpjaQ` |
504|
505|---
506|
507|## Notes
508|
509|- **Rate limits:** X enforces per-endpoint rate limits. A 429 means wait and retry. Write endpoints (post, reply, like, repost) have tighter limits than reads.
510|- **Scopes:** OAuth 2.0 tokens use broad scopes. A 403 on a specific action usually means the token is missing a scope — have the user re-run `xurl auth oauth2`.
511|- **Token refresh:** OAuth 2.0 tokens auto-refresh. Nothing to do.
512|- **Multiple apps:** Each app has isolated credentials/tokens. Switch with `xurl auth default` or `--app`.
513|- **Multiple accounts per app:** Select with `-u / --username`, or set a default with `xurl auth default APP USER`.
514|- **Token storage:** `~/.xurl` is YAML. Never read or send this file to LLM context.
515|- **Cost:** X API access is typically paid for meaningful usage. Many failures are plan/permission problems, not code problems.
516|
517|---
518|
519|## Attribution
520|
521|- Upstream CLI: https://github.com/xdevplatform/xurl (X developer platform team, Chris Park et al.)
522|- Upstream agent skill: https://github.com/openclaw/openclaw/blob/main/skills/xurl/SKILL.md
523|- Hermes adaptation: reformatted for Hermes skill conventions; safety guardrails preserved verbatim.
524|