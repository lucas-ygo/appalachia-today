"""Atomic Shop monthly article -> data/atomic-shop.json. Source: Bethesda news article, see docs/SOURCES.md."""
import re
from html.parser import HTMLParser
from common import http, http_text, run

LIST = "https://fallout.bethesda.net/_api/v1/components/news?tag=atomic-shop&games=&exclude=&offset=0&locale=en-US"


class Article(HTMLParser):
    """Walks <h3> (week) / <h4> (section) / <p> / <table> inside <article-elements>."""
    def __init__(self):
        super().__init__()
        self.in_art = False
        self.tag = None
        self.buf = ""
        self.row = None
        self.cell = None
        self.events = []  # (kind, payload)

    def handle_starttag(self, tag, attrs):
        if tag == "article-elements":
            self.in_art = True
        if not self.in_art:
            return
        if tag in ("h3", "h4", "p"):
            self.tag, self.buf = tag, ""
        elif tag == "table":
            self.events.append(("table", []))
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            self.cell = ""

    def handle_endtag(self, tag):
        if tag == "article-elements":
            self.in_art = False
        if not self.in_art:
            return
        if tag == self.tag:
            self.events.append((tag, re.sub(r"\s+", " ", self.buf).strip()))
            self.tag = None
        elif tag in ("td", "th") and self.cell is not None:
            self.row.append(re.sub(r"\s+", " ", self.cell).strip())
            self.cell = None
        elif tag == "tr" and self.row:
            self.events[-1][1].append(self.row)
            self.row = None

    def handle_data(self, d):
        if self.cell is not None:
            self.cell += d
        elif self.tag:
            self.buf += d


def build():
    arts = [a for a in http(LIST)["articles"] if a.get("game") == "Fallout 76" and "Monthly Update" in a["title"]]
    arts.sort(key=lambda a: a["date_raw"], reverse=True)
    art = arts[0]
    year = int(art["date_raw"][:4])
    art_month = int(art["date_raw"][5:7])
    MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

    def with_year(md):  # "January 1" in a December article belongs to next year
        mon = MONTHS.index(md.split()[0]) + 1
        return f"{md}, {year + (1 if mon < art_month else 0)}"
    p = Article()
    html = http_text(art["url"])
    p.feed(html)
    # The article carries one hero image (no per-item art). Keep the 1920w banner URL as-is (signed Cloudinary URL).
    hero = None
    m = re.search(r'<img alt="([^"]*)"[^>]*srcSet="(https://res\.cloudinary\.com/[^" ]+) 1920w"', html)
    if m:
        hero = {"url": m[2], "alt": m[1].replace("&#x27;", "'")}
    weeks, extras, week, section, last_p = [], [], None, None, ""
    for kind, v in p.events:
        if kind == "h3" and v.lower().startswith("week of"):
            week = {"week": v, "featured": [], "daily": []}
            weeks.append(week)
            section = None
        elif kind == "h4":
            section = v
            if week is None:
                extras.append({"title": v, "text": ""})
        elif kind == "p":
            last_p = v
            if week is None and extras and not extras[-1]["text"]:
                extras[-1]["text"] = v
            if week is not None and section and "featured" in section.lower() and not week.get("note"):
                week["note"] = v
        elif kind == "table" and week is not None and len(v) > 1:
            head = [h.lower() for h in v[0]]
            for r in v[1:]:
                if "available on" in head:
                    m = re.match(r"([A-Z][a-z]+ \d{1,2})", r[2])
                    week["daily"].append({"item": r[0], "price": r[1], "date": m and with_year(m[1]), "date_text": r[2]})
                else:
                    week["featured"].append({"item": r[0], "price": r[1]})
    return {
        "article_title": art["title"],
        "article_url": art["url"],
        "article_date": art["date_raw"],
        "image": hero,
        "perks": [e for e in extras if e["text"]],
        "items": weeks,
    }


def validate(doc):
    assert doc["items"], "no weeks parsed"
    for w in doc["items"]:
        assert w["featured"] and w["daily"], f"empty week {w['week']}"
        for d in w["daily"]:
            assert d["item"] and d["price"], d


if __name__ == "__main__":
    run("atomic-shop", "https://fallout.bethesda.net/en/news (tag atomic-shop)", build, validate)
