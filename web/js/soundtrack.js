/* Soundtrack archive: what you've earned, and how much is still sealed. */

function spotifyQuery(t) {
  return encodeURIComponent(`${t.artist} ${t.title}`);
}

async function boot() {
  starfield();
  const [state, data] = await Promise.all([API.get('/api/state'), API.get('/api/soundtrack')]);
  renderTopbar(state);

  document.getElementById('sub').textContent =
    `${data.earned} of ${data.total} tracks unlocked`;

  document.getElementById('body').innerHTML = data.chapters.map(ch => {
    const got = ch.tracks.filter(t => t.earned).length;
    return `
      <div class="panel">
        <h3 style="display:flex;align-items:center;gap:12px">
          <span>Ch ${String(ch.chapter).padStart(2, '0')} · ${esc(ch.codename)}</span>
          <span style="flex:1;height:1px;background:var(--border)"></span>
          <span style="color:${got === ch.tracks.length ? 'var(--green)' : 'var(--text-faint)'}">
            ${got}/${ch.tracks.length}</span>
        </h3>
        ${ch.tracks.map(row).join('')}
      </div>`;
  }).join('');
}

function row(t) {
  if (!t.earned) {
    return `
      <div class="track-row locked">
        <span class="num">🔒</span>
        <div class="meta">
          <div class="t">— sealed —</div>
          <div class="a">clear the mission to unlock</div>
        </div>
        <span class="for">${esc(t.problem)}</span>
      </div>`;
  }
  return `
    <div class="track-row">
      <span class="num" style="color:var(--cyan)">♪</span>
      <div class="meta">
        <div class="t">${esc(t.title)}</div>
        <div class="a">${esc(t.artist)}${t.album ? ` · ${esc(t.album)}` : ''}</div>
        ${t.why ? `<div class="w">${esc(t.why)}</div>` : ''}
        <div class="track-actions" style="margin-top:10px">
          <button class="btn sm spotify" data-spotify-app="${spotifyQuery(t)}">▶ Spotify</button>
          <a class="btn sm ghost" target="_blank" rel="noreferrer"
             href="https://open.spotify.com/search/${spotifyQuery(t)}">Web</a>
          <button class="btn sm ghost" data-copy="${esc(t.artist)} — ${esc(t.title)}">Copy</button>
        </div>
      </div>
      <span class="for">${esc(t.problem)}</span>
    </div>`;
}

document.addEventListener('click', (e) => {
  const app = e.target.closest?.('[data-spotify-app]');
  if (app) { location.href = `spotify:search:${app.dataset.spotifyApp}`; return; }
  const copy = e.target.closest?.('[data-copy]');
  if (copy) {
    navigator.clipboard?.writeText(copy.dataset.copy)
      .then(() => toast('Copied to clipboard', 'good'))
      .catch(() => toast('Could not copy', 'bad'));
  }
});

boot().catch(e => {
  document.getElementById('body').innerHTML =
    `<div class="loading" style="color:var(--red)">${esc(e.message)}</div>`;
});
