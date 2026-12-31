// Main loop: walking, zones, anomalies, photos, shop, save.
import * as THREE from 'three';
import * as D from './data.js';
import { PACKS, ANOMALY, CATALOG } from './zones/index.js';
import { buildArch } from './arch.js';
import { buildLodge, LODGE_LOOK } from './lodge.js';
import { buildHands } from './hands.js';
import { createUI } from './ui.js';
import { audio } from './audio.js';
import { createFX } from './fx.js';
import { watchUpdates } from './update.js';
import { group } from './kit.js';

const { GEAR, FLASKS, RARITY, ZONE, ZONE_R, EYE } = D;
const $ = id => document.getElementById(id), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), rand = (a, b) => a + Math.random() * (b - a);
const KEY = 'find-proof-v1', DEV = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);

// ---------- save ----------
const G = { coins: 0, levels: { camera: 0, lens: 0, lantern: 0, backpack: 0, boots: 0 }, flasks: { cocoa: 0, owl: 0, lucky: 0 }, active: { cocoa: 0, owl: 0, lucky: 0 }, bag: [], album: {}, bonus: {}, tips: {}, muted: false };
const read = k => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } };
const write = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } };
{
  const s = read(KEY); if (s) {
    G.coins = Math.max(0, +s.coins || 0); G.muted = !!s.muted; G.bonus = s.bonus || {}; G.tips = s.tips || {};
    for (const k in G.levels) G.levels[k] = clamp(s.levels?.[k] | 0, 0, GEAR[k].levels.length - 1);
    for (const k in G.flasks) { G.flasks[k] = clamp(s.flasks?.[k] | 0, 0, D.FLASK_MAX); G.active[k] = clamp(+s.active?.[k] || 0, 0, 600); }
    for (const id in s.album || {}) if (ANOMALY[id] && s.album[id]) G.album[id] = { stars: s.album[id].stars | 0, n: s.album[id].n | 0, img: read(`${KEY}:img:${id}`) || undefined };
  }
  const b = read(KEY + ':bag'); if (Array.isArray(b)) G.bag = b.filter(p => ANOMALY[p?.id] && p.price > 0);
}
// Two windows can be open (browser tab and installed app): only the newest one may write the save.
const me = Math.random(); write(KEY + ':owner', me); const stale = () => { const o = read(KEY + ':owner'); return o !== null && o !== me; };
const save = () => !stale() && write(KEY, { coins: G.coins, levels: G.levels, flasks: G.flasks, active: G.active, bonus: G.bonus, tips: G.tips, muted: G.muted, album: Object.fromEntries(Object.entries(G.album).map(([k, a]) => [k, { stars: a.stars, n: a.n }])) });
// If storage is full the photos in the bag are kept without their pictures.
const saveBag = () => stale() || write(KEY + ':bag', G.bag) || write(KEY + ':bag', G.bag.map(({ img, ...p }) => p));
const lv = k => GEAR[k].levels[G.levels[k]], cap = () => lv('backpack').v;

// ---------- stage ----------
const cv = $('c'), isTouch = matchMedia('(pointer: coarse)').matches;
const renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(68, 1, .1, 420), eye = new THREE.PerspectiveCamera(40, 4 / 3, .1, 420); cam.rotation.order = eye.rotation.order = 'YXZ'; scene.add(cam);
scene.background = new THREE.Color(); scene.fog = new THREE.Fog('#000', 10, 100);
let ratio = Math.min(devicePixelRatio || 1, isTouch ? 1.5 : 2);
const resize = () => { renderer.setPixelRatio(ratio); renderer.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.fov = cam.aspect < 1 ? 80 : 68; cam.updateProjectionMatrix(); };
addEventListener('resize', resize); resize();
const hemi = new THREE.HemisphereLight(), sun = new THREE.DirectionalLight(); scene.add(hemi, sun);
const hands = buildHands(); cam.add(hands.group); hands.setLantern(G.levels.lantern); hands.setCamera(G.levels.camera);
const lamp = new THREE.PointLight('#ffc36a', 0, 20, 1.25), flash = new THREE.PointLight('#fff6e6', 0, 70, .9); cam.add(lamp, flash); lamp.position.set(-.75, -.1, -1.1); flash.position.set(.2, .3, 0);
const fx = createFX(scene);

