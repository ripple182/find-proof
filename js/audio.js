// All sound is synthesised with WebAudio. Every entry point is a safe no-op without a context.
let ctx = null, master = null, sfx = null, musicBus = null, noiseBuf = null, plucks = [], muted = false, timer = null, lastError = null;
let tracks = [], wanted = null;
const last = {};
const MASTER = 0.85, MUSIC = 0.5;
const hz = m => 440 * Math.pow(2, (m - 69) / 12);
const rnd = (a, b) => a + Math.random() * (b - a);

function env(g, t, a, dur, vol) {
  g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(Math.max(0.0002, vol), t + a);
  g.gain.exponentialRampToValueAtTime(0.0001, t + Math.max(a + 0.02, dur));
}
// Oscillator voice. f -> f2 glide, optional lowpass lp -> lp2, optional vibrato
function tone(t, { type = 'sine', f = 440, f2 = 0, dur = 0.2, vol = 0.2, a = 0.005, lp = 0, lp2 = 0, q = 1, det = 0, vib = 0, vibF = 6, out = sfx }) {
  const o = ctx.createOscillator(), g = ctx.createGain(); o.type = type; o.detune.value = det;
  o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + dur);
  const end = t + Math.max(dur, a + 0.02) + 0.05; let tail = o;
  if (lp) { const b = ctx.createBiquadFilter(); b.type = 'lowpass'; b.Q.value = q; b.frequency.setValueAtTime(lp, t); if (lp2) b.frequency.exponentialRampToValueAtTime(lp2, t + dur); o.connect(b); tail = b; }
  if (vib) { const l = ctx.createOscillator(), lg = ctx.createGain(); l.frequency.value = vibF; lg.gain.value = vib; l.connect(lg); lg.connect(o.frequency); l.start(t); l.stop(end); }
  env(g, t, a, dur, vol); tail.connect(g); g.connect(out); o.start(t); o.stop(end);
}
function noise(t, { type = 'lowpass', f = 1000, f2 = 0, q = 0.8, dur = 0.2, vol = 0.2, a = 0.004, out = sfx }) {
  const s = ctx.createBufferSource(), b = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = noiseBuf; s.loop = true;
  b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t); if (f2) b.frequency.exponentialRampToValueAtTime(f2, t + dur);
  env(g, t, a, dur, vol); s.connect(b); b.connect(g); g.connect(out); s.start(t, Math.random() * 1.5); s.stop(t + Math.max(dur, a + 0.02) + 0.05);
}
// Plucked string: a few strings are computed once (Karplus-Strong), then played at any pitch.
function makePluck(f, bright) {
  const sr = ctx.sampleRate, N = Math.round(sr / f - 0.5), len = Math.floor(sr * 2.2), buf = ctx.createBuffer(1, len, sr), d = buf.getChannelData(0); let lp = 0, peak = 0;
  for (let i = 0; i < N; i++) { lp += bright * ((Math.random() * 2 - 1) - lp); d[i] = lp; }
  let mean = 0; for (let i = 0; i < N; i++) mean += d[i] / N; for (let i = 0; i < N; i++) d[i] -= mean;
  for (let i = N; i < len; i++) d[i] = 0.497 * (d[i - N] + (i > N ? d[i - N - 1] : 0));
  for (let i = 0; i < len; i++) peak = Math.max(peak, Math.abs(d[i])); for (let i = 0; i < len; i++) d[i] /= peak || 1;
  return { f: sr / (N + 0.5), buf };
}
function pluck(t, { f = 220, dur = 1.4, vol = 0.3, lp = 2600, out = sfx }) {
  const p = plucks[f < 200 ? 0 : 1], s = ctx.createBufferSource(), b = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = p.buf; s.playbackRate.value = f / p.f; b.type = 'lowpass'; b.frequency.value = lp; env(g, t, 0.003, dur, vol);
  s.connect(b); b.connect(g); g.connect(out); s.start(t); s.stop(t + dur + 0.05);
}
const pick = a => a[Math.floor(Math.random() * a.length)];
// Many tiny grains one after the other: leaves, stalks, snow, embers
const grains = (t, n, len, o, out = sfx) => { for (let i = 0; i < n; i++) noise(t + len * (i + Math.random()) / n, { type: 'bandpass', q: 1.6, ...o, f: o.f * rnd(0.6, 1.5), dur: rnd(0.012, 0.045), vol: o.vol * rnd(0.35, 1), out }); };
// A slow swell of close, slightly wrong notes that rises out of nothing
const swell = (t, notes, { dur = 2, vol = 0.1, lp = 500, lp2 = 1400, bend = 0.985, type = 'sawtooth', out = sfx } = {}) => notes.forEach((n, i) => { for (const d of [-9, 11]) tone(t + i * 0.05, { type, f: hz(n), f2: hz(n) * bend, dur, vol: vol * 0.6, a: dur * 0.42, lp, lp2, q: 1.5, det: d + rnd(-5, 5), out }); });
const boom = (t, vol = 0.5, dur = 1.4) => { tone(t, { f: 78, f2: 34, dur, vol, a: 0.012 }); tone(t, { type: 'triangle', f: 130, f2: 62, dur: dur * 0.5, vol: vol * 0.35, a: 0.01, lp: 300 }); noise(t, { f: 210, f2: 70, dur: dur * 0.6, vol: vol * 0.4, a: 0.01 }); };
const breath = (t, dur, vol, f = 700, out = sfx) => { noise(t, { type: 'bandpass', f: f * 0.75, f2: f * 1.35, q: 1.8, dur: dur * 0.42, vol: vol * 0.7, a: dur * 0.26, out }); noise(t + dur * 0.46, { type: 'bandpass', f: f * 1.1, f2: f * 0.5, q: 1.5, dur: dur * 0.54, vol, a: dur * 0.12, out }); };
const bowed = (t, f, dur, vol, out = sfx) => { for (const d of [0, 23]) tone(t, { type: 'sawtooth', f, f2: f * 0.96, dur, vol, a: dur * 0.4, lp: 900, lp2: 1700, q: 4, det: d, vib: f * 0.006, vibF: 5.2, out }); };   // a bow drawn over metal
const wood = (t, dur, vol, out = sfx) => { const f = rnd(62, 105); tone(t, { type: 'sawtooth', f, f2: f * rnd(1.2, 1.7), dur, vol, a: dur * 0.3, lp: 850, q: 10, vib: f * 0.22, vibF: rnd(9, 17), out }); };

