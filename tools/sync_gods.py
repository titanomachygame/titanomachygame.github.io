#!/usr/bin/env python3
"""Sync the 4 factions and 48 gods (power, Oath, AI style, portraits) from the game into wiki/assets/."""
import shutil

from gamedata import APP_DIR, WIKI_DIR, load, thumb, write

OUT = WIKI_DIR / "assets" / "img" / "gods"
OUT.mkdir(parents=True, exist_ok=True)

raw = load(
    ["PROPHECIES", "PATRON_META", "FACTIONS", "PATRONS", "AI_PERSONA", "PERSONA_INFO"],
    """{ factions: FACTIONS, personas: PERSONA_INFO, patrons: PATRONS.map((p) => {
      const q = PROPHECIES.find((x) => x.id === PATRON_META[p.id].q);
      return { ...p, persona: AI_PERSONA[p.id], stats: PATRON_META[p.id].st, oath: { id: q.id, name: q.name, desc: q.desc, vp: q.vp } };
    }) }""",
)

factions = [{
    "id": f["id"], "name": f["name"], "lead": f["lead"], "color": f["color"], "power": f["power"],
    "icon": thumb(f["img"], OUT / f"fac_{f['id']}.webp", 160, 85),
} for f in raw["factions"]]

patrons = []
for p in raw["patrons"]:
    dst = OUT / f"{p['id']}.webp"
    small = APP_DIR / "www" / "img" / "th" / p["img"].split("/")[-1]
    if small.exists():
        if not dst.exists() or dst.read_bytes() != small.read_bytes():
            shutil.copyfile(small, dst)
        img = dst.relative_to(WIKI_DIR).as_posix()
    else:
        img = thumb(p["img"], dst, 512, 85)
    if not p.get("persona"):
        raise RuntimeError(f"{p['id']} has no AI style")
    patrons.append({k: p[k] for k in ("id", "fac", "name", "title", "color", "power", "persona", "stats", "oath")} | {"img": img})

personas = [{"id": k, "name": v[0], "desc": v[1]} for k, v in raw["personas"].items()]
write("gods.json", {"factions": factions, "personas": personas, "patrons": patrons})
print(f"SYNCED: {len(factions)} factions, {len(patrons)} gods, imgs={sum(x.stat().st_size for x in OUT.glob('*.webp')) // 1024} KB")