// ---------- places ----------
const P = { x: 0, z: 0, yaw: 0, pitch: 0, walk: 0, speed: 0 };
let place = null, lodge = null, started = false, moving = false, time = 0;   // moving: walking through an arch
const POST = 3;   // half the arch width, where its posts stand
const archCircles = (x, z, ry) => [-1, 1].map(s => ({ x: x + Math.cos(ry) * POST * s, z: z - Math.sin(ry) * POST * s, r: .75 }));
function setLook(L) {
  scene.background.set(L.sky); scene.fog.color.set(L.fog[0]); scene.fog.near = L.fog[1]; scene.fog.far = L.fog[2];
  hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2]; sun.color.set(L.sun[0]); sun.intensity = L.sun[1]; sun.position.set(...L.sun[2]);
}
function makeLodge() {
  const l = buildLodge(), g = group(l.group), gates = l.arches.map(a => { const m = buildArch({ label: ZONE[a.zone].name, color: ZONE[a.zone].color, style: a.zone }); m.group.position.set(a.x, 0, a.z); m.group.rotation.y = a.ry; g.add(m.group); return { ...a, m }; });
  return { id: 'lodge', look: LODGE_LOOK, group: g, l, gates, radius: 45, circles: [...l.colliders, ...gates.flatMap(a => archCircles(a.x, a.z, a.ry))], boxes: l.boxes || [], update: l.update, beings: [] };
}
function makeZone(id) {
  const s = PACKS[id].buildScenery(), m = buildArch({ label: 'Ranger Lodge', color: '#ffcf6b', style: 'lodge' }), g = group(s.group, m.group), ry = Math.PI; m.group.position.set(0, 0, 76); m.group.rotation.y = ry;
  return { id, look: PACKS[id].look, group: g, gates: [{ zone: 'lodge', x: 0, z: 76, ry, m }], radius: ZONE_R - 1, circles: [...s.colliders, ...archCircles(0, 76, ry)], boxes: s.boxes || [], update: s.update, beings: [], spawnT: 0 };
}
function leave() {
  if (!place) return; scene.remove(place.group); place.beings.forEach(b => scene.remove(b.g)); place.beings.length = 0; fx.clear();
  if (place.id !== 'lodge') place.group.traverse(o => o.isMesh && o.geometry.dispose());   // free tablet memory
}
function enter(id, from) {
  leave();
  if (id === 'lodge') {
    place = lodge ??= makeLodge(); const a = from && place.gates.find(g => g.zone === from), s = place.l.spawn;
    if (a) { const dx = -a.x, dz = -a.z, d = Math.hypot(dx, dz); P.x = a.x + dx / d * 5; P.z = a.z + dz / d * 5; P.yaw = Math.atan2(P.x, P.z + 6); } else { P.x = s.x; P.z = s.z; P.yaw = s.yaw || 0; }
  } else { place = makeZone(id); P.x = 0; P.z = 68; P.yaw = 0; for (let i = 0; i < D.ALIVE; i++) spawn(i === 0); }
  P.pitch = 0; P.speed = 0; scene.add(place.group); setLook(place.look); if (id !== 'lodge') scene.fog.far += (lv('lantern').v - 16) * .7;
  audio.music(id); placeCam(); renderer.compile(scene, cam);
}
function travel(id) {
  if (moving) return; moving = true; const from = place.id; audio.play('enter'); ui.close(); ui.fade(true);
  setTimeout(() => {
    try { enter(id, from); } finally { last = performance.now(); push(); ui.fade(false); setTimeout(() => { moving = false; }, 250); }
    if (id === 'lodge') { ui.banner('Ranger Lodge', G.bag.length ? 'Sell your photos to Ranger Bob' : 'Safe and warm', '#ffcf6b'); lodge.l.wave?.(); }
    else { ui.banner(ZONE[id].name, 'You entered the ' + ZONE[id].name, ZONE[id].color); tip('zone', 'Find something strange, then tap the camera button.', 3200); }
    save();
  }, 400);
}
const tip = (k, text, wait = 0) => { if (G.tips[k]) return; G.tips[k] = 1; setTimeout(() => ui.toast(text, 'info'), wait); };

