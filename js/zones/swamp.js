// Misty Swamp: scenery and its 30 anomalies.
import * as THREE from 'three';
import { mat, box, ball, rock, cone, cyl, torus, disc, group, at, rng, bake } from '../kit.js';
const PI = Math.PI, sin = Math.sin, cos = Math.cos, abs = Math.abs;
// Glow material: dark base, so that the glow keeps its colour in bright light.
const GL = (c, ei = .8) => mat('#' + new THREE.Color(c).multiplyScalar(.22).getHexString(), { emissive: c, ei });
const R = (o, x = 0, y = 0, z = 0) => { o.rotation.set(x, y, z); return o; };
const UP = new THREE.Vector3(0, 1, 0), V = new THREE.Vector3();
// Tapered stick from point a to point b.
const seg = (c, a, b, r0, r1 = r0, n = 6) => { V.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]); const l = V.length(), m = cyl(c, r1, r0, l, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, n); m.quaternion.setFromUnitVectors(UP, V.normalize()); return m; };
// Bendy tube through points, with round joints.
const tube = (c, pts, r0, r1 = r0, n = 7) => { const g = group(), k = pts.length - 1; for (let i = 0; i < k; i++) { const a = r0 + (r1 - r0) * i / k, b = r0 + (r1 - r0) * (i + 1) / k; g.add(seg(c, pts[i], pts[i + 1], a, b, n), ball(c, b * 2, b * 2, b * 2, ...pts[i + 1], 7)); } return g; };

/* ---------- scenery ---------- */
const look = { sky: '#5fa99b', fog: ['#5fa99b', 22, 108], hemi: ['#d2fff0', '#7da592', 1.9], sun: ['#e0fff2', 1.5, [-30, 60, 35]] };
const POOLS = [[0, -6, 12], [-42, 30, 10], [38, -38, 9], [-20, -52, 7], [60, -4, 7], [-62, -2, 7], [24, 34, 6], [-22, 54, 6], [30, -64, 6], [-18, 16, 4]];
const PATHS = [
  [[0, 66], [5, 52], [-5, 38], [3, 24], [0, 13]],
  [[0, 13], [13, 7], [17, -6], [12, -19], [0, -24], [-12, -19], [-17, -6], [-12, 7], [0, 13]],
  [[13, 7], [26, 14], [38, 14], [46, 22]],
  [[-5, 38], [-18, 34], [-29, 37], [-40, 45]],
  [[-17, -6], [-30, -10], [-38, -22], [-48, -28]],
  [[12, -19], [24, -22], [30, -28], [48, -30]],
  [[0, -24], [-4, -36], [6, -46], [4, -54]],
];
const BLOCK = [[46, 26, 8], [-50, -32, 9], [4, -61, 7], [14, 50, 5], [-36, -2, 4]];

