"""Fallout 76 news -> data/news.json. Source: see docs/SOURCES.md."""
import re
from common import http, run

BASE = "https://fallout.bethesda.net/_api/v1/components/news?tag=&games=&exclude=&offset={}&locale=en-US"
WANT, MAX_PAGES = 20, 8


def build():
    items, offset = [], 0
    for _ in range(MAX_PAGES):
        page = http(BASE.format(offset))
        arts = page["articles"]
        for a in arts:
            if a.get("game") == "Fallout 76" and a.get("title") and a.get("url"):
                items.append({
                    "title": a["title"].strip(),
                    "url": a["url"],
                    "published": a.get("date_raw"),
                    "summary": (a.get("blurb") or "").strip(),
                    "kind": "Patch notes" if re.search(r"patch notes|update notes", a["title"], re.I) else "News",
                })
        offset += len(arts)
        if len(items) >= WANT or not page.get("hasMore") or not arts:
            break
    return {"items": items[:WANT]}


def validate(doc):
    assert doc["items"], "no Fallout 76 articles found"
    for i in doc["items"]:
        assert i["title"] and i["url"].startswith("https://"), i


if __name__ == "__main__":
    run("news", "https://fallout.bethesda.net/en/news", build, validate)