const STEP = {
  lodge(t, v) { tone(t, { type: 'triangle', f: 105 * v, f2: 58, dur: 0.1, vol: 0.24 }); noise(t, { f: 420 * v, dur: 0.06, vol: 0.16 }); if (Math.random() < 0.16) wood(t + 0.03, 0.4, 0.045); },
  woods(t, v) { noise(t, { f: 260 * v, dur: 0.09, vol: 0.3 }); grains(t, 8, 0.17, { f: 2700, vol: 0.24 }); if (Math.random() < 0.12) noise(t + 0.06, { type: 'bandpass', f: 1300, q: 3, dur: 0.03, vol: 0.32 }); },   // now and then a twig
  swamp(t, v) { noise(t, { f: 340 * v, f2: 150, dur: 0.17, vol: 0.32, a: 0.02 }); noise(t + 0.13, { type: 'bandpass', f: 520, f2: 1500 * v, q: 4, dur: 0.12, vol: 0.13, a: 0.05 }); tone(t + 0.17, { f: 130 * v, f2: 290 * v, dur: 0.07, vol: 0.09, a: 0.02 }); },
  pines(t, v) { noise(t, { f: 210 * v, dur: 0.11, vol: 0.26 }); grains(t, 5, 0.14, { f: 1700, vol: 0.17 }); },
  frost(t, v) { noise(t, { type: 'bandpass', f: 1500 * v, f2: 800, q: 1.2, dur: 0.19, vol: 0.16, a: 0.035 }); grains(t, 11, 0.2, { f: 3600, vol: 0.15 }); tone(t + 0.03, { type: 'sawtooth', f: 240 * v, f2: 330 * v, dur: 0.13, vol: 0.02, a: 0.05, lp: 1300, q: 6 }); },
  carnival(t, v) { noise(t, { f: 300 * v, f2: 170, dur: .12, vol: .3, a: .01 }); grains(t, 7, .17, { f: 3600, q: 2, vol: .2 }); if (Math.random() < .1) wood(t + .04, .6, .05); },   // mud and wet straw
  factory(t, v) { tone(t, { type: 'triangle', f: 150 * v, f2: 80, dur: .06, vol: .16 }); noise(t, { type: 'bandpass', f: 1100 * v, q: 1, dur: .045, vol: .26 }); grains(t + .01, 5, .1, { f: 2500, q: 2, vol: .2 }); if (Math.random() < .12) noise(t + .03, { f: 500, f2: 180, dur: .16, vol: .2, a: .02 }); },   // grit on concrete, now and then a puddle
  rooms(t, v) { noise(t, { f: 190 * v, f2: 110, dur: .13, vol: .34, a: .012 }); noise(t + .02, { type: 'bandpass', f: 620 * v, q: .8, dur: .1, vol: .07, a: .03 }); grains(t + .02, 4, .1, { f: 1500, vol: .045 }); if (Math.random() < .07) wood(t + .05, .5, .03); },   // thick old carpet, a board under it
  fields(t, v) { noise(t, { f: 300 * v, dur: 0.07, vol: 0.3 }); grains(t, 10, 0.2, { f: 4300, q: 2.4, vol: 0.34 }); noise(t + 0.05, { type: 'bandpass', f: 3000, f2: 5200, q: 0.8, dur: 0.18, vol: 0.09, a: 0.07 }); },
};
const RANK = { common: 0, rare: 1, epic: 2, legendary: 3, secret: 4 };