function mangrove(r, s, green) {
  const g = group(), bark = ['#5b4a3c', '#66523f', '#4e4538'][r() * 3 | 0], n = 5, lean = (r() - .5) * 2.4, l2 = (r() - .5) * 2.4;
  const a = [0, 2, 0], b = [lean, 4.6, l2 * .4], c = [lean * .2, 7.4, l2], d = [lean * .9, 9.4, l2 * 1.6];
  for (let i = 0; i < n; i++) { const q = i / n * 6.28 + r(), k = 1.3 + r() * .7; g.add(seg(bark, [cos(q) * k, 0, sin(q) * k], [cos(q) * k * .7, 1.3, sin(q) * k * .7], .13, .18, 5), seg(bark, [cos(q) * k * .7, 1.3, sin(q) * k * .7], [0, 2.5, 0], .18, .28, 5)); }
  g.add(seg(bark, a, b, .55, .45, 6), seg(bark, b, c, .46, .34, 6), seg(bark, c, d, .34, .2, 5));
  for (let i = 0; i < 4; i++) {
    const q = i * 1.57 + r(), k = i ? 2.2 + r() * 1.2 : .3, x = d[0] + cos(q) * k, z = d[2] + sin(q) * k, y = 8.6 + r() * 1.8;
    if (i) g.add(seg(bark, c, [x, y, z], .2, .1, 4));
    g.add(rock(green[i % green.length], 4.2 + r() * 1.6, 1.9 + r(), 4 + r() * 1.6, x, y + .4, z));
    for (let j = 0; j < 3; j++) { const w = r() * 6.28, h = 1.6 + r() * 2.6; g.add(R(cone(j % 2 ? '#8fb98a' : '#a3c795', .22 + r() * .14, h, x + cos(w) * 1.5, y - h / 2 + .1, z + sin(w) * 1.5, 4), PI, 0, 0)); }
  }
  g.scale.setScalar(s); return g;
}
function buildScenery() {
  const root = group(), r = rng(41), colliders = [], boxes = [], chunks = {}, glow = group(), flat = group();
  const add = (o, x = o.position.x, z = o.position.z) => { const far = Math.hypot(x, z) > 50, n = far ? 8 : 5, k = (far ? 'f' : 'n') + Math.floor((Math.atan2(z, x) + PI) / 6.2832 * n * .9999); (chunks[k] ||= group()).add(o); return o; };
  const teal = GL('#5ff0d0', .9), warm = GL('#ffc56a', .9), pink = GL('#ff9be0', .7), lime = GL('#c8ff6a', .8);
  const curves = PATHS.map(p => new THREE.CatmullRomCurve3(p.map(q => new THREE.Vector3(q[0], 0, q[1]))));
  const walk = curves.flatMap(c => c.getSpacedPoints(Math.ceil(c.getLength() / 1.15)).map((p, i) => ({ x: p.x, z: p.z, i, a: 0 })));
  { let k = 0; for (const c of curves) { const n = Math.ceil(c.getLength() / 1.15); for (let i = 0; i <= n; i++) { const t = c.getTangentAt(i / n); walk[k++].a = Math.atan2(t.x, t.z); } } }
  const free = (x, z, m, pm = 2.6 + m) => Math.hypot(x, z - 70) > 9 + m && Math.hypot(x, z - 76) > 8 + m && !POOLS.some(p => Math.hypot(x - p[0], z - p[1]) < p[2] + m) && !BLOCK.some(p => Math.hypot(x - p[0], z - p[1]) < p[2] + m) && !walk.some(p => Math.hypot(x - p.x, z - p.z) < pm);
  // Ground with soft colour patches
  { const g = new THREE.RingGeometry(0, 145, 72, 46).rotateX(-PI / 2), p = g.attributes.position, c = new Float32Array(p.count * 3), A = new THREE.Color('#4f8055'), B = new THREE.Color('#6e9a58'), D = new THREE.Color('#3f6b58'), q = new THREE.Color();
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), n = sin(x * .11 + 1) * cos(z * .13) + sin(x * .05 - z * .07) * .7; q.copy(A).lerp(n > 0 ? B : D, Math.min(1, abs(n))); q.toArray(c, i * 3); }
    g.setAttribute('color', new THREE.BufferAttribute(c, 3)); root.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 }))); }
  // Dark pools with lily pads
  const water = mat('#1c4f48', { rough: .35, emissive: '#12403a', ei: .5 }), pad = (x, z, s) => { const a = r() * 6; flat.add(R(at(cyl(r() < .5 ? '#7cc45a' : '#5dab52', s, s, .08, 0, 0, 0, 9), x, .08 + r() * .06, z, 0, 1), 0, a, 0)); flat.children.at(-1).scale.set(s, .08, s); if (r() < .3) for (let i = 0; i < 5; i++) flat.add(R(ball(i % 2 ? '#ffd3ea' : '#ff9fcf', .16, .5, .3, x + cos(i * 1.26) * .22, .34, z + sin(i * 1.26) * .22, 5), sin(i * 1.26) * .6, 0, -cos(i * 1.26) * .6)); };
  POOLS.forEach(([x, z, s], i) => {
    for (let k = 0; k < 4; k++) { const a = k * 1.57 + i, d = k ? s * .22 : 0, q = k ? s * .82 : s; flat.add(disc('#38543f', q + .9, x + cos(a) * d, .03, z + sin(a) * d, 24), disc(water, q, x + cos(a) * d, .06, z + sin(a) * d, 24)); }
    colliders.push({ x, z, r: s * .86, low: true });
    for (let k = 0; k < s * 1.6; k++) { const a = r() * 6.28, d = s * (.35 + r() * .6); pad(x + cos(a) * d, z + sin(a) * d, .5 + r() * .7); }
    for (let k = 0; k < s * 2.2; k++) { const a = r() * 6.28, d = s * (.96 + r() * .14), h = 1.6 + r() * 1.8, X = x + cos(a) * d, Z = z + sin(a) * d; if (walk.some(p => Math.hypot(X - p.x, Z - p.z) < 2.6)) continue; add(seg('#6d9a4c', [X, 0, Z], [X + r() * .3, h, Z + r() * .3], .05, .04, 3), X, Z); add(cyl('#7a4b2c', .12, .12, .6, X + .15, h, Z + .15, 5), X, Z); }
  });
  for (let k = 0; k < 26; k++) { const a = r() * 6.28, d = 20 + r() * 56, x = cos(a) * d, z = sin(a) * d, s = 1 + r() * 1.6; if (free(x, z, s, s + 2)) { flat.add(disc('#3b5a43', s + .4, x, .03, z, 12), disc(water, s, x, .06, z, 12)); pad(x, z, .5); } }
  // Boardwalk
  walk.forEach((p, i) => {
    const b = box(['#a98659', '#987650', '#b59365'][i % 3], 3.5 + r() * .5, .14, .95, 0, 0, 0); b.position.set(p.x, .1, p.z); b.rotation.set(0, p.a + (r() - .5) * .1, 0); add(b);
    if (p.i % 7 === 3) for (const s of [-1, 1]) { const x = p.x + cos(p.a) * 2 * s, z = p.z - sin(p.a) * 2 * s; if (walk.some(q => Math.hypot(x - q.x, z - q.z) < 1.5)) continue; add(cyl('#6f5438', .13, .16, 1.1, x, .55, z, 5)); if (p.i % 14 === 3 && s > 0) { glow.add(ball(warm, .42, .5, .42, x, 1.38, z, 6)); add(cone('#54402d', .32, .25, x, 1.75, z, 5)); } }
  });
  // Trees
  const green = [['#3f7f5a', '#4c9163', '#35704f'], ['#4a8a55', '#5a9c58', '#3b7650']];
  let n = 0; for (let k = 0; k < 900 && n < 62; k++) { const a = r() * 6.28, d = 14 + r() * 64, x = cos(a) * d, z = sin(a) * d, s = .75 + r() * .5; if (!free(x, z, 1.6, 4.4) || colliders.some(c => c.t && Math.hypot(c.x - x, c.z - z) < 7)) continue; add(at(mangrove(r, 1, green[n % 2]), x, 0, z, r() * 6, s)); colliders.push({ x, z, r: 1.5 * s, t: 1 }); n++; }
  for (let k = 0; k < 120; k++) { const a = k / 120 * 6.28 + r() * .04, d = 85 + (k % 3) * 8 + r() * 5; add(at(mangrove(r, 1, green[k % 2]), cos(a) * d, 0, sin(a) * d, r() * 6, 1.1 + r() * .6)); }
  for (let k = 0; k < 90; k++) { const a = k / 90 * 6.28, d = 88 + r() * 5 + (k % 2) * 13; add(rock(['#3a6d53', '#457a58', '#316350'][k % 3], 11 + r() * 5, 6 + r() * 6 + (k % 2) * 6, 9, cos(a) * d, 1.2, sin(a) * d)); }
  // Small ground detail
  for (let k = 0; k < 1900; k++) {
    const a = r() * 6.28, d = 82 * Math.sqrt(r()), x = cos(a) * d, z = sin(a) * d, q = r(); if (!free(x, z, 0, 2.2) && Math.hypot(x, z - 70) > 9) continue; if (Math.hypot(x, z - 70) < 9 && (q > .8 || abs(x) < 3)) continue;
    if (q < .72) { const h = .5 + r() * .7, c = ['#7fb35a', '#6aa257', '#94c063'][k % 3]; for (let i = 0; i < 3; i++) add(R(cone(c, .1, h * (1 - i * .15), x + (i - 1) * .16, h * .45, z + (i % 2) * .14, 3), 0, i, (1 - i) * .3)); }
    else if (q < .84) add(rock(k % 2 ? '#7d8f86' : '#69807a', .5 + r(), .4 + r() * .5, .5 + r(), x, .15, z));
    else if (q < .93) { const h = .3 + r() * .4; add(cyl('#e9e2c8', .07, .1, h, x, h / 2, z, 5)); (k % 3 ? add : o => glow.add(o))(ball(k % 3 ? '#d9654f' : pink, .5, .3, .5, x, h, z, 6)); }
    else { add(R(ball('#5fae62', .22, 1.3, .5, x, .5, z, 5), .4, 0, 0)); add(R(ball('#6fbe68', .5, 1.2, .2, x + .2, .45, z, 5), 0, 0, -.5)); }
  }
  // 1 Half-sunk stone giant
  { const s = '#93a89c', s2 = '#7c9288', m = '#6fa35a', g = group(
      ball(s, 9.5, 11, 8.5, 0, 3.4, 0, 9), box(s2, 8.4, 1.3, 2.2, 0, 5.7, 3.1), R(box(s, 1.8, 3.4, 2, 0, 4, 4.4), -.25, 0, 0), box('#54695f', 2, 1.1, .8, -2.1, 4.5, 3.6), box('#54695f', 2, 1.1, .8, 2.1, 4.5, 3.6), R(torus('#54695f', 2, .28, 0, 2.7, 3.95, PI), .15, 0, PI),
      box(s2, 1.4, 3.6, 2.4, -4.9, 3.8, 0), box(s2, 1.4, 3.6, 2.4, 4.9, 3.8, 0), ball(m, 8.6, 3, 7.8, 0, 8, -.2, 8), ball(m, 3, 1.2, 2, -3, 6.6, 2.7, 6), rock(m, 2, 2.2, 1.6, 4.6, 6, .6));
    for (let i = 0; i < 9; i++) g.add(R(cone('#8fbf6d', .3, 2 + r() * 2, -4 + i, 6.2, 3 + sin(i) * .6, 4), PI, 0, 0));
    at(g, 0, -.4, -7, 0, 1.2); g.rotation.z = .12; g.rotation.x = -.06; add(g);
    for (const x of [-2.1, 2.1]) glow.add(ball(teal, .8, .55, .4, x * 1.2 - .6, 5 + x * .14, -2.05, 7));
    const h = group(cyl(s, 1.1, 1.4, 5, 0, 2, 0, 7), box(s, 3, 2.4, 1.3, 0, 5.2, 0)); for (let i = 0; i < 4; i++) h.add(R(box(s2, .6, 2, .9, -1.15 + i * .77, 7, .3), .35 + i * .05, 0, 0)); h.add(R(box(s2, .7, 1.8, .9, 1.9, 5.7, .4), .3, 0, -.6), ball(m, 2, .7, 1.4, -.6, 4.2, .5, 6)); add(at(h, 9.2, -.4, -4.4, -.3)); glow.add(ball(lime, 1.7, 1.7, 1.7, 9, 6.5, -2.9, 8)); }
  // 2 Stilt hut
  { const g = group(), w = '#8a6a48', w2 = '#a17c53'; for (const [x, z] of [[-3.4, -3], [3.4, -3], [-3.4, 3], [3.4, 3]]) { g.add(cyl('#5f4a35', .28, .36, 5.4, x, 2.6, z, 6)); const a = -2.4; colliders.push({ x: 46 + x * cos(a) + z * sin(a), z: 26 - x * sin(a) + z * cos(a), r: .6 }); }
    g.add(box(w2, 9, .35, 8, 0, 4.8, 0), box(w, 6.4, 4, 5.4, 0, 7, -.4), R(box('#4f7a55', 4.8, .35, 7.4, -1.9, 9.9, -.2), 0, 0, .62), R(box('#5a8a5c', 4.8, .35, 7.4, 1.9, 9.9, -.2), 0, 0, -.62), box('#5b4330', 1.4, 2.7, .2, -1.2, 6.4, 2.35), cyl('#77675a', .35, .4, 2.6, 2, 11, -1.4, 6), box(w, 8.8, .16, .16, 0, 5.8, 3.8));
    for (let i = 0; i < 7; i++) g.add(box(w, .14, 1, .14, -4.3 + i * 1.43, 5.3, 3.8), box(w2, 1.5, .14, .3, -1.2, .5 + i * .66, 4.6 - i * .06)); g.add(seg(w, [-1.9, 0, 4.7], [-1.9, 5.8, 4.1], .1), seg(w, [-.5, 0, 4.7], [-.5, 5.8, 4.1], .1));
    for (let i = 0; i < 4; i++) g.add(torus('#c9b27c', .35, .05, 4.4, 4.1, -2 + i * 1.3));
    const y = -2.4; add(at(g, 46, 0, 26, y)); const q = group(box(warm, 1.5, 1.4, .1, 1.3, 7, 2.36), box(warm, .1, 1.3, 1.6, 3.25, 7, -.4), box(warm, .1, 1.3, 1.6, -3.25, 7, -.4), ball(warm, .6, .7, .6, -2.6, 6.8, 2.9, 7)); glow.add(at(q, 46, 0, 26, y)); }
  // 3 Sunken rowboat with a flag
  { const g = group(), w = '#c2573f'; for (const s of [-1, 1]) { g.add(R(box(w, .25, 1.6, 6, s * 1.35, .7, 0), 0, 0, -s * .25), R(box('#f0e3c0', .3, .3, 6.1, s * 1.55, 1.5, 0), 0, 0, -s * .25), R(box(w, .25, 1.6, 2.4, s * .75, .8, 3.9), 0, -s * .62, -s * .2)); }
    g.add(box('#7a5a3c', 2.4, .2, 6, 0, .2, 0), box('#e0b070', 2.6, .16, .7, 0, 1.1, -1), box('#e0b070', 2.6, .16, .7, 0, 1.1, 1.2), box(w, 2.6, 1.5, .25, 0, .8, -3), cyl('#6f5438', .1, .14, 7, 0, 4, .2, 5), R(box('#f3d36b', 2.6, 1.5, .1, 1.35, 6.4, .2), 0, .2, .08), seg('#a98659', [1, 1.2, 0], [4.4, .1, 1.6], .08), ball('#a98659', .9, .12, .5, 4.6, .1, 1.7, 6));
    at(g, -42, -.1, 30, .9); g.rotation.x = -.2; g.rotation.z = .12; g.scale.setScalar(1.35); add(g); }
  // 4 Mother mangrove: huge tree with arching roots and glowing mushrooms
  { const g = group(), b = '#6a5442', X = -50, Z = -32; for (let i = 0; i < 8; i++) { const q = i / 8 * 6.28 + .2; g.add(tube(b, [[cos(q) * 7, -.2, sin(q) * 7], [cos(q) * 6, 3.4, sin(q) * 6], [cos(q) * 3.4, 5.8, sin(q) * 3.4], [0, 7.5, 0]], .45, .95, 6)); colliders.push({ x: X + cos(q) * 6.7, z: Z + sin(q) * 6.7, r: .8 }); glow.add(ball(i % 2 ? teal : pink, 1.1, .5, 1.1, X + cos(q) * 6.1, 3.8, Z + sin(q) * 6.1, 7)); }
    g.add(tube(b, [[0, 7, 0], [1, 11, .5], [-.5, 15, 0]], 2, 1.2, 7)); for (let i = 0; i < 9; i++) { const q = i * .7, k = i ? 5 : 0; g.add(rock(green[0][i % 3], 9, 4.4, 9, cos(q) * k, 16 + (i % 3), sin(q) * k)); for (let j = 0; j < 3; j++) { const h = 4 + r() * 4, w = q + (j - 1) * .4; g.add(R(cone('#9cc592', .4, h, cos(w) * (k + 2.4), 15 - h / 2, sin(w) * (k + 2.4), 4), PI, 0, 0)); } }
    add(at(g, X, 0, Z)); glow.add(ball(lime, 1.5, 1.5, 1.5, X, 4.6, Z, 8)); }
  // 5 Ring of giant glowing reeds
  for (let i = 0; i < 22; i++) { const q = i / 22 * 6.28, k = 9.6 + (i % 3) * .7, x = 38 + cos(q) * k, z = -38 + sin(q) * k, h = 4 + (i * 7 % 5) * .8; if (walk.some(p => Math.hypot(x - p.x, z - p.z) < 2.8)) continue; add(seg('#4f8d63', [x, 0, z], [x + .3, h, z], .13, .09, 5), x, z); add(R(cone('#5fa56b', .22, h * .7, x + .4, h * .33, z, 4), 0, 0, -.2), x, z); glow.add(cyl(i % 4 ? teal : lime, .24, .24, 1.5, x + .3, h + .5, z, 7)); }
  // 6 Leaning bell tower, sunk to its waist
  { const g = group(), s = '#a9a48f', t = '#8c8876'; g.add(box(s, 6, 9, 6, 0, 3.6, 0), box(t, 6.7, .7, 6.7, 0, 8.1, 0), R(cone('#b0573f', 5, 4.6, 0, 14.8, 0, 4), 0, PI / 4, 0), box(t, 6.6, .6, 6.6, 0, 12.4, 0), box('#3f4f4a', 1.8, 3, .3, 0, 2.6, 3), cyl('#3f4f4a', .9, .9, .3, 0, 0, 0, 10)); g.children.at(-1).position.set(0, 4.1, 3); g.children.at(-1).rotation.x = PI / 2;
    for (const [x, z] of [[-2.6, -2.6], [2.6, -2.6], [-2.6, 2.6], [2.6, 2.6]]) g.add(box(s, .9, 4, .9, x, 10.3, z)); g.add(cyl('#d9a23c', .5, 1.4, 1.9, 0, 10.6, 0, 9), ball('#8a6420', .6, .6, .6, 0, 9.6, 0, 6), ball('#6fa35a', 4, 1.2, 3, 1.8, 8.7, 2, 6), ball('#6fa35a', 2.5, 3, 1, -2, 1.2, 3, 6));
    at(g, 4, -.3, -61, .1); g.rotation.z = -.14; add(g); colliders.push({ x: 4.3, z: -61, r: 4.4 }); }
  // 7 Frog rock near the entrance
  { const c = '#7f9d83', c2 = '#6d8b74'; add(at(group(ball(c, 7, 4.2, 6, 0, 1.6, 0, 8), ball(c2, 2.4, 2.4, 2.2, -1.9, 4, 1, 7), ball(c2, 2.4, 2.4, 2.2, 1.9, 4, 1, 7), ball(c2, 2.4, 3, 4, -3.2, .9, 0, 7), ball(c2, 2.4, 3, 4, 3.2, .9, 0, 7), R(torus('#4c6655', 2.2, .15, 0, 2.6, 2.6, PI), -.2, 0, PI), ball('#6fae5a', 4, 1, 3, 0, 3.6, -1, 6)), 14, 0, 50, -.5)); const q = group(ball(lime, .9, 1, .5, -1.9, 4.1, 2.05, 7), ball(lime, .9, 1, .5, 1.9, 4.1, 2.05, 7)); glow.add(at(q, 14, 0, 50, -.5)); colliders.push({ x: 14, z: 50, r: 4 }); }
  // 8 Giant mushrooms
  for (const [x, z, h] of [[-36, -2, 6], [-33.6, .6, 4], [-38, 1.4, 3]]) { add(cyl('#e6dcc0', .35, .6, h, x, h / 2, z, 7)); add(cone('#b0506a', h * .55, h * .4, x, h + h * .16, z, 9)); glow.add(disc(pink, h * .5, x, h - .04, z, 12)); glow.children.at(-1).rotation.x = PI; for (let i = 0; i < 5; i++) add(ball('#ffe6ee', .4, .3, .4, x + cos(i * 1.26) * h * .3, h + h * .16, z + sin(i * 1.26) * h * .3, 5)); colliders.push({ x, z, r: .9 }); }
  for (const k in chunks) root.add(bake(chunks[k])); root.add(bake(glow), bake(flat));
  // Low mist, bubbles and fireflies (three instanced draw calls)
  const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x2 = cv.getContext('2d'), gr = x2.createRadialGradient(32, 32, 2, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x2.fillStyle = gr; x2.fillRect(0, 0, 64, 64);
  const mist = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv), color: '#c4f5e4', transparent: true, opacity: .3, depthWrite: false }), 26);
  const bub = new THREE.InstancedMesh(new THREE.SphereGeometry(.5, 7, 5), mat('#bff5ea', { opacity: .55, emissive: '#5fd8c4', ei: .4 }), 36), fly = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.09, 0), new THREE.MeshBasicMaterial({ color: '#eaff8a' }), 60);
  mist.frustumCulled = bub.frustumCulled = fly.frustumCulled = false; root.add(mist, bub, fly);
  const ms = [...Array(26)].map(() => [(r() - .5) * 140, (r() - .5) * 140, 16 + r() * 16, .5 + r() * .9, r() * 6]), bs = [...Array(36)].map((_, i) => { const p = POOLS[i % POOLS.length], a = r() * 6.28, d = r() * p[2] * .8; return [p[0] + cos(a) * d, p[1] + sin(a) * d, .2 + r() * .5, r()]; }), fs = [...Array(60)].map(() => [(r() - .5) * 130, (r() - .5) * 130, 1 + r() * 3, r() * 6]);
  const M = new THREE.Matrix4(); const put = (m, i, x, y, z, s, sy = s) => { M.makeScale(s, sy, s).setPosition(x, y, z); m.setMatrixAt(i, M); };
  return { group: root, colliders: colliders.map(({ x, z, r, low }) => ({ x, z, r, low })), boxes, update(dt, t) {
    for (let i = 0; i < 26; i++) { const m = ms[i]; put(mist, i, m[0] + sin(t * .07 + m[4]) * 9, m[3], m[1] + cos(t * .05 + m[4]) * 9, m[2]); }
    for (let i = 0; i < 36; i++) { const b = bs[i], k = (t * .16 + b[3]) % 1, s = b[2] * Math.min(1, k * 4) * (k > .96 ? 0 : 1); put(bub, i, b[0] + sin(t + i) * .15, .1 + k * k * 3.4, b[1], s); }
    for (let i = 0; i < 60; i++) { const f = fs[i]; put(fly, i, f[0] + sin(t * .4 + f[3]) * 2.5, f[2] + sin(t * .9 + f[3] * 2) * .5, f[1] + cos(t * .33 + f[3]) * 2.5, .5 + abs(sin(t * 1.4 + f[3])) * .9); }
    mist.instanceMatrix.needsUpdate = bub.instanceMatrix.needsUpdate = fly.instanceMatrix.needsUpdate = true;
  } };
}

