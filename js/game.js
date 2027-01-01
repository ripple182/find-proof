// Main loop: walking, zones, anomalies, photos, shop, save.
import * as THREE from 'three';
import * as D from './data.js';
import { PACKS, ANOMALY, CATALOG } from './zones/index.js';
import { buildArch } from './arch.js';
import { buildStairs, openBunker } from './bunker.js';
import lodgePack from './lodge.js';
import { buildHands } from './hands.js';
import { createUI } from './ui.js';
import { audio } from './audio.js';
import { createEngine } from './engine.js';
import { watchUpdates } from './update.js';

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
  const b = read(KEY + ':bag'); if (Array.isArray(b)) for (const p of b) if (p?.price > 0) { if (ANOMALY[p.id]) G.bag.push(p); else G.coins += p.price; }   // photos of anomalies that no longer exist are paid out
  try { for (const k of Object.keys(localStorage)) if (k.startsWith(KEY + ':img:') && !ANOMALY[k.slice(KEY.length + 5)]) localStorage.removeItem(k); } catch {}
}
// Two windows can be open (browser tab and installed app): only the newest one may write the save.
const me = Math.random(); write(KEY + ':owner', me); const stale = () => { const o = read(KEY + ':owner'); return o !== null && o !== me; };
const save = () => !stale() && write(KEY, { coins: G.coins, levels: G.levels, flasks: G.flasks, active: G.active, bonus: G.bonus, tips: G.tips, muted: G.muted, album: Object.fromEntries(Object.entries(G.album).map(([k, a]) => [k, { stars: a.stars, n: a.n }])) });
// If storage is full the photos in the bag are kept without their pictures.
const saveBag = () => stale() || write(KEY + ':bag', G.bag) || write(KEY + ':bag', G.bag.map(({ img, ...p }) => p));
const lv = k => GEAR[k].levels[G.levels[k]], cap = () => lv('backpack').v;

// ---------- stage ----------
const cv = $('c'), isTouch = matchMedia('(pointer: coarse)').matches;
const E = createEngine(cv, { tier: isTouch ? 1 : 2 }), { renderer, scene, cam } = E; cam.rotation.order = 'YXZ';
const hands = buildHands(E); cam.add(hands.group); hands.setLantern(G.levels.lantern); hands.setCamera(G.levels.camera);
const loadBox = document.createElement('div'); loadBox.id = 'loading'; loadBox.innerHTML = '<b></b><i><u></u></i>'; document.body.append(loadBox);
const loading = (text, k = 0) => { loadBox.classList.toggle('on', text !== null); if (text !== null) { loadBox.firstChild.textContent = text; loadBox.querySelector('u').style.width = Math.round(k * 100) + '%'; } };

