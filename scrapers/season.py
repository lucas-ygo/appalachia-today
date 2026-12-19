"""Current season -> data/scoreboard.json. Source: Fallout wiki (CC BY-SA), see docs/SOURCES.md."""
import re
from datetime import datetime
from common import http, wikitext, wiki_url, unlink, run, recent

MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], 1)}


def parse_date(t):
    m = re.search(r"([A-Z][a-z]+)\s+(\d{1,2}),\s*(\d{4})", t)
    return f"{m[3]}-{MONTHS[m[1]]:02d}-{int(m[2]):02d}" if m else None


def link_target(cell):
    m = re.search(r"\[\[([^\]|]+)", cell)
    return m[1].strip() if m else None


def legacy_rows():
    """Legacy (retro) seasons: wiki section 7 of 'Fallout 76 seasons'."""
    text = wikitext("Fallout 76 seasons", 7)
    rows = []
    for chunk in text.split("\n|-")[1:]:
        cells = [re.sub(r"^\s*style=[^|]*\|", "", c).strip() for c in re.split(r"\n\|", chunk)[1:]]
        if len(cells) < 3:
            continue
        m = re.search(r"\((\d+)\)", cells[0])
        dates = re.split(r"\s+-\s+", cells[2])
        rows.append({
            "number": int(m[1]) if m else None,
            "name": re.sub(r"\s*\(\d+\)$", "", unlink(cells[0])),
            "wiki_page": link_target(cells[0]),
            "alongside": re.sub(r"\s*\(\d+\)$", "", unlink(cells[1])),
            "starts": parse_date(dates[0]),
            "ends": parse_date(dates[1]) if len(dates) > 1 else None,
            "ends_text": unlink(dates[1]) if len(dates) > 1 else "",
        })
    return rows


def page_image(page):
    """Thumbnail URL of a wiki page (hotlinked, credited to the Fallout Wiki)."""
    from urllib.parse import quote
    if not page:
        return None
    d = http("https://fallout.fandom.com/api.php?action=query&prop=pageimages&piprop=thumbnail&pithumbsize=480&format=json&redirects=1&titles=" + quote(page))
    for pg in d.get("query", {}).get("pages", {}).values():
        return (pg.get("thumbnail") or {}).get("source")
    return None


def build():
    text = wikitext("Fallout 76 seasons", 5)
    rows = []
    for chunk in text.split("\n|-")[1:]:
        cells = [c.split("|", 1)[-1] if c.lstrip().startswith("style") else c.lstrip("|") for c in re.split(r"\n\|", chunk)[1:]]
        cells = [re.sub(r"^[^|\[\]{}]*style=[^|]*\|", "", c).strip() for c in cells]
        if len(cells) < 4 or not cells[0].strip().isdigit():
            continue
        dates = cells[3]
        parts = re.split(r"\s+-\s+", dates)
        rows.append({
            "number": int(cells[0]),
            "name": unlink(cells[1]),
            "update": unlink(cells[2]),
            "wiki_page": link_target(cells[1]),
            "starts": parse_date(parts[0]),
            "ends": parse_date(parts[1]) if len(parts) > 1 else None,
            "ends_text": unlink(parts[1]) if len(parts) > 1 else "",
        })
    rows.sort(key=lambda r: r["number"])
    cur = rows[-1]
    page = cur["wiki_page"]
    legacy = legacy_rows()
    leg = legacy[-1] if legacy else None
    if leg and leg["wiki_page"]:
        leg["wiki_url"] = wiki_url(leg["wiki_page"])
        leg["image"] = page_image(leg["wiki_page"])
    cur_image = page_image(page)
    return {
        "legacy": leg,
        "legacy_history": legacy[:-1],
        "current": {**cur, "wiki_url": wiki_url(page) if page else None, "image": cur_image},
        "items": rows[-6:],  # current + recent seasons
        "rewards_note": "Reward lists are not machine-readable on the wiki; link out to the season page.",
    }


def validate(doc):
    c = doc["current"]
    assert c["name"] and c["starts"], c
    assert len(doc["items"]) >= 3
    assert doc["legacy"] is None or (doc["legacy"]["name"] and doc["legacy"]["starts"]), doc["legacy"]
    assert [r["number"] for r in doc["items"]] == sorted(r["number"] for r in doc["items"])


if __name__ == "__main__":
    if recent("scoreboard", 11):
        print("scoreboard: fresh, skipping")
    else:
        run("scoreboard", "https://fallout.fandom.com/wiki/Fallout_76_seasons", build, validate)
