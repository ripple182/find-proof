// DOM overlay UI. No three.js here. See createUI(h) at the bottom for the public surface.
import { ZONES, ZONE, RARITY, GEAR, GEAR_IDS, FLASKS, FLASK_IDS, FLASK_MAX, PAGE_BONUS, fmt } from './data.js';

const INK = '#14100b';
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const svg = (body, vb = '0 0 32 32') => `<svg viewBox="${vb}" aria-hidden="true" focusable="false">${body}</svg>`;
const L = `stroke="${INK}" stroke-width="1" stroke-linejoin="round" stroke-linecap="round"`;
const TINT = ['#6b563c', '#4c5a41', '#46545f', '#5a4a58', '#7d5232', '#66777a', '#8f7238'];   // one worn colour per gear level
// Shared light and metal, used by every drawing through url(#...).
const DEFS = `<svg class="defs" aria-hidden="true" width="0" height="0"><defs>
  <linearGradient id="gV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".3"/><stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".62"/></linearGradient>
  <linearGradient id="gH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".5"/><stop offset=".3" stop-color="#fff" stop-opacity=".22"/><stop offset=".6" stop-color="#000" stop-opacity=".05"/><stop offset="1" stop-color="#000" stop-opacity=".62"/></linearGradient>
  <linearGradient id="gM" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c9c4b6"/><stop offset=".3" stop-color="#77736a"/><stop offset=".55" stop-color="#a19c90"/><stop offset="1" stop-color="#34322d"/></linearGradient>
  <linearGradient id="gB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d9bd7c"/><stop offset=".4" stop-color="#8d6c33"/><stop offset=".65" stop-color="#b08f50"/><stop offset="1" stop-color="#4a3513"/></linearGradient>
  <radialGradient id="gL" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#8fa7ad"/><stop offset=".18" stop-color="#3d5560"/><stop offset=".55" stop-color="#121c22"/><stop offset="1" stop-color="#030506"/></radialGradient>
  <radialGradient id="gF" cx=".5" cy=".62" r=".6"><stop offset="0" stop-color="#ffe2a0"/><stop offset=".4" stop-color="#d98a35"/><stop offset="1" stop-color="#3d2008"/></radialGradient>
  </defs></svg>`;