// ---------- places ----------
lodgePack.sound = (n, o) => audio.play(n, o);
const P = { x: 0, z: 0, yaw: 0, pitch: 0, walk: 0, speed: 0 };
let place = null, lodge = null, started = false, moving = false, time = 0, dive = null;   // moving: walking through an arch. dive: on the stairs of the bunker
const POST = 3;   // half the arch width, where its posts stand
const archCircles = (x, z, ry) => [-1, 1].map(s => ({ x: x + Math.cos(ry) * POST * s, z: z - Math.sin(ry) * POST * s, r: .75 }));
const gates = list => list.map(a => { const m = (a.stairs ? buildStairs : buildArch)(E, { label: a.zone === 'lodge' ? 'Ranger Lodge' : ZONE[a.zone].name, style: a.zone }); m.group.position.set(a.x, E.height(a.x, a.z), a.z); m.group.rotation.y = a.ry; return { ...a, m }; });
// Loads and builds a place. Everything of the old one is thrown away first: tablets have little memory.
async function enter(id, from) {
  dive = null; if (id === 'rooms') openBunker();   // whoever was below finds the door open
  if (place) { place.beings.forEach(b => { scene.remove(b.g); b.c.dispose?.(); }); place.gates.forEach(a => a.m.dispose?.()); place.l.bunker?.dispose(); scene.remove(place.group); place.group.traverse(o => { if (o.isMesh && !o.isInstancedMesh && !o.geometry.userData.shared) o.geometry.dispose(); }); E.clearZone(); }
  const isLodge = id === 'lodge', pack = isLodge ? lodgePack : PACKS[id], name = isLodge ? 'Ranger Lodge' : ZONE[id].name; loading(name, .05);
  await E.ready; await E.loadEnv(pack.env || []); loading(name, .35);
  let first = []; if (isLodge) await E.loadCreatures(['ranger-bob']); else { first = firstOnes(id); await E.loadCreatures(first.map(a => a.id), (n, all) => loading(name, .35 + n / all * .55)); }
  E.setLook({ ...pack.look, exposure: (pack.look.exposure || 1) * (isLodge ? 1.2 : 1.4) }); if (pack.look.ground) { E.ground(pack.look.ground); await E.ready; } const b = pack.build(E), g = new THREE.Group(), list = gates(isLodge ? b.arches : [{ zone: 'lodge', x: 0, z: 76, ry: Math.PI, stairs: (pack.home || pack.look.home) === 'stairs' }]); if (b.group) g.add(b.group); list.forEach(a => g.add(a.m.group)); scene.add(g);
  place = { id, l: b, group: g, gates: list, radius: isLodge ? 45 : ZONE_R - 1, circles: [...(b.circles || []), ...list.flatMap(a => a.stairs ? [] : archCircles(a.x, a.z, a.ry))], boxes: [...(b.boxes || []), ...list.flatMap(a => (a.m.boxes || []).map(q => ({ x: a.x + Math.cos(a.ry) * q.lx + Math.sin(a.ry) * q.lz, z: a.z - Math.sin(a.ry) * q.lx + Math.cos(a.ry) * q.lz, w: q.w, d: q.d, ry: a.ry + (q.a || 0) })))], indoor: !!pack.look.indoor, update: b.update, beings: [], spawnT: 0 };
  if (isLodge) {
    lodge = place; const a = from && list.find(g => g.zone === from), s = b.spawn;
    if (from === 'rooms') { const q = b.bunker.at(0, 4.6); P.x = q.x; P.z = q.z; P.yaw = b.bunker.ry + Math.PI; }   // out of the bunker, the clearing ahead
    else if (a) { const dx = -a.x, dz = -a.z, d = Math.hypot(dx, dz); P.x = a.x + dx / d * 5; P.z = a.z + dz / d * 5; P.yaw = Math.atan2(P.x, P.z + 6); } else { P.x = s.x; P.z = s.z; P.yaw = s.yaw || 0; }
  } else { P.x = 0; P.z = 68; P.yaw = 0; first.forEach((a, i) => spawn(i === 0, a)); const rest = PACKS[id].anomalies.filter(a => !E.has(a.id)).map(a => a.id); setTimeout(() => place.id === id && E.loadCreatures(rest), 4000); }
  P.pitch = 0; P.speed = 0; E.lantern.on = !isLodge; E.lantern.near = 99; audio.music(id); placeCam(); E.update(.016, time, cam.position); renderer.compile(scene, cam); E.render(); loading(null);
}
function travel(id) {
  if (moving) return; moving = true; const from = place.id; audio.play(from === 'rooms' ? 'climb' : 'enter'); ui.close(); ui.fade(true);
  setTimeout(async () => {
    try { await enter(id, from); } catch (e) { console.error(e); loading(null); } last = performance.now(); push(); ui.fade(false); setTimeout(() => { moving = false; }, 250);
    if (id === 'lodge') { ui.banner('Ranger Lodge', G.bag.length ? 'Sell your photos to Ranger Bob' : 'You are safe here', '#d9b36a'); place.l.wave?.(); }
    else { ui.banner(ZONE[id].name, (id === 'rooms' ? 'You entered ' : 'You entered the ') + ZONE[id].name, ZONE[id].color); tip('zone', 'Something is out there. Take its photo.', 3200); }
    save();
  }, 400);
}
const tip = (k, text, wait = 0) => { if (G.tips[k]) return; G.tips[k] = 1; setTimeout(() => ui.toast(text, 'info'), wait); };

