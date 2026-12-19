"""Fallout 76 creator videos -> data/videos.json. Source: see docs/SOURCES.md.
YouTube channel RSS feeds (no API key). Shorts are dropped via /shorts/<id> check."""
import json, re, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from common import UA, http_text, run

CONFIG = json.loads((Path(__file__).parent / "videos_config.json").read_text())
FEED = "https://www.youtube.com/feeds/videos.xml?channel_id={}"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}
FO76 = re.compile(r"fallout\s*76|fo76|f76|appalachia", re.I)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def is_short(vid):
    """youtube.com/shorts/<id> returns 200 for Shorts and redirects (3xx) to /watch for normal videos."""
    req = urllib.request.Request(f"https://www.youtube.com/shorts/{vid}", method="HEAD", headers={"User-Agent": UA})
    try:
        with urllib.request.build_opener(_NoRedirect).open(req, timeout=15) as r:
            return r.status == 200
    except urllib.error.HTTPError as e:
        if 300 <= e.code < 400:
            return False
        raise


def build():
    items, ok = [], 0
    for ch in CONFIG["channels"]:
        try:
            root = ET.fromstring(http_text(FEED.format(ch["channel_id"])))
        except Exception as e:  # one dead channel must not kill the run
            print(f"  skip {ch['name']}: {e!r}")
            continue
        ok += 1
        n = 0
        for e in root.findall("a:entry", NS):
            title = e.findtext("a:title", "", NS).strip()
            vid = e.findtext("yt:videoId", "", NS)
            desc = e.findtext("m:group/m:description", "", NS) or ""
            if not vid or re.search(r"#shorts?\b", title + " " + desc, re.I):
                continue
            if ch.get("fo76_only") and not FO76.search(title):
                continue
            if is_short(vid):
                continue
            items.append({
                "id": vid, "title": title, "channel": ch["name"],
                "channel_url": f"https://www.youtube.com/channel/{ch['channel_id']}",
                "url": f"https://www.youtube.com/watch?v={vid}",
                "thumbnail": f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg",
                "published": e.findtext("a:published", "", NS),
            })
            n += 1
            if n >= CONFIG["max_per_channel"]:
                break
    assert ok, "no channel feeds reachable"
    items.sort(key=lambda i: i["published"], reverse=True)
    return {"items": items[: CONFIG["max_total"]]}


def validate(doc):
    assert doc["items"], "no videos found"
    for i in doc["items"]:
        assert i["id"] and i["url"].startswith("https://www.youtube.com/watch?v="), i


if __name__ == "__main__":
    run("videos", "https://www.youtube.com/feeds/videos.xml", build, validate)
