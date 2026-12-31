// All sound is synthesised with WebAudio. Every entry point is a safe no-op without a context.
let ctx = null, master = null, sfx = null, musicBus = null, noiseBuf = null, plucks = [], muted = false, timer = null, lastError = null;
let tracks = [], wanted = null, coinRun = 0, coinT = 0;
const last = {};
const MASTER = 0.85, MUSIC = 0.36;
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
const arp = (t, notes, gap, o) => notes.forEach((n, i) => tone(t + i * gap, { ...o, f: hz(n) }));

const STEP = { // filter, frequency, length, volume
  lodge: ['lowpass', 520, 0.05, 0.12], woods: ['bandpass', 1500, 0.1, 0.12], swamp: ['lowpass', 600, 0.13, 0.17], pines: ['bandpass', 1050, 0.1, 0.13], frost: ['bandpass', 2900, 0.12, 0.13], fields: ['bandpass', 2200, 0.08, 0.1] };
const RANK = { common: 0, rare: 1, epic: 2, legendary: 3, secret: 4 };

const SOUNDS = {
  step(t, o) {
    const [ty, f, d, vol] = STEP[o.zone] || STEP.woods, v = rnd(0.85, 1.15);
    noise(t, { type: ty, f: f * v, dur: d, vol, q: 0.7 }); tone(t, { f: 110 * v, f2: 55, dur: 0.06, vol: 0.09 });
    if (o.zone === 'lodge') tone(t, { type: 'triangle', f: 190 * v, f2: 120, dur: 0.05, vol: 0.1 });
    if (o.zone === 'woods' || o.zone === 'pines') noise(t + 0.04, { type: 'highpass', f: 4000, dur: 0.04, vol: 0.02 });
    if (o.zone === 'swamp') tone(t + 0.05, { f: 170 * v, f2: 380 * v, dur: 0.07, vol: 0.06 });
    if (o.zone === 'frost') noise(t + 0.05, { type: 'highpass', f: 4600, dur: 0.07, vol: 0.05 });
  },
  shutter(t) {
    noise(t, { type: 'bandpass', f: 3400, q: 1.5, dur: 0.03, vol: 0.6 }); tone(t, { type: 'square', f: 1500, f2: 500, dur: 0.025, vol: 0.12 });
    noise(t + 0.085, { type: 'bandpass', f: 2100, q: 1.5, dur: 0.045, vol: 0.55 }); tone(t + 0.085, { type: 'triangle', f: 420, f2: 170, dur: 0.05, vol: 0.28 });
    tone(t + 0.12, { f: 2600, f2: 5200, dur: 0.35, vol: 0.018, a: 0.05 });
  },
  print(t) { // little motor, then the photo drops out
    for (let i = 0; i < 9; i++) { tone(t + i * 0.1, { type: 'sawtooth', f: i % 2 ? 172 : 158, dur: 0.085, vol: 0.1, lp: 1100, q: 3, a: 0.012 }); noise(t + i * 0.1, { type: 'bandpass', f: 2500 + i * 90, q: 2, dur: 0.06, vol: 0.055 }); }
    noise(t + 0.92, { type: 'bandpass', f: 1400, f2: 4200, q: 1, dur: 0.13, vol: 0.16, a: 0.04 }); tone(t + 1.02, { type: 'triangle', f: 880, f2: 700, dur: 0.07, vol: 0.12 });
  },
  new(t) {
    arp(t, [67, 71, 74, 79], 0.085, { type: 'triangle', dur: 0.35, vol: 0.2 }); arp(t, [79, 83, 86, 91], 0.085, { dur: 0.3, vol: 0.05 });
    for (const n of [67, 74, 83]) tone(t + 0.36, { type: 'triangle', f: hz(n), dur: 0.8, vol: 0.11, a: 0.01 }); arp(t + 0.44, [91, 95, 98], 0.07, { dur: 0.4, vol: 0.045 });
  },
  rare(t, o) { // longer, fuller and higher for each rarity
    const r = RANK[o.rarity] ?? Math.max(0, Math.min(4, +o.rarity || 0));
    const notes = [[72, 76, 79], [69, 72, 76, 81], [69, 72, 76, 79, 84, 88], [60, 67, 72, 76, 79, 84, 88, 91], [57, 64, 69, 73, 76, 81, 85, 88, 93, 97]][r], gap = 0.08;
    arp(t, notes, gap, { type: 'triangle', dur: 0.3 + r * 0.12, vol: 0.18 }); if (r) arp(t + 0.02, notes.map(n => n + 12), gap, { dur: 0.35, vol: 0.05 });
    const e = t + notes.length * gap, L = 0.6 + r * 0.4;
    if (r >= 2) for (const n of [notes[0], notes[1], notes[2], notes[3]]) tone(e, { type: 'sawtooth', f: hz(n), dur: L, vol: 0.075, lp: 600, lp2: 2800, a: 0.06 });
    if (r >= 3) { tone(e, { f: 105, f2: 48, dur: 0.6, vol: 0.4 }); noise(e, { type: 'highpass', f: 5200, dur: 1.4, vol: 0.07, a: 0.02 }); for (let i = 0; i < 8 + (r - 3) * 8; i++) tone(e + 0.1 + i * 0.07, { f: hz(notes[2] + 12 + [0, 4, 7, 12][i % 4] + (i > 7 ? 5 : 0)), dur: 0.3, vol: 0.05 }); }
    if (r === 4) { tone(e, { f: 400, f2: 1600, dur: 1.6, vol: 0.05, a: 0.4, vib: 25, vibF: 7 }); for (const n of [69, 76, 81, 85]) tone(e + 0.9, { type: 'triangle', f: hz(n), dur: 1.6, vol: 0.09, a: 0.02 }); }
    duck(t, r >= 3 ? 0.35 : 0.6, 0.8 + r * 0.5);
  },
  miss(t) { noise(t, { type: 'bandpass', f: 2600, q: 1.5, dur: 0.03, vol: 0.35 }); tone(t + 0.05, { type: 'triangle', f: 330, f2: 230, dur: 0.16, vol: 0.16 }); tone(t + 0.2, { type: 'triangle', f: 250, f2: 160, dur: 0.22, vol: 0.14 }); },
  near(t) { // soft strange shimmer
    const b = 74 + [0, 2, 5][Math.floor(Math.random() * 3)];
    [0, 6, 11, 18].forEach((n, i) => tone(t + i * 0.13, { f: hz(b + n), f2: hz(b + n + 0.5), dur: 0.9, vol: 0.045, a: 0.12, vib: 9, vibF: 5 + i })); tone(t, { f: hz(b - 24), dur: 1.2, vol: 0.09, a: 0.3, vib: 3, vibF: 4 });
  },
  coin(t) {
    coinRun = t - coinT < 0.5 ? Math.min(coinRun + 1, 8) : 0; coinT = t; const f = hz(83 + coinRun);
    tone(t, { type: 'square', f, dur: 0.06, vol: 0.06, lp: 6000 }); tone(t + 0.055, { type: 'square', f: f * 1.335, dur: 0.22, vol: 0.06, lp: 6000 });
  },
  sell(t, o) { // one coin per photo, then the cash register
    const n = Math.max(3, Math.min(14, Math.round(+o.count || 5)));
    for (let i = 0; i < n; i++) { const f = hz(76 + [0, 2, 4, 7, 9][i % 5] + 12 * Math.floor(i / 5)); tone(t + i * 0.07, { type: 'square', f, dur: 0.05, vol: 0.045, lp: 6000 }); tone(t + i * 0.07 + 0.03, { f: f * 1.5, dur: 0.15, vol: 0.05 }); }
    const e = t + n * 0.07 + 0.05; noise(e, { type: 'bandpass', f: 3000, q: 2, dur: 0.06, vol: 0.35 }); tone(e, { type: 'triangle', f: 240, f2: 150, dur: 0.08, vol: 0.25 });
    for (const m of [84, 91, 96]) tone(e + 0.09, { f: hz(m), dur: 1, vol: 0.09, a: 0.002 }); for (const m of [60, 64, 67, 72]) tone(e + 0.09, { type: 'triangle', f: hz(m), dur: 0.7, vol: 0.09 });
  },
  buy(t) {
    for (let i = 0; i < 2; i++) { noise(t + i * 0.1, { type: 'bandpass', f: 1900, q: 3, dur: 0.05, vol: 0.3 }); tone(t + i * 0.1, { type: 'triangle', f: 420 + i * 120, f2: 300, dur: 0.07, vol: 0.2 }); }
    arp(t + 0.2, [67, 72, 76, 79, 84], 0.06, { type: 'triangle', dur: 0.4, vol: 0.17 }); for (const n of [60, 64, 67]) tone(t + 0.46, { type: 'sawtooth', f: hz(n), dur: 0.6, vol: 0.06, lp: 1600 });
  },
  deny(t) { tone(t, { type: 'triangle', f: 220, f2: 200, dur: 0.12, vol: 0.28 }); tone(t + 0.14, { type: 'triangle', f: 175, f2: 150, dur: 0.2, vol: 0.28 }); },
  drink(t) {
    noise(t, { type: 'bandpass', f: 1300, q: 3, dur: 0.04, vol: 0.4 }); tone(t, { f: 500, f2: 1100, dur: 0.06, vol: 0.2 });
    for (let i = 0; i < 4; i++) tone(t + 0.16 + i * 0.15, { f: 210 + i * 25, f2: 430 + i * 45, dur: 0.1, vol: 0.32, a: 0.02 });
    noise(t + 0.82, { type: 'bandpass', f: 1300, f2: 700, q: 1.2, dur: 0.4, vol: 0.12, a: 0.08 }); arp(t + 0.85, [72, 76, 79, 84], 0.06, { dur: 0.4, vol: 0.09 });
  },
  open(t) { noise(t, { type: 'bandpass', f: 900, f2: 3400, q: 0.9, dur: 0.2, vol: 0.26, a: 0.07 }); tone(t + 0.12, { type: 'triangle', f: 520, f2: 700, dur: 0.08, vol: 0.1 }); },
  close(t) { noise(t, { type: 'bandpass', f: 3000, f2: 800, q: 0.9, dur: 0.16, vol: 0.24, a: 0.03 }); tone(t + 0.12, { f: 170, f2: 90, dur: 0.1, vol: 0.28 }); },
  enter(t) { // through an arch
    noise(t, { type: 'bandpass', f: 260, f2: 2600, q: 1.2, dur: 1, vol: 0.3, a: 0.45 }); tone(t, { f: 90, f2: 180, dur: 1.1, vol: 0.2, a: 0.4 });
    [57, 64, 69, 71, 76].forEach((n, i) => tone(t + 0.35 + i * 0.09, { type: 'triangle', f: hz(n), dur: 1.5, vol: 0.09, a: 0.05, vib: 2, vibF: 5 })); arp(t + 0.6, [88, 83, 93, 95], 0.12, { dur: 0.7, vol: 0.035 }); duck(t, 0.4, 1.4);
  },
  full(t) { noise(t, { type: 'bandpass', f: 1200, f2: 4200, q: 3, dur: 0.22, vol: 0.25, a: 0.05 }); tone(t + 0.24, { f: 200, f2: 110, dur: 0.12, vol: 0.35 }); arp(t + 0.34, [76, 72, 76], 0.12, { type: 'triangle', dur: 0.2, vol: 0.2 }); },
  bob(t) { // hm-hm! through three vowel filters
    const p = rnd(0.94, 1.06), hum = (s, f1, f2, dur) => {
      const g = ctx.createGain(); env(g, s, 0.03, dur, 0.9); g.connect(sfx);
      for (const [bf, q, v] of [[290, 4, 0.7], [950, 6, 0.22], [2200, 7, 0.07]]) {
        const o = ctx.createOscillator(), b = ctx.createBiquadFilter(), bg = ctx.createGain(); o.type = 'sawtooth'; b.type = 'bandpass'; b.frequency.value = bf; b.Q.value = q; bg.gain.value = v;
        o.frequency.setValueAtTime(f1 * p, s); o.frequency.linearRampToValueAtTime(f2 * p, s + dur * 0.7); o.connect(b); b.connect(bg); bg.connect(g); o.start(s); o.stop(s + dur + 0.05);
      }
    };
    hum(t, 118, 108, 0.17); hum(t + 0.21, 142, 172, 0.32);
  },
  click(t) { tone(t, { type: 'triangle', f: 700, f2: 430, dur: 0.05, vol: 0.2 }); noise(t, { type: 'highpass', f: 3000, dur: 0.02, vol: 0.06 }); },
  bonus(t) { // a scrapbook page reward
    [[60, 0], [64, 0.12], [67, 0.24], [72, 0.36], [67, 0.5], [72, 0.62], [76, 0.62], [79, 0.62]].forEach(([n, d]) => { const L = d > 0.6 ? 1.2 : 0.2; tone(t + d, { type: 'sawtooth', f: hz(n), dur: L, vol: 0.1, lp: 2600, lp2: 900, a: 0.012 }); tone(t + d, { type: 'triangle', f: hz(n + 12), dur: L, vol: 0.09 }); });
    tone(t + 0.62, { type: 'triangle', f: hz(48), dur: 1, vol: 0.25 }); arp(t + 0.75, [84, 88, 91, 96, 100, 103], 0.07, { dur: 0.4, vol: 0.05 }); duck(t, 0.35, 1.8);
  },
};
const GAP = { step: 0.06, coin: 0.05, near: 0.8, print: 0.3, bob: 0.4, enter: 0.5, sell: 0.3 };