// ---------- anomalies ----------
function pick(zone = place.id, alive = new Set(place.beings.map(b => b.a.id)), loaded = true) {
  const luck = lv('lantern').luck, all = PACKS[zone].anomalies, list = all.filter(a => !alive.has(a.id) && (!loaded || E.has(a.id))); if (!list.length) return null;
  const w = list.map(a => RARITY[a.rarity].weight * (a.rarity === 'common' ? 1 : luck) / all.filter(b => b.rarity === a.rarity).length * (G.album[a.id] ? 1 : 2.5));
  let r = Math.random() * w.reduce((s, v) => s + v, 0); for (let i = 0; i < list.length; i++) if ((r -= w[i]) <= 0) return list[i]; return list[0];
}
const ALIVE = () => E.tier ? D.ALIVE : 12, firstOnes = zone => { const ids = new Set(), out = []; for (let i = 0; i < ALIVE(); i++) { const a = pick(zone, ids, false); if (a) { ids.add(a.id); out.push(a); } } return out; };
const inBox = (b, dx, dz) => b.ry ? [dx * Math.cos(b.ry) - dz * Math.sin(b.ry), dx * Math.sin(b.ry) + dz * Math.cos(b.ry)] : [dx, dz];   // boxes may be turned by ry
const blocked = (x, z, m) => place.circles.some(c => (c.x - x) ** 2 + (c.z - z) ** 2 < (c.r + m) ** 2) || place.boxes.some(b => { const [dx, dz] = inBox(b, x - b.x, z - b.z); return Math.abs(dx) < b.w / 2 + m && Math.abs(dz) < b.d / 2 + m; });
function spawn(near, a = pick()) {
  if (!a) return; const c = E.creature(a.id); if (!c) return; const wide = Math.min(10, a.wide || a.height * .6), m = Math.max(.8 + a.height * .22, wide * .45), size = Math.max(a.height, wide * .7); let x = 0, z = 0;
  for (let i = 0; i < 80; i++) {
    if (near && i < 50) { x = rand(-9, 9); z = rand(42, 52); } else { const q = rand(0, 6.283), d = Math.sqrt(Math.random()) * (ZONE_R - 9); x = Math.cos(q) * d; z = Math.sin(q) * d; }
    if (Math.hypot(x, z - 70) < 14 || Math.hypot(x - P.x, z - P.z) < 18 || (place.beings.some(b => Math.hypot(b.x - x, b.z - z) < 11) && i < 60)) continue;
    if (!blocked(x, z, m)) break;
  }
  const g = new THREE.Group(); g.add(c.group); g.position.set(x, E.height(x, z), z); g.rotation.y = Math.atan2(P.x - x, P.z - z) + rand(-.5, .5); scene.add(g);
  place.beings.push({ a, c, g, seen: 0, x, z, m, size, dir: rand(0, 6.283), wait: rand(0, 3), t: rand(0, 20), taken: 0, grow: 0 });
}
function pushOut(o, r) {
  for (const c of place.circles) { const dx = o.x - c.x, dz = o.z - c.z, R = c.r + r, q = dx * dx + dz * dz; if (q < R * R) { const d = Math.sqrt(q) || .001; o.x = c.x + dx / d * R; o.z = c.z + dz / d * R; } }
  for (const b of place.boxes) { const [dx, dz] = inBox(b, o.x - b.x, o.z - b.z), px = b.w / 2 + r - Math.abs(dx), pz = b.d / 2 + r - Math.abs(dz); if (px > 0 && pz > 0) { const a = px < pz ? (dx < 0 ? -px : px) : 0, c = px < pz ? 0 : (dz < 0 ? -pz : pz); if (b.ry) { o.x += a * Math.cos(b.ry) + c * Math.sin(b.ry); o.z += c * Math.cos(b.ry) - a * Math.sin(b.ry); } else { o.x += a; o.z += c; } } }
  const d = Math.hypot(o.x, o.z), max = place.radius - r; if (d > max) { o.x *= max / d; o.z *= max / d; return true; } return false;
}
const move = { moving: false, near: 0 };
function tickBeings(dt) {
  const L = place.beings; let close = 99;
  for (let i = L.length - 1; i >= 0; i--) {
    const b = L[i], a = b.a, dx = P.x - b.x, dz = P.z - b.z, d = Math.hypot(dx, dz); b.t += dt; b.grow = Math.min(1, b.grow + dt * 2); let go = 0;
    if (b.taken) {   // it is gone the moment the lantern flickers
      b.taken += dt; if (b.taken > 2.2) { dark = .35; if (b.taken > 2.35) { scene.remove(b.g); b.c.dispose?.(); L.splice(i, 1); place.spawnT = Math.max(place.spawnT, 3); continue; } }
    } else if (a.move !== 'still' && !ui.panel) {
      const sp = a.speed || 2;
      if (a.move === 'shy' && d < 11) { b.dir = Math.atan2(-dx, -dz) + Math.sin(b.t) * .5; go = Math.min(5.5, sp + 2); b.wait = 0; }
      else if (d < 7) go = 0;
      else if ((b.wait -= dt) <= 0) { go = sp; if (b.wait < -4) { b.wait = rand(1.5, 5); b.dir = rand(0, 6.283); } }
      if (go) { b.x += Math.sin(b.dir) * go * dt; b.z += Math.cos(b.dir) * go * dt; const ox = b.x, oz = b.z; if (pushOut(b, b.m) || Math.hypot(b.x, b.z - 70) < 9) b.dir = Math.atan2(-b.x, -b.z) + rand(-.6, .6); else if (Math.abs(ox - b.x) + Math.abs(oz - b.z) > .001) b.dir += dt * 2.5; b.g.position.set(b.x, E.height(b.x, b.z), b.z); }
    }
    const face = go ? b.dir : d < 26 && a.kind !== 'thing' ? Math.atan2(dx, dz) : null; if (face !== null) b.g.rotation.y += wrap(face - b.g.rotation.y) * Math.min(1, dt * (go ? 3 : 1.4));
    b.g.visible = d < (place.indoor ? 55 : 75);
    if (b.g.visible) { move.moving = go > 0; move.near = clamp(1 - (d - 5) / 10, 0, 1); const behind = d > 9 && dx * Math.sin(P.yaw) + dz * Math.cos(P.yaw) < -2, n = behind ? 8 : d > 40 ? 4 : d > 18 ? 2 : 1; b.late = (b.late || 0) + dt; b.n = (b.n || 0) + 1; if (b.c.rest = b.n % n !== 0) ; else { b.c.update(b.late, b.t, move); b.late = 0; } }
    if (!b.taken) close = Math.min(close, d);
  }
  if (L.length < ALIVE()) { place.spawnT -= dt; if (place.spawnT <= 0) { place.spawnT = 1.5; spawn(false); } }
  if (close < 20 && (nearT -= dt) <= 0) { audio.play('near'); nearT = rand(5, 9); }
}
let nearT = 3, dark = 0;

