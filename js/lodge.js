// The lodge clearing: log lodge with Ranger Bob, five archways, campfire, truck, trees.
import * as THREE from 'three';
import { box, ball, rock, cone, cyl, torus, disc, group, at, rng, mat, bake } from './kit.js';
import { ZONES } from './data.js';
import { buildArch, beam, canvasTex, fitText } from './arch.js';

export const LODGE_LOOK = { sky: '#f3b67c', fog: ['#eeb483', 50, 150], hemi: ['#ffe9cc', '#7d7350', 1.75], sun: ['#ffcf8f', 1.7, [-28, 34, 16]] };

const TAU = Math.PI * 2, glow = (c, ei = 1.2) => mat(c, { emissive: c, ei });
const LOG = ['#a8703f', '#9a6436', '#b27a47'], DARK = '#6d4526', WARM = glow('#ffb03c', .75);
const DOOR = [0, -5];
const dummy = new THREE.Object3D();
// Many copies of one baked model. list: [x, z, scale, yaw, tint?]
function scatter(model, list) {
  const src = bake(model).children[0], m = new THREE.InstancedMesh(src.geometry, src.material, list.length), c = new THREE.Color();
  list.forEach((p, i) => { dummy.position.set(p[0], 0, p[1]); dummy.rotation.set(0, p[3], 0); dummy.scale.setScalar(p[2]); dummy.updateMatrix(); m.setMatrixAt(i, dummy.matrix); m.setColorAt(i, c.set(p[4] || '#ffffff')); });
  m.computeBoundingSphere(); return m;
}

// ---- one texture for every sign, the cork board and the map
const RECT = { cork: [0, 0, 512, 340], map: [512, 0, 512, 340], lodge: [0, 340, 1024, 180], sell: [0, 520, 512, 100], book: [512, 520, 512, 100] };
ZONES.forEach((z, i) => { RECT[z.id] = [(i % 2) * 512, 620 + (i / 2 | 0) * 100, 512, 100]; });
function paint(g) {
  const at2 = (k, f) => { const [x, y, w, h] = RECT[k]; g.save(); g.translate(x, y); g.beginPath(); g.rect(0, 0, w, h); g.clip(); f(w, h); g.restore(); };
  const dot = (x, y, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); };
  at2('cork', (w, h) => {
    g.fillStyle = '#c99a63'; g.fillRect(0, 0, w, h); const r = rng(5); for (let i = 0; i < 500; i++) dot(r() * w, r() * h, 1 + r() * 2, r() < .5 ? '#b5854f' : '#dcb27c');
    const P = [[70, 80, -.1], [200, 62, .06], [350, 78, -.05], [452, 92, .1], [92, 232, .08], [246, 212, -.04], [398, 232, .07]], sky = ['#3f5f8a', '#4d7a55', '#6b4d86', '#2f6f7a', '#8a5a3c', '#35406f', '#5a7f9a'];
    P.forEach(([x, y, a], i) => {
      g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = '#00000040'; g.fillRect(-48, -46, 104, 108); g.fillStyle = '#fffaf0'; g.fillRect(-52, -50, 104, 108); g.fillStyle = sky[i]; g.fillRect(-44, -42, 88, 72);
      g.fillStyle = '#12161f'; g.beginPath(); if (i % 3 === 0) g.ellipse(0, 12, 24, 28, 0, 0, TAU); else if (i % 3 === 1) { g.moveTo(-30, 30); g.lineTo(-14, -26); g.lineTo(0, -8); g.lineTo(14, -26); g.lineTo(30, 30); } else g.roundRect(-12, -32, 24, 62, 12); g.fill();
      dot(-7, 0, 5, '#fff27a'); dot(8, 0, 5, '#fff27a'); fitText(g, ['???', 'WOW!', 'big one', 'hm?', 'again!', 'who?', 'shy'][i], 0, 45, 90, 20, '#5a3520', '#fff', 0); g.restore();
    });
    g.strokeStyle = '#e0392f'; g.lineWidth = 4; g.beginPath(); [0, 5, 1, 6, 2, 3, 6, 4, 0].forEach((i, k) => g[k ? 'lineTo' : 'moveTo'](P[i][0], P[i][1] - 44)); g.stroke(); P.forEach(p => { dot(p[0], p[1] - 44, 8, '#ffd23c'); });
    fitText(g, 'PROOF!', 246, 306, 200, 44, '#ffffff');
  });
  at2('map', (w, h) => {
    g.fillStyle = '#efdcae'; g.fillRect(0, 0, w, h); g.strokeStyle = '#8a5f36'; g.lineWidth = 10; g.strokeRect(8, 8, w - 16, h - 16);
    const p = [[86, 210], [140, 96], [256, 74], [372, 96], [426, 210]], c = [256, 236];
    p.forEach((q, i) => { g.setLineDash([12, 9]); g.lineWidth = 5; g.strokeStyle = '#a4502e'; g.beginPath(); g.moveTo(...c); g.lineTo(...q); g.stroke(); g.setLineDash([]); dot(q[0], q[1], 46, '#6b4a2d'); dot(q[0], q[1], 41, ZONES[i].color); g.fillStyle = '#24301f'; for (let k = 0; k < 4; k++) { const x = q[0] - 24 + k * 16, y = q[1] + (k % 2) * 10; g.beginPath(); g.moveTo(x - 9, y + 12); g.lineTo(x, y - 18); g.lineTo(x + 9, y + 12); g.fill(); } });
    g.fillStyle = '#8c3f2c'; g.beginPath(); g.moveTo(206, 232); g.lineTo(256, 190); g.lineTo(306, 232); g.fill(); g.fillStyle = '#b27a47'; g.fillRect(216, 232, 80, 38); fitText(g, 'YOU ARE HERE', 256, 298, 230, 30, '#7a2f1e', '#fff', 0);
  });
  at2('lodge', (w, h) => fitText(g, 'RANGER LODGE', w / 2, h / 2 + 6, w - 60, 150, '#ffe9b0', '#2a180c', .1));
  at2('sell', (w, h) => fitText(g, 'I BUY PHOTOS!', w / 2, h / 2 + 3, w - 40, 72, '#fff3cf', '#2a180c', .1));
  at2('book', (w, h) => fitText(g, 'SCRAPBOOK', w / 2, h / 2 + 3, w - 40, 78, '#fff3cf', '#2a180c', .1));
  ZONES.forEach(z => at2(z.id, (w, h) => fitText(g, z.name, w / 2, h / 2 + 3, w - 40, 72, '#fffbe8', '#24160c', .1)));
}
// Collects flat pictures from the texture into one mesh.
function pictures() {
  const pos = [], uv = [], nor = [], v = new THREE.Vector3(), n = new THREE.Vector3(), o = new THREE.Object3D(); o.rotation.order = 'YXZ';
  return {
    add(k, w, x, y, z, ry = 0, rx = 0, rz = 0) {
      const [a, b, c, d] = RECT[k], h = w * d / c; o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.updateMatrix(); n.set(0, 0, 1).transformDirection(o.matrix);
      for (const [i, j] of [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]) { v.set((i - .5) * w, (j - .5) * h, 0).applyMatrix4(o.matrix); pos.push(v.x, v.y, v.z); nor.push(n.x, n.y, n.z); uv.push((a + i * c) / 1024, 1 - (b + (1 - j) * d) / 1024); }
    },
    mesh() {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      const map = canvasTex(1024, 1024, paint); return new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map, alphaTest: .4, roughness: 1, emissive: '#ffffff', emissiveMap: map, emissiveIntensity: .45 }));
    },
  };
}