const SOUNDS = {
  step(t, o) { (Object.hasOwn(STEP, o.zone) ? STEP[o.zone] : STEP.woods)(t, rnd(0.85, 1.15)); },
  shutter(t) { // heavy mechanical shutter and the whine of the flash
    noise(t, { type: 'bandpass', f: 2600, q: 1.5, dur: 0.03, vol: 0.6 }); tone(t, { type: 'triangle', f: 310, f2: 120, dur: 0.05, vol: 0.3 });
    noise(t + 0.09, { type: 'bandpass', f: 1600, q: 1.5, dur: 0.05, vol: 0.55 }); tone(t + 0.09, { type: 'triangle', f: 230, f2: 90, dur: 0.06, vol: 0.3 }); tone(t + 0.14, { f: 3100, f2: 6400, dur: 1.1, vol: 0.011, a: 0.2 });
  },
  print(t) { for (let i = 0; i < 9; i++) { tone(t + i * 0.1, { type: 'sawtooth', f: i % 2 ? 92 : 86, dur: 0.09, vol: 0.13, lp: 700, q: 3, a: 0.012 }); noise(t + i * 0.1, { type: 'bandpass', f: 1900, q: 2, dur: 0.06, vol: 0.05 }); } noise(t + 0.92, { type: 'bandpass', f: 1100, f2: 2800, q: 1, dur: 0.14, vol: 0.13, a: 0.04 }); },
  new(t) { swell(t, [57, 58, 64], { dur: 1.9, vol: 0.075 }); tone(t + 0.1, { f: 88, f2: 58, dur: 1.7, vol: 0.2, a: 0.5 }); breath(t + 0.5, 1.4, 0.05, 900); duck(t, 0.5, 1.6); },
  rare(t, o) { // the rarer, the deeper, longer and more crowded
    const r = RANK[o.rarity] ?? Math.max(0, Math.min(4, +o.rarity || 0)), n = 50 - r * 3, dur = 1.8 + r * 0.7;
    swell(t, [[n, n + 6], [n, n + 1, n + 7], [n, n + 6, n + 13], [n, n + 1, n + 7, n + 18], [n, n + 1, n + 6, n + 13, n + 19]][r], { dur, vol: 0.085, lp: 320, lp2: 1000 + r * 350, bend: 0.97 });
    boom(t + dur * 0.42, 0.3 + r * 0.07, 1.2 + r * 0.4); if (r >= 2) bowed(t + dur * 0.4, hz(n + 37), 1.6 + r * 0.3, 0.018); if (r >= 3) { breath(t + dur * 0.6, 2.4, 0.1, 480); wood(t + 0.3, 1.5, 0.06); }
    if (r === 4) for (let i = 0; i < 4; i++) tone(t + 1 + i * 0.5, { f: hz(n + 25 - i), f2: hz(n + 23.4 - i), dur: 1.4, vol: 0.04, a: 0.4, vib: 6, vibF: 3 + i });
    duck(t, r >= 3 ? 0.2 : 0.4, dur + 0.6);
  },
  miss(t) { tone(t + 0.04, { type: 'triangle', f: 150, f2: 105, dur: 0.24, vol: 0.24 }); noise(t + 0.04, { f: 500, dur: 0.08, vol: 0.2 }); },
  near(t, o) { // a heartbeat you feel more than hear, then something breathes. opts.k 0..1: closer = faster and louder
    const k = Math.max(0, Math.min(1, +(o.k ?? 0.4) || 0)), gap = 0.92 - k * 0.32, v = 0.5 + k * 0.3;
    for (let i = 0; i < 3; i++) for (const [d, m] of [[0, 1], [0.21, 0.68]]) { const s = t + i * gap + d; tone(s, { f: 68, f2: 38, dur: 0.26, vol: v * m, a: 0.012 }); tone(s, { type: 'triangle', f: 118, f2: 64, dur: 0.13, vol: v * m * 0.4, a: 0.008, lp: 260 }); noise(s, { f: 150, dur: 0.1, vol: v * m * 0.35, a: 0.01 }); }
    breath(t + rnd(0.5, 1), rnd(1.7, 2.3), 0.05 + k * 0.05, rnd(430, 640)); duck(t, 0.6, 2.4);
  },
  coin(t) { const f = rnd(1500, 1900); for (const [m, v] of [[1, 0.05], [2.41, 0.028], [3.9, 0.012]]) tone(t, { f: f * m, dur: 0.16, vol: v }); noise(t, { f: 700, dur: 0.03, vol: 0.18 }); },
  sell(t, o) { // coins counted out on wood, then the drawer
    const n = Math.max(3, Math.min(14, Math.round(+o.count || 5))); let e = t;
    for (let i = 0; i < n; i++) { const f = rnd(1300, 2100); e = t + i * 0.085 + rnd(0, 0.03); tone(e, { f, dur: 0.13, vol: 0.04 }); tone(e, { f: f * 2.41, dur: 0.09, vol: 0.02 }); tone(e, { type: 'triangle', f: 210, f2: 130, dur: 0.05, vol: 0.13 }); }
    noise(e + 0.2, { f: 300, f2: 700, dur: 0.28, vol: 0.22, a: 0.1 }); tone(e + 0.46, { type: 'triangle', f: 120, f2: 55, dur: 0.22, vol: 0.42 }); noise(e + 0.46, { f: 900, dur: 0.07, vol: 0.32 });
  },
  buy(t) { noise(t, { type: 'bandpass', f: 700, f2: 1500, q: 0.9, dur: 0.26, vol: 0.2, a: 0.09 }); for (const d of [0.24, 0.35]) { noise(t + d, { type: 'bandpass', f: 1500, q: 3, dur: 0.04, vol: 0.35 }); tone(t + d, { type: 'triangle', f: 260, f2: 130, dur: 0.07, vol: 0.24 }); } for (const n of [45, 52]) pluck(t + 0.42, { f: hz(n), dur: 1.5, vol: 0.2, lp: 900 }); },
  deny(t) { for (const d of [0, 0.17]) { tone(t + d, { type: 'triangle', f: 130, f2: 82, dur: 0.12, vol: 0.38 }); noise(t + d, { f: 380, dur: 0.05, vol: 0.2 }); } },
  drink(t) {
    noise(t, { type: 'bandpass', f: 900, q: 3, dur: 0.05, vol: 0.4 }); tone(t, { f: 320, f2: 700, dur: 0.06, vol: 0.14 }); for (let i = 0; i < 4; i++) tone(t + 0.18 + i * 0.2, { f: 150 + i * 12, f2: 290 + i * 20, dur: 0.11, vol: 0.3, a: 0.025 });
    breath(t + 0.9, 1.3, 0.13, 760); tone(t + 1, { f: 98, f2: 110, dur: 1.4, vol: 0.12, a: 0.5 });
  },
  open(t) { noise(t, { type: 'bandpass', f: 700, f2: 2300, q: 0.8, dur: 0.24, vol: 0.24, a: 0.09 }); grains(t + 0.1, 4, 0.16, { f: 2600, vol: 0.09 }); },
  close(t) { noise(t, { type: 'bandpass', f: 2000, f2: 600, q: 0.8, dur: 0.17, vol: 0.2, a: 0.04 }); tone(t + 0.13, { type: 'triangle', f: 115, f2: 60, dur: 0.13, vol: 0.36 }); },
  enter(t) { // through an arch: the air changes
    noise(t, { type: 'bandpass', f: 160, f2: 900, q: 1.3, dur: 1.7, vol: 0.42, a: 0.8 }); swell(t, [38, 44, 45], { dur: 3, vol: 0.09, lp: 260, lp2: 700, bend: 0.94 }); boom(t + 0.95, 0.5, 2); wood(t + 0.25, 0.9, 0.06); duck(t, 0.2, 2.4);
  },
  wheel(t, o) { // the red wheel: dry iron that has not moved for years. opts.k = how fast it turns
    const k = Math.max(.3, Math.min(1, (+o.k || 2) / 5)), f = rnd(310, 430); for (const [m, v] of [[1, .05], [1.51, .03], [2.74, .014]]) tone(t, { type: 'sawtooth', f: f * m, f2: f * m * rnd(.72, 1.3), dur: rnd(.28, .42), vol: v * (.6 + k * .6), a: .05, lp: 1900, q: 5, vib: f * .09, vibF: rnd(15, 27) });
    tone(t, { type: 'sawtooth', f: 74, f2: 92, dur: .34, vol: .12 * k, a: .05, lp: 420, q: 6, vib: 16, vibF: 19 }); noise(t, { type: 'bandpass', f: 1700, q: 2.5, dur: .2, vol: .1 * k, a: .04 }); tone(t + .3, { type: 'triangle', f: 190, f2: 90, dur: .07, vol: .2 * k }); noise(t + .3, { type: 'bandpass', f: 1300, q: 3, dur: .03, vol: .2 * k });
  },
  bolts(t) { // three heavy bolts draw back, one after the other, and the steel rings
    [0, .24, .52].forEach((d, i) => { const s = t + .12 + d, f = [148, 131, 104][i]; tone(s, { type: 'triangle', f, f2: f * .45, dur: .2, vol: .55 }); noise(s, { f: 900, f2: 240, dur: .08, vol: .5 }); noise(s - .07, { type: 'bandpass', f: 2100, f2: 1200, q: 2, dur: .09, vol: .14, a: .05 }); for (const [m, v] of [[2.76, .07], [5.4, .03], [8.9, .012]]) tone(s, { f: f * m, dur: .9, vol: v }); }); boom(t + .66, .35, 1.2); duck(t, .35, 1.6);
  },
  vault(t) { // the door: weight on dry hinges, air that was shut in, a low stop at the end
    noise(t, { type: 'bandpass', f: 1500, f2: 300, q: .9, dur: 1.1, vol: .3, a: .06 }); noise(t + .3, { f: 200, f2: 420, dur: 4, vol: .22, a: 1.4 }); for (const [d, l, f, g] of [[.5, 1.5, 88, 61], [1.7, 1.3, 70, 104], [2.8, 1.5, 96, 58]]) { tone(t + d, { type: 'sawtooth', f, f2: g, dur: l, vol: .16, a: l * .35, lp: 700, lp2: 380, q: 9, vib: f * .18, vibF: rnd(7, 12) }); tone(t + d + .1, { type: 'sawtooth', f: f * 5.1, f2: g * 5.6, dur: l * .8, vol: .018, a: l * .3, lp: 1700, q: 6, vib: 24, vibF: 21 }); }
    boom(t + 4.35, .6, 1.7); for (const [m, v] of [[1, .07], [2.7, .04], [4.9, .015]]) tone(t + 4.35, { f: 118 * m, dur: 1.9, vol: v }); breath(t + 2.2, 3, .07, 300); duck(t, .3, 4.6);
  },
  stairs(t, o) { const k = Math.min(1, +o.k || 0), f = rnd(125, 160); for (const [e, v] of [[0, 1], [.13 + k * .05, .3], [.29 + k * .1, .13], [.5 + k * .1, .055]]) { tone(t + e, { type: 'triangle', f, f2: f * .5, dur: .1, vol: .34 * v, lp: e ? 600 : 0 }); noise(t + e, { type: 'bandpass', f: e ? 600 : 1000, q: 1, dur: .06, vol: .3 * v }); } tone(t, { f: 62, f2: 47, dur: .4, vol: .05 + k * .1, a: .03 }); },   // hollow: a concrete shaft
  climb(t) { for (let i = 0; i < 7; i++) this.stairs(t + i * .27, { k: 1 - i / 6 }); noise(t + .7, { type: 'bandpass', f: 200, f2: 760, q: 1.2, dur: 1.6, vol: .2, a: .9 }); duck(t, .25, 2.2); },
  full(t) { noise(t, { type: 'bandpass', f: 900, f2: 2600, q: 3, dur: 0.24, vol: 0.2, a: 0.05 }); tone(t + 0.26, { type: 'triangle', f: 110, f2: 58, dur: 0.18, vol: 0.45 }); pluck(t + 0.36, { f: hz(45), dur: 1.2, vol: 0.2, lp: 700 }); },
  bob(t) { // a low, tired hum
    const p = rnd(0.94, 1.06), hum = (s, f1, f2, dur) => {
      const g = ctx.createGain(); env(g, s, 0.05, dur, 0.9); g.connect(sfx);
      for (const [bf, q, v] of [[260, 4, 0.75], [780, 6, 0.18], [2100, 7, 0.05]]) {
        const o = ctx.createOscillator(), b = ctx.createBiquadFilter(), bg = ctx.createGain(); o.type = 'sawtooth'; b.type = 'bandpass'; b.frequency.value = bf; b.Q.value = q; bg.gain.value = v;
        o.frequency.setValueAtTime(f1 * p, s); o.frequency.linearRampToValueAtTime(f2 * p, s + dur * 0.8); o.connect(b); b.connect(bg); bg.connect(g); o.start(s); o.stop(s + dur + 0.05);
      }
    };
    hum(t, 92, 78, 0.5); breath(t + 0.5, 0.9, 0.04, 800);
  },
  click(t) { noise(t, { type: 'bandpass', f: 1500, q: 2, dur: 0.025, vol: 0.22 }); tone(t, { type: 'triangle', f: 210, f2: 130, dur: 0.04, vol: 0.18 }); },
  bonus(t) { swell(t, [33, 40, 45, 52, 57], { dur: 3.4, vol: 0.075, lp: 280, lp2: 1500, bend: 1 }); boom(t + 1.3, 0.5, 2.2); bowed(t + 1.2, hz(76), 2.2, 0.014); duck(t, 0.25, 3); },
};
const GAP = { wheel: .2, stairs: .1, step: 0.06, coin: 0.05, near: 1.8, print: 0.3, bob: 0.4, enter: 0.5, sell: 0.3, new: 0.5 };

