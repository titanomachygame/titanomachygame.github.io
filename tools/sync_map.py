#!/usr/bin/env python3
"""Sync the 17 realms, 4 provinces, monsters, Typhon and the Abyss Lord from the game into wiki/assets/."""
from gamedata import WIKI_DIR, load, number, thumb, write

OUT = WIKI_DIR / "assets" / "img" / "beasts"

raw = load(
    ["BATTLE", "FRACTURE_MAX", "TYPHON_FRACTURE", "ABYSS", "ABYSS_INFO", "WYRM_VP", "NODES", "PROVINCES", "GUARDIANS_INIT",
     "GUARDIAN_HOME", "OWN_BEAST_VP", "BEAST_INFO", "COASTAL_NODES", "GATE_HOMES", "DRAFT_POOL", "FACTIONS"],
    """{ nodes: NODES, provinces: PROVINCES, guardians: GUARDIANS_INIT, guardianHome: GUARDIAN_HOME, own: OWN_BEAST_VP,
      beastInfo: BEAST_INFO, coastal: COASTAL_NODES, homes: GATE_HOMES, free: DRAFT_POOL, factions: FACTIONS.map((f) => [f.id, f.name]),
      rules: { monsterLives: BATTLE.mon, typhonLives: BATTLE.typhon, typhonAt: TYPHON_FRACTURE, abyssLives: ABYSS.hp,
        abyssReward: ABYSS_INFO.reward, tartarusDuel: FRACTURE_MAX, tartarusWar: FRACTURE_MAX_4P } }""",
)
raw["rules"]["typhonAether"] = number(r"slew Typhon \(\+(\d+) Aether\)")

lair = {g["nid"]: g["id"] for g in raw["guardians"]}
home_prov = {n["province"]: n["home"] for n in raw["nodes"] if n.get("home")}

realms = []
for n in raw["nodes"]:
    nid = n["id"]
    traits = [t for t, on in (
        ("Home", n.get("home")), ("Monster lair", nid in lair), ("Tartarus", n.get("tartarus")),
        ("Mountain Peak", n.get("peak")), ("Coastal", nid in raw["coastal"]), ("Oracle", n.get("oracle"))) if on]
    realms.append({
        "id": nid, "name": n["name"], "suit": n["suit"], "province": n["province"], "home": n.get("home"),
        "tartarus": bool(n.get("tartarus")), "x": n["x"], "y": n["y"], "traits": traits,
        # who stands here when the war begins: every faction holds its Home and the free realms of its Province
        "start": n.get("home") or (home_prov.get(n["province"]) if nid in raw["free"] else None),
        "adj": list(raw["homes"].values()) if n.get("tartarus") else n["adj"],
        "monster": lair.get(nid),
    })

beasts = []
for g in raw["guardians"]:
    info = raw["beastInfo"][g["id"]]
    beasts.append({
        "id": g["id"], "name": g["name"], "short": info["short"], "lairId": g["nid"], "homeFaction": raw["guardianHome"][g["nid"]],
        "lives": raw["rules"]["monsterLives"], "prize": g["rewardText"], "ownGlory": raw["own"],
        "help": info["line"], "helpDesc": info["powerDesc"],
        "img": thumb(f"tita_card_bound_{g['id']}.webp", OUT / f"bound_{g['id']}.webp", 420, 82),
    })

write("map.json", {
    "provinces": [{**{k: p[k] for k in ("id", "name", "color", "nodes")}, "faction": home_prov.get(p["id"])} for p in raw["provinces"]],
    "realms": realms, "beasts": beasts, "rules": raw["rules"],
})
print(f"SYNCED MAP: {len(realms)} realms, {len(raw['provinces'])} provinces, {len(beasts)} monsters, rules={raw['rules']}")