// ---------- anomalies ----------
function pick() {
  const alive = new Set(place.beings.map(b => b.a.id)), luck = lv('lantern').luck, list = PACKS[place.id].anomalies.filter(a => !alive.has(a.id));
  const w = list.map(a => RARITY[a.rarity].weight * (a.rarity === 'common' ? 1 : luck) / PACKS[place.id].anomalies.filter(b => b.rarity === a.rarity).length * (G.album[a.id] ? 1 : 2.5));
  let r = Math.random() * w.reduce((s, v) => s + v, 0); for (let i = 0; i < list.length; i++) if ((r -= w[i]) <= 0) return list[i]; return list[0];
}
const blocked = (x, z, m) => place.circles.some(c => (c.x - x) ** 2 + (c.z - z) ** 2 < (c.r + m) ** 2) || place.boxes.some(b => Math.abs(x - b.x) < b.w / 2 + m && Math.abs(z - b.z) < b.d / 2 + m);
const box3 = new THREE.Box3(), size3 = new THREE.Vector3();
function spawn(near, a = pick()) {
  if (!a) return; const mdl = a.build(); box3.setFromObject(mdl.group).getSize(size3); const wide = Math.min(10, Math.max(size3.x, size3.z)), m = Math.max(.8 + a.height * .3, wide * .45), size = Math.max(a.height, wide * .7); let x = 0, z = 0;
  for (let i = 0; i < 80; i++) {
    if (near && i < 50) { x = rand(-9, 9); z = rand(42, 52); } else { const q = rand(0, 6.283), d = Math.sqrt(Math.random()) * (ZONE_R - 9); x = Math.cos(q) * d; z = Math.sin(q) * d; }
    if (Math.hypot(x, z - 70) < 14 || Math.hypot(x - P.x, z - P.z) < 18 || (place.beings.some(b => Math.hypot(b.x - x, b.z - z) < 11) && i < 60)) continue;
    if (!blocked(x, z, m)) break;
  }
  const g = new THREE.Group(); g.add(mdl.group); g.position.set(x, 0, z); g.rotation.y = Math.atan2(P.x - x, P.z - z) + rand(-.5, .5); scene.add(g);
  place.beings.push({ a, mdl, g, x, z, m, size, dir: rand(0, 6.283), wait: rand(0, 3), t: rand(0, 20), taken: 0, grow: 0 });
}
function pushOut(o, r) {
  for (const c of place.circles) { const dx = o.x - c.x, dz = o.z - c.z, R = c.r + r, q = dx * dx + dz * dz; if (q < R * R) { const d = Math.sqrt(q) || .001; o.x = c.x + dx / d * R; o.z = c.z + dz / d * R; } }
  for (const b of place.boxes) { const dx = o.x - b.x, dz = o.z - b.z, px = b.w / 2 + r - Math.abs(dx), pz = b.d / 2 + r - Math.abs(dz); if (px > 0 && pz > 0) { if (px < pz) o.x += (dx < 0 ? -1 : 1) * px; else o.z += (dz < 0 ? -1 : 1) * pz; } }
  const d = Math.hypot(o.x, o.z), max = place.radius - r; if (d > max) { o.x *= max / d; o.z *= max / d; return true; } return false;
}
const move = { moving: false, near: 0 };
function tickBeings(dt) {
  const L = place.beings; let close = 99;
  for (let i = L.length - 1; i >= 0; i--) {
    const b = L[i], a = b.a, dx = P.x - b.x, dz = P.z - b.z, d = Math.hypot(dx, dz); b.t += dt; b.grow = Math.min(1, b.grow + dt * 2); let go = 0, s = b.grow;
    if (b.taken) {
      b.taken += dt; b.g.position.y = b.taken < .5 ? Math.sin(b.taken / .5 * Math.PI) * .7 : 0; s = clamp((3.4 - b.taken) / .5, .001, 1);
      if (b.taken > 3.4) { fx.sparkle({ x: b.x, y: a.height * .4, z: b.z }, RARITY[a.rarity].color, 14); scene.remove(b.g); L.splice(i, 1); place.spawnT = Math.max(place.spawnT, 2.5); continue; }
    } else if (a.move !== 'still' && !ui.panel) {
      const sp = a.speed || 2;
      if (a.move === 'shy' && d < 11) { b.dir = Math.atan2(-dx, -dz) + Math.sin(b.t) * .5; go = Math.min(5.5, sp + 2); b.wait = 0; }
      else if (d < 7) go = 0;
      else if ((b.wait -= dt) <= 0) { go = sp; if (b.wait < -4) { b.wait = rand(1.5, 5); b.dir = rand(0, 6.283); } }
      if (go) { b.x += Math.sin(b.dir) * go * dt; b.z += Math.cos(b.dir) * go * dt; const ox = b.x, oz = b.z; if (pushOut(b, b.m) || Math.hypot(b.x, b.z - 70) < 9) b.dir = Math.atan2(-b.x, -b.z) + rand(-.6, .6); else if (Math.abs(ox - b.x) + Math.abs(oz - b.z) > .001) b.dir += dt * 2.5; b.g.position.x = b.x; b.g.position.z = b.z; }
    }
    const face = go ? b.dir : d < 15 && a.kind !== 'thing' ? Math.atan2(dx, dz) : null; if (face !== null) b.g.rotation.y += wrap(face - b.g.rotation.y) * Math.min(1, dt * 4);
    b.g.scale.setScalar(Math.max(.001, s)); b.g.visible = d < scene.fog.far + 8;
    if (b.g.visible) { move.moving = go > 0; move.near = clamp(1 - (d - 4) / 13, 0, 1); b.mdl.update?.(dt, b.t, move); }
    if (!b.taken) close = Math.min(close, d);
  }
  if (L.length < D.ALIVE) { place.spawnT -= dt; if (place.spawnT <= 0) { place.spawnT = 1.5; spawn(false); } }
  if (close < 20 && (nearT -= dt) <= 0) { audio.play('near'); nearT = rand(5, 9); }
}
let nearT = 3;