/* ---------- anomalies ---------- */
const anomalies = [];
// A part: baked group with its pivot at x,y,z.
const P = (x, y, z, ...kids) => { const g = group(...kids); g.position.set(x, y, z); return bake(g); };
// Register one. parts() is baked once and shared. anim(p, t, m, n, g): m = 0..1 walking, n = 0..1 near, g = whole body.
function D(id, name, rarity, kind, move, speed, height, blurb, parts, anim, size = 1) {
  let cache; anomalies.push({ id: 'swamp-' + id, name, rarity, kind, move, speed, height, blurb, build() {
    cache ||= parts(); const p = cache.map(q => q.clone()), g = group(...p), root = group(at(group(g), 0, 0, 0, 0, size)), off = Math.random() * 20; let m = 0, n = 0;
    return { group: root, update(dt, t, s) { const k = Math.min(1, dt * 6); m += ((s && s.moving ? 1 : 0) - m) * k; n += (((s && s.near) || 0) - n) * k; anim(p, t + off, m, n, g); } }; } });
}
const eye = (x, y, z, r, c = '#1b2430', w = '#fdfff4') => group(ball(w, 2 * r, 2 * r, 2 * r, x, y, z, 9), ball(c, 1.15 * r, 1.3 * r, .6 * r, x, y, z + .8 * r, 8), ball('#ffffff', .4 * r, .4 * r, .2 * r, x + .22 * r, y + .32 * r, z + 1.08 * r, 5));
const eyes = (dx, y, z, r, c, w) => group(eye(-dx, y, z, r, c, w), eye(dx, y, z, r, c, w));
const smile = (r, x, y, z, c = '#2a2f36', k = .14) => R(torus(c, r, r * k, x, y, z, PI), 0, 0, PI);
const legs = (a, b, t, m, f = 8, k = .6) => { a.rotation.x = sin(t * f) * k * m; b.rotation.x = -sin(t * f) * k * m; };
const flower = (c, x, y, z, s = 1, n = 5) => { const g = group(); for (let i = 0; i < n; i++) g.add(ball(c, .3 * s, .12 * s, .3 * s, x + cos(i / n * 6.28) * .22 * s, y, z + sin(i / n * 6.28) * .22 * s, 6)); g.add(ball('#ffd84a', .24 * s, .22 * s, .24 * s, x, y + .05 * s, z, 6)); return g; };

D('teacup-frog', 'Teacup Frog', 'common', 'creature', 'wander', 2, 1.8, 'He ordered swamp tea. Then he moved in.', () => [
  P(0, 0, 0, cyl('#f6f2ff', .8, .5, .85, 0, .58, 0, 14), R(torus('#f58fb5', .8, .07, 0, 1, 0), PI / 2, 0, 0), torus('#f58fb5', .3, .08, .95, .62, 0), cyl('#f58fb5', 1.05, .7, .12, 0, .12, 0, 14), cyl('#7d5230', .72, .72, .05, 0, .97, 0, 14), ball('#6aa5e8', .3, .3, .1, 0, .58, .66, 6), ball('#6aa5e8', .24, .24, .1, -.4, .62, .52, 6), ball('#6aa5e8', .24, .24, .1, .4, .62, .52, 6)),
  P(0, 1, 0, ball('#59bd45', 1.15, .85, 1, 0, .15, 0), ball('#d9f0a0', .8, .5, .3, 0, .05, .4), ball('#59bd45', .46, .46, .46, -.32, .55, .1), ball('#59bd45', .46, .46, .46, .32, .55, .1), eyes(.32, .57, .2, .18), smile(.26, 0, .34, .56, '#1f3a1c'), ball('#4aa83a', .3, .18, .3, -.5, .08, .6, 6), ball('#4aa83a', .3, .18, .3, .5, .08, .6, 6)),
], (p, t, m, n, g) => { g.position.y = abs(sin(t * 5)) * .35 * m; g.rotation.z = sin(t * 5) * .08 * m; p[1].position.y = 1 - n * .3 + sin(t * 2) * .05; p[1].rotation.y = sin(t * .9) * .3; });

D('fishbowl-walker', 'Fishbowl Walker', 'common', 'creature', 'wander', 2.4, 2.1, 'A goldfish who got tired of waiting for a walk.', () => [
  P(0, 0, 0, ball(mat('#a9e8ff', { opacity: .38, rough: .1 }), 1.75, 1.6, 1.75, 0, 1.25, 0, 12), R(torus('#e8fbff', .55, .07, 0, 1.96, 0), PI / 2, 0, 0), cyl('#e2c37c', .62, .5, .16, 0, .56, 0, 10), ball('#5bbf6a', .1, .7, .2, -.45, .95, -.2, 5), ball('#5bbf6a', .1, .5, .2, -.3, .85, -.35, 5)),
  P(0, 1.3, 0, ball('#ff8a2a', .62, .62, .85, 0, 0, 0), R(cone('#ffb040', .34, .5, 0, 0, -.6, 4), PI / 2, 0, 0), R(cone('#ffb040', .2, .4, 0, .38, -.05, 4), -.4, 0, 0), eyes(.24, .1, .25, .15), ball('#c9501c', .18, .12, .1, 0, -.1, .42, 6)),
  P(-.32, .55, 0, cyl('#e5483f', .13, .13, .4, 0, -.2, 0), ball('#e5483f', .36, .3, .6, 0, -.4, .1), cyl('#ffffff', .17, .17, .1, 0, -.06, 0)),
  P(.32, .55, 0, cyl('#e5483f', .13, .13, .4, 0, -.2, 0), ball('#e5483f', .36, .3, .6, 0, -.4, .1), cyl('#ffffff', .17, .17, .1, 0, -.06, 0)),
], (p, t, m, n, g) => { legs(p[2], p[3], t, m, 9, .7); g.position.y = abs(sin(t * 9)) * .08 * m; p[1].rotation.y = sin(t * 1.3) * .6 * (1 - n); p[1].position.y = 1.3 + sin(t * 2.2) * .12; p[1].position.x = sin(t * .8) * .1; p[1].scale.setScalar(.78); });

D('peeping-reeds', 'Peeping Reeds', 'common', 'monster', 'still', 0, 3.4, 'Do not blink. They never do it first.', () => {
  const b = group(ball('#5b4a36', 2.2, .4, 1.8, 0, .08, 0)); for (let i = 0; i < 9; i++) b.add(R(cone('#5f9a4a', .13, 1.5 + (i % 3) * .4, cos(i * .7) * .8, .8, sin(i * .7) * .5, 4), sin(i) * .3, 0, -cos(i * .7) * .3));
  const s = (x, z, h, r, c) => P(x, 0, z, cyl('#7fae52', .06, .1, h, 0, h / 2, 0, 5), ball('#7a4b2c', r * 2.3, r * 2.5, r * 2.1, 0, h, -.12, 8), eye(0, h, .06, r, c));
  return [P(0, 0, 0, b), s(0, 0, 3, .36, GL('#58ff8a')), s(-.75, .1, 2.2, .28, '#d2452f'), s(.75, .15, 2.4, .3, '#2f6fd2'), s(-.35, .5, 1.4, .22, '#1b2430'), s(.45, .5, 1.5, .24, '#8a3fc0')];
}, (p, t, m, n) => { for (let i = 1; i < 6; i++) { p[i].rotation.z = sin(t * 1.1 + i * 1.7) * .1; p[i].rotation.x = n * .12; p[i].rotation.y = sin(t * .7 + i * 2) * .8 * (1 - n); } });

D('boot-crab', 'Boot Crab', 'common', 'creature', 'wander', 2.2, 2.2, 'Somebody is still looking for that boot.', () => {
  const claw = s => P(s * .75, .55, .5, seg('#ff7a4a', [0, 0, 0], [s * .35, .15, .3], .12), ball('#ff5f36', .55, .5, .7, s * .4, .3, .5, 8), R(cone('#ff5f36', .16, .45, s * .28, .5, .75, 5), .9, 0, 0), R(cone('#ff5f36', .14, .4, s * .55, .4, .85, 5), 1.2, 0, 0));
  const lg = s => { const g = group(); for (let i = 0; i < 3; i++) g.add(seg('#ff7a4a', [s * .5, .45, .3 - i * .35], [s * 1.05, .55, .35 - i * .45], .08), seg('#e85a30', [s * 1.05, .55, .35 - i * .45], [s * 1.25, 0, .4 - i * .5], .08, .03)); return P(0, 0, 0, g); };
  return [P(0, 0, 0, ball('#ff7a4a', 1.2, .75, 1, 0, .5, .3), seg('#ff7a4a', [-.2, .7, .6], [-.25, 1.1, .75], .05), seg('#ff7a4a', [.2, .7, .6], [.25, 1.1, .75], .05), eyes(.25, 1.18, .72, .17), smile(.16, 0, .58, .78), R(group(cyl('#f7cf3a', .5, .44, 1.3, 0, 1.3, 0, 10), cyl('#fff2b0', .55, .55, .16, 0, 1.95, 0, 10), cyl('#37424a', .4, .4, .04, 0, 2.04, 0, 10), ball('#f7cf3a', .85, .75, 1.5, 0, .72, -.35), box('#8c5a30', .8, .14, 1.5, 0, .38, -.35)), -.22, 0, 0)), claw(-1), claw(1), lg(-1), lg(1)];
}, (p, t, m, n, g) => { p[1].rotation.x = -.3 - abs(sin(t * 1.6)) * .3 - n * .6; p[2].rotation.x = -.3 - abs(cos(t * 1.6)) * .3 - n * .6; p[3].position.y = Math.max(0, sin(t * 14)) * .12 * m; p[4].position.y = Math.max(0, -sin(t * 14)) * .12 * m; g.rotation.z = sin(t * 14) * .05 * m; });

