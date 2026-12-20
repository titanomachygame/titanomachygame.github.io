#!/usr/bin/env python3
"""Sync Fate Events, World Events, Prophecies, Quests, Blessings, Relics & 120 Faction Boons + WebP artwork into wiki/assets/."""
import json
import re
import subprocess
from pathlib import Path
from PIL import Image

WIKI_DIR = Path(__file__).resolve().parent.parent
APP_DIR = WIKI_DIR.parent
SRC_JS = APP_DIR / "src" / "titanomachy.js"
BOONS_JS = APP_DIR / "src" / "boons.js"
WWW_IMG = APP_DIR / "www" / "img"
SRC_IMG = APP_DIR / "src" / "img"

OUT_DATA = WIKI_DIR / "assets" / "data"
OUT_IMG = WIKI_DIR / "assets" / "img" / "cards"
OUT_DATA.mkdir(parents=True, exist_ok=True)
OUT_IMG.mkdir(parents=True, exist_ok=True)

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
const fs = require('fs');
const FATE_EVENTS = {extract_block('FATE_EVENTS', '[', ']')};
const WORLD_EVENTS = {extract_block('WORLD_EVENTS', '[', ']')};
const PROPHECIES = {extract_block('PROPHECIES', '[', ']')};
const MYTHIC_QUESTS = {extract_block('MYTHIC_QUESTS', '[', ']')};
const DIVINE_BLESSINGS = {extract_block('DIVINE_BLESSINGS', '[', ']')};
const RELICS = {extract_block('RELICS', '[', ']')};

const fakeRoot = {{}};
const boonsCode = fs.readFileSync({json.dumps(str(BOONS_JS))}, 'utf8');
new Function('window', boonsCode)(fakeRoot);
const FACTION_BOONS = (fakeRoot.TitanomachyBoons && fakeRoot.TitanomachyBoons.FACTION_BOONS) || {{}};

const clean = (arr, keys) => arr.map(item => {{
  const o = {{}};
  for (const k of keys) if (item[k] !== undefined && typeof item[k] !== 'function') o[k] = item[k];
  return o;
}});

const boonsFlat = [];
for (const [fac, list] of Object.entries(FACTION_BOONS)) {{
  if (!Array.isArray(list)) continue;
  for (const b of list) {{
    boonsFlat.push({{ id: b.id, fac: b.fac || fac, tier: b.tier, cost: b.cost, name: b.name, desc: b.desc, srcImg: b.img || '' }});
  }}
}}

console.log(JSON.stringify({{
  fateEvents: clean(FATE_EVENTS, ['id', 'name', 'desc']),
  worldEvents: clean(WORLD_EVENTS, ['id', 'name', 'desc']),
  prophecies: clean(PROPHECIES, ['id', 'name', 'vp', 'desc']),
  quests: clean(MYTHIC_QUESTS, ['id', 'name', 'vp', 'ae', 'reward', 'desc']),
  blessings: clean(DIVINE_BLESSINGS, ['id', 'name', 'desc']),
  relics: clean(RELICS, ['id', 'name', 'cost', 'vp', 'tartarus', 'desc', 'power', 'img']),
  boons: boonsFlat
}}));
"""
res = subprocess.run(["node", "-e", node_script], capture_output=True, text=True, encoding="utf-8", check=True)
data = json.loads(res.stdout)


def copy_thumb(src_fname: str, out_fname: str) -> str | None:
    if not src_fname:
        return None
    name = Path(src_fname).name
    src = (WWW_IMG / name) if (WWW_IMG / name).exists() else (SRC_IMG / name)
    if not src.exists():
        return None
    dst = OUT_IMG / out_fname
    if not dst.exists():
        im = Image.open(src)
        im.thumbnail((240, 240), Image.Resampling.LANCZOS)
        im.save(dst, "WEBP", quality=78, method=6)
    return f"assets/img/cards/{out_fname}"


prefix_map = {
    "fateEvents": ("tita_card_fate_", "fate_"),
    "worldEvents": ("tita_card_world_", "world_"),
    "prophecies": ("tita_card_proph_", "proph_"),
    "quests": ("tita_card_quest_", "quest_"),
    "blessings": ("tita_card_bless_", "bless_"),
}

art_ok = 0
for cat, (src_pref, dst_pref) in prefix_map.items():
    for item in data[cat]:
        rel = copy_thumb(f"{src_pref}{item['id']}.webp", f"{dst_pref}{item['id']}.webp")
        if rel:
            item["img"] = rel
            art_ok += 1

for item in data["relics"]:
    rel = copy_thumb(item.get("img", ""), f"relic_{item['id']}.webp")
    if rel:
        item["img"] = rel
        art_ok += 1
    else:
        item.pop("img", None)

for item in data["boons"]:
    src_img = item.pop("srcImg", "")
    rel = copy_thumb(src_img, f"boon_{item['id']}.webp")
    if rel:
        item["img"] = rel
        art_ok += 1

(OUT_DATA / "cards.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
kb = sum(p.stat().st_size for p in OUT_IMG.glob("*.webp")) // 1024
print(f"SYNCED CARDS ART: {art_ok}/210 images, total={kb} KB")