// ---------- photos ----------
const v = new THREE.Vector3(), fwd = new THREE.Vector3(), shotCv = document.createElement('canvas'), shot2d = shotCv.getContext('2d'); shotCv.width = 288; shotCv.height = 216;
// Is something big between the player and x,z?
function hidden(x, z, own) {
  const dx = x - P.x, dz = z - P.z, len = Math.hypot(dx, dz) || 1, ux = dx / len, uz = dz / len;
  for (const c of place.circles) { if (c.low || c.r < 2) continue; const cx = c.x - P.x, cz = c.z - P.z, k = cx * ux + cz * uz; if (k > 0 && k < len - own && Math.abs(cx * uz - cz * ux) < c.r * .75) return true; }
  for (const b of place.boxes) if (Math.min(b.w, b.d) >= .6) for (let i = 1; i < 10; i++) { const k = i / 10 * (len - own); if (Math.abs(P.x + ux * k - b.x) < b.w / 2 && Math.abs(P.z + uz * k - b.z) < b.d / 2) return true; }
  return false;
}
const target = { b: null, k: 0, d: 0, state: 'off' };
function aim() {
  target.b = null; target.k = 0; target.state = place.id === 'lodge' || ui.panel || !started ? 'off' : 'none'; if (target.state === 'off') return;
  const range = lv('lens').v; let best = 0; cam.getWorldDirection(fwd);
  for (const b of place.beings) {
    if (b.taken || b.grow < .6) continue; const h = b.a.height; v.set(b.x, h * .5, b.z).sub(cam.position); const d = Math.max(.5, v.length() - h * .25); if (d > range * 1.7) continue;
    const ang = v.angleTo(fwd), lim = Math.max(.19, Math.atan(b.size * .6 / d) * 1.05), k = 1 - ang / lim; if (k <= 0) continue;
    const ok = d <= range, score = k + (ok ? 2 : 0); if (score > best && !hidden(b.x, b.z, h * .4)) { best = score; target.b = b; target.k = k; target.d = d; target.state = ok ? 'ready' : 'far'; }
  }
}
function capture(b) {
  const h = b.a.height, d = Math.max(2, Math.hypot(b.x - P.x, b.z - P.z)); eye.position.copy(cam.position); eye.lookAt(b.x, h * .5, b.z);
  eye.fov = clamp(2 * Math.atan(b.size * .8 / d) * 57.3, 9, 78); eye.aspect = cam.aspect; eye.updateProjectionMatrix();
  const far = scene.fog.far, near = scene.fog.near; hands.group.visible = false; flash.intensity = (1.5 + d * .24) * (place.id === 'frost' ? .3 : 1); scene.fog.far = far * 1.6; scene.fog.near = Math.max(near, d); renderer.render(scene, eye);
  const W = cv.width, H = cv.height, w = Math.min(W, H * 4 / 3), q = w * 3 / 4; shot2d.drawImage(cv, (W - w) / 2, (H - q) / 2, w, q, 0, 0, 288, 216);
  hands.group.visible = true; flash.intensity = 0; scene.fog.far = far; scene.fog.near = near; return shotCv.toDataURL('image/jpeg', .72);
}
// Is scenery (a trunk, a wall) right in front of it? Checked once per photo: middle, top and low part must all be covered.
const ray = new THREE.Raycaster(), hits = [];
function covered(b) {
  const list = []; place.group.traverse(o => { if (o.isMesh && o.visible && !o.material.transparent && o.material.depthWrite) list.push(o); });
  for (const k of [.5, .85, .25]) { v.set(b.x, b.a.height * k, b.z).sub(cam.position); ray.far = Math.max(.5, v.length() - b.size * .35); ray.set(cam.position, v.normalize()); hits.length = 0; if (!ray.intersectObjects(list, false, hits).length) return false; } return true;
}
let shotT = 0;
function shutter() {
  if (!started || moving || ui.panel || place.id === 'lodge' || shotT > 0) return; shotT = .45;
  if (G.bag.length >= cap()) { audio.play('full'); ui.toast('Backpack is full! Sell your photos to Ranger Bob.', 'bad'); return; }
  aim(); hands.snap(); const b = target.state === 'ready' ? target.b : null;
  if (!b) { audio.play('shutter'); audio.play('miss'); ui.miss(); ui.toast(target.state === 'far' ? 'Too far away. Get closer!' : 'Nothing strange in this photo.', 'info'); return; }
  if (covered(b)) { audio.play('shutter'); audio.play('miss'); ui.miss(); ui.toast('Something is in the way. Step to the side!', 'info'); return; }
  const a = b.a, r = RARITY[a.rarity], q = target.k * .55 + (1 - target.d / lv('lens').v) * .6, stars = q > .58 ? 3 : q > .3 ? 2 : 1, price = Math.round(r.pay * D.STAR_PAY[stars] * lv('camera').v * (G.active.lucky > 0 ? 2 : 1)), img = capture(b);
  b.taken = .001; const old = G.album[a.id], isNew = !old; G.album[a.id] = { stars: Math.max(stars, old?.stars || 0), n: (old?.n || 0) + 1, img: !old?.img || stars >= old.stars ? img : old.img };
  if (G.album[a.id].img === img) write(`${KEY}:img:${a.id}`, img);
  G.bag.push({ id: a.id, stars, price, img }); audio.play('shutter'); audio.play('print'); ui.photo({ img, name: a.name, rarity: a.rarity, stars, price, isNew });
  if (isNew) { audio.play('new'); bonus(a.zone); } if (a.rarity !== 'common') audio.play('rare', { rarity: a.rarity });
  if (G.bag.length >= cap()) setTimeout(() => { audio.play('full'); ui.toast('Backpack full! Go back to the lodge and sell.', 'info'); }, 2300);
  saveBag(); save(); push();
}
function bonus(zone) {
  const n = CATALOG[zone].filter(a => G.album[a.id]).length, pay = D.PAGE_BONUS[n], k = zone + n; if (!pay || G.bonus[k]) return; G.bonus[k] = 1; G.coins += pay;
  setTimeout(() => { audio.play('bonus'); ui.toast(`${n} found in ${ZONE[zone].name}! Bonus ${D.fmt(pay)} coins.`, 'good'); }, 2400);
}