function duck(t, to, dur) {
  const g = musicBus.gain; g.cancelScheduledValues(t); g.setTargetAtTime(MUSIC * to, t, 0.05); g.setTargetAtTime(MUSIC, t + dur * 0.6, 0.4);
}

// ---------------------------------------------------------------- nature sounds, mixed under the music
const AMB = {
  fire(t, out) { for (let i = 0; i < 5; i++) noise(t + rnd(0, 0.9), { type: 'bandpass', f: rnd(1200, 3600), q: 2, dur: 0.025, vol: rnd(0.05, 0.2), out }); },
  cricket(t, out) { const f = rnd(4100, 4700), v = rnd(0.02, 0.045); for (let k = 0; k < 2; k++) for (let i = 0; i < 3; i++) tone(t + k * 0.38 + i * 0.05, { type: 'triangle', f, dur: 0.04, vol: v, a: 0.01, out }); },
  owl(t, out) { const f = rnd(330, 390); for (const [d, l] of [[0, 0.22], [0.42, 0.18], [0.68, 0.6]]) tone(t + d, { f, f2: f * 0.9, dur: l, vol: 0.17, a: 0.06, vib: 5, out }); },
  frog(t, out) { const f = rnd(95, 180), n = 2 + Math.floor(Math.random() * 3); for (let k = 0; k < n; k++) for (let i = 0; i < 4; i++) tone(t + k * 0.3 + i * 0.032, { type: 'sawtooth', f, f2: f * 1.3, dur: 0.035, vol: 0.14, lp: 850, q: 5, out }); },
  bubble(t, out) { for (let i = 0; i < 3; i++) { const f = rnd(200, 420); tone(t + i * rnd(0.09, 0.16), { f, f2: f * 2.1, dur: 0.08, vol: 0.13, a: 0.015, out }); } },
  drip(t, out) { const f = rnd(900, 1500); tone(t, { f, f2: f * 1.6, dur: 0.06, vol: 0.09, out }); tone(t + 0.19, { f, f2: f * 1.6, dur: 0.06, vol: 0.03, out }); },
  crow(t, out) { const f = rnd(420, 500), n = 2 + Math.floor(Math.random() * 2); for (let i = 0; i < n; i++) { tone(t + i * 0.34, { type: 'sawtooth', f, f2: f * 0.76, dur: 0.22, vol: 0.075, lp: 1700, q: 3, a: 0.03, vib: 45, vibF: 48, out }); noise(t + i * 0.34, { type: 'bandpass', f: 1500, q: 2, dur: 0.18, vol: 0.05, a: 0.03, out }); } },
  creak(t, out) { const f = rnd(75, 110); tone(t, { type: 'sawtooth', f, f2: f * 1.5, dur: 0.8, vol: 0.09, lp: 750, q: 9, a: 0.2, vib: 14, vibF: 13, out }); },
  ice(t, out) { for (let i = 0; i < 5; i++) tone(t + i * rnd(0.05, 0.12), { f: hz(96 + [0, 2, 4, 7, 11][Math.floor(Math.random() * 5)]), dur: 0.7, vol: 0.03, out }); },
  gust(t, out) { noise(t, { type: 'bandpass', f: 320, f2: 760, q: 2.5, dur: 3.2, vol: 0.2, a: 1.5, out }); },
  hum(t, out) { const f = hz(rnd(57, 62)); tone(t, { f, f2: f * 1.12, dur: 2.4, vol: 0.09, a: 0.9, vib: 5, vibF: 4.5, out }); },
};

