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
| Scoreboard / season | `data/scoreboard.json` | Fallout wiki MediaWiki API | live (`scrapers/season.py`) |
| Events & reward pools | `data/events.json` | Wiki event list + news announcements (from news.json) | live, partial (`scrapers/events.py`) |
| Atomic Shop | `data/atomic-shop.json` | Bethesda monthly Atomic Shop article | live (`scrapers/atomic_shop.py`) |
| Creator videos | `data/videos.json` | YouTube channel RSS (see below) | live (`scrapers/videos.py`) |
| Event & Minerva schedule | `data/calendar.json` | Nuka Knights event calendar + Minerva pages (see below) | live (`scrapers/nukaknights.py`) |
| Daily Ops / Expeditions | — | none | static guide page |
| Guides & builds | `src/lib/guides.ts` | Written for this site; links to Fallout Wiki | static (9 guides) |
| Tools & trackers | `src/pages/tools.astro` | Client-side only: Daily Ops reset (1pm ET), season end from `scoreboard.json`, localStorage checklist | static |

### Images (added 2026-12-19)
- News/home thumbnails: the `image` field of each article from the Bethesda news JSON (Cloudinary URLs), hotlinked at small size, linking to the article, credited "Bethesda Softworks". Hidden automatically if they fail to load. Stored in `data/news.json` as `image`.
- Video thumbnails: YouTube (i.ytimg.com) via the channel RSS.
- Atomic Shop: one hero banner from the monthly article (the first Cloudinary `<img>` with a 1920w srcSet), stored as `image` in `data/atomic-shop.json`, hotlinked, linked to the article, credited, hidden on load failure. The article has no per-item images, and the Fallout wiki has no reliable item-to-image mapping (search returned wrong files, images are Bethesda art), so individual items have no pictures.
- Everything else (hero banner, section/guide icons) is original SVG in `src/components/Hero.astro` and `Icon.astro`.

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

## Picks for remaining sections (researched 2026-12-18, approved by Lucas, built)

Fallout wiki notes (apply to all wiki picks): API `https://fallout.fandom.com/api.php` works with a descriptive User-Agent (`action=parse&page=<Title>&prop=wikitext&format=json`, `action=query&list=search`). Content is CC BY-SA 3.0, so credit "Fallout Wiki (Fandom)" with a link and do not copy prose or images, only facts/dates. robots.txt returns 403 (Cloudflare), no ToS permission checked. Community-edited, so it can lag or be wrong. One request per page per run.

### Scoreboard / season tracker: Fallout wiki (good)
- `Fallout 76 seasons` page, section 5 ("Seasons") is a wikitable: season number, name, alongside-update, availability dates, days. The last row is the current season (now 27 "You're S.P.E.C.I.A.L.", Dec 1 2026 to March 2027, end date "?" until announced).
- Season page (e.g. `You're SPECIAL (season)`): infobox has `began`, `ended`, `alongside`; section 2 "Rewards" lists rewards (verify its table format when building; it is only ~2 KB of wikitext so parse is cheap).
- No source gives live player rank or per-day SCORE. Link to the wiki `Fallout 76 score` page for the SCORE-per-level and challenge detail instead.
- **Retro / legacy season (added 2026-12-19):** the wiki calls reruns "Legacy seasons" (introduced with The Slasher update; one legacy season runs alongside the current one for a full season). Same page, section 7 table: legacy season name (number), "Ran Alongside", availability dates, days. `scrapers/season.py` writes the last row to `legacy` (and earlier ones to `legacy_history`). Currently: The City of Steel (S10), alongside S27, Dec 1 2026 to March 2027 (end date TBA). No Bethesda news article about legacy seasons was found in the news feed, Board images (added 2026-12-19, Lucas approved hotlinking): `action=query&prop=pageimages&piprop=thumbnail&pithumbsize=480` on each season's wiki page, hotlinked from static.wikia.nocookie.net, credited to the Fallout Wiki, hidden if it fails to load.
- Fallback: https://fallout.bethesda.net/en-US/seasons (301 redirect, not checked further).
- Frequency: every 12h is plenty.

