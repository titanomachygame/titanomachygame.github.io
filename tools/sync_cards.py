#!/usr/bin/env python3
"""Sync all 168 Aether Edition (v3.5.0) cards from aether/ into wiki/assets/."""
import json
import re
import subprocess
from pathlib import Path

from gamedata import APP_DIR, WIKI_DIR, thumb, write

AETHER_DIR = APP_DIR / "aether"
OUT = WIKI_DIR / "assets" / "img" / "cards"
OUT.mkdir(parents=True, exist_ok=True)

TIER_NAME = {
    "C": "Copper",
    "S": "Silver",
    "G": "Gold",
    "P": "Platinum",
    "A": "Adamant",
    "D": "Divine",
}

# Load 168 cards from aether/decks.js
node_code = (
    "const d = require(process.argv[1]);"
    "console.log(JSON.stringify(d.CARDS.map((c, idx) => ({idx, name: c.name, cost: c.cost, tier: c.tier, text: c.text, fac: c.fac}))));"
)
res = subprocess.run(
    ["node", "-e", node_code, str(AETHER_DIR / "decks.js")],
    capture_output=True, text=True, encoding="utf-8", check=True,
)
raw_cards = json.loads(res.stdout)

# Load chosen.json for divC (Divine cost)
chosen = json.loads((AETHER_DIR / "chosen.json").read_text(encoding="utf-8"))
div_cost = int(chosen.get("divC", 8))

# Import art mapping from aether/art.py
art_ns = {"__file__": str(AETHER_DIR / "art.py")}
exec((AETHER_DIR / "art.py").read_text(encoding="utf-8"), art_ns)
art_map = art_ns["A"]

# Check which cards have custom VFX in aether/fx.js
fx_text = (AETHER_DIR / "fx.js").read_text(encoding="utf-8")
div_art_dir = APP_DIR / "www" / "img"


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


cards = []
for c in raw_cards:
    name = c["name"]
    tier = c["tier"]
    fac = c["fac"]
    cost = div_cost if tier == "D" else int(c["cost"])
    cid = f"{fac}-{slugify(name)}" if tier != "D" else f"divine-{slugify(name)}"

    if tier == "D":
        gid = name.lower()
        dc_file = f"tita_dc_{gid}.webp"
        src_img = dc_file if (div_art_dir / dc_file).exists() else f"tita_d_{gid}_win.webp"
        dst_img = OUT / f"divine_{gid}.webp"
    else:
        art_key = art_map[name]
        src_img = f"tita_{art_key}.webp"
        dst_img = OUT / f"card_{fac}_{slugify(name)}.webp"

    img_rel = thumb(src_img, dst_img, 240, 80)
    cards.append({
        "id": cid,
        "name": name,
        "fac": fac,
        "tier": tier,
        "tierName": TIER_NAME[tier],
        "cost": cost,
        "desc": c["text"],
        "oneUse": tier in ("P", "A", "D"),
        "permanent": c["text"].startswith("For the rest of the war"),
        "customVfx": tier in ("A", "D"),
        "img": img_rel,
    })

write("cards.json", {
    "version": "3.5.0",
    "tiers": [{"id": k, "name": v} for k, v in TIER_NAME.items()],
    "cards": cards,
})

by_tier = {}
for c in cards:
    by_tier[c["tier"]] = by_tier.get(c["tier"], 0) + 1
kb = sum(p.stat().st_size for p in OUT.glob("*.webp")) // 1024
print(f"SYNCED CARDS (v3.5.0): total={len(cards)}, tiers={by_tier}, imgs={kb} KB")