// ---------------------------------------------------------------- music
const MAJ = [0, 2, 4, 5, 7, 9, 11], MIX = [0, 2, 4, 5, 7, 9, 10], DOR = [0, 2, 3, 5, 7, 9, 10], LYD = [0, 2, 4, 6, 7, 9, 11], HMN = [0, 2, 3, 5, 7, 8, 11], MIN = [0, 2, 3, 5, 7, 8, 10];
const _ = null;
// pick: chord notes over 16 steps (scale steps above the chord root); prog: chord roots; wind: [filter Hz, volume, sweep seconds]
// amb: [nature sound, chance on each half bar]; bass: steps with a bass note; perc: percussion style
const SONGS = {
  lodge: { root: 55, scale: MAJ, bpm: 92, prog: [0, 4, 5, 3], swing: 0.12, seed: 11, voice: 'pluck', pick: [0, _, 4, _, 7, _, 4, 9, _, _, 4, _, 7, _, 2, _], pv: 0.5, lead: 'whistle', oct: 12, dens: 0.3, lv: 0.1, bass: [0, 8], pad: 0.03, perc: 'brush', wind: [260, 0.03, 9], amb: [['fire', 0.9]] },
  woods: { root: 50, scale: DOR, bpm: 78, prog: [0, 3, 0, 6], swing: 0.06, seed: 21, voice: 'pluck', pick: [0, _, _, 4, _, _, 9, _, 7, _, _, 4, _, _, _, _], pv: 0.42, lead: 'flute', oct: 24, dens: 0.26, lv: 0.13, bass: [0], pad: 0.05, perc: '', wind: [380, 0.07, 8], amb: [['cricket', 0.55], ['owl', 0.09], ['gust', 0.07]] },
  swamp: { root: 52, scale: MIN, bpm: 72, prog: [0, 5, 0, 1], swing: 0.3, seed: 47, voice: 'marimba', pick: [0, _, _, 2, _, 4, _, _, 7, _, _, 4, _, 1, _, _], pv: 0.26, lead: 'reed', oct: 12, dens: 0.2, lv: 0.06, bass: [0, 6, 10], pad: 0.045, perc: 'drops', wind: [240, 0.09, 11], amb: [['frog', 0.3], ['bubble', 0.25], ['drip', 0.35], ['cricket', 0.15]] },
  pines: { root: 45, scale: MIN, bpm: 64, prog: [0, 3, 5, 4], swing: 0, seed: 34, voice: 'bell', pick: [0, _, _, _, 11, _, _, _, 9, _, _, _, _, _, 7, _], pv: 0.1, lead: 'flute', oct: 24, dens: 0.18, lv: 0.12, bass: [0], pad: 0.08, perc: 'heart', wind: [480, 0.13, 7], amb: [['gust', 0.2], ['owl', 0.1], ['creak', 0.1], ['hum', 0.09]] },
  frost: { root: 53, scale: LYD, bpm: 70, prog: [0, 1, 4, 0], swing: 0, seed: 63, voice: 'bell', pick: [7, _, 9, _, 11, _, 9, _, 14, _, 11, _, 9, _, _, _], pv: 0.085, lead: 'glass', oct: 24, dens: 0.2, lv: 0.08, bass: [0], pad: 0.06, perc: 'sleigh', wind: [820, 0.08, 6], amb: [['ice', 0.22], ['gust', 0.2]] },
  fields: { root: 55, scale: HMN, bpm: 86, prog: [0, 3, 0, 4], swing: 0.34, seed: 58, voice: 'pluck', pick: [0, _, 4, 7, _, 4, 2, _, 0, _, 4, 7, _, 9, _, _], pv: 0.36, lead: 'whistle', oct: 12, dens: 0.24, lv: 0.09, bass: [0, 8], pad: 0.035, perc: 'hay', wind: [560, 0.08, 9], amb: [['crow', 0.13], ['cricket', 0.35], ['creak', 0.12], ['gust', 0.1]] },
};
const deg = (s, d) => s.root + s.scale[((d % 7) + 7) % 7] + 12 * Math.floor(d / 7);

