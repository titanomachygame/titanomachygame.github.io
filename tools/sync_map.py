#!/usr/bin/env python3
"""Sync 17 Realms, 4 Provinces, 4 Monsters & Bound Beasts from titanomachy_app/src/titanomachy.js into wiki/assets/."""
import json
import re
import subprocess
from pathlib import Path
from PIL import Image

WIKI_DIR = Path(__file__).resolve().parent.parent
APP_DIR = WIKI_DIR.parent
SRC_JS = APP_DIR / "src" / "titanomachy.js"
SRC_IMG = APP_DIR / "www" / "img"
FALLBACK_IMG = APP_DIR / "src" / "img"

OUT_DATA = WIKI_DIR / "assets" / "data"
OUT_BEAST_IMG = WIKI_DIR / "assets" / "img" / "beasts"
OUT_DATA.mkdir(parents=True, exist_ok=True)
OUT_BEAST_IMG.mkdir(parents=True, exist_ok=True)

js_text = SRC_JS.read_text(encoding="utf-8")


def extract_block(var_name: str, open_ch: str, close_ch: str) -> str:
    m = re.search(rf"const\s+{var_name}\s*=\s*\{open_ch}", js_text)
    if not m:
        raise RuntimeError(f"Could not find {var_name}")
    i = m.end() - 1
    depth = 0
    in_str = None
    esc = False
    for j in range(i, len(js_text)):
        ch = js_text[j]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == in_str:
                in_str = None
            continue
        if ch in ("'", '"', "`"):
            in_str = ch
        elif ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return js_text[i : j + 1]
    raise RuntimeError(f"Unclosed block for {var_name}")


node_script = f"""
const NODES = {extract_block('NODES', '[', ']')};
const PROVINCES = {extract_block('PROVINCES', '[', ']')};
const GUARDIANS_INIT = {extract_block('GUARDIANS_INIT', '[', ']')};
const GUARDIAN_HOME = {extract_block('GUARDIAN_HOME', '{', '}')};
const BEAST_INFO = {extract_block('BEAST_INFO', '{', '}')};
const COASTAL_NODES = {extract_block('COASTAL_NODES', '[', ']')};
const REGION_SPECIAL = {extract_block('REGION_SPECIAL', '{', '}')};
console.log(JSON.stringify({{
  nodes: NODES,
  provinces: PROVINCES,
  guardians: GUARDIANS_INIT,
  guardianHome: GUARDIAN_HOME,
  beastInfo: BEAST_INFO,
  coastal: COASTAL_NODES,
  special: REGION_SPECIAL
}}));
"""
res = subprocess.run(["node", "-e", node_script], capture_output=True, text=True, encoding="utf-8", check=True)
raw = json.loads(res.stdout)

coastal_set = set(raw["coastal"])
guardian_by_nid = {g["nid"]: g for g in raw["guardians"]}
yield_map = {"ae": "+1 Aether / Year", "vp": "+1 Glory / Year", "tr": "+1 Troop / Year"}

realms = []
for n in raw["nodes"]:
    traits = []
    if n.get("home"):
        traits.append("Home Capital")
    if n["id"] in guardian_by_nid:
        traits.append("Monster Lair")
    if n.get("tartarus"):
        traits.append("Tartarus")
    if n["id"] in coastal_set:
        traits.append("Coastal")
    if n.get("peak"):
        traits.append("Mountain")
    if n.get("choke"):
        traits.append("Narrow Strait" if n.get("suit") == "pelagos" else "Narrow Pass")
    if n.get("oracle"):
        traits.append("Oracle")
    if n.get("cavalry"):
        traits.append("Cavalry Plain")
    if n.get("forge"):
        traits.append("Forge")
    if n.get("harbor"):
        traits.append("Harbor")

    realms.append({
        "id": n["id"],
        "name": n["name"],
        "suit": n["suit"],
        "province": n["province"],
        "home": n.get("home"),
        "tartarus": bool(n.get("tartarus")),
        "x": n["x"],
        "y": n["y"],
        "yieldCode": n.get("yld"),
        "yieldText": yield_map.get(n.get("yld"), "Special"),
        "perk": n.get("perk", ""),
        "perkTag": n.get("perkTag", ""),
        "special": raw["special"].get(n["id"], ""),
        "traits": traits,
        "adj": n.get("adj", []),
        "monster": guardian_by_nid[n["id"]]["id"] if n["id"] in guardian_by_nid else None,
    })

beasts = []
for g in raw["guardians"]:
    bid = g["id"]
    info = raw["beastInfo"][bid]
    # Optimize bound card artwork
    card_name = f"tita_card_bound_{bid}.webp"
    src_card = (SRC_IMG / card_name) if (SRC_IMG / card_name).exists() else (FALLBACK_IMG / card_name)
    dst_card = OUT_BEAST_IMG / f"bound_{bid}.webp"
    if src_card.exists():
        im = Image.open(src_card)
        im.thumbnail((420, 420), Image.Resampling.LANCZOS)
        im.save(dst_card, "WEBP", quality=82, method=6)
    beasts.append({
        "id": bid,
        "name": g["name"],
        "lairId": g["nid"],
        "homeFaction": raw["guardianHome"].get(g["nid"]),
        "hp": g["hp"],
        "rewardText": g["rewardText"],
        "ownBeastBonus": "+3 extra Glory when slain by its home faction",
        "trait": info["trait"],
        "traitDesc": info["traitDesc"],
        "power": info["power"],
        "powerDesc": info["powerDesc"],
        "img": f"assets/img/beasts/bound_{bid}.webp",
    })

payload = {
    "provinces": raw["provinces"],
    "realms": realms,
    "beasts": beasts,
}
(OUT_DATA / "map.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
kb = sum(p.stat().st_size for p in OUT_BEAST_IMG.glob("*.webp")) // 1024
print(f"SYNCED MAP: {len(realms)} realms, {len(raw['provinces'])} provinces, {len(beasts)} beasts, beast_imgs={kb} KB")