// ---------- photos ----------
const v = new THREE.Vector3(), fwd = new THREE.Vector3(), eye = new THREE.PerspectiveCamera(40, 4 / 3, .08, 260); eye.rotation.order = 'YXZ';
// How far is the first wall (a box at least `thick` thick) from the player in this direction?
function ray(ux, uz, thick = 0) {
  let best = 99; for (const b of place.boxes) { if (Math.min(b.w, b.d) < thick) continue; const [ox, oz] = inBox(b, P.x - b.x, P.z - b.z), [vx, vz] = inBox(b, ux, uz), q = (o, v, h) => Math.abs(v) < 1e-6 ? (Math.abs(o) < h ? [-99, 99] : [99, -99]) : [(-h * Math.sign(v) - o) / v, (h * Math.sign(v) - o) / v], [a, c] = q(ox, vx, b.w / 2), [e, f] = q(oz, vz, b.d / 2), t0 = Math.max(a, e), t1 = Math.min(c, f); if (t0 < t1 && t1 > 0) best = Math.min(best, Math.max(0, t0)); }
  return best;
}
// Is something big between the player and x,z?
function hidden(x, z, own) {
  const dx = x - P.x, dz = z - P.z, len = Math.hypot(dx, dz) || 1, ux = dx / len, uz = dz / len;
  for (const c of place.circles) { if (c.low || c.r < 2) continue; const cx = c.x - P.x, cz = c.z - P.z, k = cx * ux + cz * uz; if (k > 0 && k < len - own && Math.abs(cx * uz - cz * ux) < c.r * .75) return true; }
  if (place.indoor) return ray(ux, uz, .6) < len - own;   // thinner ones are tables and rails: you see over them
  for (const b of place.boxes) if (Math.min(b.w, b.d) >= .6) for (let i = 1; i < 10; i++) { const k = i / 10 * (len - own); if (Math.abs(P.x + ux * k - b.x) < b.w / 2 && Math.abs(P.z + uz * k - b.z) < b.d / 2) return true; }
  return false;
}
const target = { b: null, k: 0, d: 0, state: 'off' };
function aim() {
  target.b = null; target.k = 0; target.state = place.id === 'lodge' || ui.panel || !started ? 'off' : 'none'; if (target.state === 'off') return;
  const range = lv('lens').v; let best = 0; cam.getWorldDirection(fwd);
  for (const b of place.beings) {
    if (b.taken || b.grow < .6) continue; const h = b.a.height; v.set(b.x, b.g.position.y + h * .5, b.z).sub(cam.position); const d = Math.max(.5, v.length() - h * .25); if (d > range * 1.7) continue;
    const ang = v.angleTo(fwd), lim = Math.max(.19, Math.atan(b.size * .6 / d) * 1.05), k = 1 - ang / lim; if (k <= 0) continue;
    const ok = d <= range, score = k + (ok ? 2 : 0); if (score > best && !hidden(b.x, b.z, h * .4)) { best = score; target.b = b; target.k = k; target.d = d; target.state = ok ? 'ready' : 'far'; }
  }
}
function capture(b) {
  const d = Math.max(2, Math.hypot(b.x - P.x, b.z - P.z)); eye.position.copy(cam.position); eye.lookAt(b.x, b.g.position.y + b.a.height * .5, b.z); eye.fov = clamp(2 * Math.atan(b.size * .78 / d) * 57.3, 9, 78); eye.updateProjectionMatrix(); eye.updateMatrixWorld();
  return E.photo(eye, 320, 240, { flash: 1.05, clear: .4, hide: [hands.group] }).toDataURL('image/jpeg', .74);
}
// Is a trunk or rock right in front of it? True when one covers more than 60% of its width.
function covered(b) {
  const dx = b.x - P.x, dz = b.z - P.z, len = Math.hypot(dx, dz) || 1, ux = dx / len, uz = dz / len, half = Math.max(.35, Math.min(b.a.wide || b.a.height * .5, b.a.height * 1.5) * .4) / len;
  for (const c of place.circles) { if (c.low) continue; const cx = c.x - P.x, cz = c.z - P.z, k = cx * ux + cz * uz; if (k < .5 || k > len - .6) continue; const mid = (cx * uz - cz * ux) / k, w = c.r * .8 / k, lap = Math.min(half, mid + w) - Math.max(-half, mid - w); if (lap > half * 1.2) return true; } return !!place.indoor && hidden(b.x, b.z, b.a.height * .4);
}
let shotT = 0;
function shutter() {
  if (!started || !place || moving || ui.panel || place.id === 'lodge' || shotT > 0) return; shotT = .45;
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
  const n = CATALOG[zone].filter(a => G.album[a.id]).length, pay = D.PAGE_BONUS[n], k = 'r-' + zone + n; if (!pay || G.bonus[k]) return; G.bonus[k] = 1; G.coins += pay;
  setTimeout(() => { audio.play('bonus'); ui.toast(`${n} found in ${ZONE[zone].name}! Bonus ${D.fmt(pay)} coins.`, 'good'); }, 2400);
}