function duck(t, to, dur) {
  const g = musicBus.gain; g.cancelScheduledValues(t); g.setTargetAtTime(MUSIC * to, t, 0.05); g.setTargetAtTime(MUSIC, t + dur * 0.6, 0.4);
}

// ---------------------------------------------------------------- far away sounds, mixed under the drone
const AMB = {
  organ(t, out) { const n = [0, 4, 7, 4, 1, 4, 7, 4, 0], f = 262 * rnd(.8, .92), k = 2 + Math.floor(Math.random() * 5); let s = t; for (let i = 0; i < 5; i++) { const q = f * 2 ** (n[(i + k) % 9] / 12) * (1 - i * .006), d = .34 + i * .05; for (const [m, v] of [[1, .032], [2.01, .012], [3.02, .005]]) tone(s, { type: 'triangle', f: q * m, f2: q * m * .985, dur: d * 1.25, vol: v, a: .05, lp: 1100, vib: 9, vibF: 5.5, out }); s += d; } },   // the ride organ, far off, running down
  bells(t, out) { for (let i = 0; i < 4; i++) { const f = rnd(2300, 2900); tone(t + i * rnd(.11, .2), { f, dur: .28, vol: .012, out }); tone(t + i * .15, { f: f * 1.52, dur: .16, vol: .006, out }); } },   // a costume with bells
  clank(t, out) { const f = rnd(190, 260); for (const [e, v] of [[0, .09], [.55, .035], [1.1, .014]]) for (const [m, k] of [[1, 1], [2.76, .5], [5.4, .22]]) tone(t + e, { f: f * m, f2: f * m * .99, dur: .9 / m ** .4, vol: v * k, lp: 1500, out }); noise(t, { type: 'bandpass', f: 900, q: 2, dur: .05, vol: .12, out }); },   // iron on iron in an empty hall
  hum(t, out) { for (const [m, v] of [[1, .05], [2, .03], [3.01, .012]]) tone(t, { type: 'sawtooth', f: 50 * m, dur: 3.4, vol: v, a: 1.1, lp: 420, out }); },   // a transformer that should be off
  geiger(t, out) { let s = t; const n = 6 + Math.floor(Math.random() * 16); for (let i = 0; i < n; i++) { noise(s, { type: 'bandpass', f: 2600, q: 3, dur: .012, vol: rnd(.05, .11), out }); s += -Math.log(1 - Math.random()) * .14; } },
  ballast(t, out) { const d = rnd(3.5, 6); for (const [m, v] of [[1, .034], [2, .03], [3, .008], [6, .005]]) tone(t, { type: 'sawtooth', f: 60 * m + rnd(-.4, .4), dur: d, vol: v, a: d * .35, lp: 900, out }); if (Math.random() < .5) for (let i = 0; i < 4; i++) noise(t + 1 + i * rnd(.05, .2), { type: 'bandpass', f: 3400, q: 4, dur: .02, vol: .035, out }); },   // an old lamp that will not die
  farDoor(t, out) { const d = rnd(.8, 1.4); wood(t, d, .05, out); for (const [e, v] of [[0, 1], [.34, .4], [.75, .17]]) { tone(t + d + .1 + e, { type: 'triangle', f: 92, f2: 46, dur: .34, vol: .22 * v, lp: 320, out }); noise(t + d + .1 + e, { f: 420, f2: 130, dur: .2, vol: .2 * v, out }); } },   // a door, many rooms away
  above(t, out) { const n = 5 + Math.floor(Math.random() * 5), g = rnd(.5, .66), lame = rnd(.04, .13); for (let i = 0; i < n; i++) { const s = t + i * g + (i % 2 ? lame : 0), v = .2 * (.5 + .5 * Math.sin((i + 1) / (n + 1) * 3.14)); tone(s, { type: 'triangle', f: 84, f2: 48, dur: .17, vol: v, lp: 260, out }); noise(s, { f: 210, dur: .09, vol: v * .7, out }); if (i === n - 1) wood(s + .5, .9, .05, out); } },   // steps in the room above. They stop over you
  waltz(t, out) { // a dance tune on a radio behind many walls: 3/4, our own notes, the speed runs unevenly
    const c = ctx.createBiquadFilter(), h = ctx.createBiquadFilter(); c.type = 'lowpass'; c.frequency.value = 1150; c.Q.value = 2; h.type = 'highpass'; h.frequency.value = 330; c.connect(h); h.connect(out); setTimeout(() => h.disconnect(), 15000);
    const bars = [[[7, 0, 2], [3, 2, 1]], [[2, 0, 1], [-2, 1, 1], [2, 2, 1]], [[3, 0, 3]], [[8, 0, 2], [7, 2, 1]], [[5, 0, 1], [3, 1, 1], [0, 2, 1]], [[-1, 0, 2], [2, 2, 1]], [[5, 0, 2], [11, 2, 1]], [[12, 0, 1], [8, 1, 2]]], low = [[0, 3, 7], [-5, 2, 7], [0, 3, 7], [-4, 3, 8], [5, 8, 12], [-5, 2, 11], [-5, 2, 5], [-4, 3, 8]];
    let s = t, slow = rnd(.36, .42); const a = Math.floor(Math.random() * 8), base = 62 + rnd(-.5, .5); noise(t, { type: 'bandpass', f: 1900, q: .7, dur: 10, vol: .05, a: 1, out: c });
    for (let b = 0; b < 6; b++) { const k = (a + b) % 8, sag = b > 3 ? (b - 3) * .35 : 0, P = n => hz(base + n - sag + Math.sin(b * 1.7) * .14); for (const [n, at, len] of bars[k]) for (const d of [-7, 8]) tone(s + at * slow, { type: 'sawtooth', f: P(n + 12), f2: P(n + 12) * .994, dur: len * slow * 1.15, vol: .05, a: .06, lp: 1500, det: d, vib: 7, vibF: 5.6, out: c }); tone(s, { type: 'triangle', f: P(low[k][0]), dur: slow, vol: .09, a: .02, out: c }); for (const q of [1, 2]) for (const n of low[k].slice(1)) tone(s + q * slow, { type: 'triangle', f: P(n), dur: slow * .55, vol: .045, a: .02, out: c }); s += slow * 3; slow *= 1.03; }
  },
  fire(t, out) { grains(t, 7, 1.2, { f: 2200, vol: 0.13 }, out); },
  gust(t, out) { noise(t, { type: 'bandpass', f: 240, f2: 620, q: 2.2, dur: 4.6, vol: 0.32, a: 2.2, out }); },
  creak(t, out) { wood(t, rnd(0.7, 1.7), rnd(0.05, 0.1), out); if (Math.random() < 0.4) wood(t + 1.9, 0.5, 0.05, out); },
  knock(t, out) { const n = 2 + Math.floor(Math.random() * 2), g = rnd(0.32, 0.5); for (let i = 0; i < n; i++) { tone(t + i * g, { type: 'triangle', f: 175, f2: 120, dur: 0.1, vol: 0.14, lp: 600, out }); tone(t + i * g + 0.13, { type: 'triangle', f: 170, f2: 120, dur: 0.12, vol: 0.035, lp: 400, out }); } },   // wood on wood, with an echo
  owl(t, out) { const f = rnd(270, 320); for (const [d, l] of [[0, 0.3], [0.55, 0.2], [0.85, 0.9]]) for (const [e, v] of [[0, 0.1], [0.34, 0.03]]) tone(t + d + e, { f, f2: f * 0.86, dur: l, vol: v, a: 0.09, vib: 4, out }); },
  howl(t, out) { const f = rnd(230, 300); for (const [e, v] of [[0, 0.06], [0.45, 0.025], [0.9, 0.012]]) { tone(t + e, { type: 'triangle', f: f * 0.72, f2: f * 1.28, dur: 1.1, vol: v, a: 0.5, lp: 900, out }); tone(t + e + 0.75, { type: 'triangle', f: f * 1.25, f2: f * 0.8, dur: 2.3, vol: v, a: 0.35, lp: 900, vib: 4, vibF: 4.5, out }); } },
  bellow(t, out) { const f = rnd(68, 90); for (const [e, v] of [[0, 0.15], [0.5, 0.05]]) tone(t + e, { type: 'sawtooth', f, f2: f * 0.68, dur: 1.9, vol: v, a: 0.5, lp: 520, lp2: 230, q: 4, vib: 5, vibF: 17, out }); },   // something big, far off
  fox(t, out) { const f = rnd(620, 760); for (const [e, v] of [[0, 0.028], [0.3, 0.012]]) { tone(t + e, { type: 'sawtooth', f, f2: f * 0.62, dur: 0.65, vol: v, a: 0.09, lp: 1500, q: 3, vib: 50, vibF: 31, out }); noise(t + e, { type: 'bandpass', f: 1300, q: 3, dur: 0.6, vol: v, a: 0.1, out }); } },
  crow(t, out) { const f = rnd(340, 410), n = 1 + Math.floor(Math.random() * 3); for (let i = 0; i < n; i++) { tone(t + i * 0.5, { type: 'sawtooth', f, f2: f * 0.7, dur: 0.32, vol: 0.05, lp: 1300, q: 3, a: 0.04, vib: 45, vibF: 41, out }); noise(t + i * 0.5, { type: 'bandpass', f: 1200, q: 2, dur: 0.26, vol: 0.04, a: 0.04, out }); } },
  cricket(t, out) { const f = rnd(3700, 4200), v = rnd(0.006, 0.014); for (let k = 0; k < 3; k++) for (let i = 0; i < 3; i++) tone(t + k * 0.62 + i * 0.06, { type: 'triangle', f, dur: 0.045, vol: v, a: 0.012, out }); },
  frog(t, out) { const f = rnd(70, 105); for (let i = 0; i < 9; i++) tone(t + i * 0.045, { type: 'sawtooth', f, f2: f * 1.2, dur: 0.045, vol: 0.09 * (1 - i / 14), lp: 620, q: 5, out }); },
  bubble(t, out) { for (let i = 0; i < 3; i++) { const f = rnd(110, 230); tone(t + i * rnd(0.12, 0.25), { f, f2: f * 2, dur: 0.11, vol: 0.15, a: 0.02, out }); } },
  drip(t, out) { const f = rnd(700, 1200); for (const [e, v] of [[0, 0.07], [0.24, 0.024], [0.48, 0.009]]) tone(t + e, { f, f2: f * 1.5, dur: 0.07, vol: v, out }); },
  ice(t, out) { const f = rnd(1300, 1900); tone(t, { f, f2: f * 0.3, dur: 0.5, vol: 0.06, out }); tone(t + 0.02, { f: 95, f2: 46, dur: 0.9, vol: 0.22, out }); noise(t, { type: 'highpass', f: 3000, dur: 0.06, vol: 0.1, out }); },   // a lake cracks
  rustle(t, out) { const n = 2 + Math.floor(Math.random() * 3); for (let i = 0; i < n; i++) grains(t + i * rnd(0.4, 0.62), 7, 0.2, { f: 3300, vol: 0.07 }, out); },   // steps that are not yours
  breath(t, out) { breath(t, rnd(2.4, 3.4), 0.13, rnd(300, 520), out); },
  whisper(t, out) { for (let i = 0; i < 6; i++) noise(t + i * rnd(0.13, 0.19), { type: 'bandpass', f: rnd(1500, 3400), q: 3.5, dur: rnd(0.09, 0.2), vol: rnd(0.02, 0.05), a: 0.04, out }); },
};

