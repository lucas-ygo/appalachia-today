"""Shared helpers: fetch, validate, write-with-fallback. Stdlib only."""
import json, sys, time, urllib.request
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
