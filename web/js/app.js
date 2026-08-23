/* Shared helpers: fetch wrappers, starfield, toasts, formatting. */

const API = {
  async get(path) {
    const r = await fetch(path, { headers: { 'Accept': 'application/json' } });
    if (!r.ok && r.status !== 403 && r.status !== 409) throw new Error(`${path} -> ${r.status}`);
    return r.json();
  },
  async post(path, body) {
    const r = await fetch(path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body || {}),
    });
    return r.json();
  },
};

const el = (tag, cls, text) => {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.textContent = text;
  return n;
};

const esc = (s) => String(s == null ? '' : s)
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function toast(msg, kind = '') {
  let host = document.getElementById('toasts');
  if (!host) {
    host = el('div');
    host.id = 'toasts';
    document.body.appendChild(host);
  }
  const t = el('div', `toast ${kind}`, msg);
  host.appendChild(t);
  setTimeout(() => {
    t.style.transition = 'opacity .3s';
    t.style.opacity = '0';
    setTimeout(() => t.remove(), 320);
  }, 3600);
}

function fmtDuration(secs) {
  if (!secs && secs !== 0) return '—';
  const m = Math.floor(secs / 60), s = secs % 60;
  return m ? `${m}m ${String(s).padStart(2, '0')}s` : `${s}s`;
}

/* -------------------------------------------------------------- starfield */
function starfield() {
  const cv = document.getElementById('starfield');
  if (!cv) return;
  const ctx = cv.getContext('2d');
  let stars = [], w = 0, h = 0, dpr = Math.min(devicePixelRatio || 1, 2);

  function seed() {
    w = cv.width = innerWidth * dpr;
    h = cv.height = innerHeight * dpr;
    cv.style.width = innerWidth + 'px';
    cv.style.height = innerHeight + 'px';
    const n = Math.floor((innerWidth * innerHeight) / 5200);
    stars = Array.from({ length: n }, () => ({
      x: Math.random() * w,
      y: Math.random() * h,
      r: (Math.random() * 1.15 + 0.25) * dpr,
      a: Math.random() * 0.5 + 0.12,
      // Slow, individual twinkle — a static field reads as a texture, not a sky.
      tw: Math.random() * 0.011 + 0.002,
      ph: Math.random() * Math.PI * 2,
    }));
  }

  let raf = null;
  function draw(t) {
    ctx.clearRect(0, 0, w, h);
    for (const s of stars) {
      const a = s.a * (0.55 + 0.45 * Math.sin(t * s.tw + s.ph));
      ctx.globalAlpha = Math.max(0, a);
      ctx.fillStyle = '#cfe0ff';
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, 6.284);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    raf = requestAnimationFrame(draw);
  }

  seed();
  raf = requestAnimationFrame(draw);
  addEventListener('resize', () => { seed(); });
  // Stop burning frames when the tab is hidden.
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { cancelAnimationFrame(raf); raf = null; }
    else if (!raf) raf = requestAnimationFrame(draw);
  });
}

/* ------------------------------------------------------------------ topbar */
function renderTopbar(state, active) {
  const host = document.querySelector('.topbar-in');
  if (!host) return;
  const r = state.rank;
  host.innerHTML = `
    <a href="/" class="brand">◆ Dark Forest <span class="dot">Protocol</span></a>
    <div class="spacer"></div>
    <div class="meter">
      <div class="meter-top">
        <span>${esc(r.insignia)} <b>${esc(r.name)}</b></span>
        <span>${state.xp.toLocaleString()} xp</span>
      </div>
      <div class="bar"><i style="width:${(r.progress * 100).toFixed(1)}%"></i></div>
    </div>
    <div class="pill ${state.streak > 0 ? 'hot' : ''}">streak <b>${state.streak}d</b></div>
    <div class="pill">cleared <b>${state.totals.solved}</b>/${state.totals.authored}</div>
  `;
  // renderTopbar rewrites innerHTML, so the ambient control has to be re-mounted.
  if (window.Ambient) Ambient.mount(host);
  if (active) host.querySelectorAll('a').forEach(a => {
    if (a.getAttribute('href') === active) a.style.color = 'var(--amber)';
  });
}

/* Seconds until local midnight — the streak deadline. */
function secsToMidnight() {
  const now = new Date();
  const mid = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1, 0, 0, 0);
  return Math.max(0, Math.floor((mid - now) / 1000));
}

function hms(total) {
  const h = Math.floor(total / 3600), m = Math.floor((total % 3600) / 60), s = total % 60;
  return [h, m, s].map(v => String(v).padStart(2, '0')).join(':');
}