D('grinning-puddle', 'Grinning Puddle', 'common', 'monster', 'wander', 1.4, 1.2, 'It follows people home and waits by the door.', () => [
  P(0, 0, 0, ball('#5b3b80', 3.6, .36, 2.8, 0, .06, 0, 14), ball('#7a53a8', 3, .4, 2.3, 0, .1, 0, 14), ball('#5b3b80', .9, .3, .8, 1.7, .05, .8), ball('#5b3b80', .6, .26, .6, -1.8, .05, -.6), R(at(group(smile(.85, 0, 0, 0, '#2b1840', .2), box('#fff', .22, .24, .1, -.42, -.55, .12), box('#fff', .22, .24, .1, 0, -.72, .12), box('#fff', .22, .24, .1, .42, -.55, .12)), 0, .74, .5), -.8, 0, 0), ball('#7a53a8', 2.2, 1, 1.6, 0, .2, .25, 12)),
  P(-.6, .3, -.35, ball('#7a53a8', .7, .7, .7, 0, 0, 0), eye(0, .22, .12, .27)), P(.6, .3, -.35, ball('#7a53a8', .7, .7, .7, 0, 0, 0), eye(0, .22, .12, .27)),
  P(0, .2, 0, ball(GL('#ff9bf0'), .24, .24, .24, 1.2, .1, .2, 6), ball(GL('#ff9bf0'), .16, .16, .16, -1.25, .05, .4, 6), ball(GL('#ff9bf0'), .2, .2, .2, .1, .1, -1, 6)),
], (p, t, m, n, g) => { g.scale.x = 1 + sin(t * 3) * .05 * (1 + m); g.scale.z = 1 - sin(t * 3) * .05 * (1 + m); p[1].position.y = .55 + sin(t * 1.7) * .14 + n * .15; p[2].position.y = .55 + sin(t * 1.7 + 2) * .14 + n * .15; p[3].position.y = .1 + (t * .5 % 1) * .7; });

D('bulb-dragonfly', 'Bulb Dragonfly', 'common', 'creature', 'hover', 3, 3.1, 'She is the reason the swamp has no light switch.', () => {
  const wing = s => P(s * .2, 2, .2, R(ball(mat('#d6f7ff', { opacity: .6, rough: .2 }), 1.7, .06, .5, s * .9, 0, .1), 0, s * .25, 0), R(ball(mat('#d6f7ff', { opacity: .6, rough: .2 }), 1.4, .06, .42, s * .75, 0, -.45), 0, -s * .3, 0));
  return [P(0, 0, 0, ball('#2f7fd0', .6, .6, .8, 0, 1.95, .1), ball('#2a68b0', .55, .5, .5, 0, 1.95, .6), eyes(.26, 2.05, .72, .24, '#1b2430', '#ffe48a'), tube('#3d9be0', [[0, 1.95, -.2], [0, 1.85, -.8], [0, 1.95, -1.4], [0, 2.3, -1.8]], .2, .11), cyl('#8a8f98', .16, .16, .2, 0, 2.42, -1.86), ball(GL('#ffe35a', 1), .55, .62, .55, 0, 2.7, -1.9), seg('#1f4f88', [-.2, 1.7, .2], [-.3, 1.4, .3], .04), seg('#1f4f88', [.2, 1.7, .2], [.3, 1.4, .3], .04)), wing(-1), wing(1)];
}, (p, t, m, n, g) => { p[1].rotation.z = -sin(t * 26) * .45; p[2].rotation.z = sin(t * 26) * .45; g.position.y = sin(t * 2) * .15; g.rotation.x = m * .15; });

D('umbrella-newt', 'Umbrella Newt', 'common', 'creature', 'shy', 2.2, 3.1, 'Always polite. Never wet. Very proud of both.', () => [
  P(0, .5, 0, ball('#ff6a3c', .85, 1.3, .75, 0, .55, 0), ball('#ffd9a0', .6, 1, .4, 0, .5, .24), ball('#ff6a3c', 1, .72, .85, 0, 1.4, .1), eyes(.33, 1.6, .32, .19), smile(.24, 0, 1.35, .5), R(cone('#2d3a63', .16, .26, -.15, 1, .42, 4), 0, 0, -PI / 2), R(cone('#2d3a63', .16, .26, .15, 1, .42, 4), 0, 0, PI / 2), tube('#ff6a3c', [[0, .1, -.2], [.1, -.25, -.7], [-.1, -.3, -1.2]], .24, .06), seg('#ff6a3c', [-.35, .85, .1], [-.6, .45, .35], .1)),
  P(.5, 1.3, .15, seg('#ff6a3c', [-.15, 0, 0], [.2, .1, .3], .1), cyl('#6d9a4c', .05, .05, 1.5, .2, .75, .3, 5), cyl('#63b84e', .1, 1.15, .32, .1, 1.45, .25, 11), R(cone('#4a9a3e', .1, .9, .1, 1.5, .75, 3), 1.3, 0, 0), flower('#ff9fcf', .35, 1.62, .25, 1)),
  P(-.24, .45, 0, cyl('#e85a30', .13, .13, .35, 0, -.2, 0), ball('#e85a30', .34, .16, .5, 0, -.37, .1)), P(.24, .45, 0, cyl('#e85a30', .13, .13, .35, 0, -.2, 0), ball('#e85a30', .34, .16, .5, 0, -.37, .1)),
], (p, t, m, n) => { legs(p[2], p[3], t, m, 9); p[0].rotation.x = n * .28 + sin(t * 2) * .02; p[1].rotation.z = sin(t * 1.4) * .08; p[1].rotation.x = n * .1; });

D('centi-log', 'Centi-Log', 'common', 'creature', 'wander', 2.6, 2.1, 'Firewood that says no, thank you.', () => {
  const lg = o => { const g = group(); for (let i = 0; i < 6; i++) for (const s of [-1, 1]) if ((i + (s > 0 ? 1 : 0)) % 2 === o) g.add(seg('#c98a52', [s * .5, .5, 1.1 - i * .48], [s * .85, .1, 1.15 - i * .48], .08), ball('#3d6fc0', .26, .2, .38, s * .88, .1, 1.2 - i * .48, 6)); return P(0, 0, 0, g); };
  return [P(0, 0, 0, R(cyl('#6e4c33', .68, .72, 3, 0, .95, -.1, 9), PI / 2, 0, 0), R(cyl('#edc98d', .6, .6, .08, 0, .95, 1.42, 12), PI / 2, 0, 0), torus('#c99a5c', .5, .035, 0, .95, 1.47), eyes(.24, 1.1, 1.48, .17), smile(.24, 0, .8, 1.49), seg('#6e4c33', [.3, 1.5, -.7], [.6, 2, -.9], .12, .07), ball('#6fae5a', .5, .3, .4, .62, 2, -.9, 6), ball('#6fae5a', .8, .25, 1, -.2, 1.62, -.4, 6), cyl('#efe6cc', .07, .07, .3, -.1, 1.75, .6), cyl('#efe6cc', .06, .06, .24, .2, 1.72, .3), ball(GL('#ff8a4a'), .46, .28, .46, -.1, 1.95, .6, 7), ball(GL('#ff8a4a'), .34, .22, .34, .2, 1.88, .3, 7)), lg(0), lg(1)];
}, (p, t, m, n, g) => { p[1].position.y = Math.max(0, sin(t * 12)) * .14 * m; p[2].position.y = Math.max(0, -sin(t * 12)) * .14 * m; p[1].position.z = cos(t * 12) * .1 * m; p[2].position.z = -cos(t * 12) * .1 * m; g.rotation.z = sin(t * 6) * .04; g.position.y = n * abs(sin(t * 8)) * .12; });

D('slime-stack', 'Slime Stack', 'common', 'monster', 'wander', 1.6, 2.8, 'Three slimes, one coat size. No coat yet.', () => {
  const s = (y, w, h, c, ...k) => P(0, y, 0, ball(c, w, h, w * .9, 0, h * .42, 0, 12), ball(c, w * 1.12, h * .4, w, 0, h * .14, 0, 12), ...k);
  return [s(0, 2, 1.25, '#7ddc3c', eyes(.38, .75, .72, .2), box('#5cb52a', .5, .14, .2, -.38, .92, .86), box('#5cb52a', .5, .14, .2, .38, .92, .86), smile(.24, 0, .5, 1.02)), s(1, 1.45, .95, '#ff7ec4', eye(0, .52, .5, .28, '#7a2f9a'), smile(.15, 0, .26, .74)), s(1.76, .95, .75, '#ffd83c', eye(-.24, .36, .3, .11), eye(0, .5, .32, .12), eye(.24, .36, .3, .11), smile(.1, 0, .2, .44), R(cone('#4aa83a', .12, .4, .05, .85, 0, 4), 0, 0, -.4))];
}, (p, t, m, n, g) => { for (let i = 0; i < 3; i++) { const k = sin(t * (3 + m * 4) - i * .9) * (.07 + m * .05); p[i].scale.set(1 - k, 1 + k, 1 - k); p[i].position.x = i * sin(t * 2.2 - i * .6) * .09; } g.position.y = Math.max(0, sin(t * 7)) * .2 * m; p[2].rotation.y = sin(t) * .5 * (1 - n); });

D('stilt-duck', 'Stilt Duck', 'common', 'creature', 'wander', 3, 4, 'A bath toy that decided to keep its feet dry.', () => {
  const lg = s => { const g = group(); for (let i = 0; i < 5; i++) g.add(cyl(i % 2 ? '#ffffff' : '#f0503c', .09, .09, .46, 0, -.23 - i * .44, 0, 6)); g.add(ball('#ffb04a', .28, .28, .28, 0, -1.1, 0, 6), R(cone('#ff9a2a', .38, .7, 0, -2.18, .2, 3), -PI / 2 + PI, 0, 0)); return P(s * .4, 2.26, 0, g); };
  return [P(0, 0, 0, ball('#ffd52e', 1.5, 1.1, 1.8, 0, 2.55, 0), R(cone('#ffd52e', .4, .7, 0, 2.95, -.85, 6), -.8, 0, 0), ball('#f5bf1c', .3, .6, 1, -.75, 2.6, -.05), ball('#f5bf1c', .3, .6, 1, .75, 2.6, -.05)), P(0, 2.9, .5, ball('#ffd52e', 1.05, 1, 1, 0, .5, 0), ball('#ff8a2a', .62, .16, .6, 0, .42, .55), ball('#ff8a2a', .5, .14, .45, 0, .3, .5), eyes(.28, .68, .36, .15), R(cone('#ffd52e', .1, .3, 0, 1.05, -.05, 4), -.4, 0, 0)), lg(-1), lg(1)];
}, (p, t, m, n, g) => { legs(p[2], p[3], t, m, 6, .45); g.position.y = abs(sin(t * 6)) * -.06 * m; g.rotation.z = sin(t * (2 + m * 4)) * .04; p[1].rotation.y = sin(t * .8) * .7 * (1 - n); p[1].rotation.x = n * .5; });

D('bottle-ghost', 'Bottle Ghost', 'common', 'thing', 'still', 0, 2.7, 'The message inside says: "Boo. Kind regards."', () => [
  P(0, 0, 0, ball('#5b4a36', 2.2, .5, 1.9, 0, .05, 0), rock('#7d8f86', .6, .4, .5, .9, .2, .4)),
  P(0, .15, 0, cyl(mat('#7fe0a0', { opacity: .42, rough: .1 }), .72, .72, 1.4, 0, .75, 0, 12), cyl(mat('#7fe0a0', { opacity: .42, rough: .1 }), .26, .72, .5, 0, 1.7, 0, 12), cyl(mat('#7fe0a0', { opacity: .42, rough: .1 }), .26, .26, .4, 0, 2.14, 0, 10), cyl('#c98f55', .24, .2, .36, 0, 2.42, 0, 8), R(torus('#3f9a62', .28, .06, 0, 2.3, 0), PI / 2, 0, 0)),
  P(0, .8, 0, ball(GL('#e6f4ff', .7), .78, .85, .7, 0, .2, 0), cone(GL('#e6f4ff', .7), .38, .5, -.02, -.1, 0, 7), ball('#1b2430', .15, .22, .1, -.16, .28, .33, 6), ball('#1b2430', .15, .22, .1, .16, .28, .33, 6), ball('#1b2430', .14, .16, .1, 0, .06, .35, 6)),
], (p, t, m, n) => { p[1].rotation.z = -.28 + sin(t * 1.2) * .03 + sin(t * 20) * .03 * n; p[2].rotation.z = p[1].rotation.z; p[2].position.y = .8 + sin(t * 1.8) * .16; p[2].position.x = .18 + sin(t * 1.1) * .1; p[2].rotation.y = sin(t * .9) * .6 * (1 - n); });

