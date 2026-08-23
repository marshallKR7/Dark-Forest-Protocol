/* Service record: mastery by chapter, activity heatmap, aggregate stats. */

async function boot() {
  starfield();
  const [state, data] = await Promise.all([API.get('/api/state'), API.get('/api/stats')]);
  renderTopbar(state);

  const s = data.stats;
  const rank = state.rank;
  document.getElementById('sub').textContent =
    `${rank.insignia} ${rank.name} · ${state.xp.toLocaleString()} XP`
    + (rank.next ? ` · ${rank.to_next.toLocaleString()} to ${rank.next}` : ' · maximum rank');

  const pct = (v) => `${Math.round(v * 100)}%`;
  const authored = state.totals.authored;

  document.getElementById('body').innerHTML = `
    <div class="stat-grid">
      ${stat('Missions cleared', `${s.solved}<small>/${authored}</small>`)}
      ${stat('Current streak', `${s.streak}<small>d</small>`)}
      ${stat('Longest streak', `${s.streak_best}<small>d</small>`)}
      ${stat('First-try rate', pct(s.first_try_rate))}
      ${stat('Solved without hints', pct(s.no_hint_rate))}
      ${stat('Median solve time', fmtDuration(s.median_seconds))}
    </div>

    <div class="panel">
      <h3>Mastery by sector</h3>
      ${data.chapters.filter(c => c.authored > 0).map(topicRow).join('')
        || '<div style="color:var(--text-faint)">no authored sectors yet</div>'}
    </div>

    <div class="panel">
      <h3>Activity — last 120 days</h3>
      <div class="heat">${data.calendar.map(d =>
        `<i class="${level(d.n)}" title="${d.date}: ${d.n} solved"></i>`).join('')}</div>
      <div style="font-family:var(--mono);font-size:10.5px;color:var(--text-faint);
                  margin-top:12px;letter-spacing:.1em">
        ${data.calendar[0].date} → today
      </div>
    </div>

    <div class="panel">
      <h3>Solve log</h3>
      ${data.solves.length ? solveTable(data.solves) :
        '<div style="color:var(--text-faint)">nothing logged yet</div>'}
    </div>`;
}

function stat(k, v) {
  return `<div class="stat"><div class="k">${esc(k)}</div><div class="v">${v}</div></div>`;
}

function topicRow(c) {
  const frac = c.authored ? c.solved / c.authored : 0;
  return `
    <div class="topic-row ${frac >= 1 ? 'full' : ''}">
      <span class="name">${String(c.chapter).padStart(2, '0')} · ${esc(c.topic)}</span>
      <span class="track"><i style="width:${frac * 100}%"></i></span>
      <span class="num">${c.solved}/${c.authored}</span>
    </div>`;
}

function level(n) {
  if (!n) return '';
  if (n === 1) return 'l1';
  if (n === 2) return 'l2';
  if (n <= 4) return 'l3';
  return 'l4';
}

function solveTable(rows) {
  const head = `
    <div class="topic-row" style="color:var(--text-faint);border-bottom:1px solid var(--border);
                                  padding-bottom:7px;margin-bottom:9px">
      <span class="name">problem</span>
      <span style="flex:1"></span>
      <span style="min-width:66px">lang</span>
      <span style="min-width:60px">time</span>
      <span style="min-width:54px;text-align:right">xp</span>
    </div>`;
  const body = rows.slice().reverse().map(r => `
    <div class="topic-row">
      <span class="name" style="color:var(--text)">${esc(r.problem_id)}</span>
      <span style="flex:1;color:var(--text-faint)">
        ${r.first_try ? '<span style="color:var(--green)">first try</span>' : `${r.attempts} attempts`}
        ${r.hints_used ? ` · hint ${r.hints_used}` : ''}
        ${r.complexity_ok ? ' · <span style="color:var(--gold)">complexity called</span>' : ''}
      </span>
      <span style="min-width:66px;color:var(--text-dim)">${esc(r.lang)}</span>
      <span style="min-width:60px;color:var(--text-dim)">${fmtDuration(r.seconds)}</span>
      <span style="min-width:54px;text-align:right;color:var(--gold)">${r.xp}</span>
    </div>`).join('');
  return head + body;
}

boot().catch(e => {
  document.getElementById('body').innerHTML =
    `<div class="loading" style="color:var(--red)">${esc(e.message)}</div>`;
});