function buildBob() {
  const G = '#4f7d46', GD = '#3b6035', SKIN = '#f2b98f', HAIR = '#a3542a', HAT = '#cda566', out = new THREE.Group();
  const body = bake(group(cyl('#5b4630', .62, .66, 1, 0, .5, 0, 10), ball(G, 1.95, 1.9, 1.5, 0, 1.6, 0, 12), cyl(G, .62, .84, .8, 0, 2.2, 0, 12), box('#4a3020', 1.7, .16, 1.36, 0, 1.02, 0), box('#e8c25a', .3, .22, .1, 0, 1.02, .7),
    cone('#fff3dc', .32, .4, 0, 2.5, .34, 4), box('#c9472f', .16, .5, .1, 0, 2.1, .68), box(GD, .42, .36, .1, -.42, 1.95, .66), box(GD, .42, .36, .1, .42, 1.95, .66), rock('#ffd23c', .3, .3, .12, .44, 2.28, .58), ball('#fff3a0', .13, .13, .1, .44, 2.28, .65, 6),
    beam(G, .3, .24, [.85, 2.25, 0], [1.15, 1.75, .5]), beam(G, .24, .2, [1.15, 1.75, .5], [.75, 1.72, 1.15]), ball(SKIN, .42, .32, .42, .68, 1.74, 1.25, 8), ball(GD, .6, .5, .6, .82, 2.3, 0, 8), ball(GD, .6, .5, .6, -.82, 2.3, 0, 8)));
  const face = group(ball(SKIN, 1.3, 1.28, 1.2, 0, .55, 0, 12), ball('#ec9f79', .36, .32, .36, 0, .5, .64, 8), ball(SKIN, .26, .34, .2, -.66, .52, 0, 7), ball(SKIN, .26, .34, .2, .66, .52, 0, 7), ball(HAIR, 1.34, .7, 1.1, 0, .72, -.14, 10));
  for (const s of [-1, 1]) { const m = ball(HAIR, .62, .3, .3, s * .26, .3, .62, 8); m.rotation.z = -s * .35; const tip = cone(HAIR, .12, .32, s * .6, .3, .56, 6); tip.rotation.z = -s * 1.0; const br = box(HAIR, .32, .1, .12, s * .28, .94, .56); br.rotation.z = s * .12; face.add(m, tip, br, ball('#ffffff', .3, .34, .14, s * .27, .68, .53, 9), ball('#2a1a10', .15, .19, .1, s * .25, .68, .6, 8), ball('#ffffff', .05, .06, .04, s * .25 + .04, .73, .65, 5), ball('#ee9276', .26, .18, .1, s * .44, .42, .5, 7)); }
  face.add(ball('#7a2f22', .24, .16, .1, 0, .14, .52, 7));
  face.add(cyl(HAT, 1.12, 1.16, .1, 0, 1.06, 0, 16), cyl('#b88d4e', .7, .72, .16, 0, 1.17, 0, 12), cyl(HAT, .5, .68, .62, 0, 1.5, 0, 12), rock(HAT, .8, .3, .6, 0, 1.82, 0), ball('#ffd23c', .2, .2, .08, 0, 1.24, .7, 6));
  const head = bake(face); head.position.set(0, 2.5, .02);
  const lids = bake(group(ball('#e5a67d', .33, .37, .16, -.27, .68, .55, 8), ball('#e5a67d', .33, .37, .16, .27, .68, .55, 8))); lids.visible = false; head.add(lids);
  const arm = bake(group(beam(G, .28, .23, [0, 0, 0], [-.12, -.62, .12]), beam(G, .23, .2, [-.12, -.62, .12], [-.06, -1.12, .3]), ball(SKIN, .4, .44, .32, -.05, -1.32, .36, 8), ...[-1, 0, 1].map(i => ball(SKIN, .12, .26, .13, -.05 + i * .12, -1.55, .38, 6)), ball(SKIN, .22, .13, .13, .17, -1.28, .38, 6)));
  arm.position.set(-.86, 2.3, .05);
  out.add(body, head, arm); let w = 0, yaw = 0, pitch = 0, raise = 0;
  return {
    group: out, wave() { w = 2.4; },
    update(dt, t, cam) {
      const dx = cam ? cam.x - out.position.x : 0, dz = cam ? cam.z - out.position.z : 5, dist = Math.hypot(dx, dz) || 1, e = 1 - Math.exp(-5 * dt);
      yaw += (Math.max(-1.1, Math.min(1.1, Math.atan2(dx, dz))) - yaw) * e; pitch += (Math.max(-.2, Math.min(.35, (3.1 - (cam ? cam.y : 2.6)) / dist)) - pitch) * e;
      w = Math.max(0, w - dt); raise += ((w > .3 ? 1 : 0) - raise) * (1 - Math.exp(-9 * dt));
      body.scale.set(1 + Math.sin(t * 2) * .008, 1 + Math.sin(t * 2) * .012, 1 + Math.sin(t * 2) * .012);
      head.position.y = 2.5 + Math.sin(t * 2) * .025 + raise * .05; head.rotation.set(pitch, yaw, Math.sin(t * .9) * .05 + raise * Math.sin(t * 7) * .05); lids.visible = t % 3.7 < .13;
      arm.rotation.set(-.35 * (1 - raise), 0, -.12 + Math.sin(t * 2) * .02 - raise * (2.45 + Math.sin(t * 11) * .32));
    },
  };
}

