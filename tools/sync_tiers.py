#!/usr/bin/env python3
"""Tier list page from test wars: python sync_tiers.py <game version> <results prefix in qa/sim/tier, e.g. live> <YYYY-MM-DD>
Results come from: SRC=<folder with the game's titanomachy.js> node qa/sim/tier.js duel|four <worker> <of> <wars> > qa/sim/tier/<prefix>_<mode>_<worker>.json
No win percentages on the page (owner's rule): only the tiers."""
import glob, html, json, math, sys
from datetime import date
from gamedata import APP_DIR, WIKI_DIR

ver, pre, day = sys.argv[1:4]
gods = {f"{g['fac']}:{g['id']}": g for g in json.loads((WIKI_DIR / "assets/data/gods.json").read_text(encoding="utf-8"))["patrons"]}
FAC = {"olympus": "Olympians", "titans": "Titans", "gaia": "Primordials", "prometheus": "Prometheus"}
W, wars = {}, {}
for mode in ("duel", "four"):
    W[mode] = {}; wars[mode] = 0
    for f in glob.glob(str(APP_DIR / f"qa/sim/tier/{pre}_{mode}_*.json")):
        d = json.loads(open(f, encoding="utf-8").read()); wars[mode] += d["S"]["n"]
        for k, (n, w, v) in d["R"].items():
            a = W[mode].setdefault(k, [0, 0, 0]); a[0] += n; a[1] += w; a[2] += v
assert set(W["duel"]) == set(gods), set(gods) ^ set(W["duel"])

def z(mode, k):  # how far from an average god, in shares of the spread, and how sure we are
    n, w, _ = W[mode].get(k, (0, 0, 0)); p = {"duel": .5, "four": .25}[mode]
    return ((w / n - p) / math.sqrt(p * (1 - p)), n) if n else (0, 0)

S, tag = {}, {}
for k in gods:
    (a, na), (b, nb) = z("duel", k), z("four", k)
    raw = (a * na + b * nb) / (na + nb); S[k] = raw * (na + nb) / (na + nb + 25)  # few wars pull a god towards the middle
    diff = (a - b) / math.sqrt(1 / na + 1 / nb) if nb else 0
    tag[k] = "Better in a Duel" if diff > 2.2 else "Better with four gods" if diff < -2.2 else ""
sd = math.sqrt(sum(v * v for v in S.values()) / 48)
T = [("S+", "In a class of their own", "The strongest gods of this version.", .34), ("S", "The strongest", "Hard to stop, even when you play them simply.", .20),
     ("A+", "Very strong", "They win much more than their share.", .09), ("A", "Strong", "A safe choice for any war.", .04),
     ("B+", "Solid", "A little above the middle.", -.01), ("B", "Balanced", "The heart of the game. Your moves decide the war.", -.09),
     ("C", "Demanding", "They ask for a plan.", -.19), ("D", "For the brave", "The hardest gods to win with. Choose them for a challenge.", -9)]