// ---------------------------------------------------------------- music: a drone that never settles, and a few wrong notes
// root: midi note of the drone; rub: half steps of the note that beats against it; notes: sparse tones above the root;
// voice, nv: how and how loud they sound; rest: chance that a bar stays empty; pulse: loudness of the slow sub beat; wind: [filter Hz, volume, sweep seconds]
// amb: [far sound, chance on each half bar]
const SONGS = {
  lodge: { root: 41, rub: 7.04, bpm: 46, notes: [12, 15, 19, 24, 27], voice: 'string', nv: 0.2, rest: 0.4, drone: 0.05, pulse: 0, wind: [230, 0.1, 13], amb: [['fire', 0.9], ['creak', 0.14], ['gust', 0.12], ['knock', 0.03]] },
  woods: { root: 38, rub: 6, bpm: 44, notes: [12, 13, 18, 19, 25], voice: 'string', nv: 0.17, rest: 0.55, drone: 0.075, pulse: 0.2, wind: [320, 0.16, 11], amb: [['whisper', 0.12], ['owl', 0.07], ['creak', 0.14], ['rustle', 0.09], ['cricket', 0.25], ['howl', 0.03]] },
  swamp: { root: 36, rub: 1.02, bpm: 40, notes: [12, 13, 17, 18, 24], voice: 'hollow', nv: 0.075, rest: 0.6, drone: 0.075, pulse: 0.16, wind: [210, 0.17, 15], amb: [['frog', 0.17], ['bubble', 0.22], ['drip', 0.3], ['breath', 0.09], ['bellow', 0.05]] },
  pines: { root: 33, rub: 6.03, bpm: 40, notes: [24, 25, 30, 31, 36], voice: 'hollow', nv: 0.06, rest: 0.65, drone: 0.09, pulse: 0.26, wind: [400, 0.22, 9], amb: [['gust', 0.22], ['creak', 0.2], ['knock', 0.08], ['bellow', 0.05], ['breath', 0.07]] },
  frost: { root: 40, rub: 1.03, bpm: 38, notes: [24, 31, 32, 37, 43], voice: 'glass', nv: 0.03, rest: 0.55, drone: 0.06, pulse: 0.14, wind: [720, 0.19, 8], amb: [['gust', 0.3], ['ice', 0.08], ['howl', 0.06], ['creak', 0.06], ['whisper', 0.05]] },
  carnival: { root: 38, rub: 6.02, bpm: 50, notes: [12, 15, 18, 19, 24], voice: 'glass', nv: .034, rest: .45, drone: .065, pulse: .16, wind: [380, .16, 12], amb: [['organ', .11], ['creak', .24], ['bells', .07], ['gust', .12], ['whisper', .05], ['rustle', .08]] },
  factory: { root: 31, rub: 1.02, bpm: 36, notes: [12, 13, 18, 24, 25], voice: 'hollow', nv: .06, rest: .65, drone: .1, pulse: .24, wind: [180, .2, 16], amb: [['drip', .28], ['clank', .12], ['hum', .16], ['geiger', .17], ['breath', .06], ['bellow', .04]] },
  rooms: { root: 34, rub: 1.015, bpm: 38, notes: [12, 15, 18, 19, 25], voice: 'hollow', nv: .05, rest: .7, drone: .06, pulse: .1, wind: [150, .15, 19], amb: [['ballast', .34], ['farDoor', .05], ['above', .07], ['waltz', .035], ['creak', .07], ['drip', .05], ['whisper', .035], ['breath', .035]] },
  fields: { root: 37, rub: 6, bpm: 44, notes: [12, 18, 19, 20, 24], voice: 'string', nv: 0.18, rest: 0.55, drone: 0.07, pulse: 0.2, wind: [560, 0.18, 10], amb: [['crow', 0.08], ['rustle', 0.2], ['creak', 0.17], ['gust', 0.12], ['fox', 0.04], ['breath', 0.05]] },
};
const VOICE = {
  string: (t, f, v, out) => { pluck(t, { f, dur: 2.1, vol: v, lp: 1100, out }); pluck(t + 0.03, { f: f * 1.013, dur: 2, vol: v * 0.6, lp: 800, out }); },   // an old piano wire, out of tune
  hollow: (t, f, v, out) => { for (const d of [-14, 17]) tone(t, { type: 'triangle', f, f2: f * 0.985, dur: 3.6, vol: v, a: 1.1, lp: 900, det: d, vib: 2, vibF: 3.4, out }); noise(t, { type: 'bandpass', f: f * 2, q: 7, dur: 3, vol: v * 1.3, a: 1, out }); },
  glass: (t, f, v, out) => { for (const [m, k] of [[1, 1], [1.007, 0.8], [2.76, 0.18]]) tone(t, { f: f * m, dur: 4, vol: v * k, a: 0.9, vib: 2, vibF: 3, out }); },
};