const lit = (d, c, g = 'gV') => `<path d="${d}" fill="${c}" ${L}/><path d="${d}" fill="url(#${g})"/>`;   // a shape with light on it
const box = (x, y, w, h, q) => `M${x + q} ${y}h${w - 2 * q}a${q} ${q} 0 0 1 ${q} ${q}v${h - 2 * q}a${q} ${q} 0 0 1 ${-q} ${q}h${2 * q - w}a${q} ${q} 0 0 1 ${-q} ${-q}v${2 * q - h}a${q} ${q} 0 0 1 ${q} ${-q}z`;
// a dented steel hip flask with a coloured cloth band
const flask = c => svg(`${lit(box(13, 2.5, 6, 5, 1), '#5f5b52', 'gH')}<path d="M9 8h14c2.5 0 3 2 3 4v13c0 3-1.5 4.5-4 4.5H10c-2.5 0-4-1.5-4-4.5V12c0-2 .5-4 3-4z" fill="url(#gM)" ${L}/>${lit('M6 15h20v7.5H6z', c, 'gH')}<path d="M9.5 10.5v17" stroke="#fff" stroke-opacity=".35" stroke-width=".9"/><path d="M20 25.5l3-1M12 12l2 .8" stroke="#000" stroke-opacity=".45" stroke-width=".7"/>`);
const ART = {
  camera: c => svg(`${lit('M10.5 9 12 5.5h8L21.5 9z', '#25221d')}${lit(box(2.5, 8.5, 27, 18.5, 2), '#24211c')}${lit('M2.5 13.5h27v8.5h-27z', c)}<circle cx="16" cy="18" r="8" fill="url(#gM)" ${L}/><circle cx="16" cy="18" r="6.2" fill="#0b0b0a"/><circle cx="16" cy="18" r="4.8" fill="url(#gL)"/><ellipse cx="14.4" cy="16.2" rx="1.5" ry=".9" fill="#dfeaec" opacity=".75" transform="rotate(-35 14.4 16.2)"/><rect x="23" y="10" width="4.5" height="2.3" rx=".5" fill="#8f9a94" ${L}/><path d="M5 11h4" stroke="#a39d8d" stroke-width=".9"/>`),
  lens: c => svg(`${lit('M3 9.5h8V22.5H3z', '#26231e')}${lit('M11 7.5h9v17h-9z', c)}${lit('M20 5h5v22h-5z', '#26231e')}<path d="M12.7 8v16M14.4 8v16M16.1 8v16M17.8 8v16" stroke="#000" stroke-opacity=".45" stroke-width=".8"/><ellipse cx="25" cy="16" rx="4" ry="11" fill="url(#gM)" ${L}/><ellipse cx="25.3" cy="16" rx="3" ry="9" fill="url(#gL)"/><path d="M24.3 10c-.8 1.7-1 3.2-.9 4.8" fill="none" stroke="#dfeaec" stroke-opacity=".7" stroke-width="1"/>`),
  lantern: c => svg(`<path d="M7 20C4 9 9 2.5 16 2.5S28 9 25 20" fill="none" stroke="url(#gM)" stroke-width="1.1"/>${lit('M12.5 5h7l1 3.5h-9z', c)}${lit('M9.5 8.5h13l1 2h-15z', c, 'gH')}<path d="M10.5 10.5h11c2.5 4 2.5 8.5.5 12.5H10c-2-4-2-8.5.5-12.5z" fill="url(#gF)" ${L}/><path d="M16 13.5c1.8 2.6 2.3 3.7 2.3 5a2.3 2.3 0 0 1-4.6 0c0-1.3.5-2.4 2.3-5z" fill="#fff0c2"/><path d="M12.5 10.5c-1.5 4-1.5 8.5 0 12.5M19.5 10.5c1.5 4 1.5 8.5 0 12.5" fill="none" stroke="${INK}" stroke-width=".7"/>${lit(box(7.5, 23, 17, 5.5, 1.2), c, 'gH')}`),
  backpack: c => svg(`<path d="M12.5 6.5V5a3.5 3.5 0 0 1 7 0v1.5" fill="none" stroke="#2b2118" stroke-width="1.8"/>${lit('M6.5 14c0-5.5 3.5-8 9.5-8s9.5 2.5 9.5 8v14.5c-6 1-13 1-19 0z', c)}${lit('M3.5 18.5l3-1.5v10l-3-.5zM28.5 18.5l-3-1.5v10l3-.5z', c)}${lit('M7.5 8.5c5-2.5 12-2.5 17 0l.8 7.5c-6 2-12.6 2-18.6 0z', c)}${lit(box(9.5, 19.5, 13, 7.5, 1.4), c)}<path d="M12.5 9v13M19.5 9v13" stroke="#2a1c10" stroke-width="1.7"/><path d="M11.5 17.5h2v2h-2zM18.5 17.5h2v2h-2z" fill="url(#gB)" ${L}/>`),
  boots: c => svg(`${lit('M9 3.5c3 .8 7 .8 10 0l.4 12.5c1.2 2.2 3.5 3 6 3.7 2.4.8 3.3 2.3 3.3 5.3H8.5c-.5-6 .8-14 .5-21.5z', c)}${lit('M7.8 25h21.2v3.5H15l-1-1.2v1.2H7.8z', '#1d1813')}<path d="M14.5 7l4.6.8M14.5 10l4.7.8M14.6 13l4.9 1M15.5 16l5 .6M17.5 18.7l4.5-.5" stroke="#b9a98a" stroke-width=".9"/><path d="M9.3 14c2 2 2 6 .3 9" fill="none" stroke="#000" stroke-opacity=".4" stroke-width=".8"/>`),
  cocoa: () => flask('#6e4030'), owl: () => flask('#486052'), lucky: () => flask('#8a6d2c'),
};
const LN = 'fill="none" stroke="#d9d0ba" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"';
const ICON = {
  coin: svg(`<circle cx="16" cy="16" r="13" fill="url(#gB)" ${L}/><circle cx="16" cy="16" r="10.3" fill="none" stroke="#3d2b0e" stroke-opacity=".7" stroke-width=".9" stroke-dasharray="1 1.1"/><path d="m16 8 4 6h-2l3.5 5h-4.3v4h-2.4v-4h-4.3l3.5-5h-2z" fill="#46310f"/><path d="M6 12a11 11 0 0 1 8-6.5" fill="none" stroke="#fff1c4" stroke-opacity=".6" stroke-width="1.2"/>`),
  book: svg(`${lit('M5 4h20c1.5 0 2 .8 2 2v20c0 1.2-.5 2-2 2H5z', '#5a3a20')}<path d="M9 4v24" stroke="${INK}" stroke-width="1.2"/><path d="M12.5 9h11v8h-11z" fill="#cbbd9b" ${L}/><path d="M14 15.5l2.5-3.5 2 2 1.5-1.5 2 3z" fill="#2d2a24"/><path d="M27 12h2.5v8H27" fill="none" stroke="#2a1c10" stroke-width="1.6"/>`),
  sound: svg(`<path d="M5 12.5v7h4.5L16 25V7l-6.5 5.5z" ${LN}/><path d="M20.5 12c2 2.2 2 5.8 0 8M24 9c3.7 4 3.7 10 0 14" ${LN}/>`),
  mute: svg(`<path d="M5 12.5v7h4.5L16 25V7l-6.5 5.5z" ${LN}/><path d="m21 12.5 7 7M28 12.5l-7 7" ${LN}/>`),
  x: svg(`<path d="m9 9 14 14M23 9 9 23" stroke="#e6dcc4" stroke-width="2.6" stroke-linecap="round"/>`),
  hand: svg(`<path d="M11.5 17V6.8a2 2 0 0 1 4 0V14m0-1.2a2 2 0 0 1 4 .2v1.5m0-.5a2 2 0 0 1 4 .6V21c0 4-2 7-6 7h-2c-3 0-4.5-1.5-6-4l-3-5c-.9-2 1.5-3.2 2.8-1.7z" ${LN}/>`),
  arrow: svg(`<path d="M5 16h20M18 9l7.5 7-7.5 7" fill="none" stroke="#3b3323" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>`),
  shutter: svg(`<circle cx="32" cy="32" r="27" fill="url(#gM)" ${L}/><circle cx="32" cy="32" r="22.5" fill="#0c0c0b"/><circle cx="32" cy="32" r="18" fill="url(#gL)" stroke="#2b2a27" stroke-width="1.5"/><g fill="none" stroke="#000" stroke-opacity=".55" stroke-width=".9"><path d="M32 14 45 26M47.6 23 45 41M47.6 41 32 50M32 50 19 38M16.4 41 19 23M16.4 23 32 14"/></g><ellipse cx="25.5" cy="23.5" rx="5" ry="2.8" fill="#dfeaec" opacity=".6" transform="rotate(-38 25.5 23.5)"/><circle cx="32" cy="32" r="25" fill="none" stroke="#1a1917" stroke-width="1" stroke-dasharray=".8 2.5"/>`, '0 0 64 64'),
  oneStar: svg(`<path d="m16 3 4 8.5 9 1.2-6.6 6.4 1.7 9.2L16 23.8l-8.1 4.5 1.7-9.2L3 12.7l9-1.2z" fill="currentColor"/>`),
};
const ZL = 'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"';   // stamped with ink
const ZICON = {
  woods: svg(`<path d="M16 29V14M16 21l-6-5M16 18l6-6M16 14l-4-6M16 14l3-8M10 16l-5 .5M10 16l-2-5M22 12l5 0M22 12l1-6M12 29h8" ${ZL}/>`),
  swamp: svg(`<path d="M10 25V13M17 25V8M23 25V15M3 25c3-2 5-2 8 0 3-2 6-2 9 0 3-2 6-2 9 0M6 29c4-1.5 14-1.5 19 0" ${ZL}/><path d="M10 7v6M17 3v6M23 10v5" stroke="currentColor" stroke-width="3.6" stroke-linecap="round"/>`),
  pines: svg(`<path d="M16 3v26M16 7l-3 3.5M16 7l3 3.5M16 12l-5 4.5M16 12l5 4.5M16 18l-7 5M16 18l7 5" ${ZL}/>`),
  frost: svg(`<path d="M16 3.5v25M5.2 9.8l21.6 12.5M26.8 9.8 5.2 22.3M13 5.5l3 3 3-3M13 26.5l3-3 3 3M5.5 13.5l4-1.2-1-4M26.5 18.5l-4 1.2 1 4M26.5 13.5l-4-1.2 1-4M5.5 18.5l4 1.2-1 4" ${ZL}/>`),
  carnival: svg(`<path d="M16 3v5M16 8C13 13 8 15 3 16.500h26C24 15 19 13 16 8zM5 17v11h22V17M12.500 28c0-5 1-8 3.500-10.500 2.500 2.500 3.500 5.500 3.500 10.500M16 3l5 1.700-5 1.800M9 13.800V17M23 13.800V17" ${ZL}/>`),
  factory: svg(`<circle cx="16" cy="16" r="12.500" ${ZL}/><path d="M16 16m-2.200-3.800-3.300-5.700a11 11 0 0 1 11 0l-3.300 5.700a4.400 4.400 0 0 0-4.400 0zM20.400 16H27a11 11 0 0 1-5.500 9.500l-3.300-5.700A4.400 4.400 0 0 0 20.400 16zM11.600 16H5a11 11 0 0 0 5.500 9.500l3.300-5.700A4.400 4.400 0 0 1 11.600 16z" fill="currentColor"/><circle cx="16" cy="16" r="2" fill="currentColor"/>`),
  rooms: svg(`<g stroke="#a8392b" fill="none" stroke-linecap="round"><circle cx="16" cy="16" r="11.5" stroke-width="3.4"/><path d="M16 16V5M16 16l10.500-3.400M16 16l6.500 8.900M16 16l-6.500 8.900M16 16 5.500 12.600" stroke-width="2"/></g><circle cx="16" cy="16" r="3.400" fill="#a8392b"/>`),
  fields: svg(`<path d="M16 30V12M16 24c-6-1-8-5-9-10 5 1 8 4 9 8M16 20c5-2 8-6 8-11-5 2-7 5-8 9" ${ZL}/><path d="M16 3c2.5 3 2.5 8 0 11-2.5-3-2.5-8 0-11z" fill="currentColor"/>`),
};
// A faint eyeshine: two small wet points, never level.
const eyes = (x, y, d = 5) => `<circle cx="${x + 1}" cy="${y}" r=".62" fill="#c9c6a0"/><circle cx="${x + 1 + d}" cy="${y + .5}" r=".55" fill="#c9c6a0" opacity=".8"/>`;
// Dark shapes for things not found yet, by kind. They hint at nothing exact.
const SHADE = {
  creature: [`<path d="M9 36c0-6 1-9 3-12-1-4 0-7 2-9l-2-7 5 5c2-1 4-1 6 0l3-6v8c2 3 2 6 1 9 3 3 4 7 4 12z"/>${eyes(16, 19)}`, `<path d="M3 36c1-9 5-13 12-14 4-1 8-1 11-5l1-6 3 4c4 1 6 4 6 6-1 2-4 2-6 3-1 5-2 8-2 12z"/>${eyes(28, 17.5, 3)}`],
  monster: [`<path d="M12 37c1-8 0-12-2-17-1-4 2-7 6-8 0-4 1-7 4-7s5 3 4 7c5 1 7 4 6 9-2 5-3 9-2 16z"/>${eyes(17, 9, 3.6)}`, `<path d="M9 37c1-6 0-9 1-14 1-6 4-8 7-9L12 9 10 4l5 4 1-5 2 6h4l3-6v5l5-3-3 5-4 4c4 1 6 4 7 9 1 6 0 9 1 14z"/>${eyes(17, 14, 4)}`],
  thing: [`<path d="M11 37V13c1-5 4-8 9-8s8 3 9 8l1 24z"/><circle cx="24.5" cy="22" r=".7" fill="#c9c6a0"/>`, `<path d="M18 37l-1-16-5-7 6 4-1-10 3 9 4-8-1 10 6-3-6 7 1 14z"/><circle cx="20" cy="17" r=".7" fill="#c9c6a0"/>`],
};
const hash = s => { let n = 7; for (let i = 0; i < s.length; i++) n = (n * 31 + s.charCodeAt(i)) >>> 0; return n; };
const shade = a => svg(`<g fill="#0c0d0d">${(SHADE[a.kind] || SHADE.creature)[hash(a.id) % 2]}</g>`, '0 0 40 40');
// Ranger Bob's badge: worn brass, his name stamped into it.
const BADGE = 'M60 5c9 7 20 9 33 7 3 9 8 14 15 18-7 17-4 33-10 48-7 17-21 25-38 35-17-10-31-18-38-35-6-15-3-31-10-48 7-4 12-9 15-18 13 2 24 0 33-7z';
const BOB = svg(`<defs><clipPath id="cB"><path d="${BADGE}"/></clipPath></defs><path d="${BADGE}" fill="#000" opacity=".55" transform="translate(2 4)"/><g clip-path="url(#cB)"><image href="assets/ui/brass.webp" x="0" y="0" width="150" height="120" preserveAspectRatio="xMidYMid slice"/><rect width="120" height="120" fill="url(#gV)" opacity=".45"/></g>
  <path d="${BADGE}" fill="none" stroke="#2c1e0a" stroke-width="2"/><path d="${BADGE}" fill="none" stroke="#e8cf94" stroke-opacity=".5" stroke-width="1.2" transform="translate(6 5.6) scale(.9)"/>
  <path d="m60 17 7 10h-4l6 8H51l6-8h-4z" fill="#2c1e0a" opacity=".85"/><g text-anchor="middle" fill="#140c02" stroke="#f0daa2" stroke-opacity=".5" stroke-width="1.4" paint-order="stroke"><text x="60" y="53" font-size="16" letter-spacing=".5" class="bT">RANGER</text><text x="60" y="86" font-size="34" letter-spacing="2" class="bT">BOB</text></g>`, '0 0 120 120');