const VOICE = {
  pluck: (t, f, v, out) => pluck(t, { f, dur: 1.5, vol: v, lp: 2400, out }),
  marimba: (t, f, v, out) => { tone(t, { f, dur: 0.4, vol: v, out }); tone(t, { f: f * 4, dur: 0.07, vol: v * 0.3, out }); },
  bell: (t, f, v, out) => { tone(t, { f, dur: 1.6, vol: v, out }); tone(t, { f: f * 2.76, dur: 0.5, vol: v * 0.3, out }); },
  whistle: (t, f, v, out) => tone(t, { f, dur: 0.75, vol: v, a: 0.05, vib: 5, vibF: 5.5, out }),
  flute: (t, f, v, out) => { tone(t, { type: 'triangle', f, dur: 1.3, vol: v, a: 0.1, lp: 1700, vib: 4, vibF: 4.8, out }); noise(t, { type: 'bandpass', f: f * 2, q: 4, dur: 0.3, vol: v * 0.25, a: 0.05, out }); },
  reed: (t, f, v, out) => tone(t, { type: 'square', f, dur: 0.8, vol: v, a: 0.06, lp: 900, q: 2, vib: 3, vibF: 5, out }),
  glass: (t, f, v, out) => { tone(t, { f, dur: 1.8, vol: v, a: 0.08, vib: 3, vibF: 4, out }); tone(t + 0.02, { f: f * 1.5, dur: 1.2, vol: v * 0.25, a: 0.1, out }); },
};
const PERC = {
  brush(t, i, out) { if (i % 8 === 4) noise(t, { type: 'bandpass', f: 2400, q: 0.8, dur: 0.12, vol: 0.09, a: 0.02, out }); if (i % 8 === 0) tone(t, { f: 95, f2: 55, dur: 0.12, vol: 0.25, out }); },
  drops(t, i, out) { if (i === 4 || i === 12) tone(t, { f: 150, f2: 90, dur: 0.16, vol: 0.2, out }); if (i === 7 || i === 14) noise(t, { type: 'bandpass', f: 1500, q: 5, dur: 0.04, vol: 0.12, out }); },
  heart(t, i, out) { if (i === 0 || i === 3) tone(t, { f: 70, f2: 42, dur: 0.24, vol: i ? 0.18 : 0.3, out }); },
  sleigh(t, i, out) { if (i % 4 === 0) noise(t, { type: 'highpass', f: 7800, dur: 0.09, vol: i % 8 ? 0.02 : 0.035, a: 0.01, out }); },
  hay(t, i, out) { if (i % 8 === 4) noise(t, { type: 'bandpass', f: 3200, q: 1.2, dur: 0.06, vol: 0.07, out }); if (i === 0 || i === 10) tone(t, { f: 100, f2: 58, dur: 0.13, vol: 0.25, out }); },
};

