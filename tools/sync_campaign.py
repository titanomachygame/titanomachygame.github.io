#!/usr/bin/env python3
"""Sync 8-Chapter Story Campaign data and artwork from titanomachy_app into wiki/assets/."""
import json
import re
import subprocess
from pathlib import Path
from PIL import Image

WIKI_DIR = Path(__file__).resolve().parent.parent
APP_DIR = WIKI_DIR.parent
SRC_JS = APP_DIR / "src" / "titanomachy.js"
CAMP_JSON = APP_DIR / "src" / "campaign_story.json"
WWW_IMG = APP_DIR / "www" / "img"
SRC_IMG = APP_DIR / "src" / "img"

OUT_DATA = WIKI_DIR / "assets" / "data"
OUT_IMG = WIKI_DIR / "assets" / "img" / "campaign"
js_text = SRC_JS.read_text(encoding="utf-8")

# The campaign is hidden in the game since 22/12/2026. While it is, there is nothing to publish here.
if re.search(r"const CAMPAIGN_ON\s*=\s*false", js_text):
    print("SKIPPED: the campaign is hidden in the game (CAMPAIGN_ON = false)")
    raise SystemExit(0)
OUT_DATA.mkdir(parents=True, exist_ok=True)
OUT_IMG.mkdir(parents=True, exist_ok=True)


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


node_script = f"const DAILY_MODS = {extract_block('DAILY_MODS', '[', ']')}; console.log(JSON.stringify(DAILY_MODS.map(m => ({{id:m.id, name:m.name, desc:m.desc}}))));"
res = subprocess.run(["node", "-e", node_script], capture_output=True, text=True, encoding="utf-8", check=True)
mods_by_id = {m["id"]: m for m in json.loads(res.stdout)}

camp = json.loads(CAMP_JSON.read_text(encoding="utf-8"))


def save_art(src_name: str, dst_name: str) -> str:
    p = (WWW_IMG / src_name) if (WWW_IMG / src_name).exists() else (SRC_IMG / src_name)
    dst = OUT_IMG / dst_name
    if p.exists():
        im = Image.open(p)
        if im.width > 840:
            h = int(im.height * (840 / im.width))
            im = im.resize((840, h), Image.Resampling.LANCZOS)
        im.save(dst, "WEBP", quality=80, method=6)
    return f"assets/img/campaign/{dst_name}"


cover_img = save_art("tita_camp_cover.webp", "cover.webp")
epilogue_img = save_art("tita_camp_epilogue.webp", "epilogue.webp")

chapters = []
for idx, ch in enumerate(camp.get("chapters", []), start=1):
    mod_info = mods_by_id.get(ch.get("mod")) if ch.get("mod") else None
    art = save_art(f"tita_camp_{idx}.webp", f"ch{idx}.webp")
    chapters.append({
        "num": idx,
        "id": ch.get("id", f"ch{idx}"),
        "title": ch["title"],
        "place": ch.get("place", ""),
        "fac": ch.get("fac", ""),
        "patron": ch.get("patron", ""),
        "rival": ch.get("rival", ""),
        "rivalPatron": ch.get("rivalPatron", ""),
        "mode": ch.get("mode", ""),
        "length": ch.get("length", ""),
        "difficulty": ch.get("difficulty", ""),
        "mod": mod_info,
        "intro": ch.get("intro", ""),
        "victory": ch.get("victory", ""),
        "defeat": ch.get("defeat", ""),
        "img": art,
    })

out = {
    "title": camp.get("title", "The Titanomachy"),
    "subtitle": camp.get("subtitle", ""),
    "coverImg": cover_img,
    "prologue": camp.get("prologue", ""),
    "chapters": chapters,
    "epilogue": camp.get("epilogue", ""),
    "epilogueImg": epilogue_img,
}
(OUT_DATA / "campaign.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
kb = sum(p.stat().st_size for p in OUT_IMG.glob("*.webp")) // 1024
print(f"SYNCED CAMPAIGN: {len(chapters)} chapters, imgs={kb} KB")
