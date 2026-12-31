// DOM overlay UI. No three.js here. See createUI(h) at the bottom for the public surface.
import { ZONES, ZONE, RARITY, GEAR, GEAR_IDS, FLASKS, FLASK_IDS, FLASK_MAX, PAGE_BONUS, fmt } from './data.js';

const INK = '#2b1c10';
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const svg = (body, vb = '0 0 32 32') => `<svg viewBox="${vb}" aria-hidden="true" focusable="false">${body}</svg>`;
const L = `stroke="${INK}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"`;
const TINT = ['#c99a63', '#6fb35a', '#4f9bd9', '#b07be0', '#ff8a3c', '#7fe6df', '#ffc531'];   // one colour per gear level
const flask = c => svg(`<path d="M12.5 4h7v7l5 8.5c2.5 4.5 0 9-4.5 9h-8c-4.5 0-7-4.5-4.5-9l5-8.5z" fill="#fffaf0" ${L}/><path d="M9.5 19h13l1.3 2.6c1.2 2.9-.6 5.4-3.4 5.4h-8.8c-2.8 0-4.6-2.5-3.4-5.4z" fill="${c}"/><path d="M11 4h10" ${L}/><circle cx="14" cy="22.5" r="1.3" fill="#fff" opacity=".8"/><circle cx="18.5" cy="24" r="1" fill="#fff" opacity=".8"/>`);
const ART = {
  camera: c => svg(`<path d="M10.5 9 12.5 5h7l2 4z" fill="#fffaf0" ${L}/><rect x="2.5" y="9" width="27" height="18" rx="4" fill="${c}" ${L}/><path d="M4 15h24" stroke="${INK}" stroke-width="1.5" opacity=".35"/><circle cx="16" cy="18" r="7" fill="#fffaf0" ${L}/><circle cx="16" cy="18" r="3.6" fill="#2f6f8f"/><circle cx="14.6" cy="16.6" r="1.3" fill="#fff"/><circle cx="26" cy="12.3" r="1.3" fill="#ffe27a"/>`),
  lens: c => svg(`<path d="M5 9h7l4-3h9v20h-9l-4-3H5z" fill="${c}" ${L}/><path d="M12 9v14M16.5 6v20" ${L}/><ellipse cx="25" cy="16" rx="4" ry="10" fill="#bfeaff" ${L}/><path d="M24.5 10.5c-1 2-1.2 4-1 6" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"/>`),
  lantern: c => svg(`<path d="M10 8a6 6 0 0 1 12 0" fill="none" ${L}/><path d="M9 11 11.5 7h9L23 11z" fill="${c}" ${L}/><path d="M9.5 11h13l1.5 12H8z" fill="#ffe9a8" ${L}/><path d="M16 13c2.5 3 3.2 4.2 3.2 5.8a3.2 3.2 0 0 1-6.4 0C12.8 17.2 13.5 16 16 13z" fill="#ff9226"/><rect x="7" y="23" width="18" height="5" rx="1.8" fill="${c}" ${L}/>`),
  backpack: c => svg(`<path d="M12 7V5.5a4 4 0 0 1 8 0V7" fill="none" ${L}/><path d="M6 15c0-6 4-9 10-9s10 3 10 9v13H6z" fill="${c}" ${L}/><path d="M6 14c6 3.5 14 3.5 20 0" fill="none" ${L}/><rect x="10" y="19" width="12" height="7" rx="2" fill="#fffaf0" ${L}/><path d="M16 14.5v5" ${L}/>`),
  boots: c => svg(`<path d="M9 4h10v12l7 3.5c2 1 2.5 2.5 2.5 5.5H9z" fill="${c}" ${L}/><path d="M7.5 25h21.5v3.5H7.5z" fill="#5a3b22" ${L}/><path d="M9 9h10" ${L}/><path d="M15 13h4M15.5 17l4-1" stroke="#fffaf0" stroke-width="2" stroke-linecap="round"/>`),
  cocoa: () => flask(FLASKS.cocoa.color), owl: () => flask(FLASKS.owl.color), lucky: () => flask(FLASKS.lucky.color),
};
const ICON = {
  coin: svg(`<circle cx="16" cy="16" r="13" fill="#ffc21a" ${L}/><circle cx="16" cy="16" r="8.5" fill="#ffe27a"/><path d="m16 9 5 9h-3.2v4h-3.6v-4H11z" fill="#c97a00"/>`),
  book: svg(`<path d="M16 8C12 4.5 7 4.5 3 6v19c4-1.5 9-1.5 13 2 4-3.5 9-3.5 13-2V6c-4-1.5-9-1.5-13 2z" fill="#fff3d6" ${L}/><path d="M16 8v19" ${L}/><rect x="6" y="11" width="7" height="7" fill="#7fc25b" stroke="${INK}" stroke-width="1.5"/><rect x="19.5" y="13" width="7" height="7" fill="#ff9a4a" stroke="${INK}" stroke-width="1.5"/>`),
  sound: svg(`<path d="M4 12v8h5l8 7V5l-8 7z" fill="#fff" ${L}/><path d="M21 11.5c2.6 2.6 2.6 6.4 0 9M25 8c4.6 4.6 4.6 11.4 0 16" fill="none" ${L}/>`),
  mute: svg(`<path d="M4 12v8h5l8 7V5l-8 7z" fill="#fff" ${L}/><path d="m21.5 12 7 8M28.5 12l-7 8" fill="none" ${L}/>`),
  x: svg(`<path d="m8 8 16 16M24 8 8 24" stroke="#fff" stroke-width="5" stroke-linecap="round"/>`),
  hand: svg(`<path d="M11 17V6.5a2.3 2.3 0 0 1 4.6 0V14l8 1.8c2 .5 2.9 2 2.6 4L25 28H12.5L6 20.5c-1.8-2.2 1-4.7 3-3z" fill="#fff" ${L}/>`),
  arrow: svg(`<path d="M5 13h11V6l11 10-11 10v-7H5z" fill="#3f9a4e" ${L}/>`),
  shutter: svg(`<circle cx="32" cy="32" r="21" fill="#fffaf0" ${L}/><circle cx="32" cy="32" r="13.5" fill="#2f6f8f" ${L}/><circle cx="32" cy="32" r="6" fill="#16303f"/><circle cx="27" cy="26.5" r="4" fill="#fff"/>`, '0 0 64 64'),
  oneStar: svg(`<path d="m16 3 4 8.5 9 1.2-6.6 6.4 1.7 9.2L16 23.8l-8.1 4.5 1.7-9.2L3 12.7l9-1.2z" fill="currentColor" stroke="${INK}" stroke-width="2.2" stroke-linejoin="round"/>`),
};
const ZICON = {
  woods: svg(`<path d="M13.5 18h5l1 11h-7z" fill="#8a5a33" ${L}/><path d="M16 3c5 0 7 3 7 5 4 1 5 4 4 7-1 4-6 5-11 5S6 19 5 15c-1-3 0-6 4-7 0-2 2-5 7-5z" fill="#7fc25b" ${L}/>`),
  swamp: svg(`<path d="M10 27V12M17 27V7M23 27V14" ${L}/><rect x="7.8" y="8" width="4.5" height="9" rx="2.2" fill="#8a5a33" ${L}/><rect x="14.8" y="3" width="4.5" height="10" rx="2.2" fill="#8a5a33" ${L}/><rect x="20.8" y="10" width="4.5" height="8" rx="2.2" fill="#8a5a33" ${L}/><path d="M3 27c3-3 5-3 8 0 3-3 6-3 9 0 3-3 6-3 9 0" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/><path d="M3 27c3-3 5-3 8 0 3-3 6-3 9 0 3-3 6-3 9 0" fill="none" stroke="#5fc9a8" stroke-width="2" stroke-linecap="round"/>`),
  pines: svg(`<path d="M14 24h4v5h-4z" fill="#8a5a33" ${L}/><path d="m16 2 6 8h-3l6 7h-4l5 7H6l5-7H7l6-7h-3z" fill="#4f9bd9" ${L}/>`),
  frost: svg(`<g stroke="${INK}" stroke-width="6" stroke-linecap="round"><path d="M16 4v24M5.6 10l20.8 12M26.4 10 5.6 22"/></g><g stroke="#a9e4ff" stroke-width="2.8" stroke-linecap="round"><path d="M16 4v24M5.6 10l20.8 12M26.4 10 5.6 22"/></g><circle cx="16" cy="16" r="3" fill="#fff"/>`),
  fields: svg(`<path d="M16 8c0-3 1-5 4-5" fill="none" stroke="#3f7a35" stroke-width="3.5" stroke-linecap="round"/><path d="M16 8c8-3 13 2 13 9s-5 11-13 10C8 28 3 24 3 17S8 5 16 8z" fill="#ffa53a" ${L}/><path d="m9 15 2.5-3 2.5 3zM18 15l2.5-3 2.5 3zM9 20c4 4 10 4 14 0l-3 .5-2 2-2-2-2 2-2-2z" fill="${INK}"/>`),
};
const eyes = (x, y, d = 7) => `<circle cx="${x}" cy="${y}" r="2.3" fill="#f7e7bf"/><circle cx="${x + d}" cy="${y}" r="2.3" fill="#f7e7bf"/>`;
// Dark shapes for things not found yet, by kind. They hint at nothing exact.
const SHADE = {
  creature: [`<path d="M12 34V22c0-3-1-9-3-13 5 1 7 3 8 5h6c1-2 3-4 8-5-2 4-3 10-3 13v12z"/>${eyes(16.5, 21)}`, `<path d="M6 34c0-9 5-15 14-15s14 6 14 15z"/><path d="M26 22c-1-8 8-10 10-4 1 4-3 6-6 6z"/>${eyes(14, 27)}`],
  monster: [`<path d="M8 35V15C8 8 13 5 20 5s12 3 12 10v20l-4-4-4 4-4-4-4 4-4-4z"/>${eyes(16.5, 16)}`, `<path d="M10 35 7 20 3 24l3-12 6 2C13 8 16 7 20 7s7 1 8 7l6-2 3 12-4-4-3 15h-6v-5h-8v5z"/>${eyes(16.5, 17)}`],
  thing: [`<path d="M11 35V11c0-4 4-7 9-7s9 3 9 7v24z"/><circle cx="25" cy="21" r="1.8" fill="#f7e7bf"/>`, `<path d="m20 5 9 9-4 9H15l-4-9z"/><path d="M12 29h16l-3 5H15z"/><circle cx="20" cy="14" r="2.6" fill="#f7e7bf"/>`],
};
const hash = s => { let n = 7; for (let i = 0; i < s.length; i++) n = (n * 31 + s.charCodeAt(i)) >>> 0; return n; };
const shade = a => svg(`<g fill="#241a12">${(SHADE[a.kind] || SHADE.creature)[hash(a.id) % 2]}</g>`, '0 0 40 40');
const BOB = svg(`<path d="M8 120c0-26 18-36 52-36s52 10 52 36z" fill="#3f7d4a" ${L}/><path d="m44 86 16 16 16-16-6-6H50z" fill="#e8d3a2" ${L}/><path d="M57 98h6l3 22H54z" fill="#5a3b22" ${L}/><path d="m86 98 3.2 5 5.8 1.2-4 4.4.7 6-5.7-2.5-5.7 2.5.7-6-4-4.4 5.8-1.2z" fill="#ffc531" ${L}/>
  <circle cx="33" cy="58" r="7" fill="#f0b88a" ${L}/><circle cx="87" cy="58" r="7" fill="#f0b88a" ${L}/><path d="M35 44h50v20c0 16-10 25-25 25S35 80 35 64z" fill="#f7c79c" ${L}/>
  <circle cx="49" cy="57" r="4" fill="${INK}"/><circle cx="71" cy="57" r="4" fill="${INK}"/><circle cx="50.5" cy="55.5" r="1.4" fill="#fff"/><circle cx="72.5" cy="55.5" r="1.4" fill="#fff"/><circle cx="42" cy="67" r="4.5" fill="#ff9a7a" opacity=".6"/><circle cx="78" cy="67" r="4.5" fill="#ff9a7a" opacity=".6"/>
  <path d="M50 79c6 5 14 5 20 0" fill="none" ${L}/><path d="M60 70c-5-5-13-4-15 1-2 4-6 4-8 2 1 8 17 10 23 3 6 7 22 5 23-3-2 2-6 2-8-2-2-5-10-6-15-1z" fill="#8a5a33" ${L}/><ellipse cx="60" cy="66" rx="6" ry="5" fill="#f0a878" ${L}/>
  <path d="M38 36C38 14 46 8 60 12c14-4 22 2 22 24z" fill="#b98a52" ${L}/><path d="M37 31h46v7H37z" fill="#3f7d4a" ${L}/><path d="M14 40c14-8 78-8 92 0 3 5-4 8-10 7-20-5-52-5-72 0-6 1-13-2-10-7z" fill="#cda067" ${L}/>`, '0 0 120 120');

