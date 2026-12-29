/* Campaign map: chapter list, gating, today's directive. */

let STATE = null;

async function boot() {
  starfield();
  const [state, directive] = await Promise.all([
    API.get('/api/state'),
    API.get('/api/directive'),
  ]);
  STATE = state;
  renderTopbar(state);
  renderHero(state);
  renderDirective(directive, state);
  renderChapters(state);
  wireLore();
}

function renderHero(s) {
  document.getElementById('arc-title').innerHTML =
    esc(s.arc.title).replace(/(\S+)$/, '<span>$1</span>');
  document.getElementById('arc-sub').textContent = s.arc.subtitle;
  document.getElementById('arc-premise').textContent = s.arc.premise;
}

/* ------------------------------------------------------------- directive */
function renderDirective(d, state) {
  const host = document.getElementById('directive-host');
  if (!d.next && !d.echoes.length) {
    const t = state.totals || {};
    const everything = t.authored === t.problems && t.solved >= t.problems;
    host.innerHTML = `
      <div class="directive">
        <div class="directive-hd"><span>◆ Daily directive</span></div>
        <div class="directive-body">
          <div class="directive-main">
            <h2>${everything ? 'The protocol is complete' : 'No orders outstanding'}</h2>
            <div class="story">${everything
              ? `All ${t.problems} missions are cleared. Echo reviews will keep arriving on
                 schedule — answer them to keep every pattern sharp for the interview.`
              : `Every authored mission is cleared. New sectors are being written — check back,
                 or push ahead on NeetCode directly.`}</div>
          </div>
        </div>
      </div>`;
    return;
  }

  const n = d.next;
  const echoes = d.echoes.map(e => `
    <a class="btn sm ghost" href="/problem?id=${encodeURIComponent(e.id)}">
      ↻ ${esc(e.title)}
    </a>`).join('');

  host.innerHTML = `
    <div class="directive">
      <div class="directive-hd">
        <span>◆ Daily directive</span>
        <span style="color:var(--text-faint)">${new Date().toDateString()}</span>
      </div>
      <div class="directive-body">
        <div class="directive-main">
          ${n ? `
            <div class="eyebrow">Chapter ${n.chapter} · ${esc(n.codename)}</div>
            <h2>${esc(n.title)}</h2>
            <div class="story">${esc(n.story_title || 'Mission briefing available on arrival.')}</div>
          ` : `
            <div class="eyebrow">Review cycle</div>
            <h2>Sophon echoes only</h2>
            <div class="story">Nothing new is unlocked — but these need re-solving.</div>
          `}
          ${echoes ? `<div style="margin-top:14px;display:flex;gap:8px;flex-wrap:wrap">
            <span style="font-family:var(--mono);font-size:11px;color:var(--text-faint);
                         letter-spacing:.14em;text-transform:uppercase;align-self:center">
              echo</span>${echoes}</div>` : ''}
        </div>
        <div class="countdown">
          <div class="digits ${state.streak > 0 ? 'safe' : ''}" id="cd">--:--:--</div>
          <div class="lbl">${state.streak > 0 ? 'streak holds for' : 'no streak — start one'}</div>
        </div>
        ${n ? `<a class="btn primary" href="/problem?id=${encodeURIComponent(n.id)}">
                 Begin mission →</a>` : ''}
      </div>
    </div>`;

  tickCountdown();
}

function tickCountdown() {
  const node = document.getElementById('cd');
  if (!node) return;
  const paint = () => { node.textContent = hms(secsToMidnight()); };
  paint();
  setInterval(paint, 1000);
}

/* -------------------------------------------------------------- chapters */
function renderChapters(state) {
  const host = document.getElementById('chapters');
  host.innerHTML = '';

  // Open the first chapter that still has work in it.
  const firstOpen = state.chapters.find(c => c.unlocked && !c.cleared)?.chapter;

  for (const ch of state.chapters) {
    const cls = ['chapter'];
    if (!ch.unlocked) cls.push('locked');
    else if (ch.cleared) cls.push('cleared');
    else cls.push('active');
    if (ch.chapter === firstOpen) cls.push('open');

    const node = el('div', cls.join(' '));
    const pct = ch.authored ? (ch.solved / ch.authored) * 100 : 0;
    const glyph = !ch.unlocked ? '🔒' : ch.cleared ? '✓' : String(ch.chapter);

    node.innerHTML = `
      <div class="ch-hd">
        <span class="ch-num">CH${String(ch.chapter).padStart(2, '0')}</span>
        <span class="ch-glyph">${glyph}</span>
        <div class="ch-text">
          <div class="ch-name">${esc(ch.codename)}</div>
          <div class="ch-topic">${esc(ch.topic)} · ${ch.total} problems</div>
          ${ch.unlocked ? `<div class="ch-hook">${esc(ch.hook)}</div>` : ''}
        </div>
        <div class="ch-meta">
          <div class="ch-count"><b>${ch.solved}</b>/${ch.authored || ch.total}</div>
          <div class="ch-bar"><i style="width:${pct}%"></i></div>
        </div>
      </div>
      <div class="ch-body"></div>`;

    const body = node.querySelector('.ch-body');
    for (const p of ch.problems) {
      body.appendChild(missionRow(p, ch));
    }
    if (ch.pending_content) {
      body.appendChild(el('div', 'notice',
        `${ch.pending_content} mission${ch.pending_content > 1 ? 's' : ''} in this sector are `
        + `still being written — they do not block the next chapter.`));
    }

    const hd = node.querySelector('.ch-hd');
    if (ch.unlocked) hd.onclick = () => node.classList.toggle('open');
    host.appendChild(node);
  }
}