def tier(v): return next(t[0] for t in T if v > t[3])
R = {t[0]: sorted((k for k in gods if tier(S[k]) == t[0]), key=lambda k: -S[k]) for t in T}
if __name__ == "__main__":
    for t in R: print(t, len(R[t]), ", ".join(f"{gods[k]['name']} {W['duel'][k][1]}/{W['duel'][k][0]} {W['four'].get(k,[0,0])[1]}/{W['four'].get(k,[0,0])[0]}{' *' + tag[k] if tag[k] else ''}" for k in R[t]))
    e = html.escape; nice = date.fromisoformat(day); when = f"{nice:%B} {nice.day}, {nice.year}"
    def card(k):
        g = gods[k]; note = f'<span class="g-tag">{tag[k]}</span>' if tag[k] else ""
        return f'''<a class="tier-god {g['fac']}" href="factions.html#god-{g['id']}" data-fac="{g['fac']}">
            <img src="{e(g['img'])}" alt="{e(g['name'])}" loading="lazy" width="68" height="68">
            <span class="tier-txt"><b>{e(g['name'])}</b><small>{FAC[g['fac']]}</small><span>{e(g['power'])}</span>{note}</span></a>'''
    rows = "\n".join(f'''      <section class="tier-row tier-{t.lower().replace("+", "p")}" id="tier-{t.lower().replace("+", "p")}">
        <div class="tier-head"><span class="tier-mark">{t}</span><div><h2>{name}</h2><p>{say}</p></div></div>
        <div class="tier-gods">
          {"".join(card(k) for k in R[t])}
        </div>
      </section>''' for t, name, say, _ in T if R[t])
    best = "".join(f"<li><strong>{FAC[f]}:</strong> " + ", ".join(f'<a href="factions.html#god-{gods[k]["id"]}">{e(gods[k]["name"])}</a>' for k in sorted((k for k in gods if gods[k]["fac"] == f), key=lambda k: -S[k])[:3]) + "</li>" for f in FAC)
    total = (wars["duel"] + wars["four"]) // 100 * 100
    page = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>God Tier List: All 48 Gods Ranked | Titanomachy Wiki</title>
  <meta name="description" content="Tier list of the 48 gods of Titanomachy: War of the Gods, from S+ to D, ranked from more than {total:,} test wars of version {ver}.">
  <link rel="canonical" href="https://titanomachygame.github.io/tier-list.html">
  <link rel="icon" type="image/png" href="assets/img/favicon.png?v=331">
  <link rel="stylesheet" href="assets/wiki.css">
</head>
<body>
  <!-- made by tools/sync_tiers.py: change the script, not this page -->
  <header class="topbar" id="wiki-topbar"></header>
  <div class="shell">
    <aside class="sidebar" id="wiki-sidebar"></aside>
    <main class="content">
      <nav class="breadcrumbs"><a href="index.html">Wiki</a> <span>/</span> <span>God Tier List</span></nav>
      <h1 class="page-title">God Tier List</h1>
      <p class="page-lead">All 48 gods of <strong>version {ver}</strong>, from the strongest to the most demanding. Every god can win a war, so if you love one, play it.</p>
      <div class="callout"><strong>How we ranked them.</strong> The computer played more than {total:,} wars against itself, in Duels and with four gods, giving every god the same number of chances. A good player can do better with any of them, and neighbours in the list are very close. Updated {when}.</div>
      <h2>Best Three of Each People</h2>
      <ul>{best}</ul>
      <div class="filter-row" id="tier-filters">
        <span class="filter-label">Faction</span>
        <button class="f-pill active" data-fac="all" type="button">All (48)</button>
        {"".join(f'<button class="f-pill" data-fac="{f}" type="button">{n}</button>' for f, n in FAC.items())}
      </div>
{rows}
      <footer class="wiki-footer">
        <span>Next: <a href="factions.html">Factions &amp; 48 Gods →</a></span>
        <span><a href="index.html">Wiki Home</a></span>
      </footer>
    </main>
    <aside class="toc-rail" id="wiki-toc"></aside>
  </div>
  <script src="assets/wiki.js"></script>
  <script>
  document.getElementById('tier-filters').addEventListener('click', (e) => {{
    const b = e.target.closest('[data-fac]'); if (!b) return;
    document.querySelectorAll('#tier-filters .f-pill').forEach((x) => x.classList.toggle('active', x === b));
    document.querySelectorAll('.tier-god').forEach((g) => {{ g.hidden = b.dataset.fac !== 'all' && g.dataset.fac !== b.dataset.fac; }});
    document.querySelectorAll('.tier-row').forEach((r) => {{ r.hidden = !r.querySelector('.tier-god:not([hidden])'); }});
  }});
  </script>
</body>
</html>
'''
    (WIKI_DIR / "tier-list.html").write_text(page, encoding="utf-8", newline="\n"); print("written tier-list.html")