// ---------- shop ----------
const deny = text => { audio.play('deny'); ui.toast(text, 'bad'); };
const atLodge = () => started && place.id === 'lodge';
function buyGear(id) {
  if (!atLodge() || !GEAR[id]) return; const nx = GEAR[id].levels[G.levels[id] + 1]; if (!nx) return deny('That is the best one already.'); if (G.coins < nx.cost) return deny(`You need ${D.fmt(nx.cost - G.coins)} more coins.`);
  G.coins -= nx.cost; G.levels[id]++; hands.setLantern(G.levels.lantern); hands.setCamera(G.levels.camera); audio.play('buy'); ui.toast(`You got the ${nx.name}!`, 'good'); save(); push();
}
function buyFlask(id) {
  if (!atLodge() || !FLASKS[id]) return; const f = FLASKS[id]; if (G.flasks[id] >= D.FLASK_MAX) return deny('You can carry 9 of these.'); if (G.coins < f.cost) return deny(`You need ${D.fmt(f.cost - G.coins)} more coins.`);
  G.coins -= f.cost; G.flasks[id]++; audio.play('buy'); save(); push();
}
function sell() {
  if (!atLodge() || !G.bag.length) return; const total = G.bag.reduce((s, p) => s + p.price, 0), count = G.bag.length; G.coins += total; G.bag = []; audio.play('sell', { count }); ui.sold({ count, total }); lodge.l.wave?.(); saveBag(); save(); push();
  tip('album', 'Every new photo stays in your scrapbook.', 1800);
}
function drink(id) {
  if (!started || !G.flasks[id]) return; G.flasks[id]--; G.active[id] = Math.min(600, G.active[id] + FLASKS[id].secs); audio.play('drink'); ui.toast(FLASKS[id].desc, 'good'); save(); push();
}
let prompt = null;
function findPrompt() {
  prompt = null; if (!atLodge() || ui.panel) return; const { bob, book } = place.l;
  if (Math.hypot(P.x - bob.x, P.z - bob.z) < 6.5) prompt = { text: G.bag.length ? 'Sell photos to Ranger Bob' : 'Talk to Ranger Bob', go: 'shop' }; else if (book && Math.hypot(P.x - book.x, P.z - book.z) < 4) prompt = { text: 'Open your scrapbook', go: 'book' };
}
function interact() { if (!prompt || ui.panel) return; if (prompt.go === 'shop') { audio.play('bob'); lodge.l.wave?.(); } ui.open(prompt.go); }

