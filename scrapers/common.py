"""Shared helpers: fetch, validate, write-with-fallback. Stdlib only."""
import json, re, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
UA = "AppalachiaTodayBot/0.1 (unofficial Fallout 76 fan site; https://github.com/lucas-ygo/appalachia-today)"


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def http(url, data=None, headers=None, tries=3):
    h = {"User-Agent": UA, "Accept": "application/json", **(headers or {})}
    body = json.dumps(data).encode() if data is not None else None
    if body:
        h["Content-Type"] = "application/json"
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=body, headers=h)
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read())
        except Exception as e:  # network, HTTP, bad JSON
            last = e
            time.sleep(2 * (i + 1))
    raise last


def http_text(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            last = e
            time.sleep(2 * (i + 1))
    raise last


def wikitext(page, section=None):
    """Raw wikitext of a Fallout wiki page (or one section index). CC BY-SA content: credit it, copy facts only."""
    from urllib.parse import quote
    url = f"https://fallout.fandom.com/api.php?action=parse&page={quote(page)}&prop=wikitext&format=json&redirects=1"
    if section is not None:
        url += f"&section={section}"
    return http(url)["parse"]["wikitext"]["*"]


def wiki_url(page):
    from urllib.parse import quote
    return "https://fallout.fandom.com/wiki/" + quote(page.strip().replace(" ", "_"), safe="_(),:'")


def unlink(t):
    """[[a|b]] -> b, [[a]] -> a; drop templates, refs, html and bold/italic marks."""
    t = re.sub(r"<ref[^>]*?/>|<ref.*?</ref>|<!--.*?-->", "", t, flags=re.S)
    t = re.sub(r"\{\{[^{}]*\}\}", "", t)
    t = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"<br\s*/?>", "; ", t)
    t = re.sub(r"<[^>]+>", "", t).replace("'''", "").replace("''", "")
    return re.sub(r"\s+", " ", t).strip(" ;")


def recent(name, hours):
    """True if data/<name>.json is fresh and not stale, so slow-changing sources can skip cron runs."""
    old = load(name)
    if not old or old.get("stale"):
        return False
    try:
        t = datetime.strptime(old.get("checked_at") or old["updated_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - t).total_seconds() < hours * 3600
    except Exception:
        return False


def load(name):
    try:
        return json.loads((DATA / f"{name}.json").read_text())
    except Exception:
        return None


def save(name, doc):
    (DATA / f"{name}.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def run(name, source, build, validate):
    """build() -> dict of fields incl. items. On any failure keep last good file, set stale."""
    try:
        doc = {"updated_at": now(), "stale": False, "source": source, **build()}
        validate(doc)
        old = load(name)
        # Keep the old timestamp when content is unchanged, so cron commits only on real change.
        if old and {k: v for k, v in old.items() if k != "updated_at"} == {k: v for k, v in doc.items() if k != "updated_at"}:
            doc["updated_at"] = old["updated_at"]
        doc["checked_at"] = now()  # last successful check, even if content is unchanged
        save(name, doc)
        print(f"{name}: ok ({len(doc['items'])} items)")
    except Exception as e:
        print(f"{name}: FAILED: {e!r}", file=sys.stderr)
        old = load(name)
        if old:
            if not old.get("stale"):
                old["stale"] = True
                save(name, old)
        else:
            save(name, {"updated_at": now(), "stale": True, "source": source, "items": []})
