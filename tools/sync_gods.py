#!/usr/bin/env python3
"""Sync Factions, 48 Patrons, AI Personas and portrait thumbnails from titanomachy_app/src/titanomachy.js into wiki/assets/."""
import json
import re
import shutil
import subprocess
from pathlib import Path
from PIL import Image

WIKI_DIR = Path(__file__).resolve().parent.parent
APP_DIR = WIKI_DIR.parent
SRC_JS = APP_DIR / "src" / "titanomachy.js"
TH_DIR = APP_DIR / "www" / "img" / "th"
SRC_IMG = APP_DIR / "src" / "img"

OUT_DATA = WIKI_DIR / "assets" / "data"
OUT_GODS_IMG = WIKI_DIR / "assets" / "img" / "gods"
OUT_DATA.mkdir(parents=True, exist_ok=True)
OUT_GODS_IMG.mkdir(parents=True, exist_ok=True)

js_text = SRC_JS.read_text(encoding="utf-8")


def extract_block(var_name: str, open_ch: str, close_ch: str) -> str:
    m = re.search(rf"const\s+{var_name}\s*=\s*\{open_ch}", js_text)
    if not m:
        raise RuntimeError(f"Could not find {var_name} in {SRC_JS}")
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


factions_js = extract_block("FACTIONS", "[", "]")
patrons_js = extract_block("PATRONS", "[", "]")
persona_js = extract_block("AI_PERSONA", "{", "}")

node_script = f"""
const FACTIONS = {factions_js};
const PATRONS = {patrons_js};
const AI_PERSONA = {persona_js};
console.log(JSON.stringify({{ factions: FACTIONS, patrons: PATRONS, personas: AI_PERSONA }}));
"""
res = subprocess.run(["node", "-e", node_script], capture_output=True, text=True, encoding="utf-8", check=True)
raw = json.loads(res.stdout)

factions = []
for f in raw["factions"]:
    fname = Path(f["img"]).name
    fac_src = (APP_DIR / "www" / "img" / fname) if (APP_DIR / "www" / "img" / fname).exists() else (SRC_IMG / fname)
    fac_dst = OUT_GODS_IMG / f"fac_{f['id']}.webp"
    if fac_src.exists():
        im = Image.open(fac_src)
        im.thumbnail((160, 160), Image.Resampling.LANCZOS)
        im.save(fac_dst, "WEBP", quality=85, method=6)
    factions.append({
        "id": f["id"],
        "name": f["name"],
        "lead": f["lead"],
        "color": f["color"],
        "power": f["power"],
        "icon": f"assets/img/gods/fac_{f['id']}.webp",
    })

patrons = []
missing_imgs = []
for p in raw["patrons"]:
    fname = Path(p["img"]).name
    src_th = TH_DIR / fname
    src_full = SRC_IMG / fname
    dst = OUT_GODS_IMG / f"{p['id']}.webp"
    if src_th.exists():
        shutil.copy2(src_th, dst)
    elif src_full.exists():
        im = Image.open(src_full)
        im.thumbnail((288, 288), Image.Resampling.LANCZOS)
        im.save(dst, "WEBP", quality=82, method=6)
    else:
        missing_imgs.append(p["id"])
    patrons.append({
        "id": p["id"],
        "fac": p["fac"],
        "name": p["name"],
        "title": p["title"],
        "color": p.get("color", "#e4b962"),
        "power": p["power"],
        "persona": raw["personas"].get(p["id"], "warrior"),
        "img": f"assets/img/gods/{p['id']}.webp",
    })

payload = {"factions": factions, "patrons": patrons}
(OUT_DATA / "gods.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

img_kb = sum(x.stat().st_size for x in OUT_GODS_IMG.glob("*.webp")) // 1024
print(f"SYNCED: {len(factions)} factions, {len(patrons)} patrons, missing_imgs={missing_imgs}, imgs_total={img_kb} KB")
