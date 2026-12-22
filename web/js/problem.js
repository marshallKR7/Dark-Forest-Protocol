/* Mission view: briefing, spec, editor, judge, rewards. */

const PID = new URLSearchParams(location.search).get('id');
let P = null;          // problem payload
let LANG = localStorage.getItem('df150.lang') || 'java';
let CM = null;
let STATE = null;
let t0 = Date.now();
let running = false;

const MODES = { java: 'text/x-java', python: 'python' };

async function boot() {
  if (!PID) { location.href = '/'; return; }
  STATE = await API.get('/api/state');
  renderTopbar(STATE);

  const data = await API.get(`/api/problem?id=${encodeURIComponent(PID)}&lang=${LANG}`);
  if (data.error) return fail(data);
  P = data;

  document.title = `${P.title} — Dark Forest Protocol`;
  renderLeft();
  mountEditor();
  wireBar();
  wireKeys();
  startTimer();
  if (P.boss && !P.solved) bossIntro();
}

function fail(d) {
  document.getElementById('pane-left').innerHTML = `
    <div class="loading" style="color:var(--red)">
      ${d.error === 'locked'
        ? `This sector is still sealed. Clear chapter ${d.chapter - 1} first.`
        : esc(d.error)}
      <div style="margin-top:20px"><a class="btn sm ghost" href="/">← Campaign map</a></div>
    </div>`;
}

/* ------------------------------------------------------------ left pane */
function renderLeft() {
  const s = P.spec || {}, st = P.story || {};
  const host = document.getElementById('pane-left');

  const examples = (s.examples || []).map((e, i) => `
    <div class="example">
      <div class="example-hd">Example ${i + 1}</div>
      <pre><span class="k">Input:</span>  ${esc(e.input)}
<span class="k">Output:</span> ${esc(e.output)}${e.explain
  ? `\n<span class="explain">${esc(e.explain)}</span>` : ''}</pre>
    </div>`).join('');

  const constraints = (s.constraints || []).length ? `
    <div class="constraints">
      ${s.constraints.map(c => `<div>· ${esc(c)}</div>`).join('')}
    </div>` : '';

  const hints = (P.hints || []).map((h, i) => {
    const tier = i + 1;
    const cost = Math.round((STATE ? 1 : 1) * [10, 25, 50][i] || 0);
    const open = (P.session?.hints_used || 0) >= tier;
    return `
      <div class="hint ${open ? 'open' : ''}" data-tier="${tier}">
        <div class="hint-hd">
          <span>◇ Hint ${tier}</span>
          <span class="cost">${open ? 'revealed' : `−${cost}% xp`}</span>
        </div>
        <div class="hint-body">${esc(h)}</div>
      </div>`;
  }).join('');

  host.innerHTML = `
    <a href="/" style="font-family:var(--mono);font-size:11px;letter-spacing:.14em;
       text-transform:uppercase;color:var(--text-faint)">← Campaign map</a>

    <div class="briefing" style="margin-top:18px">
      <div class="briefing-hd">
        <span class="live"></span>
        <span>Transmission · Ch ${P.chapter} · ${esc(P.chapter_codename)}</span>
      </div>
      <div class="briefing-body">
        <h3>${esc(st.title || P.title)}</h3>
        ${st.brief || ''}
        ${st.directive ? `<div class="directive-line">▸ ${esc(st.directive)}</div>` : ''}
      </div>
    </div>

    <div class="spec">
      <div class="spec-hd">Problem</div>
      <h2>${esc(P.title)}</h2>
      <div class="spec-sub">
        <span class="diff ${P.difficulty}">${P.difficulty}</span>
        <span>${esc(P.chapter_topic)}</span>
        <span>·</span>
        <span>${P.n_tests} test cases</span>
        ${P.solved ? '<span style="color:var(--green)">· cleared</span>' : ''}
        ${P.is_echo ? '<span style="color:var(--violet)">· sophon echo</span>' : ''}
      </div>
      <div class="spec-statement">${s.statement || ''}</div>
      ${examples}
      ${constraints}
    </div>

    <div class="hints">
      <div class="spec-hd">Guidance</div>
      ${hints}
    </div>

    <div id="viz-host"></div>

    <div id="track-host">${P.track ? trackCard(P.track) : ''}</div>

    <div class="reveal-links">
      ${P.leetcode ? `<a href="${esc(P.leetcode)}" target="_blank" rel="noreferrer">↗ LeetCode</a>` : ''}
      ${P.neetcode ? `<a href="${esc(P.neetcode)}" target="_blank" rel="noreferrer">↗ NeetCode</a>` : ''}
    </div>`;

  host.querySelectorAll('.hint').forEach(node => {
    node.querySelector('.hint-hd').onclick = () => onHint(node);
  });

  mountViz();
}