const stars = n => `<span class="stars" aria-label="${n} stars">${[1, 2, 3].map(i => `<i class="${i <= n ? 'on' : ''}">${ICON.oneStar}</i>`).join('')}</span>`;
const pic = img => img ? `<img src="${esc(img)}" alt="" draggable="false">` : `<i class="noimg">${ART.camera('#4d4638')}</i>`;
const stamp = name => { const n = hash('' + name); return `<em class="ds">OCT ${10 + n % 21}&nbsp; 0${1 + (n >>> 5) % 4}:${String((n >>> 8) % 60).padStart(2, '0')} AM</em>`; };   // burnt in by the camera, always the same for one anomaly
const tilt = (id, m = 2.4) => ((hash(id) % 100) / 50 - 1) * m;
const rarOf = k => RARITY[k] ? k : 'common';
const worth = (g, v) => g.unit === 'x' ? 'x' + v : v + g.unit;

// Cached setters, so nothing touches the DOM unless a value changed.
const C = Symbol('cache');
const ch = (el, k, v) => { const c = el[C] || (el[C] = {}); if (c[k] === v) return false; c[k] = v; return true; };
const txt = (el, v) => { v = String(v); if (ch(el, 't', v)) el.textContent = v; };
const css = (el, p, v) => { v = String(v); if (ch(el, 's' + p, v)) el.style.setProperty(p, v); };
const cls = (el, c, on) => { if (ch(el, 'c' + c, !!on)) el.classList.toggle(c, !!on); };
const show = (el, on) => { if (ch(el, 'hid', !on)) el.hidden = !on; };
const el = html => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };

