#!/usr/bin/env python3
"""Sync the two war maps (v4.0.0, 15 realms each), their monsters and the rules into wiki/assets/. The old one (17 realms): archive/before_4.0.0/sync_map.py"""
import json
import re
from gamedata import APP_DIR, WIKI_DIR, thumb, write

AETHER = APP_DIR / "aether"
maps = json.loads((AETHER / "maps.json").read_text(encoding="utf-8"))
chosen = json.loads((AETHER / "chosen.json").read_text(encoding="utf-8"))
NAME = dict(re.findall(r"(\w+): '([^']+)'", re.search(r"const BEAST = \{(.*?)\};", (AETHER / "game.js").read_text(encoding="utf-8"), re.S).group(1)))
LIVES = {"tiny": chosen["hTiny"], "big": chosen["hBig"], "gate": chosen["hGate"]}
GLORY = {"tiny": chosen["tiny"], "big": chosen["big"], "gate": chosen["gate"]}
OUT = WIKI_DIR / "assets" / "img" / "beasts"
BOARDS = [("titanomachy_small", "Titanomachy", "tita_map.webp", "map.webp", "abyss", "The Abyss Lord"), ("flood_small", "The Flood", "tita_map_flood.webp", "map_flood.webp", "cetus", "Cetus")]
beasts, boards = {}, []
for key, name, src, dst, lord, lord_name in BOARDS:
    realms = []
    for n in maps[key]["nodes"]:
        home = next(iter(n.get("start") or {}), None)
        tart = n["id"] == "tartarus"
        mon = n.get("mon")
        if mon:
            b = beasts.setdefault(mon["id"], {"id": mon["id"], "name": NAME[mon["id"]], "img": thumb(f"tita_port_{mon['id']}.webp", OUT / f"port_{mon['id']}.webp", 420, 82), "lairs": []})
            b["lairs"].append({"board": name, "realm": n["name"], "lives": LIVES[mon["kind"]], "glory": GLORY[mon["kind"]]})
        realms.append({"id": n["id"], "name": n["name"], "x": n["x"], "y": n["y"], "sea": bool(n.get("sea")), "home": home, "tartarus": tart, "safe": bool(n.get("safe")),
                       "adj": [m["id"] for m in maps[key]["nodes"] if m.get("start")] if tart else n["adj"],
                       "monster": mon and {"id": mon["id"], "name": NAME[mon["id"]], "lives": LIVES[mon["kind"]], "glory": GLORY[mon["kind"]]}})
    beasts[lord] = {"id": lord, "name": lord_name, "img": thumb(f"tita_port_{lord}.webp", OUT / f"port_{lord}.webp", 420, 82), "lairs": [{"board": name, "realm": next(r["name"] for r in realms if r["tartarus"]), "lives": chosen["hAbyss"], "glory": chosen["abyss"]}]}
    boards.append({"id": key, "name": name, "img": thumb(src, WIKI_DIR / "assets" / "img" / dst, 1280, 82), "realms": realms, "roads": maps[key].get("curves", [])})
rules = {k: chosen[k] for k in ("goal", "win", "raze", "start", "carry", "marches", "march", "rolls", "full", "b1", "b2", "b3", "tart", "hAbyss", "abyss", "recMax")}
write("map.json", {"version": "4.0.0", "boards": boards, "beasts": sorted(beasts.values(), key=lambda b: (min(l["lives"] for l in b["lairs"]), b["name"])), "rules": rules})
print("SYNCED MAP (v4.0.0):", [(b["name"], len(b["realms"])) for b in boards], len(beasts), "monsters", rules)