D('moss-mop', 'Moss Mop', 'common', 'creature', 'shy', 2, 2.2, 'Nobody knows which side is the front. Not even Mop.', () => {
  const h = group(ball('#7fae4a', 1.5, 1.4, 1.4, 0, 1.15, 0)); for (let k = 0; k < 3; k++) for (let i = 0; i < 11; i++) { const a = i / 11 * 6.28 + k * .3, q = .5 + k * .16, y = 1.45 - k * .3; if (k && sin(a) > .5) continue; h.add(R(cone(['#8fc052', '#6f9e40', '#a4cf66'][(i + k) % 3], .24, 1, cos(a) * q, y - .1, sin(a) * q, 4), PI + sin(a) * -.25, 0, cos(a) * .25)); }
  return [P(0, 0, 0, h, flower(GL('#ff8ad0', .5), .1, 1.98, 0, 1.3)), P(0, 1.15, .62, eyes(.2, 0, .05, .2, '#1b2430', '#fff6c0')), P(-.3, .3, .1, ball('#ff9a3c', .42, .3, .62, 0, -.14, .12)), P(.3, .3, .1, ball('#ff9a3c', .42, .3, .62, 0, -.14, .12))];
}, (p, t, m, n, g) => { p[0].scale.y = 1 + sin(t * 2.4) * .03; p[0].rotation.y = sin(t * 5) * .16 * m; p[1].scale.y = (t * .37 % 1) > .95 ? .1 : 1 + n * .15; p[2].position.y = .3 + Math.max(0, sin(t * 9)) * .16 * m; p[3].position.y = .3 + Math.max(0, -sin(t * 9)) * .16 * m; g.rotation.z = sin(t * 9) * .06 * m; });

D('underwater-door', 'Underwater Door', 'rare', 'thing', 'still', 0, 4, 'Knock twice. Something wet will knock back.', () => {
  const f = '#c9a25a', b = group(cyl('#1f6a68', 1.7, 1.8, .12, 0, .06, 0, 16), box(f, .35, 3.6, .5, -1.05, 1.8, 0), box(f, .35, 3.6, .5, 1.05, 1.8, 0), box(f, 2.7, .4, .6, 0, 3.7, 0), box('#0d2c3a', 1.8, 3.4, .1, 0, 1.8, -.18)); for (let i = 0; i < 6; i++) b.add(rock(i % 2 ? '#f59a8a' : '#efe6cc', .3, .26, .26, i % 2 ? 1.1 : -1.1, .4 + i * .55, .28)); b.add(R(cone('#5fbf7a', .16, 1.3, -.8, 3, .28, 4), PI, 0, 0), R(cone('#5fbf7a', .14, .9, .5, 3.2, .28, 4), PI, 0, 0));
  return [P(0, 0, 0, b), P(-.86, .12, .12, box('#2f7fb8', 1.72, 3.36, .16, .86, 1.68, 0), box('#2569a0', 1.3, 1, .06, .86, .75, .1), torus('#d9b04c', .48, .09, .86, 2.35, .1), R(cyl(GL('#7dffe6', .9), .44, .44, .06, .86, 2.35, .08, 14), PI / 2, 0, 0), ball('#ffd45c', .2, .2, .2, 1.52, 1.5, .18, 7)), P(.35, 1.7, -.05, ball(GL('#ffe35a'), .3, .4, .1, -.24, 0, 0, 8), ball(GL('#ffe35a'), .3, .4, .1, .24, 0, 0, 8), ball('#0d2c3a', .1, .24, .1, -.24, 0, .04, 6), ball('#0d2c3a', .1, .24, .1, .24, 0, .04, 6))];
}, (p, t, m, n) => { p[1].rotation.y = -Math.max(0, .25 + sin(t * .8) * .3) - n * .9; p[2].scale.y = (t * .4 % 1) > .93 ? .08 : 1; p[2].position.y = 1.7 + sin(t * 1.3) * .2; });

D('tuba-toad', 'Tuba Toad', 'rare', 'monster', 'wander', 1.6, 3.3, 'Knows one note. Plays it at 4 in the morning.', () => {
  const br = mat('#ffc53a', { metal: .35, rough: .35 }), w = '#8a5f9e', g = group(ball(w, 2.6, 1.6, 2.1, 0, .85, 0), ball('#e9d0a8', 2, .9, .9, 0, .5, .72), ball(w, .8, .8, .8, -.68, 1.55, .5), ball(w, .8, .8, .8, .68, 1.55, .5), eyes(.68, 1.62, .66, .3, '#1b2430', '#ffd36b'), R(torus('#3f2a4c', .72, .07, 0, 1.42, .92, PI), .1, 0, PI));
  for (let i = 0; i < 8; i++) g.add(ball('#b088c4', .26, .22, .26, cos(i * 2.1) * .95, 1.25 + (i % 3) * .1, -.2 + sin(i * 2.1) * .6, 6));
  g.add(torus(br, .5, .16, .15, 1.75, -.55), seg(br, [.6, 1.7, -.55], [.75, 2.3, -.55], .17, .25, 9), cyl(br, .8, .25, .75, .82, 2.62, -.55, 12), cyl('#6b4310', .68, .68, .04, .82, 3, -.55, 12));
  const lg = s => P(s * 1.1, .5, 0, ball('#79508c', .7, .85, 1.1, 0, 0, -.25), ball('#79508c', .75, .22, .9, s * .2, -.38, .45), ball('#79508c', .4, .7, .4, -s * .15, -.1, .7));
  return [P(0, 0, 0, g), P(0, .75, .85, ball('#ffb7c9', 1.1, .8, .8, 0, 0, 0)), lg(-1), lg(1), P(.82, 3.1, -.55, ball(GL('#7dffe6'), .3, .24, .24, 0, 0, 0, 7), box(GL('#7dffe6'), .06, .6, .06, .13, .3, 0), box(GL('#7dffe6'), .26, .1, .06, .24, .55, 0))];
}, (p, t, m, n, g) => { const h = abs(sin(t * 4.5)) * m; g.position.y = h * .5; p[2].rotation.x = p[3].rotation.x = h * .7; const k = .55 + Math.max(0, sin(t * 1.8)) * .75; p[1].scale.set(k, k, k); const q = t * .29 % 1; p[4].position.y = 2.7 + q * 1; p[4].position.x = .82 + sin(q * 9) * .2; p[4].scale.setScalar(.2 + sin(q * PI) * (.9 + n * .3)); });

D('jelly-umbrella', 'Jelly Umbrella', 'rare', 'creature', 'hover', 1.6, 3.8, 'Only opens when it is not raining.', () => {
  const d = group(); for (let i = 0; i < 8; i++) d.add(new THREE.Mesh(new THREE.SphereGeometry(1.45, 4, 5, i * PI / 4, PI / 4, 0, PI / 2), mat(i % 2 ? '#fff3f8' : '#f0407a'))); d.scale.y = .8;
  const e = group(cone('#a82458', 1.42, .1, 0, 0, 0, 16), cyl('#7a4b2c', .06, .06, 1.7, 0, -.7, 0, 6), torus('#7a4b2c', .2, .07, .2, -1.5, 0, PI), cone('#ffd45c', .1, .4, 0, 1.3, 0, 6), eyes(.4, .5, 1.1, .24), smile(.2, 0, .22, 1.36)); e.children[2].rotation.z = PI; e.children[0].rotation.x = PI;
  const tn = o => { const g = group(); for (let i = 0; i < 4; i++) { const a = i * PI / 2 + o, x = cos(a) * 1.05, z = sin(a) * 1.05; g.add(tube('#ff8ab4', [[x, 0, z], [x * 1.1, -.5, z * 1.1], [x * .85, -1, z * .85], [x * 1.05, -1.6, z * 1.05]], .1, .05, 5), ball(GL('#ffb0f0', 1), .24, .24, .24, x * 1.05, -1.65, z * 1.05, 7)); } return P(0, 2.35, 0, g); };
  return [P(0, 2.35, 0, d, e), tn(0), tn(PI / 4)];
}, (p, t, m, n, g) => { const k = sin(t * 2.2); g.position.y = k * .18; p[0].scale.set(1 + k * .06, 1 - k * .09, 1 + k * .06); p[1].rotation.y = k * .22; p[2].rotation.y = -k * .22; p[1].scale.y = 1 - k * .16; p[2].scale.y = 1 + k * .16; g.rotation.z = sin(t * .9) * .1; g.rotation.x = m * .15; });

D('hopping-outhouse', 'Hopping Outhouse', 'rare', 'thing', 'shy', 2.4, 3.9, 'Occupied. It has been occupied since 1974.', () => {
  const w = '#a5764a', g = group(box(w, 1.7, 2.3, 1.6, 0, 2.1, 0), R(box('#6e4a30', 2.2, .2, 2.2, 0, 3.45, .05), .2, 0, 0)); for (let i = 0; i < 4; i++) g.add(box('#8b6039', .05, 2.3, 1.64, -.6 + i * .4, 2.1, -.01));
  g.add(box('#23180f', 1.15, 1.9, .05, 0, 2.05, .8), ball(GL('#ffe35a'), .26, .32, .08, -.2, 2.3, .82, 8), ball(GL('#ffe35a'), .26, .32, .08, .2, 2.3, .82, 8), ball('#23180f', .1, .16, .06, -.2, 2.3, .87, 5), ball('#23180f', .1, .16, .06, .2, 2.3, .87, 5));
  const moon = group(R(torus(GL('#ffe35a'), .2, .07, .55, 1.45, .1, PI * 1.2), 0, 0, 1.2));
  const lg = s => P(s * .6, 1, 0, ball('#4fae4a', .55, .6, 1.15, s * .15, .02, .1), seg('#4fae4a', [s * .15, .1, .6], [s * .2, -.75, -.1], .18, .13), ball('#66c95c', .8, .18, 1.1, s * .25, -.9, .3, 8), ball('#66c95c', .3, .2, .3, s * .55, -.9, .75, 6), ball('#66c95c', .3, .2, .3, s * .02, -.9, .85, 6));
  return [P(0, 0, 0, g), P(-.6, 1.05, .84, box('#c08c58', 1.2, 2, .1, .6, 1, .02), box('#8b6039', 1.1, .16, .06, .6, .4, .09), ball('#ffd45c', .14, .14, .14, 1.08, .9, .12, 6), moon), lg(-1), lg(1), P(0, 1.4, -.85, cyl('#ffffff', .22, .22, .4, 0, 0, -.1, 9), box('#f4f4ff', .34, .9, .04, 0, -.45, -.32), R(box('#f4f4ff', .34, .8, .04, 0, -.95, -.6), .8, 0, 0))];
}, (p, t, m, n, g) => { const h = abs(sin(t * 5)); g.position.y = h * .55 * m; g.rotation.z = sin(t * 2.5) * .05; p[2].rotation.x = p[3].rotation.x = h * .5 * m; p[1].rotation.y = -Math.max(0, sin(t * 1.1)) * .5 * (1 - n) - .06; p[4].rotation.x = sin(t * 3) * .3; });

D('question-eel', 'Question Eel', 'rare', 'monster', 'still', 0, 3.9, 'What is it? Yes, exactly.', () => {
  const c = '#26408f', pts = [[0, 0, 0], [0, .5, 0], [.12, .95, 0], [.55, 1.35, 0], [.85, 1.85, 0], [.72, 2.4, 0], [.25, 2.72, 0], [-.3, 2.7, 0], [-.65, 2.4, 0]], g = group(tube(c, pts, .34, .28, 9)); pts.forEach((q, i) => i && i < 8 && g.add(ball(GL('#5ff6ff', 1), .2, .2, .16, q[0], q[1], .3 - i * .005, 7)));
  for (let i = 3; i < 8; i++) { const q = pts[i]; g.add(R(cone('#ff7a5c', .16, .5, q[0] + (q[0] - .1) * .42, q[1] + (q[1] - 2) * .42, 0, 4), 0, 0, -Math.atan2(q[0] - .1, q[1] - 2))); }
  return [P(0, .8, 0, g), P(-.68, 3.05, 0, ball(c, .95, .8, .95, 0, 0, .1), ball('#dfe9ff', .7, .35, .7, 0, -.22, .22), eyes(.26, .16, .42, .2), smile(.17, 0, -.1, .58)), P(0, .3, 0, ball(GL('#5ff6ff', 1), .72, .6, .72, 0, 0, 0, 10)), P(0, 0, 0, cyl('#4a3b2c', 1.1, 1.3, .16, 0, .06, 0, 14), R(torus('#5b4a36', .9, .16, 0, .12, 0), PI / 2, 0, 0))];
}, (p, t, m, n) => { p[0].rotation.z = sin(t * 1.3) * .08; p[0].rotation.y = sin(t * .7) * .25; p[1].position.x = -.68 - sin(t * 1.3) * .17; p[1].rotation.z = sin(t * 1.3) * .2 + n * .4; p[1].rotation.y = sin(t * .7) * .5 * (1 - n); p[2].scale.setScalar(1 + sin(t * 3) * .12); });