function playStep(tr, t) { // 16 steps to a bar; almost everything is left to chance so that no loop is heard
  const s = tr.song, i = tr.step % 16, bar = Math.floor(tr.step / 16), out = tr.bus, spb = 60 / s.bpm / 4;
  if (i % 8 === 0) for (const [name, chance] of s.amb) if (Math.random() < chance) AMB[name](t + rnd(0, spb * 7), out);
  if (i === 0) tr.at = Math.random() < s.rest ? [] : [pick([0, 2, 3]), Math.random() < 0.45 ? pick([7, 9, 10, 13]) : -1];
  if (tr.at?.includes(i)) VOICE[s.voice](t + rnd(0, 0.09), hz(s.root + pick(s.notes) + rnd(-0.16, 0.16)), s.nv * rnd(0.6, 1), out);
  if (s.pulse && bar % 8 > 3 && (i === 0 || i === 2)) { tone(t, { f: 64, f2: 37, dur: 0.4, vol: s.pulse * (i ? 0.6 : 1), a: 0.02, out }); tone(t, { type: 'triangle', f: 104, f2: 60, dur: 0.2, vol: s.pulse * (i ? 0.2 : 0.35), a: 0.015, lp: 240, out }); }
  if (i === 0 && bar % 6 === 5) swell(t, [s.root + 12, s.root + 12 + s.rub, s.root + 25], { dur: spb * 22, vol: 0.05, lp: 240, lp2: 760, bend: 0.97, out });
}

