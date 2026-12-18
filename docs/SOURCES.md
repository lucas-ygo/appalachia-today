# Data sources

Each section reads one file from `data/<name>.json`, written by a scraper in `scrapers/`
(not built yet). If a scraper fails it must keep the last good file and set `"stale": true`.

## File format (all scrapers)

```json
{ "updated_at": "2026-12-18T10:00:00Z", "stale": false, "source": "https://…", "items": [] }
```

Extra section-specific fields are allowed (e.g. `valid_until` for nuke codes).
The front end flags a section "May be out of date" if `stale` is true or `updated_at`
is older than the section's `maxAgeHours` (see `src/lib/sections.ts`).

| Section | File | Source | Status |
|---|---|---|---|
| News & patch notes | `data/news.json` | Bethesda news JSON (see below) | live |
| Nuke codes | `data/nuke-codes.json` | Nukacrypt GraphQL (see below) | live |
| Events, Scoreboard, Daily Ops, Atomic Shop | — | TBD | coming soon |

## Picks (verified 2026-12-18, approved by Lucas)

Scrapers: `scrapers/news.py`, `scrapers/nuke_codes.py` (shared helpers in `scrapers/common.py`, stdlib only). Run `python scrapers/news.py` from the repo root. Cron: `.github/workflows/scrape.yml`, every 4h, commits only when data changed. On failure a scraper keeps the last good file and sets `stale: true`.

### News & patch notes: Bethesda Fallout news feed (primary)
- Page: https://fallout.bethesda.net/en/news (the page's own JS loads articles from the endpoint below).
- Endpoint: `GET https://fallout.bethesda.net/_api/v1/components/news?tag=&games=&exclude=&offset=0&locale=en-US`
  returns `{articles[], total, hasMore}`. Article fields: `title, blurb, date_raw (ISO), date, game, url, image, tag, id`.
- It covers all Fallout games. Keep items where `game == "Fallout 76"`. The `games=` filter accepted none of the values tried, so filter client-side and page with `offset`.
- Patch notes are ordinary articles, so match titles containing "Patch Notes". Link out only; do not copy images.
- Caveats: it is an undocumented internal API and may change. https://fallout.bethesda.net/robots.txt returns 403 (no robots file served) and no ToS on scraping was checked or found. Fetch once per run, send a descriptive User-Agent.
- Frequency: every 4h with the shared cron. Fallback options: Fallout wiki MediaWiki API (`https://fallout.fandom.com/api.php`, e.g. page "Fallout 76 patches", works, but is community content under CC BY-SA and robots.txt sits behind a Cloudflare challenge), or Google News RSS (`news.google.com/rss/search?q=fallout+76`), which gives headlines only.

### Nuke codes: Nukacrypt (community tracker)
- Site: https://nukacrypt.com (robots.txt: `User-agent: *` / `Disallow:` = everything allowed). No ToS page found.
- Endpoint: `POST https://api.nukacrypt.com/graphql`, `Content-Type: application/json`,
  body `{"query":"{ nukeCodes { alpha bravo charlie } }"}`
  returns `{"data":{"nukeCodes":{"alpha":"########","bravo":"########","charlie":"########"}}}`.
- No expiry field exists, so `valid_until` is not set. The file records `codes_changed_at` (when the codes last differed from the previous run) instead. Add `valid_until` once the weekly reset time is confirmed.
- Caveats: this is the site's own app API, not a documented public one. Credit Nukacrypt on the page.
- Frequency: every 4h with the shared cron (add a reset-day cron once the reset time is confirmed).
- Fallback: none picked yet (other trackers not verified).