D('runaway-steps', 'Runaway Steps', 'rare', 'thing', 'hover', 1.2, 3.8, 'Stepping stones on their day off.', () => {
  const s = (i, w) => { const a = i * 1.25, x = cos(a) * .8, z = sin(a) * .8; return P(x, .75 + i * .62, z, rock('#8d9ea3', w, .5, w * .9, 0, 0, 0), ball(['#74c24e', '#4fb0a0', '#c7c04a', '#74c24e', '#e58ac0'][i], w * .85, .3, w * .75, 0, .16, 0, 8), cone('#6b7d82', w * .3, .5, 0, -.4, 0, 5).rotateX(PI)); };
  const f = i => { const a = i * 1.25; return group(ball(GL('#aef7ff', 1), .24, .08, .4, cos(a) * .8, 1.09 + i * .62, sin(a) * .8 + .05, 7), ball(GL('#aef7ff', 1), .2, .08, .16, cos(a) * .8, 1.09 + i * .62, sin(a) * .8 - .24, 6)); };
  return [s(0, 1.35), s(1, 1.2), s(2, 1.1), s(3, 1), s(4, .9), P(0, 0, 0, f(0), f(2), f(4)), P(0, 0, 0, f(1), f(3))];
}, (p, t, m, n, g) => { g.rotation.y = t * .4; for (let i = 0; i < 5; i++) { p[i].position.y = .75 + i * .62 + sin(t * 1.5) * .06; p[i].rotation.z = sin(t * 1.2 + i) * .06; } const k = t * 1.4 % 2 < 1; p[5].scale.setScalar(k ? 1 : .001); p[6].scale.setScalar(k ? .001 : 1); p[5].position.y = p[6].position.y = sin(t * 1.5) * .06; });

D('piano-gator', 'Piano Gator', 'rare', 'monster', 'wander', 1.8, 1.9, 'Smile! Oh. That was a C major.', () => {
  const c = '#3f8f5a', d = '#2f7348', key = o => { const g = group(); for (let i = o; i < 9; i += 2) { const z = .85 - i * .29; g.add(box('#fffdf0', 1.05, .16, .27, 0, 0, z)); if (i % 7 !== 2 && i % 7 !== 6) g.add(box('#22262e', .6, .14, .14, -.22, .13, z - .14)); } return P(0, 1.22, -.2, g); };
  const lg = (z, o) => { const g = group(); for (const s of [-1, 1]) g.add(seg(d, [s * .5, .6, (s > 0 ? z : z - 1.5) + o], [s * .85, .1, (s > 0 ? z : z - 1.5) + o], .2, .15), ball(d, .42, .2, .55, s * .88, .1, (s > 0 ? z : z - 1.5) + o + .1, 6)); return P(0, 0, 0, g); };
  const jaw = group(ball(c, 1.1, .5, 1.9, 0, .18, .7), ball(c, .5, .5, .5, -.3, .42, .05), ball(c, .5, .5, .5, .3, .42, .05), eyes(.3, .5, .16, .2, '#1b2430', '#ffe27a'), ball(d, .2, .18, .2, -.18, .4, 1.4, 6), ball(d, .2, .18, .2, .18, .4, 1.4, 6)); for (let i = 0; i < 5; i++) for (const s of [-1, 1]) jaw.add(box(i % 2 ? '#22262e' : '#fffdf0', .1, .26, .22, s * (.46 - i * .035), -.06, .3 + i * .25));
  return [P(0, 0, 0, ball(c, 1.5, 1, 2.9, 0, .75, -.3), ball('#d8e6a0', 1.2, .6, 2.5, 0, .5, -.2), box('#22262e', 1.25, .5, 2.7, 0, 1, -.45), ball(d, 1, .32, 1.8, 0, .55, 1.7), box('#f07a8a', .6, .06, 1.2, 0, .7, 1.7)), P(0, .82, 1, jaw), P(0, .75, -1.6, tube(c, [[0, 0, 0], [0, -.15, -.7], [0, -.3, -1.4]], .42, .1), R(cone(d, .14, .4, 0, .4, -.3, 4), 0, 0, 0), cone(d, .12, .35, 0, .2, -.8, 4)), lg(.6, 0), lg(-.9, 1.5), key(0), key(1)];
}, (p, t, m, n) => { p[1].rotation.x = -.12 - Math.max(0, sin(t * 1.4)) * .35 - n * .15; p[2].rotation.y = sin(t * 2.2) * .4; p[3].position.z = sin(t * 7) * .16 * m; p[4].position.z = -sin(t * 7) * .16 * m; p[3].position.y = Math.max(0, cos(t * 7)) * .12 * m; p[4].position.y = Math.max(0, -cos(t * 7)) * .12 * m; p[5].position.y = 1.29 - Math.max(0, sin(t * 6)) * .09; p[6].position.y = 1.29 - Math.max(0, sin(t * 6 + 2)) * .09; });

D('bog-light-family', 'Bog Light Family', 'rare', 'creature', 'hover', 2, 2.9, 'Mum, Dad, Flicker and the baby. Out past bedtime.', () => {
  const f = (c, s) => P(0, 0, 0, ball(GL(c, .85), s, s * 1.05, s, 0, 0, 0, 9), cone(GL(c, .85), s * .42, s, 0, s * .72, 0, 8), R(cone(GL(c, .85), s * .2, s * .6, s * .3, s * .5, 0, 6), 0, 0, -.35), ball('#16323a', s * .17, s * .27, s * .1, -s * .19, s * .05, s * .48, 6), ball('#16323a', s * .17, s * .27, s * .1, s * .19, s * .05, s * .48, 6), ball('#16323a', s * .2, s * .13, s * .1, 0, -s * .2, s * .46, 6));
  return [f('#38c8ff', 1.05), f('#5fe84a', .85), f('#ff9a2e', .62), f('#ff62b8', .42)];
}, (p, t, m, n) => { for (let i = 0; i < 4; i++) { const a = t * .9 - i * 1.2, r = .95 - n * .15; p[i].position.set(cos(a) * r, 1.15 + i * .3 + sin(t * 2 + i * 1.4) * .22, sin(a) * r); p[i].scale.y = 1 + sin(t * 9 + i * 2) * .07; p[i].rotation.z = -sin(t * 3 + i) * .12; } });

D('sky-rowboat', 'Upside-Down Rowboat', 'epic', 'thing', 'hover', 2, 3.8, 'The crew insists that we are the wrong way up.', () => {
  const hull = (c, s) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 5, 0, PI * 2, 0, PI / 2), mat(c)); m.scale.set(1.05 * s, .95 * s, 2.3 * s); return m; };
  const st = new THREE.Mesh(new THREE.CylinderGeometry(1.06, 1.1, .3, 14), mat('#fff3d6')); st.scale.z = 2.2; const lo = R(disc('#4b2f20', 1, 0, -.1, 0, 16), PI, 0, 0); lo.scale.set(1, 1, 2.2);
  const oar = s => P(s * 1, 2.35, 0, seg('#c99a62', [0, 0, 0], [s * 1.7, .35, 0], .07), ball('#e5483f', .85, .1, .42, s * 1.95, .4, 0, 7));
  const gh = c => group(ball(c, .5, .55, .5, 0, -.5, 0), cone(c, .24, .5, 0, -.12, 0, 7), ball('#24443f', .1, .15, .08, -.1, -.55, .23, 5), ball('#24443f', .1, .15, .08, .1, -.55, .23, 5), ball('#24443f', .12, .08, .08, 0, -.4, .24, 5));
  return [P(0, 2.5, 0, hull('#d2553c', 1), st, lo, R(box('#fff3d6', .12, .16, 2, 0, .9, 0), 0, 0, 0), R(box('#e8c07a', .6, .5, .08, .45, .72, .9), -.4, .5, -.6)), oar(-1), oar(1), P(0, 2.3, 0, at(gh(GL('#a8ffe0', .7)), 0, 0, 1.1), at(gh(GL('#a8ffe0', .7)), 0, .05, 0, 0, 1.2), at(gh(GL('#a8ffe0', .7)), 0, 0, -1.1, 0, .85)), P(0, 1, 0, ...[0, 1, 2, 3, 4].map(i => ball(GL('#6fd8ff'), .14, .24, .14, sin(i * 2.4) * .8, i * .3, cos(i * 1.9) * 1.4, 6)))];
}, (p, t, m, n, g) => { g.position.y = sin(t * 1.4) * .18; g.rotation.x = sin(t * 1.1) * .07; g.rotation.z = cos(t * .9) * .07; const a = t * 2.4; p[1].rotation.set(0, sin(a) * .5, cos(a) * .25); p[2].rotation.set(0, -sin(a) * .5, -cos(a) * .25); p[3].position.y = 2.3 + sin(t * 2.4) * .08 - n * .15; p[4].position.y = .2 + (t * .6 % 1) * 1; p[4].scale.setScalar(1 - (t * .6 % 1) * .7); });

D('lord-mudsworth', 'Lord Mudsworth', 'epic', 'monster', 'wander', 1.8, 5.1, 'Monster, gentleman, winner of Best Tea 1902.', () => {
  const c = '#5f8f4a', d = '#4a7339', b = group(ball(c, 2, 2.1, 1.5, 0, 2.2, 0), ball(c, 2.4, 1.1, 1.4, 0, 2.95, 0), ball('#a9c97a', 1.2, 1.5, .5, 0, 2.05, .58), R(cone('#c23a4e', .26, .44, -.24, 3, .72, 4), 0, 0, -PI / 2), R(cone('#c23a4e', .26, .44, .24, 3, .72, 4), 0, 0, PI / 2), ball('#ffd45c', .16, .16, .1, 0, 2.5, .82, 6), ball('#ffd45c', .16, .16, .1, 0, 2.1, .84, 6)); for (let i = 0; i < 12; i++) { const a = i / 12 * 6.28; b.add(R(cone(i % 2 ? '#7fae52' : d, .24, 1.1, cos(a) * .85, 1.35, sin(a) * .62, 4), PI, 0, 0)); }
  const h = group(ball(c, 1.35, 1.15, 1.15, 0, .4, 0), eyes(.3, .55, .44, .22), torus('#ffd45c', .28, .05, .3, .55, .66), seg('#ffd45c', [.55, .45, .6], [.6, -.2, .5], .025), ball(d, .5, .2, .24, -.22, .2, .6, 6), ball(d, .5, .2, .24, .22, .2, .6, 6), cyl('#2a2740', .95, .95, .1, 0, .94, 0, 14), cyl('#2a2740', .62, .55, .85, 0, 1.35, 0, 12), cyl('#c23a4e', .58, .57, .2, 0, 1.08, 0, 12), ball('#ff9fcf', .3, .24, .2, .45, 1.15, .35, 6));
  const lg = s => P(s * .5, 1.2, 0, cyl(d, .3, .26, .9, 0, -.5, 0), ball('#2a2740', .62, .34, .9, 0, -1.02, .16));
  return [P(0, 0, 0, b), P(0, 3.4, .1, h), P(1.1, 3, .1, seg(c, [0, 0, 0], [.4, -.8, .2], .26, .2), seg(c, [.4, -.8, .2], [.25, -.55, 1], .2, .16), cyl('#fff6ff', .3, .18, .34, .25, -.25, 1.15, 10), cyl('#f58fb5', .4, .3, .06, .25, -.45, 1.15, 10), torus('#fff6ff', .12, .04, .58, -.25, 1.15)), P(-1.1, 3, .1, seg(c, [0, 0, 0], [-.45, -.9, .1], .26, .2), seg(c, [-.45, -.9, .1], [-.4, -1.7, .3], .2, .16), ball('#fff', .42, .42, .42, -.4, -1.8, .32, 7)), lg(-1), lg(1), P(1.35, 3.1, 1.25, ball(GL('#b8fff0'), .16, .2, .16, 0, 0, 0, 6), ball(GL('#b8fff0'), .22, .26, .2, .08, .3, 0, 6), ball(GL('#b8fff0'), .14, .18, .14, -.03, .6, 0, 6))];
}, (p, t, m, n, g) => { legs(p[4], p[5], t, m, 6, .5); g.position.y = abs(sin(t * 6)) * .1 * m; p[1].rotation.z = sin(t * 1.1) * .08; p[1].rotation.x = n * .3; p[3].rotation.x = -sin(t * 6) * .4 * m; p[3].rotation.z = -n * (2.1 + sin(t * 8) * .25); p[2].rotation.x = sin(t * 1.3) * .06; p[6].position.y = 3.05 + (t * .5 % 1) * .3; p[6].scale.setScalar(1 - (t * .5 % 1) * .5); });