// ---------- ui ----------
const ui = createUI({
  catalog: CATALOG, onShutter: shutter, onInteract: interact, onDrink: drink, onBuyGear: buyGear, onBuyFlask: buyFlask, onSell: sell,
  onStart() { if (started) return; started = true; audio.init(); audio.setMuted(G.muted); audio.music('lodge'); stayAwake(); lodge.l.wave?.(); ui.banner('Ranger Lodge', 'Find proof of the anomalies!', '#ffcf6b'); tip('start', 'Go outside and walk through an archway.', 2600); push(); },
  onMute(b) { G.muted = !!b; audio.setMuted(G.muted); save(); push(); },
  onPanel(name) { audio.play(name ? 'open' : 'close'); keys.clear(); if (name && document.pointerLockElement) document.exitPointerLock(); push(); },
});
const S = { bag: G.bag, album: G.album, levels: G.levels, flasks: G.flasks, active: G.active, arrows: [] };
function push() {
  S.started = started; S.coins = G.coins; S.zone = place?.id || 'lodge'; S.zoneName = S.zone === 'lodge' ? 'Ranger Lodge' : ZONE[S.zone].name; S.bag = G.bag; S.cap = cap(); S.prompt = prompt; S.muted = G.muted; ui.set(S);
}
function arrows() {
  S.arrows = []; if (place.id === 'lodge') return; const gate = place.gates[0];
  if (G.bag.length >= cap() || Math.hypot(P.x - gate.x, P.z - gate.z) > 40) mark(gate.x, 5, gate.z, '#ffffff', true);   // the way home
  if (G.active.owl > 0) for (const b of place.beings) if (!b.taken) mark(b.x, b.a.height * .6, b.z, RARITY[b.a.rarity].color);
}
function mark(px, py, pz, color, home) {
  v.set(px, py, pz).project(cam); let x = v.x, y = v.y; if (v.z > 1) { x = -x; y = -1; const m = Math.abs(x) || .01; if (m < 1) x = x / m; } S.arrows.push({ x: clamp(x * .5 + .5, .03, .97), y: clamp(.5 - y * .5, home ? .16 : .08, home ? .74 : .92), color, home });
}

