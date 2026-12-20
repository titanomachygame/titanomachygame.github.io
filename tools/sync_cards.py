#!/usr/bin/env python3
"""Sync Fate Events, World Events, Prophecies, Quests, Blessings, Relics & 120 Faction Boons into wiki/assets/data/cards.json."""
import json
import re
import subprocess
from pathlib import Path

WIKI_DIR = Path(__file__).resolve().parent.parent
APP_DIR = WIKI_DIR.parent
SRC_JS = APP_DIR / "src" / "titanomachy.js"
BOONS_JS = APP_DIR / "src" / "boons.js"
OUT_DATA = WIKI_DIR / "assets" / "data"
OUT_DATA.mkdir(parents=True, exist_ok=True)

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

// Load boons.js into a fake global root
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
    boonsFlat.push({{ id: b.id, fac: b.fac || fac, tier: b.tier, cost: b.cost, name: b.name, desc: b.desc }});
  }}
}}

console.log(JSON.stringify({{
  fateEvents: clean(FATE_EVENTS, ['id', 'name', 'desc']),
  worldEvents: clean(WORLD_EVENTS, ['id', 'name', 'desc']),
  prophecies: clean(PROPHECIES, ['id', 'name', 'vp', 'desc']),
  quests: clean(MYTHIC_QUESTS, ['id', 'name', 'vp', 'ae', 'reward', 'desc']),
  blessings: clean(DIVINE_BLESSINGS, ['id', 'name', 'desc']),
  relics: clean(RELICS, ['id', 'name', 'cost', 'vp', 'tartarus', 'desc', 'power']),
  boons: boonsFlat
}}));
"""
res = subprocess.run(["node", "-e", node_script], capture_output=True, text=True, encoding="utf-8", check=True)
data = json.loads(res.stdout)

(OUT_DATA / "cards.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
counts = {k: len(v) for k, v in data.items()}
print("SYNCED CARDS:", counts, "TOTAL=", sum(counts.values()))