D('fallen-moon', 'The Nap Moon', 'epic', 'thing', 'still', 0, 4.5, 'Fell in on Tuesday. Too comfy to go back up.', () => {
  const s = new THREE.Shape(); s.absarc(0, 0, 1.7, PI * .33, PI * 1.67, false); s.absarc(1.05, 0, 1.63, PI * 1.41, PI * .59, true);
  const m = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: .5, bevelEnabled: true, bevelSize: .12, bevelThickness: .14, bevelSegments: 1, curveSegments: 14 }), GL('#ffdf6b', .65)); m.position.z = -.25;
  return [P(0, 2.05, 0, m, R(torus('#8a5a1c', .24, .05, -1, .4, .42, PI), 0, 0, PI), R(torus('#8a5a1c', .15, .045, -.42, .42, .42, PI), 0, 0, PI), ball('#ffc03a', .4, .34, .4, -.62, .02, .45, 8), smile(.24, -.75, -.38, .42, '#8a5a1c', .2), ball('#ff9a7a', .36, .24, .1, -1.2, -.1, .4, 7), ball('#e0a83a', .4, .4, .1, -.9, -1, .4, 7), ball('#e0a83a', .26, .26, .1, -1.2, .9, .4, 7), R(cone('#6a5ae0', .62, 1.5, .35, 1.95, 0, 8), 0, 0, -.9), ball('#ffffff', .4, .4, .4, 1.15, 2.4, 0, 7), R(torus('#ffffff', .55, .14, -.1, 1.55, 0), PI / 2 - .1, -.9, 0)),
    P(0, 0, 0, cyl('#1f6a68', 2.1, 2.3, .14, 0, .06, 0, 18), cyl('#7cc45a', .6, .6, .08, 1.4, .17, .7, 9), cyl('#7cc45a', .45, .45, .08, -1.5, .17, .9, 9)), P(0, 0, 0, R(torus(GL('#ffe9a0', .6), 1.6, .05, 0, .16, 0), PI / 2, 0, 0)),
    P(.6, 2.6, 0, ...[0, 1, 2].map(i => group(box(GL('#d9ccff'), .3 + i * .12, .08, .08, i * .4, i * .45 + .2 + i * .06, 0), R(box(GL('#d9ccff'), .36 + i * .14, .08, .08, i * .4, i * .45, 0), 0, 0, .85), box(GL('#d9ccff'), .3 + i * .12, .08, .08, i * .4, i * .45 - .2 - i * .06, 0))))];
}, (p, t, m, n) => { p[0].rotation.z = -.12 + sin(t * .9) * .09; p[0].position.y = 2.05 + sin(t * .9) * .1; p[2].scale.setScalar(.6 + (t * .3 % 1) * .7); p[2].scale.y = 1; p[3].position.y = 2.4 + (t * .35 % 1) * .5; p[3].scale.setScalar(.4 + sin((t * .35 % 1) * PI) * .7 * (1 - n * .6)); });

D('late-turtle', 'Always-Late Turtle', 'epic', 'creature', 'wander', 1, 3.7, 'Her clock runs backwards, so she is never late.', () => {
  const c = '#58b0a0', k = group(ball(c, 2.1, .7, 2.4, 0, .75, -.1), ball('#c98a3c', 2.3, 1.2, 2.5, 0, 1.1, -.2, 9), R(cyl('#ffbf3a', 1.25, 1.25, .5, 0, 2, -.1, 18), PI / 2, 0, 0), torus('#a8671c', 1.2, .12, 0, 2, .17), cyl('#ffbf3a', .16, .16, .3, 0, 3.25, -.1, 7), torus('#ffbf3a', .2, .06, 0, 3.45, -.1), R(cone(c, .2, .6, 0, .7, -1.5, 5), -1.9, 0, 0)); for (let i = 0; i < 12; i++) { const a = i / 12 * 6.28; k.add(R(box('#3a2a5c', .08, i % 3 ? .16 : .3, .06, sin(a) * .88, 2 + cos(a) * .88, .22), 0, 0, -a)); }
  k.add(R(cyl(GL('#fff4c8', .55), 1.08, 1.08, .06, 0, 2, .17, 18), PI / 2, 0, 0));
  const lg = o => { const g = group(); for (const s of [-1, 1]) { const z = (s > 0) === (o > 0) ? .7 : -.9; g.add(cyl(c, .3, .34, .6, s * .85, .3, z, 7), ball('#3f8f82', .7, .2, .7, s * .85, .08, z + .05, 7)); } return P(0, 0, 0, g); };
  return [P(0, 0, 0, k), P(0, 2, .26, box('#3a2a5c', .1, .85, .05, 0, .36, 0), cone('#3a2a5c', .14, .25, 0, .85, 0, 4)), P(0, 2, .3, box('#e5483f', .13, .55, .05, 0, .22, 0), ball('#e5483f', .24, .24, .1, 0, 0, 0, 7)), P(0, .85, 1.05, ball(c, .55, .5, .7, 0, 0, .1), ball(c, .95, .85, .9, 0, .2, .6), eyes(.27, .36, .9, .19), smile(.18, 0, .1, 1.05), torus('#6a4a2a', .22, .03, -.27, .36, 1.12), torus('#6a4a2a', .22, .03, .27, .36, 1.12)), lg(1), lg(-1)];
}, (p, t, m, n, g) => { p[1].rotation.z = t * 1.6; p[2].rotation.z = t * .13 + 1; legs(p[4], p[5], t, m, 4, .25); g.rotation.z = sin(t * 4) * .04 * m; p[3].position.z = 1.05 - n * .35 + sin(t * 1.3) * .06; p[3].rotation.y = sin(t * .8) * .35 * (1 - n); });

D('thundercloud-of-eyes', 'Nosy Cloud', 'epic', 'monster', 'hover', 1.8, 4.2, 'It rains because it cannot stop staring.', () => {
  const c = '#6f5ab8', c2 = '#8a74d6', E = (x, y, z, r, k) => { const e = eye(0, 0, 0, r, k); e.position.set(x, 0, z); e.rotation.y = Math.atan2(x, z) * .8; e.position.y = y; return e; }, rn = o => { const g = group(); for (let i = 0; i < 9; i++) g.add(ball(GL('#6fd8ff'), .1, .36, .1, sin(i * 2.4 + o) * 1.1, i * .16, cos(i * 1.7 + o) * .6, 5)); return P(0, .1, 0, g); };
  return [P(0, 2.9, 0, ball(c, 2.6, 1.5, 1.7, 0, 0, 0), ball(c2, 1.5, 1.4, 1.4, -.9, .3, 0), ball(c2, 1.6, 1.6, 1.4, .5, .45, 0), ball(c, 1.3, 1, 1.2, 1.35, -.05, 0), ball(c, 1.2, .9, 1.2, -1.5, -.1, 0)), P(0, 2.9, 0, E(.35, .4, .72, .38, '#3fc04a'), E(-1.5, 0, .55, .2, '#e5483f'), E(1.05, -.25, .62, .17, '#1b2430')), P(0, 2.9, 0, E(-.75, .42, .66, .28, '#2f7fe0'), E(1.5, .1, .55, .24, '#ffa32e'), E(-.25, -.35, .8, .16, '#8a3fc0')), P(0, 2.9, 0, E(-1.1, -.28, .62, .17, '#ffa32e'), E(.45, -.4, .74, .2, '#e0408a'), E(-.15, .85, .52, .17, '#1b2430')), rn(0), P(.1, 1.75, .1, R(box(GL('#ffe94a', 1), .28, .75, .1, .1, .25, 0), 0, 0, -.4), R(box(GL('#ffe94a', 1), .5, .16, .1, .05, -.05, 0), 0, 0, -.2), R(cone(GL('#ffe94a', 1), .17, .8, 0, -.45, 0, 4), PI, 0, .25))];
}, (p, t, m, n, g) => { g.position.y = sin(t * 1.3) * .14; for (let i = 1; i < 4; i++) p[i].scale.y = ((t * .3 + i * .33) % 1) > .94 ? .12 : 1; for (let i = 1; i < 4; i++) p[i].position.x = sin(t * .9 + i) * .06 * (1 - n); p[0].scale.set(1 + sin(t * 2) * .03, 1 - sin(t * 2) * .04, 1); const q = t * 1.1 % 1; p[4].position.y = 1 - q * .9; p[4].scale.y = 1 - q * .3; p[5].scale.setScalar((t * .45 % 1) > .7 ? 1 + n * .3 : .001); });

D('lotus-queen', 'The Lotus Queen', 'legendary', 'creature', 'still', 0, 4.7, 'Opens once every hundred years. Hello, lucky you.', () => {
  const ring = (n, r, h, w, tilt, c, y, o = 0) => { const g = group(); for (let i = 0; i < n; i++) { const a = i / n * 6.28 + o, k = group(ball(c[i % c.length], w, h, .22, 0, h * .42, 0, 8)); k.position.set(sin(a) * r, 0, cos(a) * r); k.rotation.set(tilt, a, 0, 'YXZ'); g.add(k); } return P(0, y, 0, g); };
  const q = group(ball(GL('#fff0b8', .75), 1.25, 1.7, 1.15, 0, .5, 0, 12), ball(GL('#fff0b8', .75), 1.15, 1.1, 1.05, 0, 1.6, 0, 12), eyes(.26, 1.68, .42, .19, '#5a2a8a'), smile(.17, 0, 1.4, .5, '#a0406a', .2), ball('#ff9ab8', .24, .15, .08, -.43, 1.45, .4, 6), ball('#ff9ab8', .24, .15, .08, .43, 1.45, .4, 6)); for (let i = 0; i < 7; i++) { const a = i / 7 * 6.28; q.add(cone('#ffb52e', .13, .6, cos(a) * .36, 2.35, sin(a) * .36, 5), ball('#ff5f9a', .16, .16, .16, cos(a) * .36, 2.68, sin(a) * .36, 6)); }
  const mt = group(); for (let i = 0; i < 9; i++) { const a = i * .7, r = 1.5 + (i % 3) * .35; mt.add(ball(GL('#b8ffe8', 1), .15, .15, .15, cos(a) * r, 1.6 + (i * 5 % 9) * .32, sin(a) * r, 6)); }
  return [P(0, 0, 0, cyl('#4f9f4a', 2.2, 2, .2, 0, .1, 0, 16), cyl('#6fc05a', 1.7, 1.7, .1, 0, .22, 0, 14)), ring(9, .7, 2, 1.1, 1.1, ['#e0569a', '#f078b0'], .3), ring(8, .6, 2.3, 1, .62, ['#ff9ccb', '#ffb4d8'], .35, .3), ring(6, .5, 1.9, .8, .25, ['#ffd9ec', '#ffe8f4'], .4), P(0, 1.8, 0, q), P(0, 0, 0, mt)];
}, (p, t, m, n) => { const o = 1 + sin(t * 1.1) * .06 + n * .12; for (let i = 1; i < 4; i++) { const k = 1 + (o - 1) * (1 + i * .3); p[i].scale.set(k, 2 - k, k); p[i].rotation.y = sin(t * .5 + i) * .12; } p[4].position.y = 1.75 + sin(t * 1.4) * .15; p[4].rotation.z = sin(t * .9) * .08; p[5].rotation.y = t * .6; p[5].position.y = sin(t * .8) * .2; });

