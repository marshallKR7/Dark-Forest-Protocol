/* Ambient bed, synthesised in the browser.

   No audio files: a procedural drone is infinitely long, weighs nothing, works
   with the network off, and carries no licensing question. It is also easier to
   keep genuinely non-distracting than any loop would be — there is no seam to
   notice and no melody to start humming.

   Two presets, both slow and tonally static:
     deep-space    — drone + filtered noise bed. Nothing ever announces itself.
     listening-post — the same, plus a sparse sonar ping every 10-25s.
*/

const Ambient = (() => {
  const KEY = 'df150.ambient';
  const PRESETS = {
    'deep-space': { label: 'Deep space', pings: false },
    'listening-post': { label: 'Listening post', pings: true },
  };

  let ctx = null;
  let nodes = null;
  let pingTimer = null;
  let armed = false;               // waiting for a user gesture to resume

  const state = load();

  function load() {
    try {
      const raw = JSON.parse(localStorage.getItem(KEY) || '{}');
      return {
        on: !!raw.on,
        volume: typeof raw.volume === 'number' ? raw.volume : 0.35,
        preset: PRESETS[raw.preset] ? raw.preset : 'deep-space',
      };
    } catch {
      return { on: false, volume: 0.35, preset: 'deep-space' };
    }
  }

  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* private mode */ }
  }

  /* Master gain is deliberately low: `volume` 1.0 maps to 0.20 of full scale,
     so even at maximum this sits under a conversation. */
  const gainFor = (v) => 0.20 * Math.max(0, Math.min(1, v));

  /* ------------------------------------------------------------- synthesis */

  function pinkNoiseBuffer(audio, seconds = 6) {
    const n = Math.floor(audio.sampleRate * seconds);
    const buf = audio.createBuffer(1, n, audio.sampleRate);
    const out = buf.getChannelData(0);
    // Paul Kellet's pink-noise approximation — cheap and smooth enough that the
    // 6s loop point is inaudible.
    let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
    for (let i = 0; i < n; i++) {
      const w = Math.random() * 2 - 1;
      b0 = 0.99886 * b0 + w * 0.0555179;
      b1 = 0.99332 * b1 + w * 0.0750759;
      b2 = 0.96900 * b2 + w * 0.1538520;
      b3 = 0.86650 * b3 + w * 0.3104856;
      b4 = 0.55000 * b4 + w * 0.5329522;
      b5 = -0.7616 * b5 - w * 0.0168980;
      out[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362) * 0.11;
      b6 = w * 0.115926;
    }
    // Taper the ends so the loop cannot click.
    const fade = Math.floor(audio.sampleRate * 0.25);
    for (let i = 0; i < fade; i++) {
      const k = i / fade;
      out[i] *= k;
      out[n - 1 - i] *= k;
    }
    return buf;
  }

  function build(existing) {
    let audio = existing;
    if (!audio) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      audio = new AC();
      // The only trustworthy signal for "is it actually playing". Chrome can
      // leave a context suspended long after resume() was called.
      audio.onstatechange = () => { paint(); schedulePings(); };
    }

    const master = audio.createGain();
    master.gain.value = 0;                       // faded in by start()
    master.connect(audio.destination);

    const mix = audio.createGain();
    mix.gain.value = 1;
    mix.connect(master);

    // --- drone: a low fifth, lightly detuned so it breathes on its own
    const shelf = audio.createBiquadFilter();
    shelf.type = 'lowpass';
    shelf.frequency.value = 190;
    shelf.Q.value = 0.7;
    shelf.connect(mix);

    const voices = [
      { type: 'sine', hz: 55, gain: 0.55, detune: 0 },
      { type: 'sine', hz: 82.5, gain: 0.26, detune: -6 },
      { type: 'triangle', hz: 110, gain: 0.05, detune: 4 },
    ].map(v => {
      const osc = audio.createOscillator();
      osc.type = v.type;
      osc.frequency.value = v.hz;
      osc.detune.value = v.detune;
      const g = audio.createGain();
      g.gain.value = v.gain;
      osc.connect(g).connect(shelf);
      osc.start();
      return { osc, g };
    });

    // Very slow filter sweep — the only thing that moves in deep-space mode.
    const breathe = audio.createOscillator();
    breathe.frequency.value = 0.013;             // ~77s period
    const breatheDepth = audio.createGain();
    breatheDepth.gain.value = 45;
    breathe.connect(breatheDepth).connect(shelf.frequency);
    breathe.start();

    // Slow detune drift on the fifth, for a beating that never settles.
    const drift = audio.createOscillator();
    drift.frequency.value = 0.061;
    const driftDepth = audio.createGain();
    driftDepth.gain.value = 5;
    drift.connect(driftDepth).connect(voices[1].osc.detune);
    drift.start();

    // --- noise bed: distant solar wind
    const noise = audio.createBufferSource();
    noise.buffer = pinkNoiseBuffer(audio);
    noise.loop = true;
    const band = audio.createBiquadFilter();
    band.type = 'bandpass';
    band.frequency.value = 340;
    band.Q.value = 0.55;
    const noiseGain = audio.createGain();
    noiseGain.gain.value = 0.16;
    noise.connect(band).connect(noiseGain).connect(mix);
    noise.start();

    const wind = audio.createOscillator();
    wind.frequency.value = 0.021;
    const windDepth = audio.createGain();
    windDepth.gain.value = 120;
    wind.connect(windDepth).connect(band.frequency);
    wind.start();

    // --- ping bus: a feedback delay gives the pings distance
    const echo = audio.createDelay(1.5);
    echo.delayTime.value = 0.42;
    const echoFb = audio.createGain();
    echoFb.gain.value = 0.42;
    const echoTone = audio.createBiquadFilter();
    echoTone.type = 'lowpass';
    echoTone.frequency.value = 1600;
    echo.connect(echoTone).connect(echoFb).connect(echo);
    const pingBus = audio.createGain();
    pingBus.gain.value = 0.8;
    pingBus.connect(echo);
    pingBus.connect(mix);
    echoTone.connect(mix);

    return { audio, master, mix, pingBus, voices, noiseGain };
  }

  /* A single distant ping, pentatonic so consecutive ones never clash. */
  function ping(graph, when) {
    const gr = graph || nodes;
    if (!gr) return;
    const { audio, pingBus } = gr;
    const scale = [220, 261.63, 293.66, 349.23, 392.0, 523.25];
    const hz = scale[Math.floor(Math.random() * scale.length)];
    const t = when == null ? audio.currentTime : when;

    const osc = audio.createOscillator();
    osc.type = 'sine';
    osc.frequency.value = hz;
    const g = audio.createGain();
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(0.55, t + 0.02);
    g.gain.exponentialRampToValueAtTime(0.0001, t + 2.4);
    osc.connect(g).connect(pingBus);
    osc.start(t);
    osc.stop(t + 2.6);
  }

  function schedulePings() {
    clearTimeout(pingTimer);
    if (!isLive() || !state.on || !PRESETS[state.preset].pings) return;
    const wait = 10000 + Math.random() * 15000;
    pingTimer = setTimeout(() => { ping(); schedulePings(); }, wait);
  }

  /* ------------------------------------------------------------- lifecycle */

  const isLive = () => !!nodes && nodes.audio.state === 'running';

  /* Deliberately NOT async. Chrome may leave the promise from resume() pending
     indefinitely until a real user gesture arrives — awaiting it hangs the
     caller, which left the toggle painted wrong and unresponsive. Fire it and
     let onstatechange report the truth. */
  function start() {
    if (!nodes) {
      nodes = build();
      if (!nodes) return;
    }
    const r = nodes.audio.resume();
    if (r && typeof r.catch === 'function') r.catch(() => {});
    const t = nodes.audio.currentTime;
    nodes.master.gain.cancelScheduledValues(t);
    nodes.master.gain.setValueAtTime(nodes.master.gain.value, t);
    nodes.master.gain.linearRampToValueAtTime(gainFor(state.volume), t + 2.0);
    schedulePings();
  }

  function stop() {
    clearTimeout(pingTimer);
    if (!nodes) return;
    const t = nodes.audio.currentTime;
    nodes.master.gain.cancelScheduledValues(t);
    nodes.master.gain.setValueAtTime(nodes.master.gain.value, t);
    nodes.master.gain.linearRampToValueAtTime(0, t + 0.9);
  }

  /* Browsers refuse to start audio without a gesture. If it was on last time,
     arm it and begin on the first interaction instead of failing silently. */
  function arm() {
    if (armed) return;
    armed = true;
    const go = () => {
      if (!state.on) { disarm(); return; }
      start();
      if (isLive()) disarm();
      paint();
    };
    const disarm = () => {
      armed = false;
      window.removeEventListener('pointerdown', go);
      window.removeEventListener('keydown', go);
    };
    window.addEventListener('pointerdown', go);
    window.addEventListener('keydown', go);
  }

  function setOn(on) {
    state.on = on;
    save();
    if (on) {
      start();
      if (!isLive()) arm();
    } else {
      stop();
    }
    paint();
  }

  function setVolume(v) {
    state.volume = v;
    save();
    if (nodes && state.on) {
      const t = nodes.audio.currentTime;
      nodes.master.gain.cancelScheduledValues(t);
      nodes.master.gain.linearRampToValueAtTime(gainFor(v), t + 0.15);
    }
    paint();
  }

  function setPreset(p) {
    if (!PRESETS[p]) return;
    state.preset = p;
    save();
    schedulePings();
    paint();
  }

  // Don't hold an audio graph open on a tab nobody is looking at.
  document.addEventListener('visibilitychange', () => {
    if (!state.on) return;
    if (document.hidden) stop();
    else start();
  });

  /* ------------------------------------------------------------------- UI */

  let host = null;

  function mount(container) {
    host = document.createElement('div');
    host.className = 'audio-ctl';
    host.innerHTML = `
      <button class="audio-btn" id="audio-toggle" title="Ambient sound (M)"></button>
      <div class="audio-pop" id="audio-pop">
        <div class="audio-pop-row">
          <span class="audio-lbl">Volume</span>
          <input type="range" id="audio-vol" min="0" max="100" step="1">
        </div>
        <div class="audio-pop-row" style="gap:6px">
          ${Object.entries(PRESETS).map(([k, v]) =>
            `<button class="audio-preset" data-preset="${k}">${v.label}</button>`).join('')}
        </div>
        <div class="audio-hint">Synthesised locally — no files, works offline.</div>
      </div>`;
    container.appendChild(host);

    const pop = host.querySelector('#audio-pop');
    let pinned = false;
    let closeTimer = null;

    const openPop = () => {
      clearTimeout(closeTimer);
      host.classList.add('open');
      // The native tooltip would sit right on top of the panel's own controls.
      host.querySelector('#audio-toggle').removeAttribute('title');
    };
    const closePop = () => {
      pinned = false;
      host.classList.remove('open');
      paint();                       // restores the tooltip
    };
    // A short grace period, so a fast diagonal move to the slider is forgiving.
    const scheduleClose = () => {
      clearTimeout(closeTimer);
      closeTimer = setTimeout(() => {
        if (pinned) return;
        host.classList.remove('open');
        paint();
      }, 260);
    };

    host.querySelector('#audio-toggle').onclick = (e) => {
      e.stopPropagation();
      setOn(!state.on);
      openPop();
    };

    host.addEventListener('mouseenter', openPop);
    host.addEventListener('mouseleave', scheduleClose);
    pop.addEventListener('mouseenter', openPop);

    // Touching anything in the panel pins it open — otherwise dragging the
    // volume slider off its track would dismiss the panel mid-drag.
    pop.addEventListener('pointerdown', () => { pinned = true; openPop(); });

    document.addEventListener('pointerdown', (e) => {
      if (!host.contains(e.target)) closePop();
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') closePop();
    });

    const vol = host.querySelector('#audio-vol');
    vol.value = String(Math.round(state.volume * 100));
    vol.oninput = () => setVolume(+vol.value / 100);

    host.querySelectorAll('.audio-preset').forEach(b => {
      b.onclick = (e) => { e.stopPropagation(); setPreset(b.dataset.preset); };
    });

    paint();
    if (state.on) setOn(true);          // resumes, or arms for the first gesture
  }

  function paint() {
    if (!host) return;
    const btn = host.querySelector('#audio-toggle');
    const live = state.on && isLive();
    btn.textContent = state.on ? (live ? '◉' : '◌') : '○';
    btn.classList.toggle('on', !!live);
    btn.classList.toggle('armed', state.on && !live);
    if (!host.classList.contains('open')) {
      btn.title = !state.on ? 'Ambient sound: off (M to toggle)'
        : live ? `Ambient sound: ${PRESETS[state.preset].label} (M to toggle)`
               : 'Ambient sound: click anywhere to begin';
    }
    host.querySelectorAll('.audio-preset').forEach(b =>
      b.classList.toggle('on', b.dataset.preset === state.preset));
  }

  document.addEventListener('keydown', (e) => {
    if (e.key !== 'm' && e.key !== 'M') return;
    const t = e.target;
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
    if (t && t.closest && t.closest('.CodeMirror')) return;
    setOn(!state.on);
  });

  /* Small diagnostic window — 'is it actually producing sound' is otherwise
     invisible, and a silent-but-enabled bed is a confusing thing to debug. */
  function meter() {
    if (!nodes) return { built: false, live: false };
    return {
      built: true,
      live: isLive(),
      ctx: nodes.audio.state,
      time: +nodes.audio.currentTime.toFixed(2),
      masterGain: +nodes.master.gain.value.toFixed(4),
      sampleRate: nodes.audio.sampleRate,
      preset: state.preset,
    };
  }

  /* Renders the actual graph in an OfflineAudioContext and measures it.
     Proves the bed produces real, correctly-levelled audio without needing a
     user gesture — and would catch a silent graph or a NaN blowing up the mix. */
  async function renderProbe(seconds = 4) {
    const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    if (!OAC) return { supported: false };
    const off = new OAC(1, Math.floor(44100 * seconds), 44100);
    const g = build(off);
    if (!g) return { supported: false };
    g.master.gain.value = gainFor(state.volume);
    let pings = 0;
    if (PRESETS[state.preset].pings) {
      // Deterministic placement: setTimeout never fires during an offline render.
      for (let t = 1; t < seconds - 2.6; t += 3) { ping(g, t); pings++; }
    }
    const buf = await off.startRendering();
    const d = buf.getChannelData(0);
    let sum = 0, peak = 0, bad = 0;
    for (let i = 0; i < d.length; i++) {
      const v = d[i];
      if (!Number.isFinite(v)) { bad++; continue; }
      sum += v * v;
      const a = Math.abs(v);
      if (a > peak) peak = a;
    }
    const rms = Math.sqrt(sum / d.length);
    return {
      supported: true,
      seconds,
      pingsRendered: pings,
      rms: +rms.toFixed(5),
      peak: +peak.toFixed(5),
      dbfsRms: +(20 * Math.log10(rms || 1e-9)).toFixed(1),
      nonFinite: bad,
      clipped: peak > 1,
      silent: rms < 1e-5,
    };
  }

  return { mount, setOn, setPreset, setVolume, meter, renderProbe,
           get state() { return { ...state }; } };
})();

window.Ambient = Ambient;
