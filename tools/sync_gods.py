#!/usr/bin/env python3
"""Sync the 4 factions and 48 gods (v3.5.0 permanent Divine blessings, titles, portraits) into wiki/assets/."""
import json
import shutil
import subprocess

from gamedata import APP_DIR, WIKI_DIR, load, thumb, write

AETHER_DIR = APP_DIR / "aether"
OUT = WIKI_DIR / "assets" / "img" / "gods"
OUT.mkdir(parents=True, exist_ok=True)

# Pull metadata (titles, colors, portraits, AI personas) from src/titanomachy.js
raw = load(
    ["BLESS", "payTxt", "blessTxt", "PATRON_META", "FACTIONS", "PATRONS", "AI_PERSONA", "PERSONA_INFO"],
    """{ factions: FACTIONS, personas: PERSONA_INFO, patrons: PATRONS.map((p) => {
      return { ...p, persona: AI_PERSONA[p.id], stats: PATRON_META[p.id].st };
    }) }""",
)
src_by_id = {p["id"]: p for p in raw["patrons"]}

# Pull authoritative v3.5.0 48-god roster & permanent Divine blessings from aether/decks.js
res = subprocess.run(
    [
        "node", "-e",
        "const d = require(process.argv[1]);"
        "console.log(JSON.stringify(d.CARDS.filter(c => c.tier === 'D').map(c => ({id: c.name.toLowerCase(), name: c.name, text: c.text, fac: c.fac}))));",
        str(AETHER_DIR / "decks.js"),
    ],
    capture_output=True, text=True, encoding="utf-8", check=True,
)
aether_gods = json.loads(res.stdout)

FAC_V330 = {
    "olympus": {
        "name": "The Olympians",
        "lead": "Wealth, Lightning & High Monuments",
        "color": "#f5c542",
        "power": "30 unique Olympian cards & 12 permanent Divine blessings. Excels at Aether economy, targeted strikes, Shields, and Level IV Wonders.",
    },
    "titans": {
        "name": "Titans of Othrys",
        "lead": "Raw Force, Siege & Acheron Mastery",
        "color": "#ef3b39",
        "power": "30 unique Titan cards & 12 permanent Divine blessings. Excels at relentless attacks, Monument shattering, and reclaiming cards from Acheron.",
    },
    "gaia": {
        "name": "The Primordials",
        "lead": "Sea Dominion, Traps & Disruption",
        "color": "#1fc9c4",
        "power": "30 unique Primordial cards & 12 permanent Divine blessings. Excels at coastal power, defensive traps, Aether theft, and rival hexes.",
    },
    "prometheus": {
        "name": "Prometheus & Heroes",
        "lead": "Momentum, Monster Slaying & Guile",
        "color": "#b56bff",
        "power": "30 unique Hero cards & 12 permanent Divine blessings. Excels at monster hunts, swift marches, fallen-troop recovery, and battle tricks.",
    },
}

FALLBACK_TITLE = {
    "pandora": "First Mortal Woman",
    "asclepius": "God of Medicine",
    "orpheus": "Singer of Thrace",
}

factions = []
for f in raw["factions"]:
    meta = FAC_V330[f["id"]]
    factions.append({
        "id": f["id"],
        "name": meta["name"],
        "lead": meta["lead"],
        "color": meta["color"],
        "power": meta["power"],
        "icon": thumb(f["img"], OUT / f"fac_{f['id']}.webp", 160, 85),
    })

patrons = []
for g in aether_gods:
    gid = g["id"]
    p = src_by_id.get(gid, {})
    dst = OUT / f"{gid}.webp"
    src_img_name = p.get("img", f"tita_d_{gid}_win.webp").split("/")[-1]
    small = APP_DIR / "www" / "img" / "th" / src_img_name
    if small.exists():
        if not dst.exists() or dst.read_bytes() != small.read_bytes():
            shutil.copyfile(small, dst)
        img = dst.relative_to(WIKI_DIR).as_posix()
    else:
        img = thumb(src_img_name, dst, 512, 85)
    patrons.append({
        "id": gid,
        "fac": g["fac"],
        "name": g["name"],
        "title": p.get("title") or FALLBACK_TITLE.get(gid, g["name"]),
        "color": p.get("color") or FAC_V330[g["fac"]]["color"],
        "power": g["text"],
        "divineCost": 8,
        "persona": p.get("persona") or "seer",
        "stats": p.get("stats") or [5, 5, 5],
        "img": img,
    })

personas = [{"id": k, "name": v[0], "desc": v[1]} for k, v in raw["personas"].items()]
write("gods.json", {"version": "3.5.0", "factions": factions, "personas": personas, "patrons": patrons})
print(f"SYNCED GODS (v3.5.0): {len(factions)} factions, {len(patrons)} gods, imgs={sum(x.stat().st_size for x in OUT.glob('*.webp')) // 1024} KB")