// ---------- shop ----------
const deny = text => { audio.play('deny'); ui.toast(text, 'bad'); };
const atLodge = () => started && place?.id === 'lodge';
function buyGear(id) {
  if (!atLodge() || !GEAR[id]) return; const nx = GEAR[id].levels[G.levels[id] + 1]; if (!nx) return deny('That is the best one already.'); if (G.coins < nx.cost) return deny(`You need ${D.fmt(nx.cost - G.coins)} more coins.`);
  G.coins -= nx.cost; G.levels[id]++; hands.setLantern(G.levels.lantern); hands.setCamera(G.levels.camera); audio.play('buy'); ui.toast(`You got the ${nx.name}!`, 'good'); save(); push();
}
function buyFlask(id) {
  if (!atLodge() || !FLASKS[id]) return; const f = FLASKS[id]; if (G.flasks[id] >= D.FLASK_MAX) return deny('You can carry 9 of these.'); if (G.coins < f.cost) return deny(`You need ${D.fmt(f.cost - G.coins)} more coins.`);
  G.coins -= f.cost; G.flasks[id]++; audio.play('buy'); save(); push();
}
function sell() {
  if (!atLodge() || !G.bag.length) return; const total = G.bag.reduce((s, p) => s + p.price, 0), count = G.bag.length; G.coins += total; G.bag = []; audio.play('sell', { count }); ui.sold({ count, total }); place.l.wave?.(); saveBag(); save(); push();
  tip('album', 'Every new photo stays in your scrapbook.', 1800);
}
function drink(id) {
  if (!started || !G.flasks[id]) return; G.flasks[id]--; G.active[id] = Math.min(600, G.active[id] + FLASKS[id].secs); audio.play('drink'); ui.toast(FLASKS[id].desc, 'good'); save(); push();
}
let prompt = null;
function findPrompt() {
  prompt = null; if (!atLodge() || ui.panel) return; const { bob, book, bunker } = place.l;
  if (Math.hypot(P.x - bob.x, P.z - bob.z) < 6.5) prompt = { text: G.bag.length ? 'Sell photos to Ranger Bob' : 'Talk to Ranger Bob', go: 'shop' }; else if (book && Math.hypot(P.x - book.x, P.z - book.z) < 4) prompt = { text: 'Open your scrapbook', go: 'book' };
  else if (bunker?.state === 'shut') { const [x, z] = bunker.local(P.x, P.z); if (z > 0 && Math.hypot(x, z) < 5.2) prompt = { text: 'Turn the red wheel', go: 'wheel' }; }
}
function interact() { if (!prompt || ui.panel || dive || moving) return; if (prompt.go === 'wheel') { place.l.bunker.turn(); return; } if (prompt.go === 'shop') { audio.play('bob'); place.l.wave?.(); } ui.open(prompt.go); }