// ---------- input ----------
const keys = new Set(), look = new Map();   // look: every finger on the picture, so a resting thumb does not block the other
addEventListener('keydown', e => {
  if (e.repeat || !started) return; const typing = e.target instanceof Element && e.target.closest('button,input') && (e.code === 'Space' || e.code === 'Enter'); if (typing && ui.panel) return;
  keys.add(e.code); if (e.code === 'Space') { e.preventDefault(); shutter(); } if (e.code === 'KeyE') interact();
});
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
cv.addEventListener('contextmenu', e => e.preventDefault());
const turn = (dx, dy, k) => { P.yaw -= dx * k; P.pitch = clamp(P.pitch - dy * k, -1.1, 1.1); };
cv.addEventListener('pointerdown', e => {
  if (!started || ui.panel) return;
  if (e.pointerType === 'mouse') { if (document.pointerLockElement === cv) { if (e.button === 0) shutter(); return; } try { cv.requestPointerLock()?.catch?.(() => {}); } catch {} }
  look.set(e.pointerId, { x: e.clientX, y: e.clientY }); try { cv.setPointerCapture(e.pointerId); } catch {}
});
cv.addEventListener('pointermove', e => {
  if (document.pointerLockElement === cv) { turn(e.movementX, e.movementY, .0024); return; } const l = look.get(e.pointerId); if (!l) return;
  if (!ui.panel) turn(e.clientX - l.x, e.clientY - l.y, 3.4 / Math.max(700, innerWidth)); l.x = e.clientX; l.y = e.clientY;
});
for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) cv.addEventListener(n, e => look.delete(e.pointerId));
const stayAwake = () => { if (started && document.visibilityState === 'visible') navigator.wakeLock?.request('screen').catch(() => {}); };
document.addEventListener('visibilitychange', () => { if (!document.hidden && stale()) return location.reload(); stayAwake(); if (document.hidden) save(); }); addEventListener('pagehide', save);