async function onHint(node) {
  const tier = +node.dataset.tier;
  if (node.classList.contains('open')) { node.classList.remove('open'); return; }
  if (!P.solved) {
    const r = await API.post('/api/hint', { id: PID, tier });
    toast(`Hint ${tier} revealed — ${Math.round(r.penalty * 100)}% XP forfeited`, 'bad');
    node.querySelector('.cost').textContent = 'revealed';
  }
  node.classList.add('open');
}

/* ------------------------------------------------------------ visualizer */
function mountViz() {
  const host = document.getElementById('viz-host');
  if (!P.viz || !P.viz_input || !window.VIZ_PATTERNS?.[P.viz]) return;

  const unlocked = P.solved || P.session?.viz_peeked;
  host.innerHTML = `
    <div class="spec-hd" style="margin-top:26px">Sophon simulation</div>
    <div class="viz-wrap">
      <div class="viz-hd">
        <span>◈ ${esc(P.viz.replace(/-/g, ' '))}</span>
        <span class="spacer"></span>
        <span style="color:var(--text-faint)">reference algorithm</span>
      </div>
      <div id="viz-inner">
        ${unlocked ? '' : `
          <div class="viz-locked">
            Watching the reference algorithm run costs <b>10% XP</b> on an unsolved mission.<br>
            <button class="btn sm ghost" id="viz-unlock" style="margin-top:14px">
              Run simulation anyway</button>
          </div>`}
      </div>
    </div>`;

  if (unlocked) return renderVizBody();
  document.getElementById('viz-unlock').onclick = async () => {
    await API.post('/api/event', { kind: 'viz_peek', id: PID });
    toast('Simulation unlocked — 10% XP forfeited', 'bad');
    renderVizBody();
  };
}

function renderVizBody() {
  const inner = document.getElementById('viz-inner');
  inner.innerHTML = `
    <canvas id="viz-canvas" height="230"></canvas>
    <div class="viz-note" id="viz-note"></div>
    <div class="viz-ctrl">
      <button class="btn sm ghost" id="viz-play">▶ Play</button>
      <button class="btn sm ghost" id="viz-step">Step</button>
      <input type="range" id="viz-scrub" min="0" max="0" value="0">
      <span class="viz-step" id="viz-count">0/0</span>
    </div>`;
  VizEngine.mount({
    canvas: document.getElementById('viz-canvas'),
    note: document.getElementById('viz-note'),
    scrub: document.getElementById('viz-scrub'),
    count: document.getElementById('viz-count'),
    playBtn: document.getElementById('viz-play'),
    stepBtn: document.getElementById('viz-step'),
    frames: window.VIZ_PATTERNS[P.viz](P.viz_input),
  });
}

/* ----------------------------------------------------------------- editor */
function mountEditor() {
  CM = CodeMirror(document.getElementById('editor-host'), {
    value: P.draft || P.starter || '',
    mode: MODES[LANG],
    theme: 'dracula',
    lineNumbers: true,
    indentUnit: 4,
    tabSize: 4,
    indentWithTabs: false,
    autoCloseBrackets: true,
    matchBrackets: true,
    styleActiveLine: true,
    extraKeys: {
      Tab: (cm) => cm.somethingSelected()
        ? cm.indentSelection('add')
        : cm.replaceSelection('    ', 'end'),
    },
  });
  let saveTimer = null;
  CM.on('change', () => {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => {
      API.post('/api/draft', { id: PID, lang: LANG, code: CM.getValue() });
    }, 900);
  });
  setTimeout(() => CM.refresh(), 60);
}