function missionRow(p, ch) {
  const row = el('div', 'mission');
  const playable = !p.locked && p.authored;
  if (p.solved) row.classList.add('done');
  if (!playable) row.classList.add('pending');

  row.innerHTML = `
    <span class="m-mark">${p.solved ? '✓' : p.authored ? '○' : '·'}</span>
    <span class="m-title">${esc(p.title)}</span>
    <span class="m-story">${esc(p.story_title || '')}</span>
    ${!p.authored ? '<span class="tag">awaiting transmission</span>' : ''}
    ${p.difficulty === 'Hard' && p.authored ? '<span class="tag">boss</span>' : ''}
    <span class="diff ${p.difficulty}">${p.difficulty}</span>`;

  if (playable) {
    row.onclick = () => { location.href = `/problem?id=${encodeURIComponent(p.id)}`; };
  } else if (!p.authored && !p.locked && p.neetcode) {
    row.style.cursor = 'pointer';
    row.title = 'Not authored yet — opens on NeetCode';
    row.onclick = () => window.open(p.neetcode, '_blank', 'noreferrer');
  }
  return row;
}

/* ------------------------------------------------------------------ lore */
function wireLore() {
  document.getElementById('lore-link').onclick = async (e) => {
    e.preventDefault();
    const data = await API.get('/api/lore');
    const seen = data.chapters.flatMap(c => c.fragments.filter(f => f.seen));
    const body = seen.length
      ? data.chapters.map(c => {
          const got = c.fragments.filter(f => f.seen);
          if (!got.length) return '';
          return `<div style="margin-bottom:22px">
            <div style="font-family:var(--mono);font-size:10.5px;letter-spacing:.2em;
                        text-transform:uppercase;color:var(--amber);margin-bottom:10px">
              Ch ${c.chapter} · ${esc(c.codename)}</div>
            ${got.map(f => `<div class="fragment" style="margin-top:10px">
              <div class="lbl">${esc(f.title)}</div><p>${esc(f.fragment)}</p></div>`).join('')}
          </div>`;
        }).join('')
      : `<div style="color:var(--text-dim);text-align:center;padding:20px 0">
           No transmissions decoded yet. Each mission you clear releases one fragment.</div>`;

    showOverlay('cine', '✦ Transmission archive',
      `<div style="max-height:60vh;overflow-y:auto">${body}</div>`,
      [{ label: 'Close', primary: true }]);
  };
}

/* --------------------------------------------------------------- overlay */
function showOverlay(kind, title, html, buttons) {
  const host = document.getElementById('overlay-host');
  const ov = el('div', `overlay ${kind}`);
  ov.innerHTML = `
    <div class="card">
      <div class="card-hd">${esc(title)}</div>
      <div class="card-body">${html}</div>
      <div class="card-ft"></div>
    </div>`;
  const ft = ov.querySelector('.card-ft');
  for (const b of buttons || []) {
    const btn = el('button', `btn ${b.primary ? 'primary' : 'ghost'}`, b.label);
    // Run the handler BEFORE detaching: declareThen() reads its own inputs by
    // id, and they are gone from the document the moment the overlay is removed.
    btn.onclick = () => {
      try { if (b.onClick) b.onClick(ov); } finally { ov.remove(); }
    };
    ft.appendChild(btn);
  }
  ov.onclick = (e) => { if (e.target === ov) ov.remove(); };
  host.appendChild(ov);
}

boot().catch(e => {
  document.getElementById('chapters').innerHTML =
    `<div class="loading" style="color:var(--red)">link failed — ${esc(e.message)}</div>`;
});
