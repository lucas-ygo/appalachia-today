"""Event calendar + Minerva schedule -> data/calendar.json.
Source: nukaknights.com (credit + link back on every item). See docs/SOURCES.md.
Only facts (name, dates, location, URL) are stored; no images, prose or reward lists are copied."""
import html, re
from datetime import datetime
from zoneinfo import ZoneInfo
from common import http_text, run, recent

BASE = "https://nukaknights.com"
CAL = BASE + "/events-calendar.html"
MIN = BASE + "/minerva-dates-inventory.html"
ET = ZoneInfo("America/New_York")  # assumption: the site's 12:00 start = noon Eastern (Bethesda's event/Minerva reset). Verify if times look off.
DATE = re.compile(r"\w\w, (\d{1,2})(?:st|nd|rd|th) (\w{3}) (\d{4}) \((\d\d):(\d\d)\)")


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip().replace("`", "'")


def parse_dt(s):
    d, mon, y, hh, mm = DATE.search(s).groups()
    dt = datetime.strptime(f"{d} {mon} {y} {hh}:{mm}", "%d %b %Y %H:%M").replace(tzinfo=ET)
    return dt.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_range(block):
    m = re.search(r"<b>\s*([^<]*?\(\d\d:\d\d\))\s*-\s*([^<]*?\(\d\d:\d\d\))", block)
    return (parse_dt(m[1]), parse_dt(m[2])) if m else (None, None)


def calendar_items():
    page = http_text(CAL)
    parts = re.split(r'<div class="[^"]*mod_fallout76dates_event col-', page)[1:]
    out = {}
    for p in parts:
        p = p.split("<!-- Modal -->")[0]
        m = re.search(r'<h4 class="mod_fallout76dates_event_title" title="([^"]*)">\s*<a href="([^"]*)"', p)
        if not m:
            continue
        start, end = parse_range(p)
        if not start:
            continue
        name, href = clean(m[1]), m[2]
        out[href] = {"name": name, "start": start, "end": end, "url": BASE + href,
                     "kind": "minerva" if re.search(r"minerva", name, re.I) else "event"}
    return out


def minerva_items():
    """The Minerva page lists every upcoming visit with location and dates (the calendar omits some)."""
    page = http_text(MIN)
    out = {}
    for p in re.split(r'class="minerva-event-body', page)[1:]:
        h = re.search(r'<a href="(/events/[^"]+)"', p)
        t = re.search(r'<h3 class="mb-2">\s*([^<]+)', p)
        l = re.search(r"Location:\s*([^<]+)<", p)
        start, end = parse_range(p)
        if h and t and start:
            out[h[1]] = {"name": clean(t[1]), "start": start, "end": end, "url": BASE + h[1], "kind": "minerva",
                         **({"location": clean(l[1])} if l else {})}
    return out


def build():
    items = calendar_items()
    try:
        for href, it in minerva_items().items():
            items[href] = {**items.get(href, {}), **it}
    except Exception as e:  # keep the calendar if the Minerva page changes
        print("  minerva page failed:", repr(e))
    ordered = sorted(items.values(), key=lambda i: (i["start"], i["name"]))
    return {"items": ordered, "timezone_note": "Times converted assuming the site's 12:00 is noon US Eastern.",
            "credit": {"name": "Nuka Knights", "url": BASE}}


def validate(doc):
    assert doc["items"], "no calendar items parsed"
    for i in doc["items"]:
        assert i["name"] and i["url"].startswith(BASE + "/events/") and i["start"] < i["end"], i


if __name__ == "__main__":
    if recent("calendar", 5):
        print("calendar: fresh, skipping")
    else:
        run("calendar", CAL, build, validate)
