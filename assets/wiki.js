(() => {
  const NAV = [
    {
      heading: 'Getting Started',
      items: [
        { label: 'Wiki Home', href: 'index.html', icon: '🏛️' },
        { label: 'How to Play', href: 'how-to-play.html', icon: '⚔️' },
      ],
    },
    {
      heading: 'World & Lore',
      items: [
        { label: 'Factions & 48 Gods', href: 'factions.html', icon: '⚡', badge: '48' },
        { label: 'Map & 17 Realms', href: 'map.html', icon: '🗺️', badge: '17' },
        { label: 'Story Campaign', href: 'campaign.html', icon: '📜', badge: '8 Ch' },
      ],
    },
    {
      heading: 'Compendium',
      items: [
        { label: 'Cards, Events & Vault', href: 'cards.html', icon: '🃏', badge: '210' },
      ],
    },
    {
      heading: 'Updates & Help',
      items: [
        { label: 'Patch Notes & Devlog', href: 'devlog.html', icon: '🛠️' },
        { label: 'Support & FAQ', href: 'support.html', icon: '💬' },
        { label: 'Privacy Policy', href: 'privacy.html', icon: '🔒' },
      ],
    },
  ];

  const SEARCH_INDEX = [
    { title: 'Wiki Home', cat: 'Portal', href: 'index.html', desc: 'Official Titanomachy: War of the Gods Wiki — overview, infobox, factions, media gallery.' },
    { title: 'How to Play — The Three Phases', cat: 'Guide', href: 'how-to-play.html', desc: 'Division of the World, The War (Fate Cards, Aether, Forced March, Monster Hunts), and The Titanomachy finale.' },
    { title: 'Factions & 48 Gods', cat: 'World & Lore', href: 'factions.html', desc: 'Olympians, Titans, Primordials of Gaia, and Heroes of Prometheus — 48 playable Patrons and AI Battle Styles.' },
    { title: 'Map, 17 Realms & 4 Monsters', cat: 'World & Lore', href: 'map.html', desc: 'Symmetric 4-corner Greece map, Gates of Tartarus, Boreas Wyrm, Kraken of the Cyclades, Minotaur, Python of Delphi.' },
    { title: 'Cards, Events & Divine Vault', cat: 'Compendium', href: 'cards.html', desc: 'Fate Cards, 24 Fate Events, World Events, 20 Prophecies, 14 Quests, 18 Blessings, 120 Boons and Relics.' },
    { title: 'Story Campaign (8 Chapters)', cat: 'World & Lore', href: 'campaign.html', desc: 'Play through the myth of the Titanomachy from Mount Ida to the fall of Kronos and the awakening of Typhon.' },
    { title: 'Patch Notes & Devlog', cat: 'Updates', href: 'devlog.html', desc: 'Version history including v2.7.0 (17 realms, Python of Delphi) and v2.8.0 (Online 1v1, Monster Hunts, 48 God Voices).' },
    { title: 'Support & FAQ', cat: 'Help', href: 'support.html', desc: 'Troubleshooting, Online 1v1 room codes, offline saves, bug reports and contact.' },
    { title: 'Privacy Policy', cat: 'Legal', href: 'privacy.html', desc: 'Offline-first design, optional Online Duel Cloudflare Worker room privacy, zero ads or tracking.' },
  ];

  const currentFile = (location.pathname.split('/').pop() || 'index.html').toLowerCase();

  // Render Topbar
  const topbar = document.getElementById('wiki-topbar');
  if (topbar) {
    topbar.innerHTML = `
      <button class="menu-btn" id="menu-toggle" aria-label="Open navigation">☰</button>
      <a class="brand" href="index.html">
        <img src="assets/img/icon-192.webp" alt="Titanomachy icon" width="34" height="34">
        <span>
          <span class="brand-title">TITANOMACHY</span>
          <span class="brand-sub">Official Game Wiki</span>
        </span>
      </a>
      <div class="search-wrap">
        <button class="search-trigger" id="search-open" type="button">
          <span>🔍</span>
          <span>Search gods, realms, cards, mechanics…</span>
          <span class="search-kbd">Ctrl K</span>
        </button>
      </div>
      <div class="topbar-links">
        <a class="top-pill" href="https://youtu.be/apEV2BQO1fE" target="_blank" rel="noopener">▶ Trailer</a>
        <a class="top-pill gold" href="devlog.html">v2.8.0 Devlog</a>
      </div>
    `;
  }

  // Render Sidebar
  const sidebar = document.getElementById('wiki-sidebar');
  if (sidebar) {
    sidebar.innerHTML = NAV.map(g => `
      <div class="nav-group">
        <div class="nav-heading">${g.heading}</div>
        ${g.items.map(it => {
          const active = currentFile === it.href ? ' active' : '';
          const badge = it.badge ? `<span class="nav-badge">${it.badge}</span>` : '';
          return `<a class="nav-link${active}" href="${it.href}"><span>${it.icon}</span><span>${it.label}</span>${badge}</a>`;
        }).join('')}
      </div>
    `).join('');
  }

  // Auto-generate Table of Contents from h2/h3 in main content
  const tocRail = document.getElementById('wiki-toc');
  const main = document.querySelector('.content');
  if (tocRail && main) {
    const headings = Array.from(main.querySelectorAll('h2, h3')).filter(h => !h.closest('.portal-card, .faction-card'));
    if (headings.length) {
      headings.forEach((h, i) => {
        if (!h.id) {
          h.id = 'sec-' + i + '-' + h.textContent.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
        }
      });
      tocRail.innerHTML = `
        <div class="toc-title">On This Page</div>
        <ul class="toc-list">
          ${headings.map(h => `<li class="lvl-${h.tagName === 'H3' ? '3' : '2'}"><a href="#${h.id}">${h.textContent}</a></li>`).join('')}
        </ul>
      `;
    } else {
      tocRail.innerHTML = '<div class="toc-title">Titanomachy Wiki</div><p style="font-size:12px;color:var(--text-muted)">Use the left navigation or press Ctrl+K to jump anywhere.</p>';
    }
  }

  // Mobile Drawer
  const scrim = document.createElement('div');
  scrim.className = 'drawer-scrim';
  document.body.appendChild(scrim);
  const toggleMenu = (open) => {
    sidebar?.classList.toggle('open', open);
    scrim.classList.toggle('open', open);
  };
  document.getElementById('menu-toggle')?.addEventListener('click', () => {
    toggleMenu(!sidebar?.classList.contains('open'));
  });
  scrim.addEventListener('click', () => toggleMenu(false));

  // Search Modal
  const modal = document.createElement('div');
  modal.className = 'modal-backdrop';
  modal.innerHTML = `
    <div class="search-modal" role="dialog" aria-label="Search wiki">
      <div class="search-input-row">
        <span>🔍</span>
        <input id="wiki-search-input" type="search" placeholder="Type to search pages, factions, mechanics…" autocomplete="off">
        <span class="search-kbd">Esc</span>
      </div>
      <div class="search-results" id="wiki-search-results"></div>
    </div>
  `;
  document.body.appendChild(modal);

  const input = modal.querySelector('#wiki-search-input');
  const resultsEl = modal.querySelector('#wiki-search-results');

  let fullIndex = [...SEARCH_INDEX];
  let extraLoaded = false;

  const loadExtraIndex = async () => {
    if (extraLoaded) return;
    extraLoaded = true;
    const added = [];
    try {
      const [gResp, mResp, cResp, cpResp] = await Promise.all([
        fetch('assets/data/gods.json').catch(() => null),
        fetch('assets/data/map.json').catch(() => null),
        fetch('assets/data/cards.json').catch(() => null),
        fetch('assets/data/campaign.json').catch(() => null),
      ]);
      if (gResp && gResp.ok) {
        const data = await gResp.json();
        const facNames = Object.fromEntries((data.factions || []).map(f => [f.id, f.name]));
        (data.patrons || []).forEach(g => added.push({
          title: `${g.name} — ${g.title}`,
          cat: `Patron · ${facNames[g.fac] || g.fac} · ${g.persona}`,
          href: `factions.html#god-${g.id}`,
          desc: g.power,
        }));
      }
      if (mResp && mResp.ok) {
        const mdata = await mResp.json();
        (mdata.realms || []).forEach(r => added.push({
          title: r.name,
          cat: `Realm · ${r.suit} · ${r.yieldText}`,
          href: `map.html#realm-${r.id}`,
          desc: r.special || r.perk || r.traits.join(', '),
        }));
        (mdata.beasts || []).forEach(b => added.push({
          title: `${b.name} (HP ${b.hp})`,
          cat: `Monster & Bound Beast · ${b.trait}`,
          href: `map.html#beast-${b.id}`,
          desc: `${b.power}: ${b.powerDesc}`,
        }));
      }
      if (cResp && cResp.ok) {
        const cdata = await cResp.json();
        const pushCat = (arr, label, prefix) => (arr || []).forEach(x => added.push({
          title: x.name,
          cat: label + (x.fac ? ` · ${x.fac}` : '') + (x.tier ? ` · Tier ${x.tier}` : ''),
          href: `cards.html#${prefix}-${x.id}`,
          desc: x.desc || x.power || '',
        }));
        pushCat(cdata.fateEvents, 'Fate Event', 'fate');
        pushCat(cdata.worldEvents, 'World Event', 'world');
        pushCat(cdata.prophecies, 'Prophecy', 'proph');
        pushCat(cdata.quests, 'Quest', 'quest');
        pushCat(cdata.blessings, 'Divine Blessing', 'bless');
        pushCat(cdata.relics, 'Legendary Relic', 'relic');
        pushCat(cdata.boons, 'Divine Boon', 'boon');
      }
      if (cpResp && cpResp.ok) {
        const cp = await cpResp.json();
        (cp.chapters || []).forEach(ch => added.push({
          title: `Chapter ${ch.num}: ${ch.title}`,
          cat: `Story Campaign · ${ch.place || ch.fac}`,
          href: `campaign.html#ch-${ch.num}`,
          desc: ch.intro,
        }));
      }
      if (added.length) {
        fullIndex = [...SEARCH_INDEX, ...added];
        if (modal.classList.contains('open')) renderHits(input.value);
      }
    } catch (_) {}
  };

  const renderHits = (q) => {
    const term = q.trim().toLowerCase();
    const hits = term
      ? fullIndex.filter(x => (x.title + ' ' + x.desc + ' ' + x.cat).toLowerCase().includes(term)).slice(0, 20)
      : SEARCH_INDEX;
    if (!hits.length) {
      resultsEl.innerHTML = '<div style="padding:18px;text-align:center;color:var(--text-muted);font-size:13px">No matching wiki pages or gods found.</div>';
      return;
    }
    resultsEl.innerHTML = hits.map(h => `
      <a class="search-hit" href="${h.href}">
        <div class="search-hit-cat">${h.cat}</div>
        <div class="search-hit-title">${h.title}</div>
        <div class="search-hit-desc">${h.desc}</div>
      </a>
    `).join('');
  };

  const openSearch = () => {
    modal.classList.add('open');
    input.value = '';
    renderHits('');
    loadExtraIndex();
    setTimeout(() => input.focus(), 20);
  };
  const closeSearch = () => modal.classList.remove('open');

  document.getElementById('search-open')?.addEventListener('click', openSearch);
  modal.addEventListener('click', (e) => { if (e.target === modal) closeSearch(); });
  input.addEventListener('input', () => renderHits(input.value));
  resultsEl.addEventListener('click', (e) => {
    if (e.target.closest('.search-hit')) closeSearch();
  });

  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      openSearch();
    } else if (e.key === '/' && document.activeElement?.tagName !== 'INPUT' && document.activeElement?.tagName !== 'TEXTAREA') {
      e.preventDefault();
      openSearch();
    } else if (e.key === 'Escape') {
      closeSearch();
      toggleMenu(false);
      lb.classList.remove('open');
    }
  });

  // Image Lightbox
  const lb = document.createElement('div');
  lb.className = 'lightbox';
  lb.innerHTML = '<img alt=""><div class="lightbox-cap"></div>';
  document.body.appendChild(lb);
  lb.addEventListener('click', () => lb.classList.remove('open'));
  document.querySelectorAll('[data-lightbox]').forEach(el => {
    el.addEventListener('click', () => {
      lb.querySelector('img').src = el.getAttribute('data-lightbox');
      lb.querySelector('.lightbox-cap').textContent = el.getAttribute('data-caption') || '';
      lb.classList.add('open');
    });
  });
})();
