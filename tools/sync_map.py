#!/usr/bin/env python3
"""Sync the 17 realms, 4 provinces, monsters, Guardians, Duel maps (including The Flood), and v3.5.0 rules into wiki/assets/."""
import json
from gamedata import APP_DIR, WIKI_DIR, load, thumb, write

AETHER_DIR = APP_DIR / "aether"
OUT = WIKI_DIR / "assets" / "img" / "beasts"

raw = load(
    ["BATTLE", "FRACTURE_MAX", "ABYSS", "ABYSS_INFO", "WYRM_AE", "NODES", "PROVINCES", "GATE_GUARDS", "GUARDIANS_INIT",
     "GUARDIAN_HOME", "SMALL_ART", "SMALL_BEASTS", "HOST_N", "BLESS", "payTxt", "blessTxt", "BEAST_INFO", "COASTAL_NODES", "GATE_HOMES", "DRAFT_POOL", "FACTIONS"],
    """{ nodes: NODES, provinces: PROVINCES, guardians: GUARDIANS_INIT.filter((g) => !g.gate), gates: GATE_GUARDS, small: SMALL_BEASTS, guardianHome: GUARDIAN_HOME,
      beastInfo: BEAST_INFO, coastal: COASTAL_NODES, homes: GATE_HOMES, free: DRAFT_POOL, factions: FACTIONS.map((f) => [f.id, f.name]),
      rules: { monsterLives: BATTLE.mon, gateLives: BATTLE.gate, smallLives: BATTLE.small, winGlory: BATTLE.win, neutralTroops: HOST_N, abyssLives: ABYSS.hp,
        abyssReward: ABYSS_INFO.reward, tartarusDuel: FRACTURE_MAX, tartarusWar: FRACTURE_MAX_4P } }""",
)

chosen = json.loads((AETHER_DIR / "chosen.json").read_text(encoding="utf-8"))
aether_maps = json.loads((AETHER_DIR / "maps.json").read_text(encoding="utf-8"))

lair = {g["nid"]: g["id"] for g in raw["guardians"]}
gate = {g["nid"]: g for g in raw["gates"]}
small = {g["nid"]: g for g in raw["small"]}
home_prov = {n["province"]: n["home"] for n in raw["nodes"] if n.get("home")}

realms = []
for n in raw["nodes"]:
    nid = n["id"]
    traits = [t for t, on in (
        ("Home", n.get("home")), ("Monster lair", nid in lair), ("Guardian", nid in gate), ("Tartarus", n.get("tartarus")),
        ("Mountain Peak", n.get("peak")), ("Coastal", nid in raw["coastal"]), ("Oracle", n.get("oracle"))) if on]
    realms.append({
        "id": nid, "name": n["name"], "suit": n["suit"], "province": n["province"], "home": n.get("home"),
        "tartarus": bool(n.get("tartarus")), "x": n["x"], "y": n["y"], "traits": traits,
        "start": n.get("home"),  # since 3.5.0 a god starts with the Home alone
        "adj": list(raw["homes"].values()) if n.get("tartarus") else n["adj"],
        "monster": lair.get(nid), "guardian": gate[nid]["name"] if nid in gate else None,
        "small": small[nid]["name"] if nid in small else None,
    })

beasts = []
for g in raw["guardians"]:
    info = raw["beastInfo"][g["id"]]
    beasts.append({
        "id": g["id"], "name": g["name"], "short": info["short"], "lairId": g["nid"], "homeFaction": raw["guardianHome"][g["nid"]],
        "lives": int(chosen.get("hBig", 4)), "prize": f"+{int(chosen.get('big', 8))} Glory",
        "help": info["line"], "helpDesc": f"Slaying this monster grants +{int(chosen.get('big', 8))} Glory and opens its realm.",
        "img": thumb(f"tita_card_bound_{g['id']}.webp", OUT / f"bound_{g['id']}.webp", 420, 82),
    })

rules = {
    "version": "3.5.0",
    "goalDuel": int(chosen.get("goal", 100)),
    "goalFour": 80,
    "winGloryDuel": int(chosen.get("win", 8)),
    "winGloryFour": 4,
    "smallLives": 2,  # every small monster on the boards of 3.5.0 is "tiny"
    "smallGlory": int(chosen.get("tiny", 2)),
    "monsterLives": int(chosen.get("hBig", 4)),
    "monsterGlory": int(chosen.get("big", 8)),
    "gateLives": 7,
    "gateGlory": 8,
    "abyssLives": int(chosen.get("hAbyss", 10)),
    "abyssGloryDuel": int(chosen.get("abyss", 25)),
    "abyssGloryFour": 15,
    "tartarusRound": int(chosen.get("tart", 6)),
    "boards": {
        "titanomachy_small": len(aether_maps["titanomachy_small"]["nodes"]),
        "flood_small": len(aether_maps["flood_small"]["nodes"]),
        "four": len(aether_maps["four"]["nodes"]),
    },
}

write("map.json", {
    "version": "3.5.0",
    "provinces": [{**{k: p[k] for k in ("id", "name", "color", "nodes")}, "faction": home_prov.get(p["id"])} for p in raw["provinces"]],
    "realms": realms, "beasts": beasts, "rules": rules,
})
for n in ("map", "map_a", "map_b", "map_flood"):
    thumb(f"tita_{n}.webp", WIKI_DIR / "assets" / "img" / f"{n}.webp", 1280, 82)
print(f"SYNCED MAP (v3.5.0): {len(realms)} realms, {len(raw['provinces'])} provinces, {len(beasts)} monsters, rules={rules}")
