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
| News & patch notes | `data/news.json` | TBD (official) | planned |
| Nuke codes | `data/nuke-codes.json` | TBD (community tracker) | planned |
| Events, Scoreboard, Daily Ops, Atomic Shop | — | TBD | coming soon |
