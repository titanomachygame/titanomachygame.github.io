#!/usr/bin/env python3
"""Sync the 17 realms, 4 provinces, monsters, Guardians, the paintings of the Duel maps and the Abyss Lord from the game into wiki/assets/."""
from gamedata import WIKI_DIR, load, thumb, write

OUT = WIKI_DIR / "assets" / "img" / "beasts"

raw = load(
    ["BATTLE", "FRACTURE_MAX", "ABYSS", "ABYSS_INFO", "WYRM_AE", "NODES", "PROVINCES", "GATE_GUARDS", "GUARDIANS_INIT",
     "GUARDIAN_HOME", "SMALL_ART", "SMALL_BEASTS", "HOST_N", "BLESS", "payTxt", "blessTxt", "BEAST_INFO", "COASTAL_NODES", "GATE_HOMES", "DRAFT_POOL", "FACTIONS"],
    """{ nodes: NODES, provinces: PROVINCES, guardians: GUARDIANS_INIT.filter((g) => !g.gate), gates: GATE_GUARDS, small: SMALL_BEASTS, guardianHome: GUARDIAN_HOME,
      beastInfo: BEAST_INFO, coastal: COASTAL_NODES, homes: GATE_HOMES, free: DRAFT_POOL, factions: FACTIONS.map((f) => [f.id, f.name]),
      rules: { monsterLives: BATTLE.mon, gateLives: BATTLE.gate, smallLives: BATTLE.small, winGlory: BATTLE.win, neutralTroops: HOST_N, abyssLives: ABYSS.hp,
        abyssReward: ABYSS_INFO.reward, tartarusDuel: FRACTURE_MAX, tartarusWar: FRACTURE_MAX_4P } }""",
)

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
        # who stands here when the war begins: every faction holds its Home and one near realm; Guardians hold the four realms around Tartarus
        "start": n.get("home") or (home_prov.get(n["province"]) if nid in raw["free"] and nid not in gate else None),
        "adj": list(raw["homes"].values()) if n.get("tartarus") else n["adj"],
        "monster": lair.get(nid), "guardian": gate[nid]["name"] if nid in gate else None,
        "small": small[nid]["name"] if nid in small else None,
    })

beasts = []
for g in raw["guardians"]:
    info = raw["beastInfo"][g["id"]]
    beasts.append({
        "id": g["id"], "name": g["name"], "short": info["short"], "lairId": g["nid"], "homeFaction": raw["guardianHome"][g["nid"]],
        "lives": raw["rules"]["monsterLives"], "prize": g["rewardText"],
        "help": info["line"], "helpDesc": info["powerDesc"],
        "img": thumb(f"tita_card_bound_{g['id']}.webp", OUT / f"bound_{g['id']}.webp", 420, 82),
    })

write("map.json", {
    "provinces": [{**{k: p[k] for k in ("id", "name", "color", "nodes")}, "faction": home_prov.get(p["id"])} for p in raw["provinces"]],
    "realms": realms, "beasts": beasts, "rules": raw["rules"],
})
for n in ("map", "map_a", "map_b"):
    thumb(f"tita_{n}.webp", WIKI_DIR / "assets" / "img" / f"{n}.webp", 1280, 82)
print(f"SYNCED MAP: {len(realms)} realms, {len(raw['provinces'])} provinces, {len(beasts)} monsters, rules={raw['rules']}")