### Events & reward pools: partial
- Evergreen list: wiki `Fallout 76 public events` (also `Mutated public events`, `Fallout 76 community events`). Good for a static "events guide", not for "what is live now".
- Live promos (double XP weekends, Free-to-Play, community events, event schedules) are only announced in Bethesda news articles, already fetched by `scrapers/news.py`. Cheapest approach: surface FO76 news items whose title matches event words (Event, Weekend, Double, Week, Season) in an "Announcements" strip. No structured live schedule or per-event reward-pool feed exists anywhere found.
- Frequency: rides the news cron.

### Atomic Shop rotation: partial
- Bethesda publishes one "Atomic Shop Monthly Update: <Month> <Year>" article per month (found in the news JSON, e.g. 2026-12-01) listing the free Fallout 1st item, the free monthly plushie, and featured bundles per week. Pick: find the newest FO76 news item titled "Atomic Shop Monthly Update", fetch its `url` and parse the HTML text sections ("Week of December 1", "Featured Offers", ...). This is HTML scraping of a plain article, so expect it to break on layout change; keep the raw section text as a fallback and link out.
- Gives monthly/weekly featured bundles only, not the full daily rotation or live prices.
- Wiki `Atomic Shop/*` pages are mostly stale (last edits 2023 to Mar 2026), not a rotation source. Nukacrypt's GraphQL has no shop data (queries available: esm*, files, games, nukeCodes, patches, posts).
- Frequency: daily is enough (new article monthly).

### Daily Ops & Expeditions: no good source
- Daily Ops rotate daily at 1:00pm Eastern with randomized mission and mutation, but nothing found publishes today's rotation (wiki `Daily Ops` and `Daily Ops/Variables` are evergreen descriptions only). Expeditions have no tracker found either.
- Recommendation: a static Guides page (Uplink and Decryption descriptions, mutations list from `Daily Ops/Variables`, reset time) rather than a live section, or drop the live section.

### Known issue seen while researching
- The Bethesda news endpoint appears to ignore `offset` (every offset returned the same page of 4 FO76 items), so `news.py` likely only ever sees the latest page. Worth a separate check.

### Implementation notes (built 2026-12-18)
- News: the endpoint ignores `offset` entirely (and `exclude`, `page`, `limit`), returning only the latest 6 articles per query. The old pager re-read the same page, producing duplicates. `news.py` now queries tags `""`, `news`, `patchnotes` and dedupes by URL. Other working tag: `atomic-shop`. The `games=` filter returns nothing for any value tried.
- Season (`season.py`): parses the wikitable in section 5 of "Fallout 76 seasons". The current season is the highest number. The wiki's Rewards section for season 27 is an empty "Section needed" stub, so rewards are link-out only. Skips itself if the file is under 11h old.
- Events (`events.py`): parses the wikitable in section 3 of "Fallout 76 public events" (name, location). Page layout changes would trip the validator (needs 15+ events). Skips if file under 23h old. The page's announcements strip filters news.json by title keywords at build time.
- Atomic Shop (`atomic_shop.py`): finds the newest "Monthly Update" via the news endpoint `tag=atomic-shop`, then parses the article HTML with `html.parser` (h3 "Week of …" > h4 "Featured Offers"/"Weekly Offers" > tables; Fallout 1st and plushie perks are the h4s before the first week). Daily deals have dates, so the front end (`TodayDeal.astro`) picks today's deal in the browser (deal day rolls over at 12:00 ET). A day with no matching row shows nothing.

## Creator videos (added 2026-12-19)