function wireBar() {
  document.querySelectorAll('#langsel button').forEach(b => {
    b.classList.toggle('on', b.dataset.lang === LANG);
    b.onclick = () => switchLang(b.dataset.lang);
  });
  document.getElementById('btn-run').onclick = () => run('run');
  document.getElementById('btn-submit').onclick = () => onSubmit();
  document.getElementById('btn-reset').onclick = () => {
    if (confirm('Restore the starter code? Your current draft is lost.')) {
      CM.setValue(P.starters?.[LANG] || '');
    }
  };
}

async function switchLang(lang) {
  if (lang === LANG) return;
  await API.post('/api/draft', { id: PID, lang: LANG, code: CM.getValue() });
  LANG = lang;
  localStorage.setItem('df150.lang', lang);
  const data = await API.get(`/api/problem?id=${encodeURIComponent(PID)}&lang=${LANG}`);
  P = data;
  document.querySelectorAll('#langsel button')
    .forEach(b => b.classList.toggle('on', b.dataset.lang === LANG));
  CM.setOption('mode', MODES[LANG]);
  CM.setValue(P.draft || P.starter || '');
  toast(`Switched to ${lang === 'java' ? 'Java' : 'Python'}`);
}

function wireKeys() {
  document.addEventListener('keydown', (e) => {
    const meta = e.metaKey || e.ctrlKey;
    if (meta && e.key === 'Enter') {
      e.preventDefault();
      e.shiftKey ? onSubmit() : run('run');
    }
  });
}