function melody(song) { // 4 bars of 16 steps; bars 0 and 2 share a motif so the loop has a hook
  let s = song.seed * 7919; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, out = new Array(64).fill(null); let d = 4;
  for (let b = 0; b < 4; b++) for (let i = 0; i < 16; i += 2) {
    if (b === 2 && i < 10) { out[32 + i] = out[i]; continue; }
    if (r() > (i % 4 === 0 ? song.dens + 0.3 : song.dens)) continue;
    d += Math.floor(r() * 5) - 2; if (d < 0) d += 3; if (d > 8) d -= 3;
    if (i === 0) d = song.prog[b] % 7 + [0, 2, 4][Math.floor(r() * 3)] - (song.prog[b] > 4 ? 5 : 0);
    out[b * 16 + i] = d;
  }
  return out;
}

function playStep(tr, t) {
  const s = tr.song, st = tr.step % 64, i = st % 16, bar = st >> 4, loop = (tr.step >> 6) % 4, c = s.prog[bar], out = tr.bus, spb = 60 / s.bpm / 4;
  if (i % 8 === 0) for (const [name, chance] of s.amb) if (Math.random() < chance) AMB[name](t + rnd(0, spb * 6), out);
  if (i % 2) t += s.swing * spb;
  if (s.bass.includes(i)) { let n = deg(s, c + (i === 8 ? 4 : 0)) - 12; while (n > 48) n -= 12; while (n < 33) n += 12; tone(t, { type: 'triangle', f: hz(n), dur: spb * (s.bass.length > 1 ? 5 : 12), vol: 0.32, a: 0.015, lp: 600, out }); }
  if (i === 0) for (const k of [0, 2, 4]) tone(t, { type: 'sawtooth', f: hz(deg(s, c + k) + (s.root < 48 ? 12 : 0)), dur: spb * 17, vol: s.pad, a: 1, lp: 420, lp2: 700, det: k * 3 - 6, out });
  const p = s.pick[i]; if (p !== _) VOICE[s.voice](t, hz(deg(s, c + p)), s.pv * rnd(0.85, 1), out);
  // the lead rests for half of the loops so it does not wear out
  const m = tr.mel[st]; if (m !== null && loop % 2 === 1) VOICE[s.lead](t, hz(deg(s, m) + s.oct), s.lv, out);
  PERC[s.perc]?.(t, i, out);
}

