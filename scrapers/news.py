"""Fallout 76 news -> data/news.json. Source: see docs/SOURCES.md."""
import re
from common import http, run

BASE = "https://fallout.bethesda.net/_api/v1/components/news?tag={}&games=&exclude=&offset=0&locale=en-US"
# The endpoint ignores `offset` and returns only the latest ~6 articles per query, so we query
# several tags (verified: "" = all, news, patchnotes, atomic-shop) and merge/dedupe by URL.
TAGS = ["", "news", "patchnotes"]
WANT = 30


def build():
    seen, items = set(), []
    for tag in TAGS:
        for a in http(BASE.format(tag))["articles"]:
            if a.get("game") == "Fallout 76" and a.get("title") and a.get("url") and a["url"] not in seen:
                seen.add(a["url"])
                items.append({
                    "title": a["title"].strip(),
                    "url": a["url"],
                    "published": a.get("date_raw"),
                    "summary": (a.get("blurb") or "").strip(),
                    "image": a["image"] if str(a.get("image") or "").startswith("https://") else None,
                    "kind": "Patch notes" if re.search(r"patch notes|update notes", a["title"], re.I) else "News",
                })
    items.sort(key=lambda i: i["published"] or "", reverse=True)
    return {"items": items[:WANT]}


def validate(doc):
    assert doc["items"], "no Fallout 76 articles found"
    for i in doc["items"]:
        assert i["title"] and i["url"].startswith("https://"), i


if __name__ == "__main__":
    run("news", "https://fallout.bethesda.net/en/news", build, validate)