// Title picture: a night photo of a misty forest, moving mist, eyes that open and close, film grain.
const woodsArt = () => `<div class="art" aria-hidden="true"><div class="ph"></div><i class="mist a"></i><i class="mist b"></i><i class="peek"></i><i class="peek late"></i><div class="grain"></div></div>`;

const BOB_LINES = {
  full: ['Full pack. Shut the door, then show me.', 'You stayed out long. What did you get?'],
  some: ['Put them on the counter. I pay for proof.', 'Did it see you?'],
  none: ['No photos yet. Stay close to your light.', 'Bring me proof and I will pay you.', 'I heard it again last night, near the swamp.', 'The fair left years ago. I still hear the music.', 'Do not touch the drums at the factory.', 'The bunker? It is older than this lodge. I hear it humming.'],
};

export function createUI(h = {}) {
  const call = (n, ...a) => { try { h[n]?.(...a); } catch (e) { console.error(e); } };
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const catalog = h.catalog || {}, BY_ID = {}; let ALL_N = 0;
  for (const z of ZONES) for (const a of catalog[z.id] || []) { BY_ID[a.id] = a; a.zone ||= z.id; ALL_N++; }
  const root = document.getElementById('ui') || document.body.appendChild(el('<div id="ui"></div>'));
  root.classList.add('on-title');
  root.innerHTML = `${DEFS}
  <div class="arrows" data-r="arrows" aria-hidden="true"></div>
  <div class="finder" data-r="finder" aria-hidden="true" hidden><div class="fbox"><i></i><i></i><i></i><i></i><u></u></div><div class="cam"><span class="rec">REC</span><span class="clock" data-r="clock"></span><span class="bat"><s></s></span></div><b data-r="finderT"></b></div>
  <div class="hud">
    <div class="pill coins" data-r="coinsP"><i class="ic">${ICON.coin}</i><b data-r="coins">0</b></div>
    <div class="where"><div class="zone" data-r="zone">Lodge</div><button class="btn green upd" data-a="update" data-r="upd" hidden>Update ready! Tap to get it</button></div>
    <div class="btns">
      <button class="btn hb" data-now="bag" data-r="bagBtn" aria-label="Backpack"><i class="ic">${ART.backpack('#5d5a3e')}</i><b data-r="bagN">0/5</b></button>
      <button class="btn hb tan" data-now="book" data-r="bookBtn" aria-label="Scrapbook"><i class="ic">${ICON.book}</i><b data-r="bookN">0/240</b><kbd class="key">B</kbd></button>
      <button class="btn hb wood" data-now="mute" data-r="mute" aria-label="Sound"><i class="ic">${ICON.sound}</i></button>
    </div>
  </div>
  <div class="joy" data-r="joy"><div class="joyB"><div class="joyK" data-r="knob"></div></div></div>
  <div class="act" data-r="act">
    <div class="flasks">${FLASK_IDS.map((id, i) => `<button class="flask" data-now="drink" data-id="${id}" data-f="${id}" aria-label="Drink ${esc(FLASKS[id].name)}" style="--fc:${FLASKS[id].color}" hidden><i class="ic">${ART[id]()}</i><u></u><kbd class="key">${i + 1}</kbd></button>`).join('')}</div>
    <button class="shutter" data-now="shutter" data-r="shutter" aria-label="Take a photo">${ICON.shutter}</button><kbd class="key space">Space</kbd>
  </div>
  <div class="keys key" data-r="keys"><span><kbd>W A S D</kbd> walk</span><span><kbd>Mouse</kbd> look</span></div>
  <div class="fade" data-r="fade"></div>
  <div class="banner" data-r="banner" role="status" hidden><b data-r="banT"></b><span data-r="banS"></span></div>
  <div class="photos" data-r="photos"></div>
  <div class="stack"><div class="toasts" data-r="toasts" role="status" aria-live="polite"></div>
    <button class="btn green prompt" data-now="interact" data-r="prompt" hidden><i class="ic">${ICON.hand}</i><span data-r="promptT"></span><kbd class="key">E</kbd></button></div>
  <div class="scrim" data-r="scrim" hidden></div>
  <div class="party" data-r="party" aria-hidden="true"></div>
  <div class="flash" data-r="flash"></div><div class="blink" data-r="blink"><i></i><i></i></div>
  <div class="title" data-r="title">${woodsArt()}
    <div class="logo" role="heading" aria-level="1" aria-label="Find Proof"><span class="l1">FIND</span><span class="l2">PROOF</span></div>
    <button class="btn green play" data-a="play" data-r="play">Play</button>
    <p>Something is out there. Take its photo, sell the proof to Ranger Bob, and fill your scrapbook.</p>
  </div>`;
  const r = {}; root.querySelectorAll('[data-r]').forEach(e => { r[e.dataset.r] = e; });
  const flaskEl = {}; root.querySelectorAll('[data-f]').forEach(e => { flaskEl[e.dataset.f] = { b: e, n: e.querySelector('u') }; });

  let S = { started: false, coins: 0, zone: 'lodge', bag: [], cap: 5, levels: {}, flasks: {}, active: {}, album: {}, prompt: null, arrows: [] };
  let panel = null, openedAt = 0, tab = ZONES[0].id, zoom = null, sig = '', going = false, onUpdate = null, bobLine = '';
  const bagSum = () => S.bag.reduce((a, p) => a + (p.price || 0), 0);
  const foundIn = z => { let n = 0; for (const a of catalog[z] || []) if (S.album[a.id]) n++; return n; };

  // ---------- touch and joystick ----------
  const stick = { x: 0, y: 0, active: false };
  let joyId = null, holdId = null;
  const setTouch = () => root.classList.add('touch');
  if (matchMedia('(pointer: coarse)').matches) setTouch();
  addEventListener('pointerdown', e => { if (e.pointerType === 'touch') setTouch(); }, true);
  const joyMove = e => {
    const b = r.joy.getBoundingClientRect(), R = 50; let x = (e.clientX - b.left - b.width / 2) / R, y = (e.clientY - b.top - b.height / 2) / R;
    const m = Math.hypot(x, y); if (m > 1) { x /= m; y /= m; }
    r.knob.style.transform = `translate(${x * R}px,${y * R}px)`; const dead = m < .14; stick.x = dead ? 0 : x; stick.y = dead ? 0 : y;
  };
  const joyEnd = e => { if (e && e.pointerId !== joyId) return; joyId = null; stick.x = stick.y = 0; stick.active = false; r.knob.style.transform = ''; r.joy.classList.remove('on'); };
  const joyStart = e => { if (joyId !== null) return; e.preventDefault(); joyId = e.pointerId; try { r.joy.setPointerCapture(joyId); } catch {} stick.active = true; r.joy.classList.add('on'); joyMove(e); };
  r.joy.addEventListener('pointerdown', joyStart);
  r.joy.addEventListener('pointermove', e => { if (joyId === null && e.buttons && !panel) joyStart(e); else if (e.pointerId === joyId) joyMove(e); });   // a thumb that never left takes the stick again
  for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) r.joy.addEventListener(t, joyEnd);
  addEventListener('blur', () => { joyEnd(); holdId = null; });
  for (const t of ['pointerup', 'pointercancel']) addEventListener(t, e => { if (e.pointerId === holdId) holdId = null; }, true);   // a finger that rests on the prompt button

  // ---------- actions ----------
  const start = () => { if (going) return; going = true; hideTitle(); call('onStart'); };
  const hideTitle = () => { if (r.title.hidden) return; r.title.classList.add('bye'); root.classList.remove('on-title'); document.activeElement?.blur?.(); setTimeout(() => { r.title.hidden = true; }, 420); };
  const playable = () => S.zone !== 'lodge' && !panel;
  const ACT = {
    play: start, close: () => open(null), update: () => { if (!onUpdate) return; txt(r.upd, 'Updating...'); r.upd.disabled = true; onUpdate(); },
    bag: () => open(panel === 'bag' ? null : 'bag'), book: () => open(panel === 'book' ? null : 'book'),
    mute: () => { S = { ...S, muted: !S.muted }; paintMute(); call('onMute', S.muted); },
    shutter: () => { if (!playable()) return; r.shutter.animate?.([{ transform: 'scale(1)' }, { transform: 'scale(.86)' }, { transform: 'scale(1)' }], 160); call('onShutter'); },
    interact: () => call('onInteract'), drink: d => { if (playable() && S.flasks[d.id] > 0) call('onDrink', d.id); },
    sell: () => call('onSell'), gear: d => call('onBuyGear', d.id), flask: d => call('onBuyFlask', d.id),
    tab: d => { tab = d.id; zoom = null; paintPanel(true); r.scrim.querySelector('.body')?.scrollTo(0, 0); },
    zoom: d => { zoom = d.id; paintZoom(); }, unzoom: () => { zoom = null; paintZoom(); },
  };
  // Buttons used while walking react on touch down: a second finger does not always make a click.
  // All other buttons act when the finger lifts on them; a finger that moved was scrolling.
  const press = new Map();
  root.addEventListener('pointerup', e => {
    const p = press.get(e.pointerId); press.delete(e.pointerId); if (!p || !p.a.isConnected || Math.hypot(e.clientX - p.x, e.clientY - p.y) > 12) return;
    if (p.a === r.scrim) open(null); else if (!p.a.disabled) ACT[p.a.dataset.a](p.a.dataset);
  });
  root.addEventListener('pointercancel', e => press.delete(e.pointerId));
  root.addEventListener('pointerdown', e => {
    if (e.pointerType === 'touch') { const a = e.target === r.scrim ? r.scrim : e.target.closest('[data-a]'); if (a) press.set(e.pointerId, { a, x: e.clientX, y: e.clientY }); }
    e.stopPropagation(); const b = e.target.closest('[data-now]'); if (!b || b.disabled || (e.pointerType === 'mouse' && e.button)) return;
    e.preventDefault(); if (b === r.prompt) holdId = e.pointerId; ACT[b.dataset.now](b.dataset);
  });
  root.addEventListener('click', e => {
    const n = e.target.closest('[data-now]'); if (n) { if (e.detail === 0) ACT[n.dataset.now](n.dataset); n.blur(); return; }
    if (e.pointerType === 'touch') return;   // done on pointerup
    if (panel && performance.now() - openedAt < 300) return;   // the tap that opened the panel
    if (e.target === r.scrim) return open(null);
    const b = e.target.closest('[data-a]'); if (b && !b.disabled) ACT[b.dataset.a](b.dataset);
  });
  for (const t of ['mousedown', 'touchstart', 'wheel']) root.addEventListener(t, e => e.stopPropagation(), { passive: true });
  root.addEventListener('contextmenu', e => e.preventDefault());
  addEventListener('keydown', e => {
    if (e.repeat || e.ctrlKey || e.metaKey || e.altKey) return;
    if (!r.title.hidden && !going) { if (e.code === 'Enter' && document.activeElement !== r.play) start(); return; }
    if (e.code === 'Escape') { if (zoom) ACT.unzoom(); else if (panel) open(null); }
    else if (e.code === 'KeyB') ACT.book();
    else { const i = ['Digit1', 'Digit2', 'Digit3'].indexOf(e.code); if (i >= 0) ACT.drink({ id: FLASK_IDS[i] }); }
  });

  // ---------- panels ----------
  const X = '<button class="btn x" data-a="close" aria-label="Close">' + ICON.x + '</button>';
  const coinTxt = n => `<i class="ic">${ICON.coin}</i>${fmt(n)}`;
  function shopHTML() {
    const n = S.bag.length, sum = bagSum();
    const gear = GEAR_IDS.map(id => {
      const g = GEAR[id], lv = Math.min(S.levels[id] || 0, g.levels.length - 1), now = g.levels[lv], next = g.levels[lv + 1], need = next ? next.cost - S.coins : 0;
      return `<div class="ware"><div class="wArt">${ART[id](TINT[Math.min(lv + (next ? 1 : 0), 6)])}</div><h4>${esc(next ? next.name : now.name)}</h4><p class="have">${next ? 'You have: ' + esc(now.name) : 'The best one!'}</p>
        <p class="val"><span>${esc(g.what)}</span><b>${worth(g, now.v)}${next ? `<i class="ic">${ICON.arrow}</i><em>${worth(g, next.v)}</em>` : ''}</b></p>
        ${!next ? '<button class="btn buy" disabled>All done!</button>' : need > 0 ? `<button class="btn buy" disabled><span class="cost">${coinTxt(next.cost)}</span><small>Need ${fmt(Math.ceil(need))} more</small></button>` : `<button class="btn buy green" data-a="gear" data-id="${id}" data-k="g${id}" aria-label="Buy ${esc(next.name)} for ${next.cost}">${coinTxt(next.cost)}</button>`}</div>`;
    }).join('');
    const fl = FLASK_IDS.map(id => {
      const f = FLASKS[id], own = S.flasks[id] || 0, need = f.cost - S.coins, max = own >= FLASK_MAX;
      return `<div class="ware wide"><div class="wArt">${ART[id]()}<u>${own}</u></div><div class="wT"><h4>${esc(f.name)}</h4><p>${esc(f.desc)}</p></div>
        ${max ? '<button class="btn buy" disabled>Full!</button>' : need > 0 ? `<button class="btn buy" disabled><span class="cost">${coinTxt(f.cost)}</span><small>Need ${fmt(Math.ceil(need))} more</small></button>` : `<button class="btn buy green" data-a="flask" data-id="${id}" data-k="f${id}" aria-label="Buy ${esc(f.name)} for ${f.cost}">${coinTxt(f.cost)}</button>`}</div>`;
    }).join('');
    return `<div class="panel shop" role="dialog" aria-label="Ranger Bob's shop"><header><div class="bob">${BOB}</div><div class="say"><h2>Ranger Bob</h2><p>${esc(bobLine)}</p></div><span class="purse">${coinTxt(S.coins)}</span>${X}</header>
      <div class="body"><div class="sellbar">${n ? `<div class="thumbs">${S.bag.slice(0, 5).map((p, i) => `<span class="mini" style="rotate:${tilt(p.id + i, 7)}deg">${pic(p.img)}</span>`).join('')}${n > 5 ? `<em>+${n - 5}</em>` : ''}</div><button class="btn orange sellB" data-a="sell" data-k="sell">Sell ${n} photo${n > 1 ? 's' : ''} for <i class="ic">${ICON.coin}</i>${fmt(sum)}</button>`
        : `<p>Your backpack is empty. Take photos in the woods, then sell them here!</p>`}</div>
        <h3>Gear</h3><div class="wares">${gear}</div><h3>Flasks <small>Drink them out in the woods</small></h3><div class="wares three">${fl}</div></div></div>`;
  }
  function bagHTML() {
    const n = S.bag.length, full = n >= S.cap;
    return `<div class="panel bagP" role="dialog" aria-label="Backpack"><header><i class="hIc">${ART.backpack('#5d5a3e')}</i><h2>Backpack <small>${n}/${S.cap}</small></h2>${X}</header>
      <div class="body">${n ? `<div class="grid">${S.bag.map((p, i) => { const a = BY_ID[p.id] || { name: '???' }, k = rarOf(a.rarity); return `<div class="snap" style="--rc:${RARITY[k].color};rotate:${tilt(p.id + i, 1.6)}deg"><div class="im">${pic(p.img)}${stamp(a.name)}</div><b>${esc(a.name)}</b>${stars(p.stars)}<span class="pr">${coinTxt(p.price)}</span></div>`; }).join('')}</div>`
        : `<div class="empty"><i>${ART.camera('#5d5a3e')}</i><p>No photos yet.<br>Walk through an arch and look around!</p></div>`}</div>
      <footer><span>${n ? (S.zone === 'lodge' ? 'Sell them to Ranger Bob.' : full ? 'Full! Walk back to the lodge to sell.' : 'Walk back to the lodge to sell.') : `Room for ${S.cap} photos.`}</span>${n ? `<b>Total ${coinTxt(bagSum())}</b>` : ''}</footer></div>`;
  }
  function bookHTML() {
    const list = catalog[tab] || [], z = ZONE[tab], got = foundIn(tab), half = Math.ceil(list.length / 2);
    const card = a => {
      const f = S.album[a.id], k = rarOf(a.rarity), R = RARITY[k], t = tilt(a.id);
      return f ? `<button class="snap got" data-a="zoom" data-id="${a.id}" data-k="z${a.id}" style="--rc:${R.color};rotate:${t}deg"><s></s><div class="im">${pic(f.img)}${stamp(a.name)}</div><b>${esc(a.name)}</b>${stars(f.stars)}<span class="rar">${R.name}</span></button>`
        : `<div class="snap not" style="--rc:${R.color};rotate:${t * .6}deg"><div class="im">${shade(a)}</div><b>???</b><span class="rar">${R.name}</span></div>`;
    };
    const goals = Object.entries(PAGE_BONUS).map(([c, pay]) => `<li class="${got >= c ? 'ok' : ''}"><b>${c}</b><span>${got >= c ? 'Done!' : '+' + fmt(pay)}</span></li>`).join('');
    return `<div class="panel bookP" role="dialog" aria-label="Scrapbook" style="--zc:${z.color}"><header class="tabs" role="tablist">${ZONES.map(q => `<button class="tab ${q.id === tab ? 'on' : ''}" role="tab" aria-selected="${q.id === tab}" aria-label="${esc(q.name)}" data-a="tab" data-id="${q.id}" data-k="t${q.id}" style="--tc:${q.color}"><i class="ic">${ZICON[q.id]}</i><span><b>${esc(q.name)}</b><em>${foundIn(q.id)}/${(catalog[q.id] || []).length || 30}</em></span></button>`).join('')}${X}</header>
      <div class="body pages"><section><div class="pgH"><h2>${esc(z.name)}</h2><p>${got ? `You found ${got} of ${list.length}` : esc(z.tip)}</p></div><div class="grid">${list.slice(0, half).map(card).join('')}</div></section>
      <section><div class="pgH goals"><h3>Find this many, get coins!</h3><ul>${goals}</ul></div><div class="grid">${list.slice(half).map(card).join('')}</div></section></div><div class="zoomW" hidden></div></div>`;
  }
  function paintZoom() {
    const w = r.scrim.querySelector('.zoomW'); if (!w) return; const a = zoom && BY_ID[zoom], f = a && S.album[a.id];
    if (!f) { zoom = null; w.hidden = true; w.innerHTML = ''; return; }
    const k = rarOf(a.rarity), R = RARITY[k];
    w.innerHTML = `<button class="veil" data-a="unzoom" aria-label="Back"></button><div class="bigSnap" data-a="unzoom" style="--rc:${R.color}"><s></s><div class="im">${pic(f.img)}${stamp(a.name)}</div><div class="info"><h2>${esc(a.name)}</h2><div class="row">${stars(f.stars)}<span class="rar">${R.name}</span></div><p>${esc(a.blurb)}</p><small>Photographed ${f.n === 1 || !f.n ? 'once' : f.n + ' times'}</small></div><button class="btn x" data-a="unzoom" aria-label="Back">${ICON.x}</button></div>`;
    w.hidden = false;
  }
  const HTML = { shop: shopHTML, bag: bagHTML, book: bookHTML };
  function panelSig() {
    if (panel === 'shop') return [S.coins, S.bag.length, bagSum(), GEAR_IDS.map(i => S.levels[i]), FLASK_IDS.map(i => S.flasks[i]), bobLine].join();
    if (panel === 'bag') return [S.bag.length, S.cap, bagSum(), S.zone].join();
    let n = 0; for (const a of catalog[tab] || []) { const f = S.album[a.id]; if (f) n += 1000 + (f.n || 0) * 3 + f.stars; } return tab + n;
  }
  function paintPanel(force) {
    if (!panel) return; const s = panelSig(); if (!force && s === sig) return; sig = s;
    const top = r.scrim.querySelector('.body')?.scrollTop || 0, key = document.activeElement?.dataset?.k;
    r.scrim.innerHTML = HTML[panel](); const b = r.scrim.querySelector('.body'); if (top) b.scrollTop = top;
    if (key) r.scrim.querySelector(`[data-k="${key}"]`)?.focus({ preventScroll: true });
    if (panel === 'book' && zoom) paintZoom();
  }
  function open(name) {
    name = HTML[name] ? name : null; if (name === panel) return;
    panel = name; zoom = null; openedAt = performance.now(); joyEnd(); root.classList.toggle('has-panel', !!name);
    if (name) {
      if (name === 'shop') { const q = BOB_LINES[!S.bag.length ? 'none' : S.bag.length >= S.cap ? 'full' : 'some']; bobLine = q[Math.floor(Math.random() * q.length)]; }
      if (name === 'book') { if (ZONE[S.zone]) tab = S.zone; r.bookBtn.classList.remove('fresh'); }
      r.scrim.innerHTML = ''; r.scrim.hidden = false; paintPanel(true);
    } else { r.scrim.hidden = true; r.scrim.innerHTML = ''; document.activeElement?.blur?.(); }
    call('onPanel', panel);
  }

  // ---------- state ----------
  const paintMute = () => { if (ch(r.mute, 'm', !!S.muted)) { r.mute.firstElementChild.innerHTML = S.muted ? ICON.mute : ICON.sound; r.mute.setAttribute('aria-pressed', !!S.muted); } };
  const pins = [], HOME = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 4 3 16h4v11h18V16h4z" fill="none" stroke="#efe6cf" stroke-width="2.2" stroke-linejoin="round"/><path d="M13 27v-8h6v8z" fill="#e2a24c"/></svg>';
  function set(next) {
    S = { ...S, ...next }; S.bag ||= []; S.album ||= {}; S.levels ||= {}; S.flasks ||= {}; S.active ||= {};
    let found = 0; for (const k in S.album) if (BY_ID[k]) found++;
    if (S.started) hideTitle(); else txt(r.play, S.coins > 0 || found ? 'Continue' : 'Play');
    const old = r.coins[C]?.t; txt(r.coins, fmt(S.coins)); if (old !== undefined && old !== r.coins[C].t) r.coinsP.animate?.([{ scale: 1 }, { scale: 1.14 }, { scale: 1 }], 260);
    txt(r.zone, S.zoneName || ZONE[S.zone]?.name || 'Lodge'); css(r.zone, '--zc', ZONE[S.zone]?.color || '#b98a4a');
    const full = S.bag.length >= S.cap; txt(r.bagN, full ? 'FULL' : `${S.bag.length}/${S.cap}`); cls(r.bagBtn, 'full', full);
    txt(r.bookN, `${found}/${ALL_N || 240}`); paintMute(); cls(root, 'in-lodge', S.zone === 'lodge');
    for (const id of FLASK_IDS) {
      const f = flaskEl[id], n = S.flasks[id] || 0, left = S.active[id] || 0;
      show(f.b, n > 0 || left > 0); txt(f.n, n); cls(f.b, 'on', left > 0); css(f.b, '--p', Math.round(Math.min(1, left / FLASKS[id].secs) * 120) / 120);
    }
    show(r.prompt, !!S.prompt); if (S.prompt) txt(r.promptT, S.prompt.text);
    const A = S.arrows || [];
    for (let i = 0; i < Math.max(A.length, pins.length); i++) {
      if (!pins[i]) pins[i] = r.arrows.appendChild(el('<i></i>'));
      const a = A[i]; show(pins[i], !!a); if (!a) continue; if (ch(pins[i], 'home', !!a.home)) { pins[i].className = a.home ? 'home' : ''; pins[i].innerHTML = a.home ? HOME : ''; }
      css(pins[i], 'left', (a.x * 100).toFixed(1) + '%'); css(pins[i], 'top', (a.y * 100).toFixed(1) + '%'); css(pins[i], '--ac', a.color || '#6fe3c1');
    }
    if (panel) paintPanel();
  }

  // ---------- messages ----------
  let banT = 0; const queue = []; let shown = 0;
  function banner(title, sub = '', color = '#fff') {
    clearTimeout(banT); r.banT.textContent = title; r.banS.textContent = sub || ''; r.banner.style.setProperty('--zc', color || '#fff');
    r.banner.hidden = true; void r.banner.offsetWidth; r.banner.hidden = false; banT = setTimeout(() => { r.banner.hidden = true; }, 3000);
  }
  function toast(text, kind = 'info') {
    if (queue.some(q => q[0] === text) || [...r.toasts.children].some(c => c.textContent === text)) return;
    queue.push([text, kind]); if (queue.length > 4) queue.shift(); pump();
  }
  function pump() {
    while (shown < 2 && queue.length) {
      const [text, kind] = queue.shift(), t = el(`<div class="toast ${esc(kind)}"></div>`); t.textContent = text; shown++; r.toasts.append(t);
      setTimeout(() => t.classList.add('bye'), 2300); setTimeout(() => { t.remove(); shown--; pump(); }, 2540);
    }
  }
  const flash = (o, ms) => r.flash.animate?.([{ opacity: reduced.matches ? o * .3 : o }, { opacity: 0 }], { duration: ms, easing: 'ease-out' });
  const blink = () => { for (const [i, e] of [...r.blink.children].entries()) e.animate?.([{ transform: `translateY(${i ? 100 : -100}%)` }, { transform: 'none', offset: .45 }, { transform: `translateY(${i ? 100 : -100}%)` }], 170); };
  // A printed photo: slides out of a slot, waits a moment, then flies into the backpack button.
  const live = [];
  function photo(p = {}) {
    flash(.95, 330); while (live.length) live[0].fly(260);
    const k = rarOf(p.rarity), R = RARITY[k], w = el(`<div class="print" data-rar="${k}" style="--rc:${R.color}"><div class="slot"></div><div class="paper"><div class="im">${pic(p.img)}${stamp(p.name)}</div><b>${esc(p.name)}</b><div class="row">${stars(p.stars || 1)}<span class="rar">${R.name}</span></div><span class="pr">${coinTxt(p.price)}</span>${p.isNew ? '<u>NEW!</u>' : ''}</div></div>`);
    r.photos.append(w); if (p.isNew) r.bookBtn.classList.add('fresh');
    const paper = w.lastElementChild;
    paper.animate([{ transform: 'translateY(-100%)', clipPath: 'inset(100% -60% 0 -60%)' }, { transform: 'translateY(-42%)', clipPath: 'inset(42% -60% 0 -60%)', offset: .5 }, { transform: 'translateY(-38%)', clipPath: 'inset(38% -60% 0 -60%)', offset: .6 }, { transform: 'none', clipPath: 'inset(-40% -60% -40% -60%)' }], { duration: 520 });
    paper.querySelector('.im').firstElementChild.animate([{ filter: 'brightness(3) saturate(0)' }, { filter: 'brightness(1) saturate(1)' }], { duration: 950 });
    w.firstElementChild.animate([{ opacity: 1 }, { opacity: 1, offset: .85 }, { opacity: 0 }], { duration: 620, fill: 'forwards' });
    const me = { t: 0, fly(ms) {
      clearTimeout(me.t); const i = live.indexOf(me); if (i < 0) return; live.splice(i, 1);
      const a = paper.getBoundingClientRect(), b = r.bagBtn.getBoundingClientRect(), x = b.left + b.width / 2 - a.left - a.width / 2, y = b.top + b.height / 2 - a.top - a.height / 2;
      const fl = paper.animate([{ transform: 'none' }, { transform: `translate(${x * .35}px,${y * .2 + 24}px) scale(.7) rotate(8deg)`, offset: .4 }, { transform: `translate(${x}px,${y}px) scale(.1) rotate(24deg)` }], { duration: ms, easing: 'ease-in', fill: 'forwards' });
      const end = () => { if (!w.isConnected) return; w.remove(); r.bagBtn.animate?.([{ scale: 1 }, { scale: 1.2 }, { scale: 1 }], 240); }; fl.onfinish = end; setTimeout(end, ms + 200);
    } };
    live.push(me); me.t = setTimeout(() => me.fly(480), 1720);
  }
  const miss = () => { flash(.35, 180); blink(); };
  function aim(state = 'off', name = '', k = 0) {
    const on = state !== 'off'; show(r.finder, on); if (!on) return;
    const d = new Date(), z = n => String(n).padStart(2, '0'); txt(r.clock, `0${1 + d.getHours() % 4}:${z(d.getMinutes())}:${z(d.getSeconds())} AM`);   // it is always deep night out there
    if (ch(r.finder, 'st', state)) r.finder.dataset.st = state;
    css(r.finder, '--k', Math.round((state === 'none' ? 0 : Math.max(0, Math.min(1, k || 0))) * 25) / 25);
    txt(r.finderT, state === 'far' ? 'Get closer' : state === 'ready' ? (name || '???') : '');
  }
  const fade = on => cls(r.fade, 'on', on);
  function sold({ count = 0, total = 0 } = {}) {
    const b = el(`<div class="soldT"><b>${coinTxt(total).replace('</i>', '</i>+')}</b><span>${count} photo${count === 1 ? '' : 's'} sold!</span></div>`); r.party.append(b); setTimeout(() => b.remove(), 1900);
    const to = (r.scrim.querySelector('.purse') || r.coinsP).getBoundingClientRect(), W = innerWidth, H = innerHeight;
    for (let i = 0, n = reduced.matches ? 4 : Math.min(26, 8 + count * 2); i < n; i++) {
      const c = el(`<i class="fly">${ICON.coin}</i>`), a = Math.random() * 6.28, d = 60 + Math.random() * Math.min(W, H) * .3, x = W / 2 + Math.cos(a) * d, y = H * .45 + Math.sin(a) * d; r.party.append(c);
      const an = c.animate([{ transform: `translate(${W / 2}px,${H * .45}px) scale(.2)` }, { transform: `translate(${x}px,${y}px) scale(1.2)`, offset: .4, easing: 'ease-in' }, { transform: `translate(${to.left + 14}px,${to.top + 8}px) scale(.6)` }], { duration: 850 + i * 28, easing: 'ease-out', fill: 'forwards' });
      an.onfinish = () => c.remove(); setTimeout(() => c.remove(), 2200);
    }
    bobLine = 'So it is real. I will lock these away.'; if (panel === 'shop') paintPanel();
  }
  const updateReady = go => { onUpdate = go; show(r.upd, true); };
  return { get holding() { return holdId !== null && !r.prompt.hidden; }, stick, set, open, close: () => open(null), get panel() { return panel; }, banner, toast, photo, miss, aim, fade, sold, updateReady };
}
