/* Declarative canvas visualiser.
   A pattern produces an array of frames; this renders one frame at a time and
   owns play / pause / step / scrub. Frames are plain data, so patterns stay
   readable and never touch the canvas. */

const VizEngine = (() => {
  const TONE = {
    idle:   { fill: '#111725', stroke: '#2c3b52', text: '#8fa0b8' },
    active: { fill: '#3d2a12', stroke: '#ff8c42', text: '#ffb37a' },
    hit:    { fill: '#123222', stroke: '#49b87d', text: '#8ce0af' },
    miss:   { fill: '#331612', stroke: '#e8503c', text: '#f0958a' },
    inwin:  { fill: '#12262b', stroke: '#4ecdc4', text: '#9be6e0' },
    done:   { fill: '#0d1118', stroke: '#1b2534', text: '#43506b' },
    note:   { fill: '#1b1430', stroke: '#9b7fe8', text: '#c4b3f5' },
  };
  const MONO = '12px ui-monospace, "SF Mono", Menlo, monospace';
  const MONO_SM = '10px ui-monospace, "SF Mono", Menlo, monospace';

  let ctx, cv, frames = [], idx = 0, playing = false, timer = null, ui = {};

  function mount(opts) {
    cv = opts.canvas;
    ctx = cv.getContext('2d');
    frames = opts.frames || [];
    ui = opts;
    idx = 0;
    playing = false;

    ui.scrub.max = String(Math.max(0, frames.length - 1));
    ui.scrub.value = '0';
    ui.scrub.oninput = () => { stop(); idx = +ui.scrub.value; draw(); };
    ui.playBtn.onclick = () => (playing ? stop() : play());
    ui.stepBtn.onclick = () => { stop(); idx = (idx + 1) % frames.length; draw(); };

    new ResizeObserver(() => draw()).observe(cv.parentElement);
    draw();
  }

  function play() {
    if (idx >= frames.length - 1) idx = 0;
    playing = true;
    ui.playBtn.textContent = '❙❙ Pause';
    timer = setInterval(() => {
      if (idx >= frames.length - 1) return stop();
      idx++;
      draw();
    }, 620);
  }

  function stop() {
    playing = false;
    clearInterval(timer);
    ui.playBtn.textContent = '▶ Play';
  }

  function draw() {
    if (!frames.length) return;
    idx = Math.max(0, Math.min(idx, frames.length - 1));
    const f = frames[idx];

    const dpr = Math.min(devicePixelRatio || 1, 2);
    const w = cv.parentElement.clientWidth;
    const sideW = f.side ? Math.min(190, Math.max(130, w * 0.28)) : 0;
    const mainW = w - sideW - (sideW ? 16 : 0);
    const rows = (f.row ? 1 : 0) + (f.row2 ? 1 : 0);
    const treeDepth = f.tree ? Math.max(0, ...f.tree.nodes.map(n => n.depth)) + 1 : 0;
    const h = 120 + rows * 46 + (treeDepth ? treeDepth * 52 + 10 : 0)
      + (f.grid ? gridLayout(f.grid, mainW - 28).height : 0)
      + (f.graph ? graphHeight(f.graph) + 10 : 0)
      + (f.timeline ? timelineHeight(f.timeline) + 10 : 0);
    cv.width = w * dpr;
    cv.height = h * dpr;
    cv.style.width = w + 'px';
    cv.style.height = h + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    let y = 20;
    if (f.banner) { drawBanner(f.banner, 14, y, mainW - 28); y += 30; }

    if (f.tree) y = drawTree(f.tree, 14, y, mainW - 28);
    if (f.graph) y = drawGraph(f.graph, 14, y, mainW - 28);
    if (f.timeline) y = drawTimeline(f.timeline, 14, y, mainW - 28);
    if (f.grid) y = drawGrid(f.grid, 14, y, mainW - 28);
    y = drawRow(f.row, 14, y, mainW - 28, f.pointers, f.window);
    if (f.row2) y = drawRow(f.row2, 14, y + 10, mainW - 28, f.pointers2, null);

    if (f.side) drawSide(f.side, mainW + 16, 20, sideW - 14, h - 34);

    ui.note.innerHTML = f.note || '';
    ui.count.textContent = `${idx + 1}/${frames.length}`;
    ui.scrub.value = String(idx);
  }

  function drawBanner(b, x, y, w) {
    const t = TONE[b.tone] || TONE.note;
    ctx.fillStyle = t.fill;
    ctx.strokeStyle = t.stroke;
    rr(x, y, w, 22, 3);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = t.text;
    ctx.font = MONO;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(fit(b.text, w - 20), x + 10, y + 12);
  }

  /* Returns the y below the row it drew. */
  function drawRow(row, x, y, w, pointers, win) {
    if (!row) return y;
    const items = row.items || [];
    const n = Math.max(1, items.length);
    // Long rows (a 32-bit word) get narrow cells and gaps so they still fit the panel.
    const gap = n > 20 ? 2 : 5;
    const cw = Math.max(n > 20 ? 12 : 20, Math.min(56, (w - gap * (n - 1)) / n));
    const ch = 34;

    if (row.caption) {
      ctx.fillStyle = '#43506b';
      ctx.font = MONO_SM;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'top';
      ctx.fillText(row.caption.toUpperCase(), x, y);
      y += 14;
    }

    // Window bracket sits behind the cells.
    if (win && win.hi >= win.lo && items.length) {
      const lo = Math.max(0, win.lo), hi = Math.min(items.length - 1, win.hi);
      const bx = x + lo * (cw + gap) - 3;
      const bw = (hi - lo + 1) * cw + (hi - lo) * gap + 6;
      ctx.strokeStyle = TONE.inwin.stroke;
      ctx.lineWidth = 1;
      ctx.setLineDash([3, 3]);
      rr(bx, y - 4, bw, ch + 8, 4);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    items.forEach((it, i) => {
      const cx = x + i * (cw + gap);
      const t = TONE[it.state] || TONE.idle;
      ctx.fillStyle = t.fill;
      ctx.strokeStyle = t.stroke;
      ctx.lineWidth = it.state === 'active' ? 1.6 : 1;
      rr(cx, y, cw, ch, 3);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = t.text;
      ctx.font = MONO;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(fit(String(it.text), cw - 6), cx + cw / 2, y + ch / 2 + 1);

      ctx.fillStyle = '#2f3a4d';
      ctx.font = MONO_SM;
      ctx.textBaseline = 'top';
      ctx.fillText(String(i), cx + cw / 2, y + ch + 4);
    });

    y += ch + 18;

    (pointers || []).forEach(p => {
      if (p.i == null || p.i < 0 || p.i >= items.length) return;
      const cx = x + p.i * (cw + gap) + cw / 2;
      const col = p.tone === 'cyan' ? '#4ecdc4' : p.tone === 'violet' ? '#9b7fe8' : '#ff8c42';
      ctx.fillStyle = col;
      ctx.beginPath();
      ctx.moveTo(cx, y - 12);
      ctx.lineTo(cx - 4, y - 5);
      ctx.lineTo(cx + 4, y - 5);
      ctx.closePath();
      ctx.fill();
      ctx.font = MONO_SM;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      ctx.fillText(p.label, cx, y - 3);
    });

    return y + ((pointers || []).length ? 14 : 0);
  }

  /* A 2-D board of cells (Word Search, N-Queens). Square cells, row-major. */
  function gridLayout(grid, w) {
    const cells = grid.cells || [];
    const cols = Math.max(1, ...cells.map(r => r.length));
    const gap = 4;
    const cs = Math.max(18, Math.min(40, (w - gap * (cols - 1)) / cols));
    return { cells, gap, cs, height: (grid.caption ? 14 : 0) + cells.length * (cs + gap) + 12 };
  }

  function drawGrid(grid, x, y, w) {
    const { cells, gap, cs, height } = gridLayout(grid, w);
    const top = y;
    if (grid.caption) {
      ctx.fillStyle = '#43506b';
      ctx.font = MONO_SM;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'top';
      ctx.fillText(grid.caption.toUpperCase(), x, y);
      y += 14;
    }
    cells.forEach((r, ri) => r.forEach((it, ci) => {
      const cx = x + ci * (cs + gap), cy = y + ri * (cs + gap);
      const t = TONE[it.state] || TONE.idle;
      ctx.fillStyle = t.fill;
      ctx.strokeStyle = t.stroke;
      ctx.lineWidth = it.state === 'active' ? 1.8 : 1;
      rr(cx, cy, cs, cs, 3);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = t.text;
      ctx.font = MONO;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(String(it.text), cx + cs / 2, cy + cs / 2 + 1);
    }));
    return top + height;
  }

  /* A tree: x from a precomputed rank, y from depth, so no two nodes overlap
     and the drawing reads like the textbook picture. Binary trees rank by
     in-order position over n nodes; an n-ary search tree passes `slots` (its
     leaf count) and fractional ranks so parents sit centred over children.
     Returns the y below it. */
  function drawTree(tree, x, y, w) {
    const nodes = tree.nodes || [];
    if (tree.caption) {
      ctx.fillStyle = '#43506b';
      ctx.font = MONO_SM;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'top';
      ctx.fillText(tree.caption.toUpperCase(), x, y);
      y += 14;
    }
    if (!nodes.length) {
      ctx.fillStyle = '#2f3a4d';
      ctx.font = MONO;
      ctx.textAlign = 'left';
      ctx.fillText('(empty tree)', x, y + 10);
      return y + 34;
    }
    const n = tree.slots || nodes.length;
    const r = Math.max(10, Math.min(16, w / (n * 2.4)));
    const step = n > 1 ? (w - 2 * r) / (n - 1) : 0;
    const pos = new Map(nodes.map(nd => [nd.id, {
      cx: x + r + (n > 1 ? nd.order * step : (w - 2 * r) / 2),
      cy: y + r + 4 + nd.depth * 52,
    }]));

    ctx.lineWidth = 1;
    for (const nd of nodes) {
      if (nd.parent == null) continue;
      const a = pos.get(nd.parent), b = pos.get(nd.id);
      ctx.strokeStyle = nd.state === 'idle' ? '#2c3b52' : (TONE[nd.state] || TONE.idle).stroke;
      ctx.beginPath();
      ctx.moveTo(a.cx, a.cy);
      ctx.lineTo(b.cx, b.cy);
      ctx.stroke();
    }
    for (const nd of nodes) {
      const { cx, cy } = pos.get(nd.id);
      const t = TONE[nd.state] || TONE.idle;
      ctx.fillStyle = t.fill;
      ctx.strokeStyle = t.stroke;
      ctx.lineWidth = nd.state === 'active' ? 2 : 1;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = t.text;
      ctx.font = r < 13 ? MONO_SM : MONO;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(String(nd.val), cx, cy + 1);
    }
    const maxDepth = Math.max(...nodes.map(nd => nd.depth));
    return y + (maxDepth + 1) * 52 + 6;
  }

  /* A general graph: nodes carry normalised positions (x, y in 0..1) chosen by
     the pattern, edges are {a, b, state, dir}. dir draws an arrowhead at b.
     Returns the y below it. */
  function graphHeight(g) {
    return (g.caption ? 14 : 0) + (g.h || 200);
  }

  function drawGraph(g, x, y, w) {
    const top = y;
    if (g.caption) {
      ctx.fillStyle = '#43506b';
      ctx.font = MONO_SM;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'top';
      const cap = fit(g.caption.toUpperCase(), w);
      ctx.font = MONO_SM;
      ctx.fillText(cap, x, y);
      y += 14;
    }
    const H = g.h || 200;
    const r = g.r || 15;
    const pad = (g.nodes || []).some(nd => nd.badge != null) ? 14 : 0;  // room for badges
    const pos = new Map((g.nodes || []).map(nd => [nd.id, {
      cx: x + r + 2 + nd.x * (w - 2 * r - 4),
      cy: y + pad + r + 2 + nd.y * (H - pad - 2 * r - 4),
    }]));

    for (const e of (g.edges || [])) {
      const a = pos.get(e.a), b = pos.get(e.b);
      if (!a || !b) continue;
      const t = TONE[e.state];
      ctx.strokeStyle = !t || e.state === 'idle' ? '#2c3b52' : t.stroke;
      ctx.lineWidth = e.state === 'active' || e.state === 'miss' ? 2 : 1;
      if (e.dash) ctx.setLineDash([4, 3]);
      const dx = b.cx - a.cx, dy = b.cy - a.cy, len = Math.hypot(dx, dy) || 1;
      const ux = dx / len, uy = dy / len;
      // e.off shifts the edge sideways, so a -> b and b -> a do not overlap.
      const nx = -uy * (e.off || 0), ny = ux * (e.off || 0);
      const sx = a.cx + ux * r + nx, sy = a.cy + uy * r + ny;
      const ex = b.cx - ux * (r + (e.dir ? 2 : 0)) + nx, ey = b.cy - uy * (r + (e.dir ? 2 : 0)) + ny;
      ctx.beginPath();
      ctx.moveTo(sx, sy);
      ctx.lineTo(ex, ey);
      ctx.stroke();
      ctx.setLineDash([]);
      if (e.label != null) {
        const side = e.off ? Math.sign(e.off) : 1;
        // 42% of the way along, so labels of two edges crossing at their midpoints do not collide.
        const lx = sx + (ex - sx) * 0.42 - uy * 9 * side, ly = sy + (ey - sy) * 0.42 + ux * 9 * side;
        ctx.font = MONO_SM;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.lineWidth = 3;
        ctx.strokeStyle = '#05070b';
        ctx.strokeText(String(e.label), lx, ly);
        ctx.fillStyle = !t || e.state === 'idle' ? '#5d6b84' : t.text;
        ctx.fillText(String(e.label), lx, ly);
        ctx.strokeStyle = !t || e.state === 'idle' ? '#2c3b52' : t.stroke;
      }
      if (e.dir) {
        ctx.fillStyle = ctx.strokeStyle;
        ctx.beginPath();
        ctx.moveTo(ex, ey);
        ctx.lineTo(ex - ux * 8 - uy * 4, ey - uy * 8 + ux * 4);
        ctx.lineTo(ex - ux * 8 + uy * 4, ey - uy * 8 - ux * 4);
        ctx.closePath();
        ctx.fill();
      }
    }
    for (const nd of (g.nodes || [])) {
      const { cx, cy } = pos.get(nd.id);
      const t = TONE[nd.state] || TONE.idle;
      ctx.fillStyle = t.fill;
      ctx.strokeStyle = t.stroke;
      ctx.lineWidth = nd.state === 'active' ? 2 : 1;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = t.text;
      ctx.font = String(nd.label).length > 2 || r < 13 ? MONO_SM : MONO;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(String(nd.label), cx, cy + 1);
      if (nd.badge != null) {
        ctx.fillStyle = '#43506b';
        ctx.font = MONO_SM;
        ctx.fillText(String(nd.badge), cx, cy - r - 7);
      }
    }
    return top + graphHeight(g);
  }

  /* Intervals on a number line: one bar per lane (lane defaults to the bar's index),
     an axis with end labels, and optional vertical marks (queries, a sweep line). */
  function timelineHeight(tl) {
    const lanes = Math.max(1, ...(tl.bars || []).map((b, i) => (b.lane ?? i) + 1));
    return (tl.caption ? 14 : 0) + 12 + lanes * 20 + 22;
  }

  function drawTimeline(tl, x, y, w) {
    const top = y;
    if (tl.caption) {
      ctx.fillStyle = '#43506b';
      ctx.font = MONO_SM;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'top';
      ctx.fillText(fit(tl.caption.toUpperCase(), w), x, y);
      ctx.font = MONO_SM;
      y += 14;
    }
    const lo = tl.lo, hi = tl.hi === tl.lo ? tl.lo + 1 : tl.hi;
    const X = v => x + 10 + ((v - lo) / (hi - lo)) * (w - 20);
    const bars = tl.bars || [];
    const lanes = Math.max(1, ...bars.map((b, i) => (b.lane ?? i) + 1));
    const laneTop = y + 12;
    const axisY = laneTop + lanes * 20 + 4;

    for (const m of (tl.marks || [])) {
      const t = TONE[m.tone] || TONE.note;
      ctx.strokeStyle = t.stroke;
      ctx.lineWidth = 1;
      ctx.setLineDash([3, 3]);
      ctx.beginPath();
      ctx.moveTo(X(m.x), y + 2);
      ctx.lineTo(X(m.x), axisY);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = t.text;
      ctx.font = MONO_SM;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      if (m.label != null) ctx.fillText(String(m.label), X(m.x), y - 1);
    }
    bars.forEach((b, i) => {
      const lane = b.lane ?? i;
      const t = TONE[b.state] || TONE.idle;
      const bx = X(b.a), bw = Math.max(4, X(b.b) - X(b.a));
      const by = laneTop + lane * 20;
      ctx.fillStyle = t.fill;
      ctx.strokeStyle = t.stroke;
      ctx.lineWidth = b.state === 'active' ? 1.8 : 1;
      rr(bx, by, bw, 14, 3);
      ctx.fill();
      ctx.stroke();
      if (b.label != null) {
        ctx.fillStyle = t.text;
        ctx.font = MONO_SM;
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';
        const label = String(b.label);
        if (ctx.measureText(label).width + 8 < bw) ctx.fillText(label, bx + 4, by + 7.5);
        else { ctx.textAlign = 'left'; ctx.fillText(label, bx + bw + 4, by + 7.5); }
      }
    });
    ctx.strokeStyle = '#2c3b52';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(x + 10, axisY);
    ctx.lineTo(x + w - 10, axisY);
    ctx.stroke();
    ctx.fillStyle = '#43506b';
    ctx.font = MONO_SM;
    ctx.textBaseline = 'top';
    const ticks = tl.ticks || [lo, hi];
    for (const v of ticks) {
      ctx.textAlign = 'center';
      ctx.fillText(String(v), X(v), axisY + 4);
    }
    return top + timelineHeight(tl);
  }

  function drawSide(side, x, y, w, h) {
    ctx.strokeStyle = '#1b2534';
    ctx.lineWidth = 1;
    rr(x, y, w, h, 3);
    ctx.stroke();

    ctx.fillStyle = '#43506b';
    ctx.font = MONO_SM;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'top';
    ctx.fillText((side.title || '').toUpperCase(), x + 9, y + 8);

    let ry = y + 26;
    const lh = 17;
    for (const e of (side.entries || [])) {
      if (ry + lh > y + h - 4) {
        ctx.fillStyle = '#2f3a4d';
        ctx.fillText('…', x + 9, ry);
        break;
      }
      const t = TONE[e.tone] || TONE.idle;
      ctx.fillStyle = t.text;
      ctx.font = MONO;
      const label = e.v == null ? String(e.k) : `${e.k} → ${e.v}`;
      ctx.fillText(fit(label, w - 18), x + 9, ry);
      ry += lh;
    }
    if (!(side.entries || []).length) {
      ctx.fillStyle = '#2f3a4d';
      ctx.font = MONO;
      ctx.fillText('(empty)', x + 9, ry);
    }
  }

  function fit(s, maxPx) {
    ctx.font = MONO;
    if (ctx.measureText(s).width <= maxPx) return s;
    let out = s;
    while (out.length > 1 && ctx.measureText(out + '…').width > maxPx) out = out.slice(0, -1);
    return out + '…';
  }

  function rr(x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  return { mount };
})();