function startTimer() {
  const node = document.getElementById('timer');
  setInterval(() => {
    const s = Math.floor((Date.now() - t0) / 1000);
    node.textContent = `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
  }, 1000);
}

/* ----------------------------------------------------------------- judging */
async function run(mode) {
  if (running) return;
  running = true;
  const btns = [document.getElementById('btn-run'), document.getElementById('btn-submit')];
  btns.forEach(b => b.disabled = true);
  showResults(`<span style="color:var(--text-dim)">${mode === 'submit'
    ? 'submitting' : 'running'} · ${LANG}…</span>`, '');

  try {
    const r = await API.post('/api/run', { id: PID, lang: LANG, code: CM.getValue(), mode });
    renderResults(r, mode);
    return r;
  } catch (e) {
    showResults('<span class="verdict-fail">judge error</span>',
      `<div class="compile-error">${esc(e.message)}</div>`);
  } finally {
    running = false;
    btns.forEach(b => b.disabled = false);
  }
}

function showResults(hd, body) {
  document.getElementById('results').style.display = '';
  document.getElementById('results-hd').innerHTML = hd;
  document.getElementById('results-body').innerHTML = body;
}

function renderResults(r, mode) {
  if (r.error) {
    showResults('<span class="verdict-fail">blocked</span>',
      `<div class="compile-error">${esc(r.error)}</div>`);
    return;
  }
  if (r.compile_error) {
    showResults(
      `<span class="verdict-fail">✗ ${LANG === 'java' ? 'compile error' : 'load error'}</span>`,
      `<div class="compile-error">${esc(r.compile_error)}</div>`);
    return;
  }

  const pass = r.passed === r.total;
  const hd = `
    <span class="${pass ? 'verdict-pass' : 'verdict-fail'}">
      ${pass ? '✓ all tests passed' : `✗ ${r.passed}/${r.total} passed`}
    </span>
    <span style="color:var(--text-faint)">${mode === 'run' ? 'sample tests' : 'full suite'}</span>
    <span style="margin-left:auto;color:var(--text-faint)">${r.elapsed_ms}ms · ${r.lang}</span>`;

  const cases = r.results.map((t, i) => `
    <div class="tcase ${t.status} ${t.status !== 'pass' ? 'open' : ''}">
      <div class="tcase-hd">
        <span class="st">${t.status === 'pass' ? '✓' : '✗'} ${t.status === 'tle' ? 'too slow' : t.status}</span>
        <span>test ${i + 1}${t.visible ? '' : ' (hidden)'}</span>
        <span class="ms">${t.ms == null ? '' : t.ms < 1 ? '<1ms' : Math.round(t.ms) + 'ms'}</span>
      </div>
      <div class="tcase-body">
        ${t.visible || t.status !== 'pass' ? `
          <div class="row"><span class="lbl">input</span><span class="val">${esc(t.input)}</span></div>
          ${t.status === 'tle' ? '' /* the answer was right — only the speed was wrong */ : `
          <div class="row"><span class="lbl">expected</span><span class="val exp">${esc(t.expected)}</span></div>
          ${t.actual !== undefined
            ? `<div class="row"><span class="lbl">got</span><span class="val act">${esc(t.actual)}</span></div>` : ''}`}
          ${t.message ? `<div class="row"><span class="lbl">note</span><span class="val msg">${esc(t.message)}</span></div>` : ''}
          ${t.trace ? `<div class="trace">${esc(Array.isArray(t.trace) ? t.trace.join(' | ') : t.trace)}</div>` : ''}
        ` : '<div style="color:var(--text-faint)">hidden test — passed</div>'}
      </div>
    </div>`).join('');

  const note = mode === 'run'
    ? `<div class="hidden-note">Run only checks the sample tests. Submit runs all
       ${P.n_tests}, including the stress cases that enforce the intended complexity.</div>`
    : '';

  showResults(hd, cases + note);
  document.querySelectorAll('.tcase-hd').forEach(h => {
    h.onclick = () => h.parentElement.classList.toggle('open');
  });
}

/* ------------------------------------------------------- submit + rewards */
async function onSubmit() {
  if (running) return;
  if (P.solved || !P.complexity?.time) return doSubmit();
  declareThen(doSubmit);
}

async function doSubmit() {
  const r = await run('submit');
  if (!r || !r.ok) return;

  P.solved = true;
  if (r.rank) renderTopbar({ ...STATE, xp: r.xp, rank: r.rank,
                             streak: r.award?.streak ?? STATE.streak,
                             totals: STATE.totals });

  const a = r.award || { total: 0, parts: [] };
  const parts = a.parts.map(p => `
    <div class="xp-part ${p.xp < 0 ? 'minus' : 'plus'}">
      <span>${esc(p.label)}</span><b>${p.xp > 0 ? '+' : ''}${p.xp}</b>
    </div>`).join('');

  const body = `
    <div class="xp-total">+${a.total}<small> XP</small></div>
    <div class="xp-parts">${parts}</div>
    ${r.reward ? `
      <div class="fragment">
        <div class="lbl">✦ Transmission fragment decoded</div>
        <p>${esc(r.reward)}</p>
      </div>` : ''}
    ${r.track ? trackCard(r.track) : ''}`;

  showOverlay('', a.echo ? '↻ Echo cleared' : '✓ Mission cleared', body, [
    { label: 'Stay here', onClick: () => {} },
    { label: r.cinematic ? 'Continue →' : 'Next mission →', primary: true,
      onClick: () => r.cinematic ? cinematic(r.cinematic) : nextMission() },
  ]);
}

/* Spotify SEARCH links, not track ids: a stale id 404s, a search always lands.
   The app URI opens the desktop client; the https link is the fallback. */
function spotifyQuery(t) {
  return encodeURIComponent(`${t.artist} ${t.title}`);
}

function trackCard(t) {
  return `
    <div class="track">
      <div class="track-hd"><span>♪ Track unlocked</span></div>
      <div class="track-body">
        <div class="track-title">${esc(t.title)}</div>
        <div class="track-artist">${esc(t.artist)}</div>
        ${t.album ? `<div class="track-album">${esc(t.album)}</div>` : ''}
        ${t.why ? `<p class="track-why">${esc(t.why)}</p>` : ''}
        <div class="track-actions">
          <button class="btn sm spotify" data-spotify-app="${spotifyQuery(t)}">
            ▶ Open in Spotify</button>
          <a class="btn sm ghost" target="_blank" rel="noreferrer"
             href="https://open.spotify.com/search/${spotifyQuery(t)}">Search on the web</a>
          <button class="btn sm ghost" data-copy="${esc(t.artist)} — ${esc(t.title)}">Copy</button>
        </div>
      </div>
    </div>`;
}

/* Delegated so it works inside any overlay, including ones built later. */
document.addEventListener('click', (e) => {
  const app = e.target.closest?.('[data-spotify-app]');
  if (app) {
    location.href = `spotify:search:${app.dataset.spotifyApp}`;
    return;
  }
  const copy = e.target.closest?.('[data-copy]');
  if (copy) {
    navigator.clipboard?.writeText(copy.dataset.copy)
      .then(() => toast('Copied to clipboard', 'good'))
      .catch(() => toast('Could not copy', 'bad'));
  }
});

function declareThen(next) {
  const chips = ['O(1)', 'O(log n)', 'O(n)', 'O(n log n)', 'O(n^2)', 'O(2^n)'];
  const body = `
    <p style="color:var(--text-dim);margin:0 0 4px">
      Before the suite runs — what does your solution cost? Calling both correctly is worth
      <b style="color:var(--gold)">+15% XP</b>. Getting it wrong costs nothing.</p>
    <div class="declare-row">
      <div class="declare-field">
        <label>Time complexity</label>
        <input id="dc-time" placeholder="O(n)" autocomplete="off">
        <div class="declare-chips">${chips.map(c =>
          `<span class="chip" data-for="dc-time">${c}</span>`).join('')}</div>
      </div>
      <div class="declare-field">
        <label>Space complexity</label>
        <input id="dc-space" placeholder="O(1)" autocomplete="off">
        <div class="declare-chips">${chips.map(c =>
          `<span class="chip" data-for="dc-space">${c}</span>`).join('')}</div>
      </div>
    </div>`;

  showOverlay('', '◈ Declare complexity', body, [
    { label: 'Skip', onClick: next },
    { label: 'Declare & submit', primary: true, onClick: async () => {
        await API.post('/api/declare', {
          id: PID,
          time: document.getElementById('dc-time')?.value || '',
          space: document.getElementById('dc-space')?.value || '',
        });
        next();
      } },
  ]);

  document.querySelectorAll('.chip').forEach(c => {
    c.onclick = () => { document.getElementById(c.dataset.for).value = c.textContent; };
  });
  setTimeout(() => document.getElementById('dc-time')?.focus(), 80);
}

function bossIntro() {
  showOverlay('boss', '⚠ Threat contact', `
    <div class="droplet"></div>
    <div class="boss-title">Droplet inbound</div>
    <div class="boss-sub">${esc(P.title)} · Hard</div>
    <div class="boss-body">${esc((P.story || {}).directive
      || 'This one does not yield to a first instinct. Read it twice.')}</div>`,
    [{ label: 'Engage', primary: true }]);
}

function cinematic(c) {
  showOverlay('cine', '✦ Chapter complete', `
    <div class="cine-title">${esc(c.title || c.codename)}</div>
    <div class="cine-text">${esc(c.text)}</div>`,
    [{ label: 'Return to map', primary: true, onClick: () => { location.href = '/'; } }]);
}

async function nextMission() {
  const d = await API.get('/api/directive');
  location.href = d.next ? `/problem?id=${encodeURIComponent(d.next.id)}` : '/';
}

function showOverlay(kind, title, html, buttons) {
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
  document.getElementById('overlay-host').appendChild(ov);
  return ov;
}

boot().catch(e => fail({ error: e.message }));