// ---------- loop ----------
let bob = 0;
function placeCam() { cam.position.set(P.x, EYE + Math.abs(Math.sin(bob)) * .09 * Math.min(1, P.speed / 8), P.z); cam.rotation.set(P.pitch, P.yaw, 0); cam.updateMatrixWorld(); }
function walk(dt) {
  let x = ui.stick.x, y = ui.stick.y; const on = (...k) => k.some(c => keys.has(c));
  if (on('KeyD')) x += 1; if (on('KeyA')) x -= 1; if (on('KeyS', 'ArrowDown')) y += 1; if (on('KeyW', 'ArrowUp')) y -= 1; if (on('ArrowLeft')) P.yaw += dt * 2; if (on('ArrowRight')) P.yaw -= dt * 2;
  const n = Math.hypot(x, y); if (n > 1) { x /= n; y /= n; } if (ui.panel || moving || !started) x = y = 0;
  const max = lv('boots').v * (G.active.cocoa > 0 ? 1.6 : 1), s = Math.sin(P.yaw), c = Math.cos(P.yaw), want = Math.hypot(x, y) * max; P.speed += (want - P.speed) * Math.min(1, dt * 10);
  if (want > .05) {
    const k = Math.ceil(want * dt / .4); for (let i = 0; i < k; i++) { P.x += (x * c + y * s) * max * dt / k; P.z += (y * c - x * s) * max * dt / k; pushOut(P, .9); }   // small steps, so fast boots never pass a wall
    for (const b of place.beings) { if (b.taken) continue; const dx = P.x - b.x, dz = P.z - b.z, R = .9 + Math.min(3.5, b.m) * .85, q = dx * dx + dz * dz; if (q < R * R) { const d = Math.sqrt(q) || .001; P.x = b.x + dx / d * R; P.z = b.z + dz / d * R; } } pushOut(P, .9);
  }
  const was = Math.floor(bob / Math.PI); if (P.speed > .4) bob += dt * (3.6 + P.speed * .5); if (Math.floor(bob / Math.PI) !== was) audio.play('step', { zone: place.id });
  if (!moving && started) for (const a of place.gates) { const dx = P.x - a.x, dz = P.z - a.z, lx = dx * Math.cos(a.ry) - dz * Math.sin(a.ry), lz = dx * Math.sin(a.ry) + dz * Math.cos(a.ry); if (Math.abs(lx) < 2.7 && Math.abs(lz) < 1.1) { travel(a.zone); break; } }
}
let up = 0, last = performance.now(), slowT = 0, uiT = 0, saveT = 0;
function step(dt) {
  time += dt; shotT -= dt; walk(dt); placeCam(); place.update?.(dt, time, cam.position); for (const a of place.gates) a.m.update(dt, time);
  if (place.id !== 'lodge') tickBeings(dt); aim(); ui.aim(target.state, target.b ? (G.album[target.b.a.id] ? target.b.a.name : '???') : '', target.k);
  const want = place.id === 'lodge' ? 0 : 1; up += (want - up) * Math.min(1, dt * 3.5); hands.update(dt, time, { speed: P.speed, up: want, aim: target.state === 'ready' ? 1 : 0 });
  const L = lv('lantern').v; lamp.distance = L * 1.5; lamp.intensity = up * (14 + L * .7) * (1 + Math.sin(time * 11) * .025 + Math.sin(time * 5.3) * .035);
  if (started && !ui.panel) for (const k in G.active) if (G.active[k] > 0) { G.active[k] = Math.max(0, G.active[k] - dt); if (!G.active[k]) ui.toast(`${FLASKS[k].name} is finished.`, 'info'); }
  fx.update(dt, cam); audio.update();
  if ((uiT -= dt) <= 0) { uiT = .12; findPrompt(); arrows(); push(); } if (started && (saveT += dt) > 15) { saveT = 0; save(); }
}
function frame(now) {
  requestAnimationFrame(frame); const raw = (now - last) / 1000; last = now; const dt = clamp(raw, 0, .05);
  if (raw < .2 && started && !moving) { slowT = clamp(slowT + (raw > 1 / 40 ? raw : -raw), 0, 3); if (slowT > 2 && ratio > .75) { ratio *= .84; slowT = 0; resize(); } }   // lower the resolution on slow tablets
  step(dt); renderer.render(scene, cam);
}
enter('lodge'); push(); requestAnimationFrame(frame);
watchUpdates({ onReady: go => ui.updateReady(go), isIdle: () => !started, beforeReload: save });
if (DEV) window.__game = { G, P, D, ui, renderer, scene, cam, target, travel, shutter, sell, buyGear, buyFlask, push, spawn, covered, hits, cool() { shotT = 0; }, placeCam, ANOMALY, CATALOG, get place() { return place; }, get ratio() { return ratio; } };
