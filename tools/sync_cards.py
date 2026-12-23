#!/usr/bin/env python3
"""Sync Fate Cards, battle cards, Vault gifts, Relics and Oaths from the game into wiki/assets/."""
import json
import subprocess

from gamedata import BOONS_JS, WIKI_DIR, load, number, thumb, write

OUT = WIKI_DIR / "assets" / "img" / "cards"

data = load(
    ["BATTLE", "DICE_FACES", "CORE_DICE", "FACTION_DICE", "AETHER_RUNES", "BUILD_RUNES", "MARCH_RUNES", "ENEMY_RUNES",
     "DICE_TEXT", "CARD_FX", "TACTICS", "RELICS", "PROPHECIES", "PATRON_META", "PATRONS"],
    """(() => {
      const FACS = Object.keys(FACTION_DICE);
      // the same five groups as the in-game Codex
      const kind = (id) => (id === 'stone' || BUILD_RUNES.has(id) ? 'Build' : MARCH_RUNES.has(id) ? 'Attack' : ENEMY_RUNES.has(id) ? 'Strike' : AETHER_RUNES.has(id) ? 'Aether' : 'Rally');
      const label = (id) => DICE_FACES.find((d) => d.id === id).label;
      const card = (id, fac) => ({ id, fac, name: label(id), kind: kind(id), desc: DICE_TEXT[id], effect3d: !!CARD_FX[id] });
      const fateCards = [...CORE_DICE.map((id) => card(id, null)),
        ...FACS.flatMap((f) => FACTION_DICE[f].filter((id) => !CORE_DICE.includes(id)).map((id) => card(id, f)))];
      const oaths = PROPHECIES.map((p) => ({ id: p.id, name: p.name, vp: p.vp, desc: p.desc,
        gods: PATRONS.filter((g) => PATRON_META[g.id].q === p.id).map((g) => ({ id: g.id, name: g.name })) })).filter((o) => o.gods.length);
      return { fateCards, battleCards: TACTICS.map(({ id, name, desc, img }) => ({ id, name, desc, img })),
        relics: RELICS.map(({ id, name, cost, vp, tartarus, desc, img }) => ({ id, name, cost, vp, tartarus, desc, img })), oaths };
    })()""",
)

res = subprocess.run(
    ["node", "-e", "const w={};new Function('window',require('fs').readFileSync(process.argv[1],'utf8'))(w);"
     "console.log(JSON.stringify(w.TitanomachyBoons.ALL_BOONS.map(({id,fac,cost,name,desc,img})=>({id,fac,cost,name,desc,img}))))", str(BOONS_JS)],
    capture_output=True, text=True, encoding="utf-8", check=True)
data["gifts"] = json.loads(res.stdout)

# The Vault asks for a little more than the number in the Relic list (relicCost in the game)
extra = number(r"let cost = r\.cost \+ (\d+)")
for r in data["relics"]:
    r["cost"] += extra

for c in data["fateCards"]:
    c["img"] = thumb(f"tita_rune_{c['id']}.webp", OUT / f"fate_{c['id']}.webp", 240)
for key, prefix in (("battleCards", "battle"), ("relics", "relic"), ("gifts", "gift")):
    for x in data[key]:
        x["img"] = thumb(x["img"], OUT / f"{prefix}_{x['id']}.webp", 240)
for o in data["oaths"]:
    o["img"] = thumb(f"tita_card_proph_{o['id']}.webp", OUT / f"oath_{o['id']}.webp", 240)

write("cards.json", data)
counts = {k: len(v) for k, v in data.items()}
print(f"SYNCED CARDS: {counts}, total={sum(counts.values())}, imgs={sum(p.stat().st_size for p in OUT.glob('*.webp')) // 1024} KB")