// Goods for the shelves
const camGood = (x, y, z, c, l) => group(box(c, .72, .46, .36, x, y + .23, z), box('#2a2a2e', .28, .14, .3, x, y + .52, z), cyl('#2a2a2e', .18, .18, .24, x + .04, y + .22, z + .26, 9).rotateX(1.57), cyl(l, .12, .12, .05, x + .04, y + .22, z + .39, 9).rotateX(1.57));
const lampGood = (x, y, z, c, l) => group(cyl(c, .24, .26, .12, x, y + .06, z), cyl(l, .17, .17, .42, x, y + .33, z), cyl(c, .1, .25, .16, x, y + .62, z), torus(c, .16, .025, x, y + .75, z, Math.PI));
const packGood = (x, y, z, c, c2) => group(ball(c, .85, 1.05, .6, x, y + .5, z, 9), box(c2, .6, .4, .16, x, y + .33, z + .28), box(c2, .74, .14, .5, x, y + .8, z + .06), box('#f1d27a', .1, .16, .05, x, y + .42, z + .38), torus(c2, .13, .035, x, y + 1.0, z, Math.PI));
const flaskGood = (x, y, z, c) => group(cyl(c, .13, .17, .42, x, y + .21, z, 8), cyl('#e9e3d2', .08, .12, .12, x, y + .48, z, 8), cyl('#8a5a34', .08, .08, .1, x, y + .58, z, 7));
const bootGood = (x, y, z, c) => group(box(c, .24, .5, .28, x, y + .3, z), box(c, .24, .22, .5, x, y + .14, z + .12), box('#2b221a', .27, .07, .54, x, y + .035, z + .12), box(c, .24, .5, .28, x + .32, y + .3, z), box(c, .24, .22, .5, x + .32, y + .14, z + .12), box('#2b221a', .27, .07, .54, x + .32, y + .035, z + .12));