function startBed(tr) { // endless: wind with a slow sweep, and the drone (each part drifts on its own clock)
  const s = tr.song, [f, vol, secs] = s.wind, make = (c, p) => { const n = ctx['create' + c](); for (const k in p) n[k].value = p[k]; return n; };
  const lfo = (hz, amt, to) => { const l = make('Oscillator', { frequency: hz }), g = make('Gain', { gain: amt }); l.connect(g); g.connect(to); l.start(); tr.nodes.push(l); };
  const w = ctx.createBufferSource(), b = make('BiquadFilter', { frequency: f, Q: 1.3 }), g = make('Gain', { gain: vol }); b.type = 'bandpass'; w.buffer = noiseBuf; w.loop = true; w.playbackRate.value = 0.8;
  w.connect(b); b.connect(g); g.connect(tr.bus); w.start(); tr.nodes.push(w); lfo(1 / secs, f * 0.4, b.frequency); lfo(1 / (secs * 0.63), vol * 0.55, g.gain);
  const lp = make('BiquadFilter', { frequency: 260, Q: 2.5 }), dg = make('Gain', { gain: 1 }); lp.type = 'lowpass'; lp.connect(dg); dg.connect(tr.bus); lfo(1 / 17, 120, lp.frequency); lfo(1 / 11, 0.3, dg.gain);
  for (const [n, type, det, v] of [[0, 'sawtooth', -6, 1], [0, 'sawtooth', 7, 1], [12, 'sawtooth', 3, 0.5], [12 + s.rub, 'triangle', -4, 0.7], [0, 'sine', 0, 1.8]]) {
    const o = make('Oscillator', { frequency: hz(s.root + n), detune: det }), og = make('Gain', { gain: s.drone * v }); o.type = type; o.connect(og); og.connect(lp); o.start(); tr.nodes.push(o);
  }
}
function startTrack() {
  if (!ctx || !wanted) return;
  const now = ctx.currentTime;
  for (const tr of tracks) if (!tr.end) { tr.end = now + 2.2; tr.bus.gain.cancelScheduledValues(now); tr.bus.gain.setTargetAtTime(0, now, 0.45); }
  if (!wanted.song) return;
  const bus = ctx.createGain(); bus.gain.setValueAtTime(0.0001, now); bus.gain.linearRampToValueAtTime(1, now + 2.5); bus.connect(musicBus);
  const tr = { song: wanted.song, bus, step: 0, next: now + 0.1, end: 0, nodes: [] };
  tracks.push(tr); startBed(tr);
}
function pump() {
  if (!ctx || ctx.state !== 'running') return;
  const now = ctx.currentTime;
  for (let k = tracks.length - 1; k >= 0; k--) {
    const tr = tracks[k];
    if (tr.end && now > tr.end) { tr.nodes.forEach(n => n.stop()); tr.bus.disconnect(); tracks.splice(k, 1); continue; }
    if (tr.next < now - 0.05) tr.next = now + 0.03; // the tab was throttled: skip on instead of catching up in a burst
    while (tr.next < now + 0.22) { if (!muted && !tr.end) playStep(tr, tr.next); tr.step++; tr.next += 60 / tr.song.bpm / 4; }
  }
}
const guard = f => { try { return f(); } catch (e) { lastError = e; /* sound must never break the game */ } };