D('bathtub-kraken', 'Bathtub Kraken', 'legendary', 'monster', 'wander', 2, 4.4, 'The sea was full. The tub was free.', () => {
  const st = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 6, 0, PI * 2, PI / 2, PI / 2), mat('#fbfbff')); st.scale.set(2, 1.25, 1.35); st.position.y = 1.9; const rim = R(torus('#ffffff', 1, .09, 0, 1.92, 0), PI / 2, 0, 0); rim.scale.set(2, 1.35, 1.6);
  const w = R(disc('#48b8d8', 1, 0, 1.84, 0, 18), 0, 0, 0); w.scale.set(1.92, 1, 1.28);
  const T = '#e0568a', tn = (x, z, s, c) => { const pts = [[0, 0, 0], [s * .5, .7, .15], [s * 1, 1, .25], [s * 1.35, 1.7, .2], [s * 1.05, 2.3, .1], [s * .6, 2.15, .1]], g = group(tube(c, pts, .34, .12, 8)); for (let i = 1; i < 6; i++) g.add(ball('#ffd0e0', .2, .2, .16, pts[i][0], pts[i][1], pts[i][2] + .3 - i * .035, 6)); return P(x, 1.7, z, g); };
  const ft = s => { const g = group(); for (const z of [-.6, .6]) g.add(seg('#ffbf3a', [s * .95, 1, z], [s * 1.2, .25, z * 1.15], .16, .12), ball('#ffbf3a', .5, .3, .62, s * 1.22, .15, z * 1.15 + .08, 7)); return g; };
  return [P(0, 0, 0, st, rim, w, cyl('#c9ccd8', .1, .1, .7, 1.75, 2.2, -.4), R(cyl('#c9ccd8', .1, .1, .5, 1.6, 2.5, -.4), 0, 0, PI / 2)), P(0, 2.2, 0, ball(T, 1.7, 2, 1.5, 0, .6, 0, 11), ball('#c23f74', .4, .3, .2, -.4, 1.3, .5, 6), eyes(.42, .62, .55, .38, '#1b2430', '#fff3a8'), smile(.24, 0, .1, .74), ball('#6fd0f0', 1.6, .8, 1.5, 0, 1.55, -.05, 9), R(torus('#ffffff', .72, .12, 0, 1.4, 0), PI / 2, 0, 0), ...[0, 1, 2, 3].map(i => ball('#ffffff', .24, .24, .16, -.55 + i * .37, 1.68 + (i % 2) * .1, .56, 6))), tn(-1.2, .3, -1, T), tn(1.2, .3, 1, T), tn(-.8, -.6, -.7, '#c23f74'), tn(.8, -.6, .7, '#c23f74'), P(0, 0, 0, ft(-1), ft(1)), P(0, 1.95, 0, ...[...Array(12)].map((_, i) => ball(GL('#dff8ff', .5), .35 + (i % 3) * .14, .32 + (i % 3) * .1, .36, cos(i * .524) * 1.6, sin(i * 2) * .08, sin(i * .524) * 1.02, 7)))];
}, (p, t, m, n, g) => { for (let i = 0; i < 4; i++) { const s = i % 2 ? 1 : -1; p[2 + i].rotation.z = s * (sin(t * 1.8 + i * 1.3) * .22 - n * .2); p[2 + i].rotation.x = sin(t * 1.4 + i) * .2; } p[1].position.y = 2.2 + sin(t * 1.6) * .14; p[1].rotation.y = sin(t * .7) * .4 * (1 - n); g.position.y = abs(sin(t * 6)) * .16 * m; g.rotation.z = sin(t * 6) * .05 * m; p[7].position.y = 1.95 + sin(t * 3) * .05; });

D('lighthouse-snail', 'Lighthouse Snail', 'legendary', 'creature', 'wander', 1, 6, 'Guides lost ships home. Very, very slowly.', () => {
  const c = '#4a8fe0', b = mat('#fff2a0', { opacity: .3, emissive: '#ffe98a', ei: .8 }), l = group(); for (let i = 0; i < 5; i++) { const r = 1.15 - i * .13; l.add(cyl(i % 2 ? '#fffaf0' : '#e5403c', r - .13, r, .78, 0, 1.35 + i * .78, -.5, 12)); }
  l.add(ball('#8a5a3c', 2.6, 1, 2.6, 0, .95, -.5, 10), cyl('#3a4260', .85, .75, .16, 0, 4.98, -.5, 12), cyl('#3a4260', .1, .1, .95, .5, 5.45, -.5, 5), cyl('#3a4260', .1, .1, .95, -.5, 5.45, -.5, 5), cone('#e5403c', .85, .7, 0, 6.2, -.5, 10), ball('#ffd45c', .2, .2, .2, 0, 6.55, -.5, 6), box('#3a2a20', .5, .8, .2, 0, 1.7, .55), box('#ffd45c', .3, .36, .12, .1, 3, .33), box('#ffd45c', .3, .36, .12, -.12, 4.1, .2));
  return [P(0, 0, 0, ball(c, 1.7, .7, 4.4, 0, .3, -.1, 11), ball('#8fc0ff', 1.9, .22, 4.6, 0, .1, -.1, 11), l), P(0, .5, 1.7, tube(c, [[0, -.1, -.3], [0, .5, .1], [0, 1, .25]], .5, .45), ball(c, 1.1, .95, 1, 0, 1.15, .35), seg(c, [-.25, 1.45, .4], [-.42, 2.05, .5], .1), seg(c, [.25, 1.45, .4], [.42, 2.05, .5], .1), eyes(.42, 2.15, .5, .27), smile(.24, 0, 1.1, .82), ball('#ff9a9a', .24, .16, .1, -.4, 1.1, .75, 6), ball('#ff9a9a', .24, .16, .1, .4, 1.1, .75, 6)), P(0, 5.45, -.5, ball(GL('#fff2a0', 1.2), .8, .85, .8, 0, 0, 0, 10)), P(0, 5.45, -.5, R(cone(b, .75, 3, 1.75, 0, 0, 10), 0, 0, PI / 2), R(cone(b, .75, 3, -1.75, 0, 0, 10), 0, 0, -PI / 2))];
}, (p, t, m, n, g) => { p[3].rotation.y = t * 1.3; p[2].scale.setScalar(1 + sin(t * 4) * .06); p[1].rotation.y = sin(t * .7) * .3 * (1 - n); p[1].rotation.x = sin(t * 1.5) * .05 - n * .12; const k = sin(t * 3) * .03 * (.4 + m); p[0].scale.z = 1 + k; g.rotation.z = sin(t * 1.5) * .015; }, 0.9);

D('the-plug', 'The Swamp Plug', 'secret', 'thing', 'still', 0, 6, 'Whatever you do, do not pull it. Who holds the chain?', () => {
  const ch = group(); for (let i = 0; i < 9; i++) { const l = torus('#ffc93a', .27, .075, 0, i * .43, 0); l.rotation.y = i % 2 ? PI / 2 : 0; l.scale.y *= 1.15; ch.add(l); }
  const sw = (r, c, w) => { const g = group(); for (let i = 0; i < 3; i++) g.add(R(torus(c, r, w, 0, 0, 0, 1.5), -PI / 2, 0, i * 2.094)); return g; }, fish = group(); for (let i = 0; i < 3; i++) { const a = i * 2.094, f = group(ball(['#ff8a2a', '#ff5f9a', '#ffe04a'][i], .3, .4, .75, 0, 0, 0, 7), R(cone(['#ff8a2a', '#ff5f9a', '#ffe04a'][i], .25, .4, 0, 0, -.5, 4), PI / 2, 0, 0), eyes(.12, .08, .24, .08)); f.position.set(cos(a) * 2.15, 0, sin(a) * 2.15); f.rotation.y = -a; fish.add(f); }
  return [P(0, 0, 0, cyl('#164a58', 2.6, 2.7, .1, 0, .05, 0, 22), R(torus('#d6dce8', 1.25, .2, 0, .25, 0), PI / 2, 0, 0)), P(0, .3, 0, cyl('#2b2f3a', 1.05, .85, .7, 0, .35, 0, 16), cyl('#3d4352', 1.15, 1.15, .2, 0, .75, 0, 16), torus('#ffc93a', .36, .1, 0, 1.15, 0), R(box('#e5403c', .2, .06, 1, 0, .88, .55), 0, .8, 0), R(box('#e5403c', .2, .06, 1, 0, .88, .55), 0, -.8, 0)), P(0, 1.85, 0, ch), P(0, .16, 0, sw(1.6, GL('#4ff0ff', 1), .09)), P(0, .13, 0, sw(2.1, GL('#4ff0ff', 1), .07)), P(0, .5, 0, fish), P(0, 5.7, 0, ball(GL('#fff2b0', 1), .9, .5, .9, 0, .3, 0, 9), ball(GL('#fff2b0', 1), .16, .16, .16, .8, 0, .1, 5), ball(GL('#fff2b0', 1), .16, .16, .16, -.7, .1, -.3, 5), ball(GL('#fff2b0', 1), .12, .12, .12, .2, -.4, .7, 5))];
}, (p, t, m, n) => { const tug = Math.max(0, sin(t * 1.6)) ** 3; p[1].position.y = .3 + tug * .22 + sin(t * 30) * .02 * tug; p[1].rotation.z = sin(t * 22) * .03 * tug; p[2].position.y = 1.85 + tug * .22; p[2].rotation.z = sin(t * 1.1) * .03; p[2].rotation.y = sin(t * .6) * .4; p[3].rotation.y = -t * 2.4; p[4].rotation.y = -t * 1.6; p[5].rotation.y = -t * (1.1 + n); p[5].position.y = .55 + sin(t * 2) * .12; p[6].rotation.y = t; p[6].scale.setScalar(1 + sin(t * 3) * .12); }, 0.94);

D('the-big-hello', 'The Big Hello', 'secret', 'monster', 'still', 0, 6, 'The swamp has waited all its life to wave at you.', () => {
  const c = '#8fd06a', d = '#6aa84e', f = (x, h, w, a) => { const g = group(tube(c, [[0, -.1, 0], [0, h * .5, .04], [0, h, .12]], w, w * .85, 8), ball('#fff0c0', w * 1.1, w * 1.4, .2, 0, h * 1.02, -w * .7, 7), box(d, w * 1.5, .06, .1, 0, h * .5, w * .95)); const q = P(x, 4.4 - abs(x) * .16, 0, g); q.userData.a = a; return q; };
  const b = group(cyl('#1f6a68', 2.4, 2.6, .14, 0, .05, 0, 20), R(torus('#4a8f86', 1.7, .1, 0, .14, 0), PI / 2, 0, 0), cyl(c, .85, 1.15, 2.6, 0, 1.2, 0, 10), ball(c, 2.9, 2.9, 1.3, 0, 3.4, 0, 11), torus('#ff8a5c', .98, .16, 0, 2.1, 0)); b.children[4].rotation.x = PI / 2; b.add(flower('#ff9fcf', 0, 2.15, 1.05, 1.6)); for (let i = 0; i < 9; i++) { const a = i * .7; b.add(R(cone(i % 2 ? d : '#a9dc7c', .2, 1, cos(a) * 1, 1.5, sin(a) * 1, 4), PI, 0, 0)); if (i % 2) b.add(cyl('#5dab52', .5, .5, .08, cos(a) * 2, .18, sin(a) * 2, 9)); }
  return [P(0, 0, 0, b), P(0, 3.4, .5, ball('#fffdf0', 1.7, 1.5, .8, 0, 0, 0, 12), ball(GL('#ffb02e', 1), .85, .9, .3, 0, 0, .32, 12), ball('#1b2430', .42, .5, .2, 0, 0, .46, 9), ball('#ffffff', .2, .2, .1, .16, .2, .54, 6)), f(-1.05, 1.35, .3), f(-.36, 1.75, .33), f(.36, 1.65, .33), f(1.02, 1.25, .28), P(1.2, 2.9, .1, tube(c, [[0, 0, 0], [.7, .35, .1], [1.1, 1, .15]], .4, .3, 8), ball('#fff0c0', .4, .5, .2, 1.15, 1.1, -.12, 7))];
}, (p, t, m, n, g) => { g.rotation.z = sin(t * (1.5 + n * .5)) * (.08 + n * .06); for (let i = 0; i < 4; i++) { p[2 + i].rotation.z = (1.5 - i) * .13 + sin(t * 1.7 + i) * .04; p[2 + i].rotation.x = Math.max(0, sin(t * 2.2 - i * .7)) * .55; } p[6].rotation.z = sin(t * 1.6) * .15 - .1; p[1].scale.y = (t * .23 % 1) > .95 ? .1 : 1; p[1].position.x = sin(t * .8) * .12 * (1 - n); }, 0.93);
export default { look, buildScenery, anomalies };