// ---------- ui ----------
const ui = createUI({
  catalog: CATALOG, onShutter: shutter, onInteract: interact, onDrink: drink, onBuyGear: buyGear, onBuyFlask: buyFlask, onSell: sell,
  onStart() { if (started) return; started = true; audio.init(); audio.setMuted(G.muted); audio.music('lodge'); stayAwake(); place?.l.wave?.(); ui.banner('Ranger Lodge', 'Find proof of the anomalies!', '#ffcf6b'); tip('start', 'Go outside. Walk through an archway, or open the bunker.', 2600); push(); },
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
  v.set(px, py + E.height(px, pz), pz).project(cam); let x = v.x, y = v.y; if (v.z > 1) { x = -x; y = -1; const m = Math.abs(x) || .01; if (m < 1) x = x / m; } S.arrows.push({ x: clamp(x * .5 + .5, .03, .97), y: clamp(.5 - y * .5, home ? .16 : .08, home ? .74 : .92), color, home });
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
function placeCam() { cam.position.set(P.x, E.height(P.x, P.z) + EYE + Math.abs(Math.sin(bob)) * .09 * Math.min(1, P.speed / 8), P.z); cam.rotation.set(P.pitch, P.yaw, 0); cam.updateMatrixWorld(); }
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
  if (!moving && started) for (const a of place.gates) { const dx = P.x - a.x, dz = P.z - a.z, lx = dx * Math.cos(a.ry) - dz * Math.sin(a.ry), lz = dx * Math.sin(a.ry) + dz * Math.cos(a.ry); if (a.stairs ? Math.abs(lx) < 1.4 && lz < .35 && lz > -2 : Math.abs(lx) < 2.7 && Math.abs(lz) < 1.1) { travel(a.zone); break; } }
}
// Down the stairs of the bunker: the camera follows the steps, then the zone below loads.
const DIVE = 2.5;
function startDive() { const [, z] = place.l.bunker.local(P.x, P.z); dive = { t: 0, from: z, x: P.x, z: P.z, yaw: P.yaw, pitch: P.pitch, n: 0 }; keys.clear(); ui.aim('off'); S.prompt = prompt = null; push(); }
function tickDive(dt) {
  const B = place.l.bunker, d = dive; d.t += dt; const k = clamp(d.t / DIVE, 0, 1), e = k * k * (1.6 - .6 * k), q = B.ride(e, d.from), m = clamp(d.t / .7, 0, 1), s = m * m * (3 - 2 * m), step = Math.floor((d.from - q.lz) / .88);   // two treads to a step
  P.x = d.x + (q.x - d.x) * Math.max(s, .0001); P.z = q.z + (d.z - q.z) * (1 - s) * (1 - s); P.yaw = d.yaw + wrap(B.ry - d.yaw) * s; P.pitch = d.pitch + (-.56 * (1 - .8 * clamp((k - .55) / .45, 0, 1)) - d.pitch) * s; P.speed = 6;
  const f = (d.from - q.lz) / .88, bump = Math.abs(Math.sin(f * Math.PI)) * .1; cam.position.set(P.x, q.y + EYE + bump, P.z); cam.rotation.set(P.pitch, P.yaw, Math.sin(f * Math.PI) * .012); cam.updateMatrixWorld(); if (step !== d.n) { d.n = step; audio.play('stairs', { k }); }
  place.update?.(dt, time, cam.position); hands.update(dt, time, { speed: 0, up: 0, aim: 0 }); audio.update(); if (d.t > DIVE - .45 && !moving) travel('rooms');
}
let up = 0, last = performance.now(), uiT = 0, saveT = 0;
function step(dt) {
  time += dt; if (!place) return; if (dive) return tickDive(dt); if (moving) return; shotT -= dt; walk(dt); placeCam(); place.update?.(dt, time, cam.position);
  const B = place.l.bunker; if (B) { B.hold(prompt?.go === 'wheel' && !ui.panel && (keys.has('KeyE') || ui.holding)); if (B.state === 'swing') { pushOut(P, .9); placeCam(); } else if (B.state === 'open' && B.inside(P.x, P.z)) return startDive(); }
  if (place.indoor) E.lantern.near = Math.min(ray(-Math.sin(P.yaw), -Math.cos(P.yaw)), 1.6 + ray(Math.cos(P.yaw), -Math.sin(P.yaw)), 1.6 + ray(-Math.cos(P.yaw), Math.sin(P.yaw))); for (const a of place.gates) a.m.update(dt, time);
  if (place.id !== 'lodge') tickBeings(dt); aim(); ui.aim(target.state, target.b ? (G.album[target.b.a.id] ? target.b.a.name : '???') : '', target.k);
  const want = place.id === 'lodge' ? 0 : 1; up += (want - up) * Math.min(1, dt * 3.5); hands.update(dt, time, { speed: P.speed, up: want, aim: target.state === 'ready' ? 1 : 0 });
  dark = Math.max(0, dark - dt); E.lantern.range = Math.min(36, 5 + lv('lantern').v * .72); E.lantern.power = dark > 0 ? (Math.sin(time * 70) > .6 ? .5 : .04) : 1.45;
  if (started && !ui.panel) for (const k in G.active) if (G.active[k] > 0) { G.active[k] = Math.max(0, G.active[k] - dt); if (!G.active[k]) ui.toast(`${FLASKS[k].name} is finished.`, 'info'); }
  audio.update();
  if ((uiT -= dt) <= 0) { uiT = .12; findPrompt(); arrows(); push(); } if (started && (saveT += dt) > 15) { saveT = 0; save(); }
}
function frame(now) {
  requestAnimationFrame(frame); const raw = (now - last) / 1000; last = now; const dt = clamp(raw, 0, .05);
  step(dt); if (place && !loadBox.classList.contains('on')) { E.update(dt, time, cam.position); E.render(); }
}
push(); requestAnimationFrame(frame); await enter('lodge'); push();
watchUpdates({ onReady: go => ui.updateReady(go), isIdle: () => !started, beforeReload: save });
if (DEV) window.__game = { get dive() { return dive; }, G, P, D, E, ui, renderer, scene, cam, target, travel, shutter, sell, buyGear, buyFlask, push, spawn, covered, cool() { shotT = 0; }, placeCam, ANOMALY, CATALOG, get place() { return place; }, get moving() { return moving; } };