export function buildLodge() {
  const out = new THREE.Group(), colliders = [], boxes = [], pics = pictures(), ticks = [], r = rng(42);
  const wall = (x, z, w, d) => boxes.push({ x, z, w, d }), solid = (x, z, rr) => colliders.push({ x, z, r: rr });

  // ---- arches: left to right as you look out of the door
  const arches = [58, 29, 0, -29, -58].map((deg, i) => { const a = deg * Math.PI / 180, x = Math.sin(a) * 34, z = Math.cos(a) * 34; return { zone: ZONES[i].id, x, z, ry: Math.atan2(DOOR[0] - x, DOOR[1] - z) }; });
  arches.forEach((a, i) => {
    const m = buildArch({ label: ZONES[i].name, color: ZONES[i].color, style: a.zone }); at(m.group, a.x, 0, a.z, a.ry); out.add(m.group); ticks.push(m.update);
    for (const s of [-1, 1]) for (const k of [3.3, 4.6]) solid(a.x + Math.cos(a.ry) * k * s, a.z - Math.sin(a.ry) * k * s, .8);
  });
  const nearPath = (x, z, w) => arches.some(a => { const dx = a.x - DOOR[0], dz = a.z - DOOR[1], l2 = dx * dx + dz * dz, k = Math.max(0, Math.min(1.1, ((x - DOOR[0]) * dx + (z - DOOR[1]) * dz) / l2)); return Math.hypot(x - DOOR[0] - dx * k, z - DOOR[1] - dz * k) < w; });
  const inLodge = (x, z, m) => Math.abs(x) < 13.5 + m && z > -24 - m && z < -1 + m;

  // ---- ground, stone paths
  const ground = group(disc('#7f9a4a', 142, 0, 0, 0, 40)), stones = new THREE.Group();
  for (let i = 0; i < 46; i++) { const a = r() * TAU, d = 8 + r() * 42, x = Math.sin(a) * d, z = Math.cos(a) * d; ground.add(disc(['#8aa653', '#748f42', '#91a957'][i % 3], 2.5 + r() * 4, x, .012 + (i % 6) * .003, z, 9)); }
  for (const a of arches) { const dx = a.x - DOOR[0], dz = a.z - DOOR[1], n = 15, L = Math.hypot(dx, dz), nx = dz / L, nz = -dx / L; for (let i = 0; i <= n; i++) { const k = i / n, w = Math.sin(k * 7 + a.x) * .5 * Math.sin(k * Math.PI); ground.add(disc('#c4a06a', 1.75 + (i % 3) * .2, DOOR[0] + dx * k + nx * w, .036 + (i % 2) * .004, DOOR[1] + dz * k + nz * w, 9)); if (i < 2) continue; for (let j = 0; j < 3; j++) { const o = w + (j - 1) * .95 + (r() - .5) * .5, q = k + (r() - .5) * .04, s = cyl(['#d9cfbb', '#c7bba4', '#b6ab98'][(i + j) % 3], .4 + r() * .22, .5 + r() * .15, .1, DOOR[0] + dx * q + nx * o, .06, DOOR[1] + dz * q + nz * o, 7); s.rotation.y = r() * 6; stones.add(s); } } }
  ground.add(disc('#c4a06a', 4.6, 0, .034, -.5, 14)); out.add(bake(ground), bake(stones));

  // ---- dusk sky with a few clouds
  const dome = new THREE.SphereGeometry(145, 24, 12, 0, TAU, 0, Math.PI * .55), dc = [], c0 = new THREE.Color(), HZ = new THREE.Color('#ffc98a'), MID = new THREE.Color('#ee9a80'), TOP = new THREE.Color('#6f78b4');
  for (let i = 0; i < dome.attributes.position.count; i++) { const h = Math.max(0, dome.attributes.position.getY(i) / 145); if (h < .32) c0.copy(HZ).lerp(MID, h / .32); else c0.copy(MID).lerp(TOP, Math.min(1, (h - .32) / .45)); dc.push(c0.r, c0.g, c0.b); }
  dome.setAttribute('color', new THREE.Float32BufferAttribute(dc, 3)); const sky = new THREE.Mesh(dome, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, fog: false, depthWrite: false, toneMapped: false })); sky.renderOrder = -5; out.add(sky);
  const cl = new THREE.MeshBasicMaterial({ color: '#ffd9b0', fog: false, toneMapped: false, transparent: true, opacity: .75 }), clouds = new THREE.Group();
  for (let i = 0; i < 11; i++) { const a = i / 11 * TAU + r() * .3, h = 34 + r() * 26, d = 112; for (let j = 0; j < 3; j++) { const b = ball(cl, 20 - j * 5, 3.4 - j * .5, 5, (j - 1) * 8, (j % 2) * 1.6, 0, 8), g = group(b); at(g, Math.sin(a) * d, h, Math.cos(a) * d, a); clouds.add(g); } } const cb = bake(clouds); cb.children[0].renderOrder = -4; out.add(cb);

  // ---- soft wall of trees (six sectors, so that unseen ones are skipped)
  const pine = group(cyl('#6a4630', .28, .42, 3, 0, 1.4, 0, 5)), oak = group(cyl('#7a5236', .35, .55, 4.4, 0, 2.2, 0, 6));
  for (let i = 0; i < 4; i++) { const c = cone(['#3d6b45', '#477a4b', '#548a50', '#669a55'][i], 2.5 - i * .5, 3.7, 0, 3.3 + i * 2.1, 0, 7); c.rotation.y = i; pine.add(c); }
  for (let i = 0; i < 5; i++) oak.add(rock(['#5d8f3f', '#6f9f45', '#83ad4c'][i % 3], 4.6 - i * .35, 3.6, 4.4, Math.cos(i * 1.9) * 1.4 * (i < 4), 5.2 + i * .75, Math.sin(i * 1.9) * 1.4 * (i < 4)));
  const P = [[], [], [], [], [], []], O = [[], [], [], [], [], []];
  for (let ring = 0; ring < 6; ring++) { const R = 48.5 + ring * 5.2, n = Math.round(R * 1.15); for (let i = 0; i < n; i++) { const a = (i + r() * .8 + ring * .4) / n * TAU, d = R + (r() - .5) * 3.4, s = Math.min(5, a / TAU * 6 | 0), it = [Math.sin(a) * d, Math.cos(a) * d, .95 + r() * .6 + ring * .07, r() * 6, ['#ffffff', '#e6f2d8', '#ffe6c0', '#d6e6d6'][i % 4]]; (r() < .68 ? P : O)[s].push(it); } }
  P.forEach(l => out.add(scatter(pine, l))); O.forEach(l => out.add(scatter(oak, l)));
  // ---- small plants
  const tuft = group(), flower = group(cyl('#5f8f3a', .03, .04, .5, 0, .25, 0, 4), cone('#6f9f45', .1, .3, .1, .14, 0, 4), rock('#ffffff', .3, .2, .3, 0, .54, 0), ball('#ffd23c', .13, .16, .13, 0, .6, 0, 5)), fern = group();
  for (let i = 0; i < 4; i++) { const c = cone(i % 2 ? '#8fb34f' : '#6d9440', .09, .6 + i * .1, Math.cos(i * 1.7) * .14, .3, Math.sin(i * 1.7) * .14, 4); c.rotation.set(Math.sin(i * 1.7) * .35, 0, -Math.cos(i * 1.7) * .35); tuft.add(c); }
  for (let i = 0; i < 7; i++) { const a = i / 7 * TAU, c = cone(i % 2 ? '#4f8a45' : '#5f9a4a', .2, 1.3, Math.cos(a) * .45, .42, Math.sin(a) * .45, 4); c.rotation.set(Math.sin(a) * 1.05, 0, -Math.cos(a) * 1.05); fern.add(c); }
  const spot = (n, R, f) => { const l = []; let k = 0; while (l.length < n && k++ < n * 6) { const a = r() * TAU, d = Math.sqrt(r()) * R, x = Math.sin(a) * d, z = Math.cos(a) * d; if (!nearPath(x, z, 2.3) && !inLodge(x, z, .4)) l.push(f(x, z)); } return l; };
  out.add(scatter(tuft, spot(420, 50, (x, z) => [x, z, .8 + r() * .8, r() * 6])), scatter(flower, spot(150, 47, (x, z) => [x, z, .8 + r() * .6, r() * 6, ['#ffffff', '#ffb0c8', '#ffd27a', '#b9c8ff', '#ff9a7a'][r() * 5 | 0]])), scatter(fern, spot(70, 50, (x, z) => [x, z, .8 + r() * .7, r() * 6]).filter(p => Math.hypot(p[0], p[1]) > 26)));

  // ---- the lodge shell
  const sh = new THREE.Group(), T = 6.8, PEAK = 12.1, logX = (x0, x1, y, z, c, e = 0) => sh.add(beam(c, .37, .37, [x0 - e, y, z], [x1 + e, y, z], 7));
  for (let i = 0; i < 10; i++) {
    const y = .34 + i * .68, c = LOG[i % 3], c2 = LOG[(i + 1) % 3];
    logX(-12, 12, y, -22, c, .7); if (y < 5.5) { logX(-12, -3.2, y, -6, c, 0); logX(3.2, 12, y, -6, c, 0); sh.add(beam(c, .37, .37, [-12.7, y, -6], [-12, y, -6]), beam(c, .37, .37, [12, y, -6], [12.7, y, -6])); } else logX(-12, 12, y, -6, c, .7);
    for (const s of [-12, 12]) sh.add(beam(c2, .37, .37, [s, y + .3, -22.7], [s, y + .3, -5.3], 7));
  }
  for (const s of [-12, 12]) sh.add(box(DARK, .7, .6, 16.6, s, .2, -14));
  for (let i = 0; i < 8; i++) { const y = T + .34 + i * .66, h = 12.3 * (1 - (y - T) / (PEAK - T)) - .3; if (h > .5) for (const z of [-22, -6]) logX(-h, h, y, z, LOG[(i + 1) % 3]); }
  const slope = Math.atan2(PEAK - T, 12.4), RL = 15.6;
  for (const s of [-1, 1]) {
    const roof = new THREE.Group(); roof.position.set(0, PEAK + .15, -12.4); roof.rotation.z = -s * slope;
    roof.add(box('#a8794a', RL, .18, 22.6, s * RL / 2, 0, 0)); for (let i = 0; i < 9; i++) { const b = box(['#9c4632', '#8a3b2a', '#a9503a'][i % 3], 1.95, .22, 23, s * (.8 + i * 1.72), .22, 0); b.rotation.z = s * .07; roof.add(b); }
    for (let i = 0; i < 6; i++) roof.add(box(DARK, RL - .4, .3, .3, s * RL / 2, -.22, -9.4 + i * 3.9)); sh.add(roof);
  }
  sh.add(beam('#7d3323', .3, .3, [0, PEAK + .5, -24], [0, PEAK + .5, -.8], 6));
  for (const z of [-9.8, -14, -18.2]) sh.add(beam(DARK, .28, .28, [-12, T, z], [12, T, z], 7), beam(DARK, .2, .2, [0, T, z], [0, PEAK, z], 6));
  for (let i = 0; i < 12; i++) sh.add(box(['#b98a55', '#ad7d4a', '#c39560'][i % 3], 1.97, .1, 16, -11 + i * 2, .03, -14)); for (let i = 0; i < 6; i++) sh.add(box(i % 2 ? '#a57a4b' : '#97703f', 25, .1, .72, 0, .02, -5.3 + i * .76));
  // door frame, open doors folded against the front
  for (const s of [-1, 1]) { sh.add(box(DARK, .45, 5.6, 1.1, s * 3.1, 2.8, -6)); const d = group(box('#8c5a30', 2.9, 5.2, .22, 0, 2.65, 0), box(DARK, 2.9, .3, .3, 0, .9, 0), box(DARK, 2.9, .3, .3, 0, 4.4, 0), box(WARM, 1.5, 1.1, .3, 0, 3.4, 0), box(DARK, .14, 1.1, .34, 0, 3.4, 0), ball('#e8c25a', .24, .24, .5, s * 1.1, 2.4, 0, 7)); at(d, s * 4.75, .05, -5.35, 0); sh.add(d); wall(s * 7.6, -6, 9, .9); wall(s * 12, -14, .9, 17); }
  sh.add(box(DARK, 6.7, .5, 1.1, 0, 5.65, -6)); wall(0, -22, 25, .9);
  // windows (seen from both sides)
  const win = (x, y, z, ry, w = 2.6, h = 2.2) => { const g = group(box(WARM, w, h, .82), box(DARK, w + .5, .26, 1.0, 0, h / 2 + .1, 0), box(DARK, w + .7, .26, 1.2, 0, -h / 2 - .1, 0), box(DARK, .26, h + .4, 1.0, -w / 2 - .1, 0, 0), box(DARK, .26, h + .4, 1.0, w / 2 + .1, 0, 0), box(DARK, .13, h, .92), box(DARK, w, .13, .92)); at(g, x, y, z, ry); sh.add(g); };
  for (const s of [-1, 1]) { win(s * 9.1, 3.3, -6, 0); win(s * 12, 3.5, -10, Math.PI / 2); win(s * 12, 3.5, -18, Math.PI / 2); }
  win(0, 9.2, -6, 0, 1.6, 1.3);
  // porch: posts, rail, lamps, rocking chair, sign
  for (const x of [-11.6, -4.4, 4.4, 11.6]) { sh.add(beam('#8c5a30', .32, .3, [x, 0, -1.9], [x, PEAK - Math.abs(x) * .427 - .4, -1.9], 7)); solid(x, -1.9, .4); }
  for (const s of [-1, 1]) { for (const y of [.7, 1.5]) sh.add(beam('#a8703f', .12, .12, [s * 4.4, y, -1.9], [s * 11.6, y, -1.9], 6)); for (let i = 0; i < 6; i++) sh.add(box('#97703f', .12, 1.1, .12, s * (5.4 + i * 1.05), .95, -1.9)); wall(s * 8, -1.9, 7.2, .4); sh.add(box('#33291f', .1, .8, .1, s * 3.9, 6.2, -5.1), box(WARM, .4, .55, .4, s * 3.9, 5.6, -5.1), box('#33291f', .55, .12, .55, s * 3.9, 5.94, -5.1), box('#33291f', .5, .1, .5, s * 3.9, 5.28, -5.1)); }
  sh.add(box('#5a3820', 9.2, 1.9, .3, 0, 7.55, -1.7), box('#8a5a30', 8.8, 1.55, .36, 0, 7.55, -1.7)); pics.add('lodge', 8.5, 0, 7.55, -1.5); for (const x of [-3.6, 3.6]) sh.add(beam('#33291f', .05, .05, [x, 8.4, -1.7], [x, 10.3, -1.7], 4));
  const chair = group(box('#a8703f', 1.3, .14, 1.2, 0, .95, 0), box('#a8703f', 1.3, 1.5, .14, 0, 1.7, -.6), box('#c9472f', 1.1, .16, 1, 0, 1.08, 0)); for (const s of [-1, 1]) chair.add(box(DARK, .12, .95, .12, s * .6, .5, .5), box(DARK, .12, .95, .12, s * .6, .5, -.5), torus(DARK, 1.1, .07, s * .6, 1.12, 0, 1.6).rotateY(1.57).rotateZ(-2.36), box(DARK, .14, .1, 1.2, s * .65, 1.5, 0)); at(chair, 9, .1, -4, .4); sh.add(chair); solid(9, -4, .9);
  sh.add(cyl('#8a5f36', .55, .5, 1.1, -9.5, .55, -4.2, 9), torus('#4a4a4a', .55, .05, -9.5, .9, -4.2).rotateX(1.57), rock('#6f9f45', 1.3, .9, 1.3, -9.5, 1.4, -4.2), ball('#ff9a7a', .35, .3, .35, -9.2, 1.8, -3.9, 6), ball('#ffd27a', .35, .3, .35, -9.8, 1.8, -4.1, 6)); solid(-9.5, -4.2, .8);
  // chimney and fireplace
  const FX = -8.5, FZ = -20.9; for (let i = 0; i < 13; i++) for (let j = 0; j < 4; j++) { const y = .5 + i * 1.02; if (y < 3 && (j === 1 || j === 2)) continue; const b = rock(['#a39a8c', '#8d857a', '#b5ac9b', '#99897a'][(i * 3 + j) % 4], 1.5, 1.35, y < 6 ? 2.2 : 1.8, FX - 1.65 + j * 1.1, y, FZ - (y > 6 ? .1 : 0)); b.rotation.y = (i + j) * .8; sh.add(b); }
  sh.add(box('#8d857a', 3.9, 14, 1, FX, 7, FZ - .5), box('#2a211c', 2.2, 2.9, .3, FX, 1.5, FZ + .06), box(DARK, 5, .35, 1.7, FX, 3.55, FZ + .75), box('#8d857a', 4.6, .24, 1.5, FX, .12, FZ + 1.4), box('#6f675e', 4.3, .5, 2.4, FX, 13.9, FZ - .3)); wall(FX, FZ + .3, 4.6, 2.4);
  for (const i of [-1, 1]) sh.add(beam(DARK, .16, .16, [FX - .8, .35 + (i > 0) * .15, FZ + .7 + i * .2], [FX + .8, .35 + (i < 0) * .15, FZ + .7 - i * .2], 6)); sh.add(lampGood(FX - 1.7, 3.72, FZ + .8, '#c9472f', WARM), flaskGood(FX + 1.8, 3.72, FZ + .8, '#6fe3c1'), ball('#f1e4c3', .6, .6, .2, FX, 4.1, FZ + .8, 10), torus(DARK, .3, .05, FX, 4.1, FZ + .88));
  // rugs, armchair, dog
  ['#8c3f2c', '#e8c98a', '#4f7d46', '#e8c98a', '#c9572f'].forEach((c, i) => sh.add(cyl(c, 3.6 - i * .68, 3.6 - i * .68, .04, 0, .09 + i * .012, -12.4, 20)));
  sh.add(cyl('#5b7fa3', 2.2, 2.2, .04, FX + .3, .09, -17.4, 16), cyl('#e8dcc0', 1.7, 1.7, .05, FX + .3, .1, -17.4, 16));
  const arm = group(box('#4f7d46', 1.9, .7, 1.7, 0, .65, 0), box('#5c8c50', 1.9, 1.9, .5, 0, 1.4, -.8), box('#5c8c50', .45, 1.1, 1.8, -.95, .9, 0), box('#5c8c50', .45, 1.1, 1.8, .95, .9, 0), box('#e8c98a', .9, .7, .25, .1, 1.3, -.45)); at(arm, -9.7, .05, -13, 2.7); sh.add(arm); solid(-9.7, -13, 1.3);
  // counter
  sh.add(box('#8c5a30', 9.8, 1.5, 1.2, 0, .78, -17.6), box('#c99a63', 10.3, .2, 1.7, 0, 1.6, -17.6)); for (const s of [-1, 1]) sh.add(box('#8c5a30', .9, 1.5, 3.6, s * 4.7, .78, -19.8), box('#c99a63', 1.2, .2, 4, s * 4.7, 1.6, -19.8)); for (let i = 0; i < 9; i++) sh.add(box(i % 2 ? '#a06a3c' : '#94602f', .98, 1.2, .1, -4.32 + i * 1.08, .78, -16.96));
  wall(0, -19.4, 10.6, 5.1); sh.add(box('#5a3820', 4.3, .92, .12, 0, .85, -16.88)); pics.add('sell', 4.1, 0, .85, -16.8);
  sh.add(box('#c9472f', 1, .5, .8, 3.3, 1.95, -17.7), box('#a53624', 1, .5, .2, 3.3, 2.35, -17.95), box(glow('#b7ff9d', .8), .6, .22, .1, 3.3, 2.4, -17.83), cyl('#e8c25a', .05, .24, .18, 2.1, 1.79, -17.2, 9)); // till, bell
  for (let i = 0; i < 4; i++) { const p = box(i % 2 ? '#fffaf0' : '#efe2c4', .62, .03, .74, -1.9, 1.73 + i * .035, -17.4); p.rotation.y = i * .3; sh.add(p); } sh.add(box('#3f5f8a', .46, .02, .46, -1.9, 1.865, -17.45).rotateY(.9)); sh.add(flaskGood(-3.1, 1.7, -17.6, '#ff8a5c'), flaskGood(-3.6, 1.7, -17.4, '#6fe3c1'), flaskGood(-4.1, 1.7, -17.6, '#ffd23c'));
  // shelves behind Bob
  sh.add(box('#7d4f2b', 10, 5.6, .14, 0, 3.6, -21.55)); for (const y of [2.2, 3.55, 4.9]) sh.add(box('#c08a50', 10, .16, 1, 0, y, -21.1)); for (const x of [-5, -1.7, 1.7, 5]) sh.add(box(DARK, .18, 5.6, 1, x, 3.6, -21.1)); sh.add(box(DARK, 10.4, .24, 1.1, 0, 6.35, -21.1));
  const SZ = -21, warm2 = glow('#8ff0ff', 1); [['#9a6a3e', '#a9e4ff'], ['#3f8fe0', '#a9e4ff'], ['#5e7a42', '#cfe8a0']].forEach((c, i) => sh.add(camGood(-4.4 + i * 1.05, 4.98, SZ, c[0], c[1]))); [['#c98a1c', '#8ff0ff'], ['#8a5cd6', '#66f5ff'], ['#e9e3d2', '#ff9a7a']].forEach((c, i) => sh.add(camGood(2.35 + i * 1.0, 4.98, SZ, c[0], c[1])));
  ['#d8402f', '#e0a53a', '#54407e', '#4f7d46'].forEach((c, i) => sh.add(lampGood(-4.5 + i * .8, 3.63, SZ, c, i === 2 ? warm2 : WARM))); [['#c9572f', '#e8c98a'], ['#4f7d46', '#c99a63'], ['#3f6fa8', '#f1e4c3']].forEach((c, i) => sh.add(packGood(2.3 + i * 1.05, 3.6, SZ, c[0], c[1])));
  ['#ff8a5c', '#6fe3c1', '#ffd23c', '#ff8a5c', '#6fe3c1', '#ffd23c'].forEach((c, i) => sh.add(flaskGood(-4.5 + i * .48, 2.28, SZ, c))); ['#8a5a34', '#e2b23a', '#c9472f'].forEach((c, i) => sh.add(bootGood(2.1 + i * 1.0, 2.28, SZ, c))); ['#e0a53a', '#d8402f'].forEach((c, i) => sh.add(lampGood(-.9 + i * 1.8, 4.98, SZ, c, WARM))); sh.add(packGood(0, 4.98, SZ, '#7d4f9a', '#ffd23c'));
  // cork board, map
  sh.add(box(DARK, 5.0, 3.5, .2, 8.6, 4.3, -21.45)); pics.add('cork', 4.7, 8.6, 4.3, -21.33); sh.add(box(DARK, .2, 3.5, 5, -11.55, 3.7, -14)); pics.add('map', 4.7, -11.43, 3.7, -14, Math.PI / 2);
  // scrapbook on its stand
  const BX = 6.9, BZ = -16.6; sh.add(cyl('#7d4f2b', .55, .75, .3, BX, .2, BZ, 8), beam('#8c5a30', .24, .2, [BX, .2, BZ], [BX, 1.6, BZ], 8)); const bk = group(box('#8c5a30', 2.1, .14, 1.4, 0, 0, 0), box('#8c5a30', 2.1, .24, .12, 0, .12, .68), box('#8a2f3a', 1.96, .1, 1.24, 0, .12, 0));
  for (const s of [-1, 1]) { const p = box('#fbf0d2', .9, .16, 1.12, s * .46, .22, 0); p.rotation.z = s * .1; bk.add(p); for (let i = 0; i < 2; i++) { const q = group(box('#ffffff', .4, .02, .4), box(['#3f5f8a', '#6b4d86', '#4d9a75', '#c9572f'][i + s + 1], .32, .03, .26, 0, 0, -.03)); q.position.set(s * (.46 + (i ? .1 : -.1)), .325 + (i ? .01 : -.01), -.26 + i * .52); q.rotation.set(0, (i - .5) * .5, s * .1); bk.add(q); } } bk.add(box(glow('#ff5470', .8), .1, .02, 1.5, .02, .34, .1));
  at(bk, BX, 1.72, BZ, -.45); bk.rotation.order = 'YXZ'; bk.rotation.x = .5; sh.add(bk); solid(BX, BZ, .9);
  { const a = -.45, sx = BX + Math.sin(a) * .82, sz = BZ + Math.cos(a) * .82; const s = box('#5a3820', 1.9, .42, .08, sx, 1.02, sz); s.rotation.y = a; sh.add(s); pics.add('book', 1.8, sx + Math.sin(a) * .06, 1.02, sz + Math.cos(a) * .06, a); }
  // right side: bench, barrel, plant, hooks
  sh.add(box('#a8703f', 1.2, .2, 4, 10.7, 1.1, -10.6), box(DARK, 1, 1, .2, 10.7, .55, -9), box(DARK, 1, 1, .2, 10.7, .55, -12.2), box('#c9572f', 1, .3, 1, 10.7, 1.32, -9.5), box('#5b7fa3', 1, .3, 1, 10.7, 1.32, -11.6)); wall(10.8, -10.6, 1.4, 4.2);
  sh.add(cyl('#8a5f36', .6, .6, 1.5, 10.8, .8, -20.6, 9), torus('#4a4a4a', .62, .05, 10.8, .5, -20.6).rotateX(1.57), torus('#4a4a4a', .62, .05, 10.8, 1.2, -20.6).rotateX(1.57), beam('#c08a50', .05, .05, [10.6, 1, -20.6], [10.3, 3.2, -20.9], 5), beam('#c08a50', .05, .05, [11, 1, -20.5], [11.2, 3.4, -20.7], 5)); solid(10.8, -20.6, .8);
  sh.add(cyl('#c9572f', .55, .4, .8, -10.8, .45, -7.6, 8), ...[0, 1, 2, 3, 4, 5].map(i => { const c = cone(i % 2 ? '#5f9a4a' : '#4f8a45', .3, 2, -10.8 + Math.cos(i) * .4, 1.7, -7.6 + Math.sin(i) * .4, 4); c.rotation.set(Math.sin(i) * .4, 0, -Math.cos(i) * .4); return c; })); solid(-10.8, -7.6, .8);
  for (const x of [-7, -3.5, 3.5, 7]) sh.add(beam('#33291f', .03, .03, [x, T, -14], [x, 5.9, -14], 4), box('#33291f', .5, .1, .5, x, 5.9, -14), box(WARM, .36, .5, .36, x, 5.6, -14), box('#33291f', .44, .08, .44, x, 5.32, -14)); // hanging lamps
  for (let i = 0; i < 17; i++) { const x = -11 + i * 1.375; sh.add(ball(WARM, .2, .26, .2, x, 6.1 - Math.sin((i % 4) / 4 * Math.PI) * .3, -9.8, 5)); }
  out.add(bake(sh));

  // ---- yard: campfire, truck, signpost, table, woodpile
  const yd = new THREE.Group(), CX = 6.9, CZ = 20;
  for (let i = 0; i < 9; i++) yd.add(rock(i % 2 ? '#a39a8c' : '#8d857a', .7, .5, .6, CX + Math.cos(i / 9 * TAU) * 1.15, .2, CZ + Math.sin(i / 9 * TAU) * 1.15)); for (let i = 0; i < 4; i++) { const a = i * 1.57 + .4; yd.add(beam(DARK, .14, .14, [CX + Math.cos(a) * .8, .1, CZ + Math.sin(a) * .8], [CX - Math.cos(a) * .1, .75, CZ - Math.sin(a) * .1], 6)); } yd.add(disc('#5b4a38', 1.5, CX, .05, CZ, 12)); solid(CX, CZ, 1.3);
  for (const a of [.5, 2.6, 4.7]) { const x = CX + Math.cos(a) * 2.9, z = CZ + Math.sin(a) * 2.9, l = beam('#8c5a30', .42, .42, [x - Math.sin(a) * 1, .42, z + Math.cos(a) * 1], [x + Math.sin(a) * 1, .42, z - Math.cos(a) * 1], 8); yd.add(l); solid(x, z, .8); }
  // signpost with one arrow per arch
  const SX = -12.2, SZ2 = 11; yd.add(beam('#8c5a30', .22, .18, [SX, 0, SZ2], [SX, 5.6, SZ2], 7), cone('#9c4632', .4, .5, SX, 5.8, SZ2, 6)); solid(SX, SZ2, .5);
  arches.forEach((a, i) => { const y = 4.95 - i * .68, left = a.x > SX, tilt = (i - 2) * .16, g = group(box(ZONES[i].color, 2.9, .56, .14, 0, 0, 0), box('#5a3820', 3.04, .66, .1, 0, 0, 0)), t = cyl(ZONES[i].color, .47, .47, .14, left ? -1.5 : 1.5, 0, 0, 4); t.rotation.x = 1.57; g.add(t); const cx = SX + (left ? -.7 : .7); at(g, cx, y, SZ2 - .55, tilt); yd.add(g); pics.add(a.zone, 2.7, cx - Math.sin(tilt) * .09, y, SZ2 - .55 - Math.cos(tilt) * .09, tilt + Math.PI); });
  // ranger truck
  const tk = group(box('#4f7d46', 6.6, 1, 2.9, 0, 1.25, 0), box('#f1e4c3', 6.64, .26, 2.94, 0, 1.3, 0), box('#4f7d46', 2.4, 1.5, 2.6, .5, 2.4, 0), box('#f1e4c3', 2.6, .16, 2.8, .5, 3.2, 0), box('#a9d8e8', 2.44, .85, 2.3, .5, 2.5, 0), box('#a9d8e8', 1.9, .85, 2.64, .5, 2.5, 0), box('#4f7d46', .16, .9, 2.66, .5, 2.5, 0), box('#4f7d46', 1.6, .3, 2.7, 2.4, 1.85, 0), box('#3b6035', 2.5, .6, .16, -2, 2, 1.36), box('#3b6035', 2.5, .6, .16, -2, 2, -1.36), box('#3b6035', .16, .6, 2.8, -3.2, 2, 0), box('#c99a63', 1, .9, 1, -2.3, 2.2, .5), box('#a8703f', .9, .7, .9, -1.6, 2.1, -.6), box('#d9dde2', .3, .4, 3, 3.4, .95, 0), box('#2a2a2e', .1, .6, 1.4, 3.32, 1.5, 0), box(WARM, .16, .4, .45, 3.32, 1.5, 1.05), box(WARM, .16, .4, .45, 3.32, 1.5, -1.05), box(glow('#ff9d3b', 1), 1.2, .22, .4, .5, 3.4, 0));
  for (const x of [-2.1, 2.2]) for (const z of [-1.4, 1.4]) tk.add(cyl('#2a2622', .72, .72, .5, x, .72, z, 12).rotateX(1.57), cyl('#d9dde2', .34, .34, .56, x, .72, z, 8).rotateX(1.57)); for (const z of [-1.5, 1.5]) tk.add(ball('#ffd23c', .6, .6, .08, .5, 1.45, z, 8)); at(tk, -20.5, 0, -3, -.55); yd.add(tk); for (const k of [-2.2, 0, 2.2]) solid(-20.5 + Math.cos(.55) * k, -3 + Math.sin(.55) * k, 1.9);
  const pt = group(box('#b27a47', 4, .18, 1.7, 0, 1.6, 0), box('#a8703f', 4, .16, .7, 0, .9, 1.6), box('#a8703f', 4, .16, .7, 0, .9, -1.6), cyl('#e8553f', .5, .3, .35, -.8, 1.87, 0, 9), ball('#ffd27a', .3, .3, .3, -.9, 2.1, .1, 6), ball('#7fc25b', .3, .3, .3, -.65, 2.1, -.1, 6), camGood(.9, 1.69, .1, '#3f8fe0', '#a9e4ff')); for (const x of [-1.5, 1.5]) for (const s of [-1, 1]) pt.add(beam(DARK, .1, .1, [x, 1.55, s * .3], [x, 0, s * 1.4], 5)); at(pt, 20.5, 0, -2.5, .5); yd.add(pt); solid(19.6, -2, 1.7); solid(21.4, -3, 1.7);
  for (let j = 0; j < 4; j++) for (let i = 0; i < 6 - j; i++) yd.add(cyl(LOG[(i + j) % 3], .4, .4, 2, 14.6, .4 + j * .68, -19.6 + i * .8 + j * .4, 7).rotateZ(1.57), cyl('#e2bd86', .32, .32, 2.06, 14.6, .4 + j * .68, -19.6 + i * .8 + j * .4, 7).rotateZ(1.57)); wall(14.6, -17.6, 2.2, 5.2);
  for (const [x, z, s] of [[-14, 14, 1.2], [27, 5, 1.5], [-28, 5, 1.3], [12.5, 30, 1.1], [-24, -20, 1.7], [24, -22, 1.6], [-9, 26, 1]]) { if (nearPath(x, z, 3)) continue; yd.add(rock('#a39a8c', 2.2 * s, 1.5 * s, 1.9 * s, x, .5 * s, z), rock('#8d857a', 1.2 * s, .9 * s, 1.1 * s, x + 1.3 * s, .3 * s, z + .5 * s), rock('#7fa34a', 1.4 * s, .4 * s, 1.2 * s, x, 1.18 * s, z)); solid(x, z, 1.3 * s); }
  out.add(bake(yd), pics.mesh());

  // ---- living parts
  const flameA = mat('#ff5a10', { emissive: '#ff5206', ei: .8 }), flameB = mat('#ffb52a', { emissive: '#ffae1a', ei: .8 });
  const fires = [[FX, .5, FZ + .75, .85], [CX, .3, CZ, 1.15]].map(([x, y, z, s], i) => { const f = bake(group(cone(flameA, .5, 1.5, 0, .75, 0, 6), cone(flameA, .32, 1, -.42, .5, .1, 5), cone(flameA, .32, 1.1, .42, .5, -.05, 5), cone(flameB, .3, .95, .05, .5, .32, 5), cone(flameB, .18, .6, -.35, .32, .32, 5), cone(flameB, .18, .55, .4, .3, .28, 5))); at(f, x, y, z, i ? 0 : 0, s); f.userData.s = s; out.add(f); return f; });
  const fur = '#c98a4e', dog = bake(group(ball(fur, 1.5, .75, 1.2, 0, .36, 0, 10), ball('#f4e2c0', .7, .45, .6, -.1, .3, .4, 8), ball(fur, .72, .56, .6, .55, .34, .5, 9), ball('#f4e2c0', .42, .28, .36, .78, .24, .72, 7), ball('#2a1a10', .14, .12, .12, .9, .3, .88, 6), ball('#8a5a30', .22, .42, .16, .32, .36, .75, 7), ball('#8a5a30', .22, .42, .16, .78, .5, .28, 7), torus(fur, .55, .12, -.2, .24, .2, 2.4).rotateX(1.57), box('#c9472f', .16, .3, .5, .3, .36, .38))); at(dog, FX + .5, .13, -17.4, .2, 1.15); out.add(dog); solid(FX + .5, -17.4, 1);
  const bob = buildBob(); bob.group.position.set(0, 0, -19.3); out.add(bob.group);
  const smoke = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.6, 1), mat('#fff4e6', { opacity: .55 }), 8); smoke.frustumCulled = false; out.add(smoke);
  const FN = 46, fp = new Float32Array(FN * 3), fs = Array.from({ length: FN }, () => { let x, z; do { const a = r() * TAU, d = 14 + r() * 30; x = Math.sin(a) * d; z = Math.cos(a) * d; } while (inLodge(x, z, 3)); return [x, 1 + r() * 3.5, z, r() * 6]; }), fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.BufferAttribute(fp, 3));
  const flies = new THREE.Points(fg, new THREE.PointsMaterial({ color: '#fff27a', size: .17, transparent: true, opacity: .95, toneMapped: false })); flies.frustumCulled = false; out.add(flies);
  const fireL = new THREE.PointLight('#ff9440', 24, 13, 1.5), lampL = new THREE.PointLight('#ffcc80', 30, 24, 1.3); fireL.position.set(FX, 2, FZ + 2.4); lampL.position.set(0, 5.6, -13.6); out.add(fireL, lampL);

  return {
    group: out, colliders, boxes, arches, bob: { x: 0, z: -19.3 }, book: { x: BX, z: BZ }, spawn: { x: 0, z: -9.6, yaw: 0 }, radius: 45, wave: bob.wave,
    update(dt, t, cam) {
      for (let i = 0; i < ticks.length; i++) ticks[i](dt, t);
      bob.update(dt, t, cam); const fl = Math.sin(t * 11) * .5 + Math.sin(t * 17.3) * .3;
      for (let i = 0; i < 2; i++) { const f = fires[i], s = f.userData.s; f.scale.set(s * (1 + Math.sin(t * 9 + i) * .07), s * (1 + fl * .16 + Math.sin(t * 7 + i * 2) * .08), s); f.rotation.y = Math.sin(t * 3 + i) * .15; }
      fireL.intensity = 24 + fl * 4; dog.scale.y = 1.15 * (1 + Math.sin(t * 1.7) * .035);
      for (let i = 0; i < 8; i++) { const k = (t * .11 + i / 8) % 1; dummy.position.set(FX + Math.sin(t * .5 + i) * .3 + k * 3.2, 14.4 + k * 8, FZ - .3); dummy.rotation.set(i, t * .2 + i, 0); dummy.scale.setScalar((.5 + k * 2) * Math.min(1, (1 - k) * 3)); dummy.updateMatrix(); smoke.setMatrixAt(i, dummy.matrix); } smoke.instanceMatrix.needsUpdate = true;
      for (let i = 0; i < FN; i++) { const f = fs[i]; fp[i * 3] = f[0] + Math.sin(t * .5 + f[3]) * 1.6; fp[i * 3 + 1] = f[1] + Math.sin(t * .9 + f[3] * 2) * .6; fp[i * 3 + 2] = f[2] + Math.cos(t * .4 + f[3]) * 1.6; } fg.attributes.position.needsUpdate = true;
    },
  };
}