export const audio = {
  // Call from a tap or key press (browsers need that). Safe to call again.
  init() {
    guard(() => {
      if (ctx) { if (ctx.state !== 'running') ctx.resume?.()?.catch?.(() => {}); return; }
      const AC = globalThis.AudioContext || globalThis.webkitAudioContext; if (!AC) return;
      const c = new AC();
      const comp = c.createDynamicsCompressor(); comp.threshold.value = -16; comp.knee.value = 14; comp.ratio.value = 5; comp.attack.value = 0.004; comp.release.value = 0.2;
      master = c.createGain(); master.gain.value = muted ? 0 : MASTER; comp.connect(master); master.connect(c.destination);
      sfx = c.createGain(); sfx.gain.value = 0.8; sfx.connect(comp); musicBus = c.createGain(); musicBus.gain.value = MUSIC; musicBus.connect(comp);
      noiseBuf = c.createBuffer(1, c.sampleRate * 2, c.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      ctx = c; plucks = [makePluck(110, 0.35), makePluck(294, 0.5)]; c.resume?.()?.catch?.(() => {});
      timer = setInterval(() => guard(pump), 60); timer?.unref?.();
      if (typeof document !== 'undefined') document.addEventListener?.('visibilitychange', () => guard(() => (document.hidden ? ctx.suspend() : ctx.resume())?.catch?.(() => {})));
      startTrack();
    });
  },
  setMuted(b) { muted = !!b; guard(() => { if (ctx) master.gain.setTargetAtTime(muted ? 0 : MASTER, ctx.currentTime, 0.02); }); },
  get muted() { return muted; },
  get error() { return lastError; },              // for tests
  sounds: Object.keys(SOUNDS), modes: Object.keys(SONGS),
  play(name, opts) {
    if (!ctx || muted || ctx.state !== 'running' || !Object.hasOwn(SOUNDS, name)) return;
    guard(() => { const t = ctx.currentTime; if (t - (last[name] ?? -9) < (GAP[name] ?? 0.03)) return; last[name] = t; SOUNDS[name](t + 0.005, opts || {}); });
  },
  // 'lodge' | a zone id | null to stop. Calling it again with the same mode does nothing.
  music(mode) {
    const key = '' + mode; if (wanted?.key === key) return;
    wanted = { key, song: Object.hasOwn(SONGS, key) ? SONGS[key] : null };
    guard(startTrack);
  },
  update() { guard(pump); },
};
