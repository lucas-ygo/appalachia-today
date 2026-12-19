"""Weekly nuke codes -> data/nuke-codes.json. Source: Nukacrypt GraphQL, see docs/SOURCES.md."""
import re
from common import http, run, load, now

URL = "https://api.nukacrypt.com/graphql"
SILOS = ["alpha", "bravo", "charlie"]


def build():
    r = http(URL, {"query": "{ nukeCodes { alpha bravo charlie } }"})
    codes = r["data"]["nukeCodes"]
    items = [{"silo": s.title(), "code": codes[s]} for s in SILOS]
    old = load("nuke-codes")
    same = old and [i["code"] for i in old.get("items", [])] == [i["code"] for i in items]
    changed = old["codes_changed_at"] if same and old.get("codes_changed_at") else now()
    # Keep our own archive of past code sets (we only know when we first saw each set).
    history = list((old or {}).get("history", []))
    if old and not same and old.get("items"):
        history.insert(0, {"first_seen": old.get("codes_changed_at") or old["updated_at"], "last_seen": old.get("checked_at") or old["updated_at"],
                           "codes": {i["silo"]: i["code"] for i in old["items"]}})
    return {"items": items, "codes_changed_at": changed, "history": history[:52]}


def validate(doc):
    assert len(doc["items"]) == 3
    for i in doc["items"]:
        assert re.fullmatch(r"\d{8}", i["code"]), f"bad code for {i['silo']}"


if __name__ == "__main__":
    run("nuke-codes", "https://nukacrypt.com", build, validate)
