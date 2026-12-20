(() => {
  const ICONS = {
    home: '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 10.5L12 3l9 7.5"/><path d="M5 10v10h14V10"/><path d="M9 20v-6h6v6"/></svg>',
    play: '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M14.5 17.5L3 6V3h3l11.5 11.5"/><path d="M13 19l6-6"/><path d="M16 16l4 4"/><path d="M19 21l2-2"/></svg>',
    gods: '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M13 2L4 14h7l-1 8 10-12h-7l0-8z"/></svg>',
    map: '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M9 4L3 7v13l6-3 6 3 6-3V4l-6 3-6-3z"/><path d="M9 4v13M15 7v13"/></svg>',
    camp: '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>',
    cards: '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="4" y="3" width="12" height="17" rx="2"/><path d="M16 7h2a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H9"/></svg>',
    dev: '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.7-3.7a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9l-3.7 3.7z"/></svg>',
    music: '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>',
    help: '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 0 1 5 0c0 2-2.5 2-2.5 4"/><circle cx="12" cy="17" r=".6" fill="currentColor"/></svg>',
    lock: '<svg class="nav-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>',
  };

  const NAV = [
    {
      heading: 'Getting Started',
      items: [
        { label: 'Wiki Home', href: 'index.html', icon: ICONS.home },
        { label: 'How to Play & Mechanics', href: 'how-to-play.html', icon: ICONS.play },
      ],
    },
    {
      heading: 'World & Lore',
      items: [
        { label: 'Factions & 48 Gods', href: 'factions.html', icon: ICONS.gods, badge: '48' },
        { label: 'Map & 17 Realms', href: 'map.html', icon: ICONS.map, badge: '17' },
        { label: 'Story Campaign', href: 'campaign.html', icon: ICONS.camp, badge: '8 Ch' },
        { label: 'Sound of the Gods', href: 'soundtrack.html', icon: ICONS.music, badge: 'OST' },
      ],
    },
    {
      heading: 'Compendium',
      items: [
        { label: 'Cards, Events & Vault', href: 'cards.html', icon: ICONS.cards, badge: '210' },
      ],
    },
    {
      heading: 'Updates & Help',
      items: [
        { label: 'News & Updates', href: 'devlog.html', icon: ICONS.dev },
        { label: 'Support & FAQ', href: 'support.html', icon: ICONS.help },
        { label: 'Privacy Policy', href: 'privacy.html', icon: ICONS.lock },
      ],
    },
  ];

  const SEARCH_INDEX = [
    { title: 'Wiki Home', cat: 'Portal', href: 'index.html', desc: 'Official Titanomachy: War of the Gods Wiki — overview, infobox, factions, media gallery.' },
    { title: 'How to Play & Core Mechanics', cat: 'Guide', href: 'how-to-play.html', desc: 'Three Phases, 8 Core Fate Cards, Combat Tactics (Assault, Aegis, Ambush, Wrath), Monuments, Forced March & Strategy Tips.' },
    { title: 'Factions & 48 Gods', cat: 'World & Lore', href: 'factions.html', desc: 'Olympians, Titans, Primordials of Gaia, and Heroes of Prometheus — 48 playable Patrons and AI Battle Styles.' },
    { title: 'Map, 17 Realms & 4 Monsters', cat: 'World & Lore', href: 'map.html', desc: 'Symmetric 4-corner Greece map, Gates of Tartarus, Boreas Wyrm, Kraken of the Cyclades, Minotaur, Python of Delphi.' },
    { title: 'Cards, Events & Divine Vault', cat: 'Compendium', href: 'cards.html', desc: 'Fate Cards, 24 Fate Events, World Events, 20 Prophecies, 14 Quests, 18 Blessings, 9 Relics and 120 Boons.' },
    { title: 'Story Campaign (8 Chapters)', cat: 'World & Lore', href: 'campaign.html', desc: 'Play through the myth of the Titanomachy from Mount Ida to the fall of Kronos and the awakening of Typhon.' },
    { title: 'Sound of the Gods — OST & 48 Voices', cat: 'Audio', href: 'soundtrack.html', desc: 'Four original symphonic war suites by Atlas Choir (Wrath of Olympus, Chains of Othrys, Tempest of Aegean, Abyss of Tartarus) & 336 god voice lines.' },
    { title: 'News, Updates & Devlog', cat: 'Updates', href: 'devlog.html', desc: 'Official news, announcements, and version history (v2.6.1, v2.7.0, v2.8.0 Online 1v1 & 48 Voices).' },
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
      const tocLinks = new Map(Array.from(tocRail.querySelectorAll('a')).map(a => [a.getAttribute('href').slice(1), a]));
      const obs = new IntersectionObserver((entries) => {
        entries.forEach(en => {
          if (en.isIntersecting) {
            tocLinks.forEach(a => a.classList.remove('active'));
            tocLinks.get(en.target.id)?.classList.add('active');
          }
        });
      }, { rootMargin: '-72px 0px -70% 0px', threshold: 0 });
      headings.forEach(h => obs.observe(h));
    } else {
      tocRail.innerHTML = '<div class="toc-title">Titanomachy Wiki</div><p style="font-size:12px;color:var(--text-muted)">Use the left navigation or press Ctrl+K to jump anywhere.</p>';
    }
  }

  // Reading progress bar & Back to Top button
  const prog = document.createElement('div');
  prog.className = 'read-progress';
  document.body.appendChild(prog);

  const backTop = document.createElement('button');
  backTop.className = 'back-top';
  backTop.type = 'button';
  backTop.setAttribute('aria-label', 'Back to top');
  backTop.textContent = '↑';
  backTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  document.body.appendChild(backTop);

  const onScroll = () => {
    const doc = document.documentElement;
    const max = doc.scrollHeight - doc.clientHeight;
    prog.style.width = max > 0 ? Math.min(100, (window.scrollY / max) * 100) + '%' : '0%';
    backTop.classList.toggle('show', window.scrollY > 420);
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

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