const stars = n => `<span class="stars" aria-label="${n} stars">${[1, 2, 3].map(i => `<i class="${i <= n ? 'on' : ''}">${ICON.oneStar}</i>`).join('')}</span>`;
const pic = img => img ? `<img src="${esc(img)}" alt="" draggable="false">` : `<i class="noimg">${ART.camera('#d9c49a')}</i>`;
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

// Title picture: three rows of pines with mist between them.
function woodsArt() {
  let s = 11; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const row = (base, hMin, hMax, step) => {
    let d = `M-60 900V${base}`;
    for (let x = -60; x < 1660; x += step * (.6 + rnd() * .7)) {
      const h = hMin + rnd() * (hMax - hMin), w = h * .23, y = base - h;
      d += `M${x} ${y}l${w * .5} ${h * .34}h${-w * .2}l${w * .45} ${h * .3}h${-w * .22}l${w * .5} ${h * .4}h${-w * 2.06}l${w * .5} ${-h * .4}h${-w * .22}l${w * .45} ${-h * .3}h${-w * .2}z`;
    }
    return d + `M-60 ${base - 6}h1720v400H-60z`;
  };
  return `<svg class="art" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
    <defs><linearGradient id="tSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#102a30"/><stop offset=".55" stop-color="#2d6a63"/><stop offset="1" stop-color="#d9a45c"/></linearGradient>
    <radialGradient id="tMoon"><stop offset="0" stop-color="#fff3c4" stop-opacity=".75"/><stop offset="1" stop-color="#fff3c4" stop-opacity="0"/></radialGradient>
    <linearGradient id="tMist" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfeadd" stop-opacity="0"/><stop offset=".5" stop-color="#cfeadd" stop-opacity=".5"/><stop offset="1" stop-color="#cfeadd" stop-opacity="0"/></linearGradient></defs>
    <rect width="1600" height="900" fill="url(#tSky)"/><circle cx="1230" cy="190" r="260" fill="url(#tMoon)"/><circle cx="1230" cy="190" r="72" fill="#fff3c4"/><circle cx="1208" cy="172" r="13" fill="#ecd99a"/><circle cx="1252" cy="212" r="18" fill="#ecd99a"/>
    <path d="${row(640, 150, 270, 62)}" fill="#3b7a6c"/><rect class="mist a" x="-300" y="520" width="2200" height="170" fill="url(#tMist)"/>
    <path d="${row(745, 220, 370, 92)}" fill="#1f5047"/><rect class="mist b" x="-300" y="640" width="2200" height="170" fill="url(#tMist)"/>
    <g fill="#ffe27a" class="peek"><circle cx="352" cy="718" r="8"/><circle cx="380" cy="718" r="8"/></g><g fill="#9dffcf" class="peek late"><circle cx="1180" cy="742" r="7"/><circle cx="1204" cy="742" r="7"/></g>
    <path d="${row(880, 170, 330, 150)}" fill="#10302b"/></svg>`;
}
const LENS = svg(`<circle cx="32" cy="32" r="28" fill="#fffaf0" stroke="${INK}" stroke-width="7"/><circle cx="32" cy="32" r="18" fill="#3f9a8c" stroke="${INK}" stroke-width="4"/><circle cx="32" cy="33" r="9" fill="#10201c"/><circle cx="25" cy="24" r="5.5" fill="#fff"/>`, '0 0 64 64');