function startWind(tr, [f, vol, secs]) { // endless soft noise with a slow sweep
  const s = ctx.createBufferSource(), b = ctx.createBiquadFilter(), g = ctx.createGain(), l = ctx.createOscillator(), lf = ctx.createGain(), lg = ctx.createGain();
  s.buffer = noiseBuf; s.loop = true; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = 1.1; g.gain.value = vol; l.frequency.value = 1 / secs; lf.gain.value = f * 0.35; lg.gain.value = vol * 0.5;
  l.connect(lf); lf.connect(b.frequency); l.connect(lg); lg.connect(g.gain); s.connect(b); b.connect(g); g.connect(tr.bus); s.start(); l.start(); tr.nodes = [s, l];
}
function startTrack() {
  if (!ctx || !wanted) return;
  const now = ctx.currentTime;
  for (const tr of tracks) if (!tr.end) { tr.end = now + 1.6; tr.bus.gain.cancelScheduledValues(now); tr.bus.gain.setTargetAtTime(0, now, 0.3); }
  if (!wanted.song) return;
  const bus = ctx.createGain(); bus.gain.setValueAtTime(0.0001, now); bus.gain.linearRampToValueAtTime(1, now + 1.2); bus.connect(musicBus);
  const tr = { song: wanted.song, mel: melody(wanted.song), bus, step: 0, next: now + 0.1, end: 0, nodes: [] };
  tracks.push(tr); startWind(tr, wanted.song.wind);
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
