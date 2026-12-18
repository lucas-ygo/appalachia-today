"""Public events list -> data/events.json. Source: Fallout wiki (CC BY-SA), see docs/SOURCES.md."""
import re
from common import wikitext, wiki_url, unlink, run, recent


def build():
    text = wikitext("Fallout 76 public events", 3)
    items = []
    for chunk in text.split("\n|-")[1:]:
        cells = [c for c in re.split(r"\n\|(?!\-)", chunk)]
        # cells[0] = leftovers, [1]=icon, [2]=name(+icon template), [3]=location, [4]=form id
        cells = [c for c in cells if c.strip()]
        links = re.findall(r"^\s*\|?\s*\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", "\n".join(cells), flags=re.M)
        if len(cells) < 3:
            continue
        name_cell = next((c for c in cells if re.match(r"\s*\[\[(?!File:)", c)), None)
        if not name_cell:
            continue
        idx = cells.index(name_cell)
        loc_cell = cells[idx + 1] if idx + 1 < len(cells) else ""
        name = unlink(name_cell.split("\n")[0])
        loc = unlink(loc_cell.split("class=\"hidden\"")[0])
        if name and loc:
            items.append({"name": name, "location": loc, "wiki_url": wiki_url(re.match(r"\s*\[\[([^\]|]+)", name_cell)[1])})
    return {"items": items, "reward_note": "Every public event awards Treasury Notes; per-event reward pools are not published in a structured source."}


def validate(doc):
    assert len(doc["items"]) >= 15, f"only {len(doc['items'])} events parsed"
    for i in doc["items"]:
        assert i["name"] and i["location"], i


if __name__ == "__main__":
    if recent("events", 23):
        print("events: fresh, skipping")
    else:
        run("events", "https://fallout.fandom.com/wiki/Fallout_76_public_events", build, validate)