const BOB_LINES = {
  full: ['Whoa, a full backpack! Let me see!', 'My eyebrows are ready. Show me those photos!'],
  some: ['Ooh, new photos! I pay in real coins.', 'What did you see out there?'],
  none: ['No photos yet? The woods are waiting!', 'Bring me proof and I will pay you.', 'I heard something giggle near the swamp.'],
};

export function createUI(h = {}) {
  const call = (n, ...a) => { try { h[n]?.(...a); } catch (e) { console.error(e); } };
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const catalog = h.catalog || {}, BY_ID = {}; let ALL_N = 0;
  for (const z of ZONES) for (const a of catalog[z.id] || []) { BY_ID[a.id] = a; a.zone ||= z.id; ALL_N++; }
  const root = document.getElementById('ui') || document.body.appendChild(el('<div id="ui"></div>'));
  root.classList.add('on-title');
  root.innerHTML = `
  <div class="arrows" data-r="arrows" aria-hidden="true"></div>
  <div class="finder" data-r="finder" aria-hidden="true" hidden><div class="fbox"><i></i><i></i><i></i><i></i><u></u></div><b data-r="finderT"></b></div>
  <div class="hud">
    <div class="pill coins" data-r="coinsP"><i class="ic">${ICON.coin}</i><b data-r="coins">0</b></div>
    <div class="where"><div class="zone" data-r="zone">Lodge</div><button class="btn green upd" data-a="update" data-r="upd" hidden>Update ready! Tap to get it</button></div>
    <div class="btns">
      <button class="btn hb" data-now="bag" data-r="bagBtn" aria-label="Backpack"><i class="ic">${ART.backpack('#ff9a4a')}</i><b data-r="bagN">0/5</b></button>
      <button class="btn hb tan" data-now="book" data-r="bookBtn" aria-label="Scrapbook"><i class="ic">${ICON.book}</i><b data-r="bookN">0/150</b><kbd class="key">B</kbd></button>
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
    <div class="logo" role="heading" aria-level="1" aria-label="Find Proof"><i class="lgLan">${ART.lantern('#ff8a3c')}</i><span class="l1">FIND</span><span class="l2">PR<i>${LENS}</i><i>${LENS}</i>F</span><i class="lgCam">${ART.camera('#ff9a4a')}</i></div>
    <button class="btn green play" data-a="play" data-r="play">Play</button>
    <p>Take photos of strange things, sell them to Ranger Bob, and fill your scrapbook!</p>
  </div>`;
  const r = {}; root.querySelectorAll('[data-r]').forEach(e => { r[e.dataset.r] = e; });
  const flaskEl = {}; root.querySelectorAll('[data-f]').forEach(e => { flaskEl[e.dataset.f] = { b: e, n: e.querySelector('u') }; });

  let S = { started: false, coins: 0, zone: 'lodge', bag: [], cap: 5, levels: {}, flasks: {}, active: {}, album: {}, prompt: null, arrows: [] };
  let panel = null, openedAt = 0, tab = ZONES[0].id, zoom = null, sig = '', going = false, onUpdate = null, bobLine = '';
  const bagSum = () => S.bag.reduce((a, p) => a + (p.price || 0), 0);
  const foundIn = z => { let n = 0; for (const a of catalog[z] || []) if (S.album[a.id]) n++; return n; };

  // ---------- touch and joystick ----------
  const stick = { x: 0, y: 0, active: false };
  let joyId = null;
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
  addEventListener('blur', () => joyEnd());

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
    e.preventDefault(); ACT[b.dataset.now](b.dataset);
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
    return `<div class="panel bagP" role="dialog" aria-label="Backpack"><header><i class="hIc">${ART.backpack('#ff9a4a')}</i><h2>Backpack <small>${n}/${S.cap}</small></h2>${X}</header>
      <div class="body">${n ? `<div class="grid">${S.bag.map((p, i) => { const a = BY_ID[p.id] || { name: '???' }, k = rarOf(a.rarity); return `<div class="snap" style="--rc:${RARITY[k].color};rotate:${tilt(p.id + i, 1.6)}deg"><div class="im">${pic(p.img)}</div><b>${esc(a.name)}</b>${stars(p.stars)}<span class="pr">${coinTxt(p.price)}</span></div>`; }).join('')}</div>`
        : `<div class="empty"><i>${ART.camera('#ff9a4a')}</i><p>No photos yet.<br>Walk through an arch and look around!</p></div>`}</div>
      <footer><span>${n ? (S.zone === 'lodge' ? 'Sell them to Ranger Bob.' : full ? 'Full! Walk back to the lodge to sell.' : 'Walk back to the lodge to sell.') : `Room for ${S.cap} photos.`}</span>${n ? `<b>Total ${coinTxt(bagSum())}</b>` : ''}</footer></div>`;
  }
  function bookHTML() {
    const list = catalog[tab] || [], z = ZONE[tab], got = foundIn(tab), half = Math.ceil(list.length / 2);
    const card = a => {
      const f = S.album[a.id], k = rarOf(a.rarity), R = RARITY[k], t = tilt(a.id);
      return f ? `<button class="snap got" data-a="zoom" data-id="${a.id}" data-k="z${a.id}" style="--rc:${R.color};rotate:${t}deg"><s></s><div class="im">${pic(f.img)}</div><b>${esc(a.name)}</b>${stars(f.stars)}<span class="rar">${R.name}</span></button>`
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
    w.innerHTML = `<button class="veil" data-a="unzoom" aria-label="Back"></button><div class="bigSnap" data-a="unzoom" style="--rc:${R.color}"><s></s><div class="im">${pic(f.img)}</div><div class="info"><h2>${esc(a.name)}</h2><div class="row">${stars(f.stars)}<span class="rar">${R.name}</span></div><p>${esc(a.blurb)}</p><small>Photographed ${f.n === 1 || !f.n ? 'once' : f.n + ' times'}</small></div><button class="btn x" data-a="unzoom" aria-label="Back">${ICON.x}</button></div>`;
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
  const pins = [], HOME = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 4 3 16h4v11h18V16h4z" fill="#fff" stroke="#2a1b10" stroke-width="2.6" stroke-linejoin="round"/><path d="M13 27v-8h6v8z" fill="#e2574c" stroke="#2a1b10" stroke-width="2.2"/></svg>';
  function set(next) {
    S = { ...S, ...next }; S.bag ||= []; S.album ||= {}; S.levels ||= {}; S.flasks ||= {}; S.active ||= {};
    let found = 0; for (const k in S.album) if (BY_ID[k]) found++;
    if (S.started) hideTitle(); else txt(r.play, S.coins > 0 || found ? 'Continue' : 'Play');
    const old = r.coins[C]?.t; txt(r.coins, fmt(S.coins)); if (old !== undefined && old !== r.coins[C].t) r.coinsP.animate?.([{ scale: 1 }, { scale: 1.14 }, { scale: 1 }], 260);
    txt(r.zone, S.zoneName || ZONE[S.zone]?.name || 'Lodge'); css(r.zone, '--zc', ZONE[S.zone]?.color || '#ffb45a');
    const full = S.bag.length >= S.cap; txt(r.bagN, full ? 'FULL' : `${S.bag.length}/${S.cap}`); cls(r.bagBtn, 'full', full);
    txt(r.bookN, `${found}/${ALL_N || 150}`); paintMute(); cls(root, 'in-lodge', S.zone === 'lodge');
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
    const k = rarOf(p.rarity), R = RARITY[k], w = el(`<div class="print" data-rar="${k}" style="--rc:${R.color}"><div class="slot"></div><div class="paper"><div class="im">${pic(p.img)}</div><b>${esc(p.name)}</b><div class="row">${stars(p.stars || 1)}<span class="rar">${R.name}</span></div><span class="pr">${coinTxt(p.price)}</span>${p.isNew ? '<u>NEW!</u>' : ''}</div></div>`);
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
    bobLine = 'Amazing proof! These go right on my wall.'; if (panel === 'shop') paintPanel();
  }
  const updateReady = go => { onUpdate = go; show(r.upd, true); };
  return { stick, set, open, close: () => open(null), get panel() { return panel; }, banner, toast, photo, miss, aim, fade, sold, updateReady };
}