- File: `data/videos.json`, scraper `scrapers/videos.py`, creator list in `scrapers/videos_config.json` (edit this to add/remove channels; `fo76_only` keeps only titles mentioning Fallout 76). Stdlib only; runs every 4h in `scrape.yml`.
- Source: YouTube channel RSS `https://www.youtube.com/feeds/videos.xml?channel_id=<UC…>` (no key, latest 15 per channel). One request per channel per run, descriptive User-Agent.
- Shorts filter: drop entries tagged `#short(s)` and any id where `HEAD https://www.youtube.com/shorts/<id>` returns 200 (normal videos answer 3xx redirect to /watch). If YouTube changes this behaviour, only the `is_short` function needs fixing.
- Item fields: `id, title, channel, channel_url, url, thumbnail (i.ytimg.com), published`. Thumbnails are YouTube's own, hotlinked; videos are linked out, never embedded.
- A dead channel feed is skipped; if all fail the last good file is kept and marked stale.

Re-checked 2026-12-19 (thorough search, still no source): Bethesda's own Daily Ops articles only describe the pools (locations, factions, mutations) as randomized daily and never publish a daily result. Nukacrypt GraphQL has no Daily Ops query. The only "today's Daily Ops" listing found was the fan blog fallout-blog.pages.dev ("Daily Fallout 76 Briefing"): last post 2026-06-30, no stated source, and one post admits the rotation "wasn't posted in pre-crawled sources", so it looks auto-generated and unreliable; not used. Google Sheets and Fandom pages found are static guides. Revisit if a community tracker with an API appears.

## Nuka Knights comparison (researched 2026-12-19, approved by Lucas)
(Superseded 2026-12-19: Lucas approved using their calendar and Minerva schedule, see next section. Everything else below is still not scraped.) Its robots.txt allows everything except `/cms/`. Its features: sticky bar with nuke codes + season countdown, event calendar (community-curated, forward-dated), Minerva schedule, nuke code history, Atomic Shop weekly articles, datamining/insider/PTS/builds/maps/tips articles, polls, comments and accounts, tools (AP calculator, CAMP item DB, shop currency converter, interactive map), Discord bot, mobile app, German/English.
Built here from our own sources: global status bar (nuke codes + season day/countdown, from `nuke-codes.json` and `scoreboard.json`); nuke code history (`history` in `nuke-codes.json`, accumulated by `scrapers/nuke_codes.py` from when tracking began, no backfill).
Not matched and why: forward event calendar, Minerva schedule, datamining/insider (no public structured source; theirs is hand-curated, so copying would be taking their content); accounts, comments, polls (need a backend); German version, push app, Discord bot (out of scope for a static site).

## Nuka Knights event calendar + Minerva schedule (approved by Lucas 2026-12-19)
- File `data/calendar.json`, scraper `scrapers/nukaknights.py` (stdlib only). Items: `name, kind (event|minerva), start, end (UTC ISO), url, location (Minerva only)`; top-level `credit` and `timezone_note`.
- Pages (server-rendered HTML, English): `https://nukaknights.com/events-calendar.html` and `https://nukaknights.com/minerva-dates-inventory.html`. No API, RSS or ToS page exists; robots.txt only disallows `/cms/`. Two requests per run, descriptive User-Agent, scraper skips itself unless the file is over 5h old (cron runs every 4h, so effectively every 8h).
- Calendar parse: blocks split on `mod_fallout76dates_event col-`; title+link from `<h4 class="mod_fallout76dates_event_title" title=…><a href=…>`; dates from the first `<b>Tu, 15th Dec 2026 (12:00) - … (12:00)</b>`. Minerva parse: blocks split on `minerva-event-body`; name in `<h3 class="mb-2">`, `Location: …`, same date format. The Minerva page has visits the calendar omits, so it is merged in by URL.
- Time zone is not stated on the site. Starts are always 12:00, so we assume noon US Eastern (matches Bethesda event resets) and convert to UTC. If a start time looks an hour or more off, change `ET` in the scraper.
- Terms: we copy only facts (names, dates, locations, URLs) and link every item back to its Nuka Knights page, credited in the events page footer note. No images, descriptions or reward lists are copied or hotlinked (their images are Bethesda art; reward lists load via JS). Their footer says content is © its respective owners, so keep it to facts and links. If they ask us to stop, remove the scraper and the Upcoming schedule section.
- Breakage: a layout change makes `validate` fail (needs items with name, `/events/` URL, start < end), the last good file is kept and marked stale.
