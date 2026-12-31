// Whispering Woods: a friendly but strange oak forest at blue-green dusk.
import * as THREE from 'three';
import { mat, box, ball, rock, cone, cyl, torus, disc, group, at, rng, bake } from '../kit.js';

const S = Math.sin, C = Math.cos, PI = Math.PI;
// Dark base plus emissive keeps the colour strong instead of washing out to white
const glow = (c, i = .75) => { const k = new THREE.Color(c), d = '#' + k.clone().multiplyScalar(.25).getHexString(); k.setRGB(k.r ** 1.6, k.g ** 1.6, k.b ** 1.6); return mat(d, { emissive: '#' + k.getHexString(), ei: i }); };
const R = (m, x = 0, y = 0, z = 0) => { m.rotation.set(x, y, z); return m; };
// Moves a loose list of meshes together
const G = (x, y, z, ...kids) => { const g = group(...kids.flat()); g.position.set(x, y, z); return g; };

// ---------------------------------------------------------------- scenery
const curve = (pts, n) => new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], 0, p[1]))).getSpacedPoints(n);
const PATHS = [
  [[0, 82], [0, 62], [-7, 46], [1, 32], [1, 20], [-7, 6], [-11, -10], [-5, -30], [3, -46], [4, -76]],
  [[-6, 46], [-20, 44], [-38, 50]],
  [[-4, 50], [14, 52], [30, 46], [40, 38]],
  [[-11, -12], [-26, -18], [-44, -28]],
  [[-5, 2], [12, 6], [24, -8], [33, -16], [42, -17], [54, -17], [62, -8]],
];
const BROOK = [[-120, 8], [-84, 14], [-58, 25], [-34, 20], [-12, 27], [1, 26], [16, 25], [36, 16], [58, 21], [84, 10], [120, 14]];

function ribbon(color, pts, w, y, r) {
  const v = []; let pl, pr;
  pts.forEach((p, i) => {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1;
    const k = w / 2 * (.85 + r() * .3), L = [p.x + dz / l * k, y, p.z - dx / l * k], Q = [p.x - dz / l * k, y, p.z + dx / l * k];
    if (pl) v.push(...pl, ...pr, ...L, ...pr, ...Q, ...L);
    pl = L; pr = Q;
  });
  // make every triangle face up
  for (let i = 0; i < v.length; i += 9) {
    const cr = (v[i + 5] - v[i + 2]) * (v[i + 6] - v[i]) - (v[i + 3] - v[i]) * (v[i + 8] - v[i + 2]);
    if (cr < 0) for (let k = 0; k < 3; k++) { const s = v[i + 3 + k]; v[i + 3 + k] = v[i + 6 + k]; v[i + 6 + k] = s; }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.computeVertexNormals();
  return new THREE.Mesh(g, typeof color === 'string' ? mat(color) : color);
}

function buildScenery() {
  const root = new THREE.Group(), colliders = [], boxes = [], r = rng(11), cells = new Map(), lights = new THREE.Group();
  const put = (o, x, z, ry = 0, s = 1) => {
    if (o.isMesh) { const y = o.position.y, w = group(o); o.position.set(0, 0, 0); w.position.y = y; o = w; }
    const k = Math.floor((x + 120) / 60) + '_' + Math.floor((z + 120) / 60);
    if (!cells.has(k)) cells.set(k, new THREE.Group());
    at(o, x, o.position.y, z, ry, s); cells.get(k).add(o);
  };
  const lit = (o, x, y, z, s = 1) => lights.add(at(o, x, y, z, 0, s));
  const pick = a => a[r() * a.length | 0];
  const paths = PATHS.map((p, i) => curve(p, i ? 26 : 70)), brook = curve(BROOK, 110), allPath = paths.flat();
  const near = (list, x, z) => { let m = 1e9; for (const p of list) { const d = (p.x - x) ** 2 + (p.z - z) ** 2; if (d < m) m = d; } return Math.sqrt(m); };

  // ground: low-poly patchwork
  {
    const g = new THREE.PlaneGeometry(300, 300, 92, 92).rotateX(-PI / 2).toNonIndexed(), p = g.attributes.position, col = new Float32Array(p.count * 3);
    const a = new THREE.Color('#3f7d55'), b = new THREE.Color('#5a9a55'), c = new THREE.Color('#2f6b5c'), o = new THREE.Color();
    for (let i = 0; i < p.count; i += 3) {
      const x = p.getX(i), z = p.getZ(i), n = S(x * .07 + S(z * .05) * 2) * C(z * .06 + 1) * .5 + .5;
      o.copy(a).lerp(n > .5 ? b : c, Math.abs(n - .5) * 1.5).multiplyScalar(.93 + r() * .14);
      for (let k = 0; k < 3; k++) o.toArray(col, (i + k) * 3);
    }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
    root.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95 })));
    const flat = new THREE.Group();
    flat.add(ribbon('#6f6a4c', brook, 8.6, .03, r));
    paths.forEach((q, i) => { flat.add(ribbon('#8a7350', q, i ? 3.6 : 4.8, .05 + i * .004, r)); flat.add(ribbon('#a58c62', q, i ? 2.3 : 3.2, .08 + i * .004, r)); });
    root.add(bake(flat));
    root.add(ribbon(mat('#2c8fa6', { emissive: '#0f6a86', ei: .5, rough: .4 }), brook, 5.8, .11, r));
  }

  // trees
  const LEAF = ['#2f7f62', '#3a8f5e', '#2a7068', '#4c9c58', '#33866f'], BARK = ['#5d4a3c', '#6b5442', '#54463f'];
  const oak = (big) => {
    const g = new THREE.Group(), h = 5 + r() * 2.5, b = pick(BARK), l = pick(LEAF), l2 = pick(LEAF);
    g.add(cyl(b, .5, .85, h, 0, h / 2, 0, 6), cone(b, 1.5, 1.6, 0, .7, 0, 5));
    g.add(R(cyl(b, .16, .3, 3, 1.1, h * .8, 0, 5), 0, 0, -.8), R(cyl(b, .16, .3, 3, -1, h * .86, .3, 5), 0, 0, .8));
    const n = big ? 5 : 3;
    for (let i = 0; i < n; i++) { const a = i / n * PI * 2 + r(), q = 1.7 + r() * .6; g.add(R(rock(i % 2 ? l : l2, 4.2 + r(), 3.2 + r(), 4.2 + r(), C(a) * q, h + .5 + r() * 1.3, S(a) * q), r(), r() * 6, 0)); }
    g.add(R(rock('#5fb062', 3.8, 3, 3.8, 0, h + 2.7, 0), .3, r() * 6, 0));
    return g;
  };
  const LAND = [[12, -13, 13], [-42, 51, 14], [44, 45, 8], [-48, -30, 14], [44, -17, 12], [4, -60, 9], [1, 26, 8], [0, 70, 11], [0, 76, 10]];
  const free = (x, z, m) => LAND.every(l => Math.hypot(x - l[0], z - l[1]) > l[2] + m);
  const trees = [];
  for (let i = 0; i < 900 && trees.length < 74; i++) {
    const a = r() * PI * 2, d = Math.sqrt(r()) * 79, x = C(a) * d, z = S(a) * d;
    if (!free(x, z, 0) || near(allPath, x, z) < 4.6 || near(brook, x, z) < 5 || trees.some(t => Math.hypot(t[0] - x, t[1] - z) < 7.5)) continue;
    const s = .85 + r() * .5; trees.push([x, z]); put(oak(true), x, z, r() * 6, s); colliders.push({ x, z, r: 1.05 * s });
  }
  // soft wall
  for (let i = 0; i < 250; i++) {
    const ring = i % 3, a = i / 250 * PI * 2 + r() * .02, d = 84 + ring * 9 + r() * 5, x = C(a) * d, z = S(a) * d;
    if (Math.hypot(x, z - 76) < 11) continue;
    put(oak(false), x, z, r() * 6, 1.25 + ring * .3 + r() * .4);
    if (ring === 0) { const b = rock(pick(LEAF), 7, 4.5, 5, 0, 1.4, 0); put(b, C(a + .02) * (d + 1), S(a + .02) * (d + 1), r() * 6); }
  }

  // small detail
  const spot = (m, f) => { for (let k = 0; k < 8; k++) { const a = r() * PI * 2, d = Math.sqrt(r()) * 82, x = C(a) * d, z = S(a) * d; if (near(allPath, x, z) > m && near(brook, x, z) > 3.6 && Math.hypot(x - 12, z + 13) > 6.5) return f(x, z); } };
  const GR = ['#5fae5b', '#79c062', '#4a9a62', '#8ccb66'];
  for (let i = 0; i < 1000; i++) spot(1.9, (x, z) => { const c = pick(GR), h = .5 + r() * .6; put(group(R(cone(c, .13, h, 0, h / 2, 0, 3), .15), R(cone(c, .11, h * .8, .18, h * .38, .05, 3), 0, 0, -.4), R(cone(c, .11, h * .7, -.17, h * .33, 0, 3), 0, 0, .45)), x, z, r() * 6, 1 + r() * .5); });
  const FL = ['#ffe28a', '#ffffff', '#e39bff', '#8ad8ff'];
  for (let i = 0; i < 230; i++) spot(2, (x, z) => { const c = pick(FL); put(group(cone('#4a9a62', .05, .6, 0, .3, 0, 3), rock(c, .32, .2, .32, 0, .62, 0)), x, z, r() * 6, .9 + r() * .6); });
  for (let i = 0; i < 130; i++) spot(2.2, (x, z) => put(rock(pick(['#7f8d8c', '#6d7f82', '#94a097']), .7 + r(), .5 + r() * .5, .6 + r() * .8, 0, .15, 0), x, z, r() * 6));
  for (let i = 0; i < 80; i++) spot(2.6, (x, z) => { const g = new THREE.Group(), c = pick(['#4fa35f', '#6cba5e']); for (let k = 0; k < 9; k++) { const q = k / 9 * PI * 2, w = group(R(cone(c, .13, .8, 0, .32, .28, 4), .75), R(cone(c, .1, .6, 0, .5, .72, 4), 1.7)); w.rotation.y = q; g.add(w); } put(g, x, z, r(), .8 + r() * .5); });
  for (let i = 0; i < 30; i++) spot(4, (x, z) => { if (!free(x, z, 0)) return; const c = pick(LEAF); put(group(rock(c, 2.4, 1.8, 2.2, 0, .7, 0), rock(pick(LEAF), 1.7, 1.4, 1.6, 1.1, .5, .3), rock('#e8657a', .25, .25, .25, .3, 1.5, .7), rock('#e8657a', .25, .25, .25, -.6, 1.1, .9)), x, z, r() * 6); colliders.push({ x, z, r: 1.1 }); });
  // glowing mushrooms, often by a tree
  const cy = glow('#59e8d4', .7);
  for (let i = 0; i < 95; i++) spot(2, (x, z) => { if (i < 60) { const t = pick(trees), a = r() * 6; x = t[0] + C(a) * 1.7; z = t[1] + S(a) * 1.7; } const s = .7 + r() * .8; put(cyl('#e6e0c8', .08, .12, .5, 0, .25, 0, 5), x, z, 0, s); lit(cone(cy, .34, .3, 0, 0, 0, 7), x, .55 * s, z, 1); lights.children.at(-1).scale.set(.34 * s, .3 * s, .34 * s); });

  // 1. giant hollow oak
  {
    const g = new THREE.Group(), b = '#6a5140', b2 = '#59443a';
    g.add(cyl(b, 3.6, 5, 15, 0, 7.5, 0, 11));
    for (let i = 0; i < 9; i++) { const a = i / 9 * PI * 2 + .35, w = group(R(cyl(i % 2 ? b : b2, .5, 1.3, 6.5, 0, 1.2, 4.6, 6), -1.02)); w.rotation.y = a; g.add(w); }
    for (let i = 0; i < 6; i++) { const a = i / 6 * PI * 2, w = group(R(cyl(b2, .6, 1.5, 10, 0, 16, 4.4, 6), .95)); w.rotation.y = a; g.add(w); }
    for (let i = 0; i < 9; i++) { const a = i / 9 * PI * 2; g.add(R(rock(LEAF[i % 5], 11, 7.5, 11, C(a) * 9, 19 + (i % 3) * 1.6, S(a) * 9), i, i, 0)); }
    for (let i = 0; i < 5; i++) { const a = i / 5 * PI * 2; g.add(R(rock(i % 2 ? '#5fb062' : '#4c9c58', 10, 7, 10, C(a) * 4.5, 24, S(a) * 4.5), i, i, 0)); }
    // hollow, faces the path
    const h = group(ball('#8a6b50', 5, 7.4, 2, 0, 3.4, 4.1, 12), ball('#2a1d1c', 4, 6.4, 2, 0, 3.2, 4.45, 12), disc('#7d6a4a', 2.6, 0, .12, 6)); h.rotation.y = -1.2; g.add(h);
    put(g, 12, -13); colliders.push({ x: 12, z: -13, r: 5.6 });
    const y = glow('#ffc861', .9), dir = [S(-1.2), C(-1.2)];
    [[-.9, 3.9], [.9, 3.9]].forEach(([s, h]) => lit(ball(y, .75, 1, .4), 12 + dir[0] * 5.35 + dir[1] * s, h, -13 + dir[1] * 5.35 - dir[0] * s));
    lights.children.slice(-2).forEach(o => { o.scale.set(.75, 1, .75); });
    for (let i = 0; i < 9; i++) { const a = i / 9 * PI * 2 + .2, d = 8 + (i % 3) * 1.4, hh = 9.5 + (i % 4) * 1.2, x = 12 + C(a) * d, z = -13 + S(a) * d; const c = box('#3a3230', .06, 17 - hh, .06, 0, (17 + hh) / 2, 0); put(c, x, z); lit(ball(y, 1, 1, 1), x, hh, z); lights.children.at(-1).scale.set(.8, 1.05, .8); put(group(cyl('#5a4636', .3, .45, .2, 0, hh + .55, 0, 6)), x, z); }
  }
  // 2. mushroom ring
  for (let i = 0; i < 10; i++) {
    const a = i / 10 * PI * 2, x = -42 + C(a) * 9, z = 51 + S(a) * 9, h = 2.2 + (i * 7 % 5) * .55, w = 1.5 + (i * 3 % 4) * .28, c = i % 2 ? '#e2574c' : '#c9478a';
    put(group(cyl('#efe6cf', .35, .55, h, 0, h / 2, 0, 8), cyl('#d8caa9', .8, .45, .25, 0, h * .7, 0, 8), ball(c, w * 2, w * 1.4, w * 2, 0, h + .1, 0, 10), cyl('#f5ead2', w * .86, w * .5, .35, 0, h - .12, 0, 10)), x, z); colliders.push({ x, z, r: Math.max(.75, w - .75) });
    for (let k = 0; k < 5; k++) { const q = k * 1.26 + i; lit(ball(cy, 1, 1, 1, 0, 0, 0, 6), x + C(q) * w * .74, h + .1 + w * .45, z + S(q) * w * .74, .34); }
  }
  put(disc('#4fae7c', 7, 0, .035, 0, 18), -42, 51);
  // 3. bridge over the brook (flat, you walk at ground height)
  {
    const g = new THREE.Group();
    for (let i = 0; i < 12; i++) g.add(box(i % 2 ? '#9a7448' : '#87643e', 5.6, .12, .72, 0, .15, -4.4 + i * .8));
    for (const s of [-1, 1]) { g.add(box('#6d4f35', .3, .25, 10, s * 2.7, 1.55, 0), box('#7d5c3d', .2, .18, 10, s * 2.7, .85, 0)); for (let k = -2; k <= 2; k++) g.add(cyl('#5d432e', .2, .24, 2, s * 2.7, 1, k * 2.4, 6), ball('#8a6a48', .5, .5, .5, s * 2.7, 2.05, k * 2.4, 6)); boxes.push({ x: 1 + s * 2.7, z: 26, w: .4, d: 10 }); }
    put(g, 1, 26); [[-1.7, 21.2], [3.7, 21.2], [-1.7, 30.8], [3.7, 30.8]].forEach(p => lit(ball(glow('#ffc861', .9), 1, 1, 1, 0, 0, 0, 8), p[0], 2.55, p[1], .55));
  }
  // 4. old treehouse
  {
    const g = new THREE.Group(), b = '#664e3e', w = '#a37a4c', w2 = '#8d683f';
    g.add(cyl(b, 1.1, 1.8, 15, 0, 7.5, 0, 8), cone(b, 3, 2.6, 0, 1, 0, 6));
    g.add(box(w2, 9, .4, 8, 0, 6.2, 0)); for (const s of [-1, 1]) g.add(R(box(b, .35, 5, .35, s * 2.4, 4.4, 0), 0, 0, s * -.8), R(box(b, .35, 5, .35, 0, 4.4, s * 2.2), s * .8));
    g.add(box(w, 5.6, 4, 4.6, -.6, 8.4, -.8), box('#5a3f2d', 1.5, 2.6, .2, -1.6, 7.7, 1.55)); for (let i = 0; i < 4; i++) g.add(box(w2, 5.7, .1, 4.7, -.6, 7 + i * .9, -.8));
    g.add(R(box('#b8543f', 4.2, .35, 6, -2.4, 11.2, -.8), 0, 0, .62), R(box('#c9614a', 4.2, .35, 6, 1.2, 11.2, -.8), 0, 0, -.62));
    for (let i = 0; i < 7; i++) g.add(box(w2, .2, 1.4, .2, -4.3 + i * 1.43, 7, 3.8)); g.add(box(w, 9, .2, .25, 0, 7.7, 3.8));
    for (const s of [-.5, .5]) g.add(box('#7d5c3d', .16, 6.6, .16, 2.4 + s, 3.2, 4.2)); for (let i = 0; i < 8; i++) g.add(box(w, 1.1, .14, .16, 2.4, .7 + i * .75, 4.2));
    for (let i = 0; i < 7; i++) { const a = i / 7 * PI * 2; g.add(R(rock(LEAF[i % 5], 7, 5, 7, C(a) * 4, 15 + i % 3, S(a) * 4), i, i, 0)); } g.add(rock('#5fb062', 7, 5, 7, 0, 18, 0));
    g.add(box('#d8c49a', .08, 4.4, .08, -3.6, 4, 2.6), R(torus('#3a3a40', .75, .25, -3.6, 1.5, 2.6), 0, .5));
    put(g, 44, 45, -2.2); colliders.push({ x: 44, z: 45, r: 2.1 });
    // glow follows the rotation of the house
    const y = glow('#ffc861', .9), h = new THREE.Group(); h.add(box(y, 1.3, 1.3, .16, .9, 8.7, 1.56), box(y, .16, 1.3, 1.4, 2.24, 8.7, -.8), ball(y, .5, .6, .5, -3, 8.6, 2.3, 7)); at(h, 44, 0, 45, -2.2); lights.add(h);
  }
  // 5. standing stones
  for (let i = 0; i < 9; i++) {
    const a = i / 9 * PI * 2 + .75, x = -48 + C(a) * 9, z = -30 + S(a) * 9, h = 4.6 + (i * 5 % 4) * .8, g = new THREE.Group();
    g.add(R(box('#7f8f95', 2.1, h * 2, 1.2, 0, 0, 0), (r() - .5) * .16, 0, (r() - .5) * .2), R(rock('#5f9f6a', 2.2, .8, 1.5, 0, h - .1, 0), 0, 1, 0), rock('#6d7f82', 1.6, 1, 1.4, 1, .2, .4));
    put(g, x, z, -a + PI / 2); colliders.push({ x, z, r: 1.25 });
    const m = new THREE.Group(), u = glow('#6fe0ff', .9); for (const s of [-1, 1]) m.add(R(box(u, .16, 1, .06, -.2, h * .62, s * .78), 0, 0, .5), R(box(u, .16, 1, .06, .25, h * .62, s * .78), 0, 0, -.5), box(u, .7, .16, .06, 0, h * .4, s * .78)); at(m, x, 0, z, -a + PI / 2); lights.add(m);
  }
  put(group(cyl('#8b9a9c', 2.4, 2.8, .5, 0, .25, 0, 9)), -48, -30); lit(torus(glow('#6fe0ff', .9), 1.5, .12), -48, .53, -30); lights.children.at(-1).rotation.x = PI / 2; lights.children.at(-1).scale.setScalar(1.5); colliders.push({ x: -48, z: -30, r: 2.6, low: true });
  // 6. fallen log tunnel, along x
  {
    const g = new THREE.Group();
    for (let i = 0; i < 16; i++) { const a = i / 16 * PI * 2, y = 2.6 + S(a) * 3.7, z = C(a) * 3.7; if (y < -.6) continue; g.add(R(box(BARK[i % 3], 16, .7, 1.6, 0, y, z), -a + PI / 2), R(box('#b08a5c', 16.5, .3, 1.4, 0, 2.6 + S(a) * 3.35, C(a) * 3.35), -a + PI / 2)); }
    for (let i = 0; i < 7; i++) g.add(rock(GR[i % 4], 3, .8, 2.6, -6.5 + i * 2.2, 6.55, (i % 3 - 1) * .9)); g.add(R(cyl(BARK[0], .5, .8, 4, 3, 7.4, 1.4, 6), .5), rock(LEAF[1], 2.4, 1.8, 2.4, 3, 9.4, 2.6));
    for (let i = 0; i < 4; i++) g.add(cyl('#e6e0c8', .12, .16, .7, -5 + i * 2.6, 7, 1.2 - i % 2 * 2.6, 5));
    put(g, 44, -17); for (const s of [-1, 1]) boxes.push({ x: 44, z: -17 + s * 3.7, w: 16, d: 1.1 });
    for (let i = 0; i < 4; i++) { const o = cone(cy, .55, .5, 0, 0, 0, 8); o.scale.set(.6, .5, .6); o.position.set(39 + i * 2.6, 7.5, -15.8 - i % 2 * 2.6); lights.add(o); }
    for (let i = 0; i < 5; i++) lit(ball(cy, 1, 1, 1, 0, 0, 0, 6), 38.5 + i * 2.8, 5.55, -17 + (i % 2 ? .8 : -.8), .3);
  }
  // 7. moon gate
  {
    const g = new THREE.Group(); for (let i = 0; i < 18; i++) { const a = i / 18 * PI * 2, y = 3.9 + S(a) * 4.7; if (y < -.3) continue; g.add(R(box(i % 2 ? '#9aa8a6' : '#84949a', 1.5, 1.6, 1.5, C(a) * 4.7, y, 0), 0, 0, a)); if (i % 3 === 0) g.add(R(rock('#4c9c58', 1.5, 1, 1.9, C(a) * 5.3, 3.9 + S(a) * 5.3, 0), i, 0, 0)); }
    for (const s of [-1, 1]) { g.add(box('#7b8b8e', 3, 1.6, 2.4, s * 5, .6, 0)); colliders.push({ x: 4 + s * 4.9, z: -60, r: 1.4 }); }
    for (let i = 0; i < 6; i++) g.add(box('#5fae5b', .1, 1 + i % 3 * .7, .1, -2.5 + i, 7.2 - Math.abs(i - 2.5) * .35 - (i % 3) * .35, .5));
    put(g, 4, -60); lit(torus(glow('#fff0a8', .9), 3.85, .12), 4, 3.9, -60); lights.children.at(-1).scale.setScalar(3.85);
  }
  // signpost where the first paths split
  put(group(cyl('#6d4f35', .15, .2, 3.4, 0, 1.7, 0, 6), R(box('#a37a4c', 1.9, .5, .14, .6, 2.9, .1), 0, .2, .06), R(box('#8d683f', 1.7, .5, .14, -.6, 2.2, .1), 0, -.2, -.05)), 3.4, 53); colliders.push({ x: 3.4, z: 53, r: .4 });

  for (const c of cells.values()) root.add(bake(c));
  root.add(bake(lights));

  // sky: moon and stars, not touched by fog
  const moon = new THREE.Mesh(new THREE.CircleGeometry(11, 28), new THREE.MeshBasicMaterial({ color: '#eafff0', fog: false, toneMapped: false })); moon.position.set(-58, 66, -140); moon.lookAt(0, 0, 0); root.add(moon);
  const dot = document.createElement('canvas'); dot.width = dot.height = 32; { const x = dot.getContext('2d'), q = x.createRadialGradient(16, 16, 1, 16, 16, 16); q.addColorStop(0, '#fff'); q.addColorStop(.35, 'rgba(255,255,255,.8)'); q.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = q; x.fillRect(0, 0, 32, 32); }
  const map = new THREE.CanvasTexture(dot), pts = (n, f, o) => { const a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set(f(i), i * 3); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); const p = new THREE.Points(g, new THREE.PointsMaterial({ map, transparent: true, depthWrite: false, ...o })); p.frustumCulled = false; root.add(p); return p; };
  pts(170, () => { const a = r() * PI * 2, e = .3 + r() * 1.1; return [C(a) * C(e) * 165, S(e) * 165, S(a) * C(e) * 165]; }, { size: 1.7, color: '#dffcff', fog: false });
  const seeds = Array.from({ length: 130 }, () => [r() * 150 - 75, .8 + r() * 3.4, r() * 150 - 75, r() * 6.28, .3 + r() * .5]);
  const flies = pts(130, i => seeds[i].slice(0, 3), { size: .5, color: '#f4ff8a', blending: THREE.AdditiveBlending }), fp = flies.geometry.attributes.position;
  // light flecks that drift down the brook
  const fleck = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 6).rotateX(-PI / 2), mat('#c9fbff', { opacity: .55 }), 46), mx = new THREE.Matrix4(); fleck.frustumCulled = false; root.add(fleck);
  return { group: root, colliders, boxes, update(dt, t) {
    for (let i = 0; i < 130; i++) { const s = seeds[i], k = t * s[4] + s[3]; fp.setXYZ(i, s[0] + S(k) * 2.5, s[1] + S(k * 1.7) * .7, s[2] + C(k * .8) * 2.5); } fp.needsUpdate = true;
    for (let i = 0; i < 46; i++) { const u = (i * 2.37 + t * .8) % 108, j = u | 0, f = u - j, a = brook[j], b = brook[j + 1], o = (i % 5 - 2) * .75; mx.makeScale(.55 + S(t * 2 + i) * .2, 1, .1); mx.setPosition(a.x + (b.x - a.x) * f, .16, a.z + (b.z - a.z) * f + o); fleck.setMatrixAt(i, mx); } fleck.instanceMatrix.needsUpdate = true;
  } };
}

// ---------------------------------------------------------------- anomalies
// P: one rigid part, baked once and shared. The position is its pivot.
const cache = new Map();
const P = (key, x, y, z, f) => { if (!cache.has(key)) cache.set(key, bake(group(...f().flat(3)))); const g = cache.get(key).clone(); g.position.set(x, y, z); return g; };
// A big eye that looks to +z
const eye = (x, y, z, s, px = 0, py = 0, iris = '#1c1a22') => [ball('#ffffff', s, s, s * .8, x, y, z), ball(iris, s * .58, s * .62, s * .3, x + px * s, y + py * s, z + s * .33), ball('#ffffff', s * .2, s * .2, s * .12, x + px * s + s * .12, y + py * s + s * .15, z + s * .47, 6)];
const eyes = (dx, y, z, s, px, py, iris) => [eye(-dx, y, z, s, px, py, iris), eye(dx, y, z, s, px, py, iris)];
// Smooth walk amount 0..1
const gait = () => { let a = 0; return (dt, moving) => (a += ((moving ? 1 : 0) - a) * Math.min(1, dt * 6)); };
const list = [];
const add = (rarity, kind, move, speed, height, id, name, blurb, build) => list.push({ id: 'woods-' + id, name, rarity, kind, move, speed, height, blurb, build });

add('common', 'creature', 'wander', 2.4, 2.3, 'lamp-fox', 'Lamp Fox', 'Switches itself off when it wants to sleep.', () => {
  const o = '#e8813a', g = new THREE.Group(), w = gait();
  const body = P('fox', 0, 0, 0, () => [ball(o, .85, .8, 1.7, 0, 1, -.1), ball('#fff0dc', .6, .6, .6, 0, .95, .6), R(cyl('#c9a35a', .09, .12, .7, 0, 1.4, .65), .25)]);
  const legs = [[-.27, .55], [.27, -.7], [.27, .55], [-.27, -.7]].map(p => P('foxleg', p[0], .85, p[1], () => [cyl(o, .13, .1, .55, 0, -.3, 0, 6), cyl('#40302c', .12, .14, .3, 0, -.7, .02, 6)]));
  const tail = P('foxtail', 0, 1.15, -.85, () => [R(ball(o, .42, .42, 1.2, 0, .28, -.5), .5), R(ball('#fff0dc', .34, .34, .5, 0, .58, -1.02), .5)]);
  const head = P('foxhead', 0, 1.75, .75, () => [cyl(glow('#ffd070', .7), .36, .66, .72, 0, 0, 0, 10), torus('#c9643a', .37, .05, 0, .36, 0).rotateX(PI / 2), R(torus('#c9643a', .66, .05, 0, -.36, 0), PI / 2), cone(o, .17, .42, -.24, .5, 0, 4), cone(o, .17, .42, .24, .5, 0, 4), eyes(.24, .06, .5, .3), R(cone(o, .2, .5, 0, -.24, .75, 6), PI / 2), ball('#2b2024', .15, .13, .13, 0, -.24, 1)]);
  g.add(body, tail, head, ...legs);
  return { group: g, update(dt, t, { moving, near }) { const a = w(dt, moving) * .65; legs.forEach((l, i) => l.rotation.x = S(t * 9 + (i > 1 ? PI : 0)) * a); tail.rotation.y = S(t * 2.4) * .4; head.rotation.z = S(t * 1.3) * .1 + near * .2; head.rotation.y = S(t * .7) * .3 * (1 - near); } };
});

add('common', 'monster', 'wander', 1.6, 2.5, 'stump-stroller', 'Stump Stroller', 'Tired of standing around. It has been a tree for 90 years.', () => {
  const g = new THREE.Group(), w = gait();
  const body = P('stump', 0, .75, 0, () => [cyl('#7a5a42', .78, .95, 1.3, 0, .6, 0, 9), cyl('#e0b97c', .7, .7, .1, 0, 1.28, 0, 12), cyl('#b98a52', .46, .46, .12, 0, 1.285, 0, 12), cyl('#e0b97c', .28, .28, .14, 0, 1.29, 0, 10), eyes(.3, .85, .78, .42), R(box('#3d2a24', .7, .12, .1, 0, .4, .86), -.05), box('#fff6df', .15, .16, .1, -.14, .34, .9), R(cyl('#6a4c39', .1, .16, .9, -1.05, .65, 0, 5), 0, 0, .9), R(cyl('#6a4c39', .1, .16, .9, 1.05, .65, 0, 5), 0, 0, -.9), ball('#d94f4a', .45, .28, .45, .85, .15, .45), cyl('#6cba5e', .03, .04, .45, .3, 1.5, 0, 4), R(ball('#8ce06a', .4, .1, .22, .48, 1.72, 0, 6), 0, 0, .3), R(ball('#8ce06a', .34, .1, .2, .14, 1.68, 0, 6), 0, 0, -.4)]);
  const legs = [0, 1, 2, 3].map(i => P('stumpleg', (i % 2 ? .5 : -.5), .8, i < 2 ? .42 : -.42, () => [cyl('#6a4c39', .24, .16, .6, 0, -.35, 0, 6), R(cone('#5a4032', .2, .6, 0, -.7, .14, 5), PI / 2)]));
  g.add(body, ...legs);
  return { group: g, update(dt, t, { moving, near }) { const a = w(dt, moving); legs.forEach((l, i) => l.rotation.x = S(t * 7 + (i === 0 || i === 3 ? 0 : PI)) * .6 * a); body.rotation.z = S(t * 7) * .09 * a + S(t * 1.5) * .03; body.position.y = .75 + Math.abs(S(t * 7)) * .1 * a - near * .08; } };
});

add('common', 'thing', 'still', 0, 3.6, 'nowhere-door', 'Nowhere Door', 'Knock knock. Nobody has ever said who is there.', () => {
  const g = new THREE.Group();
  const frame = P('door', 0, 0, 0, () => [box('#f0e2c0', .3, 3.3, .4, -.95, 1.65, 0), box('#f0e2c0', .3, 3.3, .4, .95, 1.65, 0), box('#f0e2c0', 2.4, .34, .5, 0, 3.4, 0), box('#8a7a68', 2.6, .16, 1.3, 0, .08, .25), box(glow('#8f7bff', .8), 1.64, 3.1, .06, 0, 1.7, -.1), [[-.4, 2.6], [.35, 2.9], [.1, 1.9], [-.5, 1.2], [.5, 1.3], [0, .7]].map(p => R(box(glow('#fff3a0', 1), .16, .16, .04, p[0], p[1], -.05), 0, 0, .78))]);
  const leaf = P('doorleaf', -.8, 1.7, .08, () => [box('#d8473f', 1.6, 3.1, .16, .8, 0, 0), [[.45, .8], [1.15, .8], [.45, -.7], [1.15, -.7]].map(p => box('#a8322f', .5, 1.1, .2, p[0], p[1], 0)), ball('#ffd23c', .24, .24, .5, 1.42, 0, 0), torus('#ffd23c', .16, .05, .8, .1, .14)]);
  g.add(frame, leaf); let k = 0;
  return { group: g, update(dt, t, { near }) { k += (near - k) * Math.min(1, dt * 3); leaf.rotation.y = -.55 - S(t * .9) * .25 - k * .9; } };
});

add('common', 'thing', 'hover', 1, 2.9, 'picnic', 'Picnic For Nobody', 'The sandwiches are always fresh. That is the strange part.', () => {
  const g = new THREE.Group();
  const cloth = P('pic', 0, 1.3, 0, () => { const a = []; for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) a.push(box((i + j) % 2 ? '#ffffff' : '#e8483f', .5, .07, .5, i * .5 - 1.25, Math.abs(i - 2.5) * -.05, j * .5 - 1.25)); for (const s of [-1, 1]) for (let i = 0; i < 6; i++) a.push(R(box(i % 2 ? '#ffffff' : '#e8483f', .5, .5, .06, i * .5 - 1.25, -.3, s * 1.5), s * -.2)); return a; });
  const basket = P('picb', -.55, 1.65, -.3, () => [cyl('#b98144', .55, .42, .6, 0, 0, 0, 9), torus('#8f5f30', .5, .06, 0, .3, 0, PI), R(torus('#8f5f30', .55, .06, 0, .28, 0), PI / 2), R(cyl('#e8b86a', .12, .12, .9, .2, .4, 0, 6), 0, 0, -.5)]);
  const food = P('picf', .5, 1.55, .5, () => [cone('#f4dca0', .4, .2, 0, .1, 0, 3), cone('#e2574c', .42, .1, 0, .24, 0, 3), cone('#7bc65a', .44, .07, 0, .32, 0, 3), cone('#f4dca0', .4, .2, 0, .42, 0, 3)]);
  const apple = P('pica', .7, 2.1, -.6, () => [ball('#d8302f', .5, .46, .5), cyl('#5a4032', .03, .03, .2, 0, .28, 0, 4), ball('#7bc65a', .24, .06, .14, .12, .34, 0, 6)]);
  const cup = P('picc', -.5, 2, .8, () => [cyl('#7fd0f0', .24, .16, .36, 0, 0, 0, 9), torus('#7fd0f0', .13, .04, .24, 0, 0), cyl('#6b3f2a', .2, .2, .02, 0, .18, 0, 9)]);
  const halo = P('pich', 0, .75, 0, () => [R(torus(glow('#b6ff8f', .9), .8, .05), PI / 2), R(torus(glow('#b6ff8f', .9), .45, .05, 0, -.3, 0), PI / 2)]);
  g.add(cloth, basket, food, apple, cup, halo);
  return { group: g, update(dt, t, { near }) { cloth.rotation.z = S(t * 1.2) * .06; basket.position.y = 1.68 + S(t * 1.7) * .1; food.position.y = 1.65 + S(t * 2.1 + 1) * .18; food.rotation.y = t; apple.position.y = 2.2 + S(t * 1.6 + 2) * .25 + near * .3; apple.rotation.y = t * 1.5; cup.position.y = 2 + S(t * 1.9 + 4) * .2; cup.rotation.z = S(t) * .4; halo.scale.setScalar(1 + S(t * 3) * .12); } };
});

add('common', 'creature', 'shy', 2, 1.6, 'pencil-hog', 'Pencil Hedgehog', 'Draws a wobbly line wherever it goes. Never has a rubber.', () => {
  const g = new THREE.Group(), w = gait();
  const body = P('hog', 0, .15, 0, () => { const a = [ball('#b98a5e', 1.3, 1, 1.7, 0, .5, 0), ball('#f0d3a4', .85, .75, .8, 0, .42, .75), R(cone('#f0d3a4', .22, .5, 0, .38, 1.2, 7), PI / 2), ball('#2b2024', .2, .2, .2, 0, .4, 1.45), eyes(.23, .62, 1.02, .3), ball('#f0d3a4', .25, .25, .12, -.4, .85, .65), ball('#f0d3a4', .25, .25, .12, .4, .85, .65)], c = ['#ff5a5a', '#ffb52e', '#57c85a', '#3fa7ff', '#b06bff', '#ff7ec2'];
    let n = 0; for (let i = 0; i < 4; i++) for (let j = 0; j < 5; j++) { const p = new THREE.Group(); p.add(cyl(c[n++ % 6], .09, .09, .75, 0, .75, 0, 6), cone('#f4dca0', .09, .17, 0, 1.21, 0, 6), cone(c[(n - 1) % 6], .045, .09, 0, 1.27, 0, 5)); p.position.set(0, .4, .3 - i * .28); p.rotation.set(-.15 - i * .33, 0, (j - 2) * .52 + (i % 2 ? .12 : -.12)); a.push(p); } return a; });
  const feet = [-1, 1].map(s => P('hogfoot', s * .35, .25, 0, () => [ball('#8a6240', .26, .3, .34, 0, -.1, .45), ball('#8a6240', .26, .3, .34, 0, -.1, -.45)]));
  g.add(body, ...feet);
  return { group: g, update(dt, t, { moving, near }) { const a = w(dt, moving); body.position.y = .15 + Math.abs(S(t * 10)) * .06 * a - near * .1; body.rotation.z = S(t * 10) * .05 * a; body.scale.y = 1 + S(t * 2.5) * .03; feet[0].position.z = S(t * 10) * .16 * a; feet[1].position.z = -feet[0].position.z; } };
});

add('common', 'thing', 'hover', 1.6, 4.1, 'acorn-balloon', 'Acorn Balloon', 'The pilot is a ladybird. She has a very small map.', () => {
  const g = new THREE.Group();
  const top = P('acorn', 0, 2.9, 0, () => [ball('#d99a4a', 2, 2.2, 2, 0, -.1, 0, 12), cone('#d99a4a', .5, .6, 0, -1.2, 0, 8).rotateX(PI), R(cyl('#7a5636', 1.12, 1.12, .3, 0, .35, 0, 12), 0), ball('#8a6340', 2.2, 1.3, 2.2, 0, .5, 0, 12), cyl('#5a4032', .1, .14, .4, 0, 1.2, 0, 5), [0, 1, 2, 3, 4, 5].map(i => ball('#6d4c30', .35, .25, .35, C(i * 1.05) * .85, .8, S(i * 1.05) * .85, 6))]);
  const bas = P('acornb', 0, 2.9, 0, () => [cyl('#c08a4c', .48, .36, .5, 0, -2.1, 0, 8), R(torus('#8f5f30', .48, .06, 0, -1.86, 0), PI / 2), [0, 1, 2, 3].map(i => cyl('#f0e2c0', .025, .025, .8, C(i * 1.57 + .78) * .42, -1.55, S(i * 1.57 + .78) * .42, 4)), ball('#e8342f', .5, .42, .42, .05, -1.72, .15), ball('#2b2024', .28, .28, .28, .05, -1.66, .38), ball('#fff', .11, .11, .08, -.02, -1.6, .5, 6), ball('#fff', .11, .11, .08, .12, -1.6, .5, 6)]);
  const fire = P('acornf', 0, 1.42, 0, () => [cone(glow('#ffb52e', 1), .16, .42, 0, .1, 0, 6)]);
  g.add(top, bas, fire);
  return { group: g, update(dt, t, { near }) { bas.rotation.z = S(t * 1.1) * .13; top.rotation.z = S(t * 1.1 + .5) * .05; fire.scale.set(1, .8 + S(t * 17) * .25 + near * .5, 1); g.children[0].rotation.y = t * .2; } };
});

add('common', 'creature', 'wander', .8, 2.8, 'cottage-snail', 'Cottage Snail', 'Always at home. Dinner is at six.', () => {
  const g = new THREE.Group();
  const slug = P('snail', 0, 0, 0, () => [ball('#c9d97a', .95, .5, 2.7, 0, .24, 0), ball('#c9d97a', .7, 1, .7, 0, .65, 1.15), ball('#e88a8a', .16, .1, .1, -.24, .72, 1.42, 6), ball('#e88a8a', .16, .1, .1, .24, .72, 1.42, 6), R(torus('#5a6a2c', .13, .03, 0, .72, 1.48, PI), 0, 0, PI)]);
  const stalk = [-1, 1].map(s => P('snaileye' + s, s * .2, 1.05, 1.2, () => [cyl('#c9d97a', .06, .08, .6, 0, .25, 0, 6), eye(0, .62, .02, .36)]));
  const house = P('snailh', 0, .45, -.3, () => [box('#f4e4c4', 1.25, 1.05, 1.35, 0, .5, 0), R(box('#b8483f', 1.1, .14, 1.65, -.4, 1.28, 0), 0, 0, .75), R(box('#b8483f', 1.1, .14, 1.65, .4, 1.28, 0), 0, 0, -.75), R(box('#f4e4c4', .85, .85, 1.3, 0, 1, 0), 0, 0, PI / 4), box('#8f8a88', .26, .6, .26, .38, 1.6, -.3), box('#6d8f4a', .4, .7, .06, 0, .37, .69), box(glow('#ffd25a', .95), .06, .4, .4, .63, .6, .1), box(glow('#ffd25a', .95), .06, .4, .4, -.63, .6, .1), ball(glow('#ffd25a', .95), .32, .32, .06, 0, 1.13, .68), [-1, 1].map(s => box('#8a5a3a', .12, .06, .5, s * .66, .36, .1))]);
  const puff = [0, 1].map(() => P('puff', .38, 2.3, -.6, () => [ball('#eef4f4', .3, .28, .3, 0, 0, 0, 7)]));
  g.add(slug, house, ...stalk, ...puff);
  return { group: g, update(dt, t, { near }) { slug.scale.z = 1 + S(t * 3) * .05; house.rotation.z = S(t * 1.5) * .05; stalk.forEach((s, i) => { s.rotation.z = (i ? -1 : 1) * (.2 + S(t * 1.8 + i) * .12); s.scale.y = 1 - near * .45; }); puff.forEach((p, i) => { const k = (t * .4 + i * .5) % 1; p.position.y = 2.35 + k * .8; p.scale.setScalar(.4 + S(k * PI) * .8); }); } };
});

add('common', 'creature', 'hover', 2, 3.3, 'kite-moth', 'Kite Moth', 'Someone let go of the string a long time ago.', () => {
  const g = new THREE.Group();
  const body = P('moth', 0, 2.2, 0, () => [ball('#f2e6d4', .5, .5, .55, 0, .5, .12), ball('#a78a78', .42, .95, .42, 0, 0, 0), ball('#f2e6d4', .55, .3, .5, 0, .25, 0), eyes(.16, .56, .34, .28), [-1, 1].map(s => [R(cyl('#7a5f52', .03, .04, .5, s * .22, .92, .1, 4), 0, 0, s * -.5), ball('#7a5f52', .2, .32, .06, s * .36, 1.1, .1, 6)])]);
  const wings = [-1, 1].map(s => P('mothw' + s, s * .15, 2.3, 0, () => { const t = (c, w, h, x, y, z) => { const m = box(c, w, h, .06, x * s, y, z); m.rotation.z = PI / 4; return m; }; return [t('#7fb8d8', 1.25, 1.25, .95, .35, 0), t('#e8f4f0', .9, .9, .95, .35, .03), t('#e8894a', .5, .5, .95, .35, .06), t('#5a8fc0', .85, .85, .75, -.65, -.02), t('#ffd98a', .45, .45, .75, -.65, .03), ball(glow('#fff07a', .9), .26, .26, .1, .95 * s, .35, .1, 8)]; }));
  const tail = [0, 1, 2].map(i => P('motht', 0, 1.6 - i * .45, 0, () => [cyl('#f2e6d4', .025, .025, .5, 0, -.2, 0, 4), R(cone('#e8564a', .13, .25, -.14, -.35, 0, 4), 0, 0, -PI / 2), R(cone('#e8564a', .13, .25, .14, -.35, 0, 4), 0, 0, PI / 2)]));
  g.add(body, ...wings, ...tail);
  return { group: g, update(dt, t, { near }) { const f = S(t * (5 + near * 5)) * .55; wings[0].rotation.y = -f; wings[1].rotation.y = f; body.position.y = 2.2 - f * .08; tail.forEach((q, i) => { q.position.x = S(t * 2.4 - i * .9) * .12 * (i + 1); q.rotation.z = S(t * 2.4 - i * .9) * .35; }); } };
});

add('common', 'thing', 'still', 0, 1.9, 'mushroom-choir', 'Mushroom Choir', 'They only know one song, and it has no words.', () => {
  const g = new THREE.Group(), D = [[-1.05, .8, '#ff9a4a', .1], [-.42, 1.25, '#f2d24a', -.35], [.3, .95, '#e86aa0', .35], [.95, 1.15, '#8a7bea', -.1], [0, .6, '#5fc8b0', .85]];
  const all = D.map((d, i) => P('choir' + i, d[0], 0, d[3], () => { const h = d[1], q = .75 + h * .25; return [cyl('#fbf0d8', .24 * q, .32 * q, h, 0, h / 2, 0, 8), ball(d[2], 1 * q, .75 * q, 1 * q, 0, h + .08, 0, 10), eyes(.12 * q, h * .55, .27 * q, .2 * q), ball('#7a2f3a', .17 * q, .22 * q, .1, 0, h * .28, .3 * q, 8), ball('#fff', .2 * q, .12 * q, .2 * q, .2 * q, h + .38 * q, .2 * q, 6), ball('#fff', .16 * q, .1 * q, .16 * q, -.22 * q, h + .36 * q, .16 * q, 6)]; }));
  const note = [0, 1].map(i => P('note', 0, 1.8, 0, () => { const c = glow('#fff07a', 1); return [ball(c, .22, .17, .1, 0, 0, 0, 7), box(c, .05, .42, .05, .09, .2, 0), R(box(c, .2, .07, .05, .17, .36, 0), 0, 0, -.5)]; }));
  g.add(...all, ...note);
  return { group: g, update(dt, t, { near }) { all.forEach((m, i) => { m.scale.y = 1 + Math.max(0, S(t * 3 + i * 1.25)) * (.16 + near * .12); m.rotation.z = S(t * 1.5 + i) * .1; }); note.forEach((n, i) => { const k = (t * .35 + i * .5) % 1; n.position.set((i ? .7 : -.7) + S(t * 2 + i * 2) * .2, 1.3 + k * .9, .4); n.scale.setScalar(S(k * PI) * 1.2 + .01); }); } };
});

add('common', 'creature', 'hover', .8, 3.7, 'upside-owl', 'Upside Owl', 'It says WHO, but the other way up.', () => {
  const g = new THREE.Group();
  const br = P('owlb', 0, 3.3, 0, () => [R(cyl('#6a4f3c', .14, .2, 3, 0, 0, 0, 6), 0, 0, PI / 2), R(cyl('#6a4f3c', .06, .1, .8, 1, .25, 0, 5), 0, 0, -.6), R(ball('#6cc05e', .5, .12, .3, 1.35, .55, 0, 6), 0, 0, .4), ball('#6cc05e', .45, .12, .3, -1.5, .15, .05, 6), ball('#6cc05e', .4, .12, .3, 1.55, .1, .1, 6)]);
  const owl = P('owl', 0, 3.2, 0, () => [ball('#8d6a9e', 1.4, 1.7, 1.2, 0, -1.05, 0, 11), ball('#f0dcc0', 1, 1.05, .6, 0, -.85, .38), [[-.2, -.7], [.2, -.7], [0, -.45], [-.35, -.95], [.35, -.95], [0, -.95]].map(p => ball('#c9a58a', .15, .2, .08, p[0], p[1], .69, 6)), [-1, 1].map(s => [ball('#ffb52e', .26, .24, .4, s * .3, -.12, .05, 7), R(cone('#6d4f80', .2, .5, s * .45, -1.95, .1, 4), PI, 0, s * -.35), ball('#e6cfe8', .68, .68, .24, s * .32, -1.42, .48)]), R(cone('#ffb52e', .13, .32, 0, -1.2, .75, 5), PI - .5)]);
  const lids = P('owle', 0, 3.2, 0, () => [-1, 1].map(s => [ball(glow('#ffe066', .75), .5, .5, .2, s * .32, -1.42, .58), ball('#1c1a22', .26, .26, .16, s * .32, -1.42, .67)]));
  const wing = [-1, 1].map(s => P('owlw', s * .66, 2.8, 0, () => [ball('#6d4f80', .25, 1.3, .8, 0, -.6, 0)]));
  const hang = G(0, 0, 0); hang.add(owl, lids, ...wing); g.add(br, hang);
  return { group: g, update(dt, t, { near }) { hang.position.x = 0; hang.rotation.z = 0; owl.rotation.y = lids.rotation.y = S(t * .8) * .7 * (1 - near); lids.scale.y = 1; const f = Math.max(0, S(t * 1.1)) ** 8 * .8 + near * .35; wing[0].rotation.z = -f; wing[1].rotation.z = f; br.rotation.z = S(t * 1.3) * .03; } };
});

add('common', 'monster', 'shy', 1.4, 1.7, 'leaf-heap', 'Peeking Leaf Heap', 'Please do not jump in. It is shy.', () => {
  const g = new THREE.Group(), w = gait();
  const heap = P('heap', 0, 0, 0, () => { const r = rng(5), c = ['#e0702e', '#f0a238', '#c9462e', '#f4c84a', '#a8542c'], a = [ball('#9a4e26', 2.9, 1.8, 2.5, 0, .25, 0, 9)]; for (let i = 0; i < 85; i++) { const q = i * 2.4, e = Math.sqrt(i / 85), y = C(e * 1.5) * .95 + .22, k = S(e * 1.5) * 1.5; if (S(q) * k > .45 && Math.abs(C(q) * k) < .78 && y < .85) continue; a.push(R(box(c[i % 5], .5, .06, .34, C(q) * k, y, S(q) * k * .87), r() * 1.6 - .8, r() * 6, r() * 1.6 - .8)); } return a; });
  const face = P('heapf', 0, .55, 1.2, () => [ball('#3a2420', 1.35, .6, .5, 0, 0, -.02), eyes(.3, .02, .2, .42)]);
  const hand = [-1, 1].map(s => P('heaph' + s, s * 1.15, .45, .85, () => [R(cyl('#5d4032', .07, .1, .8, s * .2, .25, 0, 5), 0, 0, s * -.5), [-1, 0, 1].map(i => R(cyl('#5d4032', .04, .05, .34, s * .42 + i * .1, .72, 0, 4), 0, 0, i * -.5))]));
  const leaf = P('heapl', 0, 1.6, 0, () => [R(box('#f4c84a', .4, .05, .3), .4, 0, .3)]);
  g.add(heap, face, ...hand, leaf);
  return { group: g, update(dt, t, { moving, near }) { const a = w(dt, moving); heap.scale.set(1 + S(t * 6) * .04 * a, 1 + S(t * 2) * .03 + S(t * 6) * .08 * a, 1); face.position.y = .55 - near * .12 + S(t * 2) * .03; face.scale.y = (t % 3.4) < .15 ? .12 : 1; hand[0].rotation.z = S(t * 3) * .3; hand[1].rotation.z = S(t * 3 + 1) * .3; const k = t * .5 % 1; leaf.position.set(S(t * 4) * .3, 1.75 - k * .5, .3); leaf.rotation.y = t * 3; } };
});

add('common', 'thing', 'still', 0, 3.6, 'juggled-stones', 'Juggled Stones', 'Nobody is juggling them. They checked.', () => {
  const g = new THREE.Group(), u = glow('#7dffd0', 1);
  const base = P('jug', 0, 0, 0, () => [rock('#6f7f86', 2, .8, 1.8, 0, .15, 0), R(torus(u, .6, .05, 0, .57, 0), PI / 2)]);
  const st = [0, 1, 2].map(i => P('jugs' + i, 0, 2, 0, () => [R(rock(['#8fa0a6', '#a59a90', '#7d8fa8'][i], 1.05 - i * .14, .85 - i * .08, .95 - i * .12), i, 0, 0), i === 0 ? [box(u, .5, .12, .86), box(u, .12, .5, .86)] : i === 1 ? R(box(u, .12, .55, .82), 0, 0, .6) : [box(u, .1, .42, .68, -.12), box(u, .1, .42, .68, .12)]]));
  g.add(base, ...st);
  return { group: g, update(dt, t, { near }) { st.forEach((s, i) => { const a = t * (1.3 + near) + i * 2.094; s.position.set(C(a) * .95, 2.05 + S(a) * 1.05, S(a * 2) * .2); s.rotation.y = t * (1 + i * .3); s.rotation.x = S(t + i) * .3; }); } };
});

add('rare', 'monster', 'still', 0, 3.3, 'blinking-hill', 'Blinking Hill', 'You had your picnic on it last summer. It remembers.', () => {
  const g = new THREE.Group();
  const hill = P('hill', 0, 0, 0, () => [ball('#5fae58', 5.2, 4.2, 4.2, 0, 0, -.2, 14), ball('#7cc765', 3.2, 1.2, 2.6, -.4, 1.6, -.3, 10), [[-1.2, 2, -.5, 1.1], [1.1, 1.95, -.7, .8]].map(p => [cyl('#6a4f3c', .07, .1, .7, p[0], p[1], p[2], 5), rock('#3a8f5e', p[3], p[3] * 1.1, p[3], p[0], p[1] + .7, p[2])]), [[-2, .8, 1], [1.9, .9, 1.1], [-1.4, .4, 1.75], [1.3, .3, 1.8]].map(p => [ball('#fff', .3, .1, .3, ...p, 6), ball('#ffd23c', .14, .16, .14, ...p, 6)]), ball('#3d7a48', 2.3, 1.75, .8, 0, .92, 1.6, 12)]);
  const ball1 = P('hille', 0, .95, 1.72, () => [ball('#fffbe8', 1.85, 1.35, .7, 0, 0, 0, 14)]);
  const iris = P('hilli', 0, .95, 2.02, () => [ball(glow('#ffb52e', .7), .85, .85, .22, 0, 0, 0, 12), ball('#1c1a22', .4, .66, .2, 0, 0, .08, 10), ball('#fff', .18, .18, .1, .16, .2, .17, 6)]);
  const lid = P('hilll', 0, .95, 1.7, () => [ball('#4c9a50', 2.05, 1.6, 1, 0, 0, .04, 12)]);
  g.add(hill, ball1, iris, lid);
  return { group: g, update(dt, t, { near }) { hill.scale.y = 1 + S(t * 1.2) * .02; const b = t % 4.2; const k = b < .5 ? S(b / .5 * PI) : 0, c = Math.max(k, .22 - near * .2); lid.scale.set(1, .12 + c * .9, 1); lid.position.y = .95 + (1 - c) * .72; iris.position.x = S(t * .7) * .4 * (1 - near); } };
});

add('rare', 'creature', 'wander', 2.6, 5.4, 'stilt-fawn', 'Stilt Fawn', 'Grew up very quickly. Mostly the legs.', () => {
  const g = new THREE.Group(), w = gait();
  const body = P('fawn', 0, 3.5, 0, () => [ball('#c98a58', .85, .85, 1.7, 0, .15, 0), ball('#f4dcc0', .6, .45, 1.2, 0, -.08, 0), [[-.3, .35, .3], [.3, .4, .1], [-.32, .35, -.3], [.3, .35, -.45], [.12, .57, -.2]].map(p => ball('#fff4e0', .17, .12, .2, ...p, 6)), ball('#fff', .3, .35, .25, 0, .4, -.85, 7)]);
  const legs = [[-.26, .55], [.26, -.55], [.26, .55], [-.26, -.55]].map(p => P('fawnleg', p[0], 3.5, p[1], () => [cyl('#c98a58', .11, .08, 1.75, 0, -.85, 0, 6), ball('#a86c42', .24, .24, .24, 0, -1.72, 0, 6), cyl('#c98a58', .07, .07, 1.6, 0, -2.5, 0, 6), cyl('#3d2a2a', .09, .13, .22, 0, -3.38, 0, 6)]));
  const head = P('fawnh', 0, 3.9, .7, () => [R(cyl('#c98a58', .16, .24, .8, 0, .25, .12, 6), .4), ball('#c98a58', .55, .55, .65, 0, .72, .35), ball('#f4dcc0', .32, .28, .4, 0, .62, .65), ball('#2b2024', .15, .12, .1, 0, .68, .86, 6), eyes(.2, .82, .56, .22), [-1, 1].map(s => [R(ball('#c98a58', .5, .2, .1, s * .45, .85, .25, 7), 0, 0, s * .3), R(cyl('#8a6a4c', .035, .05, .55, s * .2, 1.15, .25, 4), 0, 0, s * -.4), ball(glow('#9dff7a', 1), .24, .24, .24, s * .32, 1.42, .25, 7)])]);
  g.add(body, ...legs, head);
  return { group: g, update(dt, t, { moving, near }) { const a = w(dt, moving) * .3; legs.forEach((l, i) => l.rotation.x = S(t * 4 + (i > 1 ? PI : 0)) * a); body.position.y = 3.5 + S(t * 1.6) * .04; head.rotation.x = S(t * .9) * .1 + near * .55; head.rotation.z = S(t * .6) * .08; } };
});

add('rare', 'thing', 'wander', 2.2, 3.9, 'late-clock', 'Late Clock', 'It is always running, and it is always late.', () => {
  const g = new THREE.Group(), w = gait();
  const body = P('clock', 0, 1.1, 0, () => [box('#7d4a34', 1.1, 1.9, .7, 0, .95, 0), box('#8f573d', 1.35, .25, .85, 0, .12, 0), box('#8f573d', 1.4, 1.1, .8, 0, 2.05, 0), cone('#7d4a34', .9, .45, 0, 2.7, 0, 4).rotateY(PI / 4), box('#2e1c1c', .7, 1.05, .1, 0, .88, .34), cyl(glow('#fff2cc', .55), .5, .5, .1, 0, 2.05, .4, 16).rotateX(PI / 2), [0, 1, 2, 3].map(i => box('#3a2624', .08, .14, .05, S(i * PI / 2) * .4, 2.05 + C(i * PI / 2) * .4, .47)), ball('#1c1a22', .13, .16, .06, -.18, 2.15, .46, 7), ball('#1c1a22', .13, .16, .06, .18, 2.15, .46, 7)]);
  const hand = P('clockh', 0, 3.15, 1.1 - .58, () => [box('#d8302f', .06, .42, .04, 0, .18, 0), box('#3a2624', .28, .07, .04, .12, 0, 0)]);
  const pend = P('clockp', 0, 2.4, .42, () => [box('#ffd23c', .05, .65, .04, 0, -.32, 0), ball('#ffd23c', .34, .34, .1, 0, -.7, 0)]);
  const legs = [-1, 1].map(s => P('clockl', s * .3, 1.15, 0, () => [cyl('#f0a030', .07, .07, 1.05, 0, -.52, 0, 6), [-1, 0, 1].map(i => R(box('#f0a030', .1, .09, .5, i * .13, -1.09, .2), 0, i * .5, 0))]));
  g.add(body, hand, pend, ...legs);
  return { group: g, update(dt, t, { moving, near }) { const a = w(dt, moving); legs[0].rotation.x = S(t * 10) * .8 * a; legs[1].rotation.x = -legs[0].rotation.x; const y = Math.abs(S(t * 10)) * .1 * a; body.position.y = 1.1 + y; hand.position.y = 3.15 + y; pend.position.y = 2.4 + y; pend.rotation.z = S(t * 3.2) * .35; hand.rotation.z = -t * (2 + near * 10); } };
});
add('rare', 'thing', 'hover', .8, 3.4, 'standing-puddle', 'Standing Puddle', 'All the other puddles are lying down. This one had enough.', () => {
  const g = new THREE.Group(), wt = glow('#3fb8e8', .7);
  const pud = P('pud', 0, 1.9, 0, () => [R(cyl(wt, 1.25, 1.25, .1, 0, 0, 0, 18), PI / 2), [0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => ball(wt, .75 + (i * 7 % 4) * .1, .75 + (i * 5 % 4) * .12, .22, C(i * .698) * 1.15, S(i * .698) * 1.15, 0, 9)), [.4, .85].map(q => torus('#c9f4ff', q, .035, .1, -.1, .1))]);
  const fish = P('pudf', 0, 1.9, .2, () => [ball('#ff8a3a', .85, .5, .24), R(cone('#ffb52e', .3, .4, -.52, 0, 0, 4), 0, 0, -PI / 2), cone('#ffb52e', .16, .3, 0, .28, 0, 4), box('#fff', .1, .42, .25, .08, 0, 0), eye(.28, .08, .08, .22)]);
  const drops = [0, 1, 2].map(() => P('pudd', 0, 0, 0, () => [ball(wt, .2, .3, .2, 0, 0, 0, 7)]));
  const duck = P('pudk', 0, 3.2, 0, () => [ball('#ffd93c', .55, .4, .4, 0, .1, 0), ball('#ffd93c', .32, .32, .32, .2, .4, 0), R(cone('#ff8a2e', .08, .18, .42, .38, 0, 5), 0, 0, -PI / 2), ball('#1c1a22', .07, .07, .36, .27, .45, 0, 6)]);
  g.add(pud, fish, duck, ...drops);
  return { group: g, update(dt, t, { near }) { pud.scale.set(1 + S(t * 2.2) * .05, 1 - S(t * 2.2) * .05, 1); pud.rotation.z = S(t * .6) * .2; const a = t * (.9 + near); fish.position.set(C(a) * .65, 1.9 + S(a) * .6, .2); fish.rotation.z = a + PI / 2; duck.position.y = 3.2 + S(t * 2.2) * -.07; duck.rotation.z = S(t * 1.8) * .2; drops.forEach((d, i) => { const k = (t * .7 + i / 3) % 1; d.position.set((i - 1) * .55, .85 - k * .8, 0); d.scale.setScalar(1 - k * .5); }); } };
});

add('rare', 'creature', 'wander', 1.8, 1.9, 'boot-caterpillar', 'Boot Caterpillar', 'Leaves home at nine. Has its shoes on by noon.', () => {
  const g = new THREE.Group(), w = gait(), BC = ['#e8453c', '#3f8fe8', '#ffc22e', '#8a5ae0', '#3fae6a'];
  const seg = [0, 1, 2, 3, 4].map(i => P('cat' + i, 0, .75, .5 - i * .68, () => [ball(i % 2 ? '#b8e04a' : '#8fc93a', 1 - i * .05, .95 - i * .05, .85), ball('#ffe98a', .2, .2, .2, -.4, .22, 0, 6), ball('#ffe98a', .2, .2, .2, .4, .22, 0, 6), [-1, 1].map(s => [cyl('#6f9a2e', .07, .07, .4, s * .32, -.42, 0, 5), cyl(BC[(i + (s > 0 ? 2 : 0)) % 5], .13, .14, .28, s * .32, -.52, 0, 7), ball(BC[(i + (s > 0 ? 2 : 0)) % 5], .27, .24, .46, s * .32, -.63, .1, 7)])]));
  const head = P('cath', 0, 1.15, 1.1, () => [ball('#ffd23c', 1.05, 1, .95), eyes(.23, .12, .4, .36), R(torus('#8a4a1e', .16, .035, 0, -.16, .45, PI), 0, 0, PI), ball('#ff9a7a', .2, .13, .1, -.4, -.12, .34, 6), ball('#ff9a7a', .2, .13, .1, .4, -.12, .34, 6), [-1, 1].map(s => [R(cyl('#6f9a2e', .035, .045, .4, s * .25, .58, 0, 4), 0, 0, s * -.4), ball(glow('#ff6ad0', .9), .22, .22, .22, s * .34, .76, 0, 7)])]);
  g.add(...seg, head);
  return { group: g, update(dt, t, { moving, near }) { const a = .35 + w(dt, moving) * .65; seg.forEach((s, i) => { s.position.y = .78 + Math.max(0, S(t * 5 + i * 1.25)) * .28 * a; s.position.x = S(t * 2 + i * .8) * .08; s.rotation.x = C(t * 5 + i * 1.25) * .2 * a; }); head.position.y = 1.15 + S(t * 2.5) * .06 + near * .12; head.rotation.z = S(t * 1.6) * .14; } };
});

add('rare', 'thing', 'hover', 2.4, 3.6, 'book-flock', 'Flock of Books', 'They fly south when the library closes.', () => {
  const g = new THREE.Group(), CO = [['#c0392b', '#ffd23c'], ['#2f6fb8', '#ffffff'], ['#2f9a5f', '#ffb8d8']], POS = [[-.75, 2.9, .2], [.85, 2.3, .4], [-.35, 1.35, .1]];
  const wings = [], birds = CO.map((c, i) => { const b = new THREE.Group(); for (const s of [-1, 1]) { const h = P('book' + i + s, 0, 0, 0, () => [box(c[0], .95, .09, 1.2, s * .48, 0, 0), box('#fff6df', .85, .1, 1.06, s * .44, .08, 0), box('#f0e0b8', .8, .05, 1, s * .42, .15, 0), [0, 1, 2, 3].map(k => box('#8a7a6a', .55, .02, .05, s * .44, .18, -.33 + k * .22)), box(c[1], .4, .1, .5, s * .5, -.02, 0)]); wings.push(h); b.add(h); } b.position.set(...POS[i]); b.rotation.x = .55; g.add(b); return b; });
  const sp = P('booksp', 0, 2.1, 0, () => [0, 1, 2, 3, 4, 5].map(i => R(box(glow('#ffe066', 1), .14, .14, .14, C(i * 1.05) * 1.5, S(i * 2.1) * .9, S(i * 1.05) * 1.1), .8, .8, 0)));
  g.add(sp);
  return { group: g, update(dt, t, { near }) { birds.forEach((b, i) => { const f = S(t * (6 + i + near * 3) + i * 2) * .6; wings[i * 2].rotation.z = -f - .15; wings[i * 2 + 1].rotation.z = f + .15; b.position.y = POS[i][1] - f * .14 + S(t * 1.2 + i * 2) * .15; b.position.x = POS[i][0] + S(t * .8 + i) * .2; b.rotation.z = S(t * .8 + i) * .2; }); sp.rotation.y = t * .7; } };
});

add('rare', 'monster', 'still', 0, 3.2, 'hungry-mailbox', 'Hungry Mailbox', 'Your letter was delicious. Send more.', () => {
  const g = new THREE.Group(), B = '#3f7fd0';
  const base = P('mail', 0, 0, 0, () => [R(cyl('#8a6340', .15, .2, 1.4, 0, .65, 0, 6), .05), [0, 1, 2, 3, 4].map(i => cone('#5fae58', .12, .5 + i % 2 * .3, C(i * 1.3) * .35, .25, S(i * 1.3) * .35, 4)), box(B, 1.15, .5, 1.7, 0, 1.5, 0), box(glow('#ff8a3a', .8), .95, .06, 1.4, 0, 1.77, 0), [0, 1, 2, 3].map(i => cone('#fffbe8', .11, .22, -.42 + i * .28, 1.84, .78, 4)), R(box('#ff6a8a', .5, .08, 1, 0, 1.8, .85), .3), R(box('#ff6a8a', .5, .5, .08, 0, 1.45, 1.34), -.1)]);
  const lid = P('maill', 0, 1.85, -.75, () => [R(cyl(B, .575, .575, 1.7, 0, .12, .8, 12), PI / 2), box('#2a2140', .95, .06, 1.5, 0, -.0, .82), [0, 1, 2, 3].map(i => cone('#fffbe8', .1, .2, -.42 + i * .28, -.1, 1.55, 4).rotateX(PI)), eyes(.27, .36, 1.68, .44)]);
  const flag = P('mailf', .64, 1.75, -.2, () => [box('#e8342f', .08, .85, .1, 0, .4, 0), box('#e8342f', .08, .34, .5, 0, .72, .22)]);
  const letter = [0, 1].map(i => P('letter', 0, 2, 1, () => [box('#ffffff', .5, .34, .04), R(box('#d8d0c0', .3, .03, .05, -.11, .06, .01), 0, 0, -.6), R(box('#d8d0c0', .3, .03, .05, .11, .06, .01), 0, 0, .6), ball('#e8342f', .1, .1, .06, 0, -.02, .02, 6)]));
  g.add(base, lid, flag, ...letter);
  return { group: g, update(dt, t, { near }) { lid.rotation.x = -.14 - Math.abs(S(t * 2.2)) * .24 - near * .15; flag.rotation.x = S(t * 1.4) * .7; letter.forEach((l, i) => { const k = (t * .35 + i * .5) % 1; l.position.set((i ? -1 : 1) * (1 - k) * .9, 1.95 + S(k * PI) * .55, 2 - k * 1.7); l.rotation.set(t * 2, i + t, 0); l.scale.setScalar(k > .9 ? (1 - k) * 10 : Math.min(1, k * 6 + .01)); }); } };
});

add('rare', 'creature', 'hover', 1, 3.9, 'bluebell-jelly', 'Bluebell Jelly', 'Rings very softly when the wind goes through it.', () => {
  const g = new THREE.Group(), pk = glow('#ffb8f0', .85);
  const bell = P('bell', 0, 2.7, 0, () => [ball('#5b6bea', 1.7, 1.7, 1.7, 0, .1, 0, 12), cyl('#5b6bea', .85, 1.1, .75, 0, -.3, 0, 12), [0, 1, 2, 3, 4, 5].map(i => { const a = i * 1.047, q = group(R(cone('#8d9aff', .5, .8, 0, -.72, 1.12, 4), 2.3)); q.rotation.y = a; return q; }), R(cyl('#4c9c58', .06, .1, .7, .08, 1.1, 0, 5), 0, 0, -.35), [0, 1, 2, 3].map(i => { const q = group(R(cone('#5fb062', .22, .7, 0, .85, .35, 4), 1)); q.rotation.y = i * 1.57; return q; }), eyes(.3, .2, .78, .42), ball('#ff9ad8', .22, .14, .1, -.55, -.06, .76, 6), ball('#ff9ad8', .22, .14, .1, .55, -.06, .76, 6)]);
  const ten = [0, 1, 2].map(i => P('bellt' + i % 2, C(i * 2.094 + .5) * .42, 2.1, S(i * 2.094 + .5) * .42, () => [[0, 1, 2].map(k => ball('#8d9aff', .1, .5, .1, .26, -.2 - k * .36, .1, 6)), ball(pk, .22, .22, .22, .26, -1.2, .1, 7), [0, 1, 2, 3].map(k => ball('#b0b8ff', .13, .5, .13, S(k * 1.6) * .1, -.2 - k * (.38 - i % 2 * .07), 0, 6)), ball(pk, .28, .28, .28, 0, -1.7 + i % 2 * .3, 0, 8)]));
  g.add(bell, ...ten);
  return { group: g, update(dt, t, { near }) { const k = S(t * 2); bell.scale.set(1 + k * .07, 1 - k * .07, 1 + k * .07); bell.position.y = 2.7 + S(t * 2 - .6) * .15; ten.forEach((q, i) => { q.position.y = 2.1 + S(t * 2 - .6) * .15; q.rotation.z = S(t * 1.7 + i) * .22 + C(i * 2.094 + .5) * near * .4; q.rotation.x = C(t * 1.4 + i) * .2; }); } };
});

add('epic', 'monster', 'wander', 1.2, 5.6, 'grandpa-oak', 'Grandpa Oak', 'Knows every joke in the forest. All of them are about squirrels.', () => {
  const g = new THREE.Group(), w = gait(), b = '#6f523e';
  const body = P('gran', 0, 1.1, 0, () => [cyl(b, .8, 1.05, 2.8, 0, 1.3, 0, 9), eyes(.36, 2.05, .72, .46), R(box('#e8f0dc', .55, .16, .2, -.38, 2.42, .85), 0, 0, -.25), R(box('#e8f0dc', .55, .16, .2, .38, 2.42, .85), 0, 0, .25), R(cone('#8a6a4c', .2, .75, 0, 1.75, 1.1, 6), PI / 2 + .2), [[-.55, 1.25, .5], [.55, 1.25, .5], [0, 1.15, .8], [-.3, .75, .85], [.3, .75, .85], [0, .3, .9]].map((p, i) => R(rock(i % 2 ? '#b8d8a0' : '#d4e8c0', .85, .8, .6, ...p), i, i, 0)), box('#4a2f28', .4, .1, .1, 0, 1.45, .98), [[0, 3.6, 0, 2.6], [-1.1, 3.1, .1, 1.7], [1.1, 3.1, 0, 1.7], [.3, 3.2, -.9, 1.8], [0, 3.2, .55, 1.3]].map((p, i) => R(rock(['#4c9c58', '#3a8f5e', '#5fb062'][i % 3], p[3], p[3] * .72, p[3], p[0], p[1], p[2]), i, i, 0)), [[-.9, 3.5, .8], [.7, 3.7, .95], [1.4, 3.4, .7], [-1.5, 3, .8], [.1, 4.15, .9]].map(p => ball(glow('#ff9a3a', .9), .3, .32, .3, ...p, 7))]);
  const arm = [-1, 1].map(s => P('grana' + s, s * .85, 2.9, .1, () => [R(cyl(b, .16, .26, 1.5, s * .45, -.5, .1, 6), 0, 0, s * .75), R(cyl(b, .13, .17, 1.1, s * 1, -1.3, .35, 6), -.5, 0, s * .1), [-1, 0, 1].map(i => R(cyl(b, .04, .07, .4, s * 1.02 + i * .13, -1.95, .62, 4), -.4, 0, i * .4)), rock('#5fb062', .6, .4, .6, s * .2, -.05, 0)]));
  const leg = [-1, 1].map(s => P('granl', s * .48, 1.3, 0, () => [cyl('#5d4334', .32, .42, 1.1, 0, -.6, 0, 7), [-1, 0, 1].map(i => R(cone('#5d4334', .17, .7, i * .24, -1.15, .35, 5), PI / 2, 0, i * -.4))]));
  g.add(body, ...arm, ...leg);
  return { group: g, update(dt, t, { moving, near }) { const a = w(dt, moving); leg[0].rotation.x = S(t * 4) * .5 * a; leg[1].rotation.x = -leg[0].rotation.x; body.rotation.z = S(t * 4) * .05 * a + S(t * 1.1) * .03; arm[0].rotation.x = -S(t * 4) * .4 * a + S(t) * .08; arm[1].rotation.x = S(t * 4) * .4 * a - near * 1.6; arm[1].rotation.z = near * (.5 + S(t * 7) * .35); } };
});

add('epic', 'thing', 'still', 0, 4.3, 'napping-moon', 'Napping Moon', 'So who is that up in the sky?', () => {
  const g = new THREE.Group(), m = glow('#ffdf6a', .8);
  const base = P('nap', 0, 0, 0, () => [ball('#e8f0ff', 2.6, .75, 1.6, 0, .35, 0, 9), ball('#ffffff', 1.4, .7, 1.2, -.9, .5, .2, 9), ball('#ffffff', 1.3, .65, 1.2, .9, .45, .2, 9), ball('#c8d8f8', 1.2, .5, 1, 0, .35, .7, 9)]);
  const moon = P('napm', 0, 2.1, 0, () => { const a = []; for (let i = 0; i < 23; i++) { const u = i / 22, q = PI * .5 + (u - .5) * PI * 1.35 + PI / 2, k = S(u * PI) * .8 + .2; a.push(ball(m, k, k, k * .75, C(q) * -1.05 - .35, S(q) * 1.3, 0, 9)); } return [a, [[1, .3, .3], [1.0, -.35, .28]].map(p => ball('#d8b040', .22, .2, .1, p[0] - .1, p[1], p[2], 7))]; });
  const face = P('napf', .55, 2.1, .34, () => [[-1, 1].map(s => R(torus('#5a3a20', .13, .035, s * .22, .16, .02, PI), 0, 0, PI)), ball('#ff9a7a', .2, .13, .08, -.36, -.1, -.02, 7), ball('#ff9a7a', .2, .13, .08, .36, -.1, -.02, 7), ball('#7a3a2a', .15, .19, .1, 0, -.2, .02, 8)]);
  const cap = P('napc', .1, 3.35, 0, () => [R(cone('#5a6be0', .5, 1.1, .1, .4, 0, 8), 0, 0, -.35), R(torus('#ffffff', .46, .13, -.02, -.02, 0), PI / 2, -.35, 0), ball('#ffffff', .32, .32, .32, .38, .95, 0, 7), box('#ffd23c', .14, .14, .7, .12, .3, 0)]);
  const z = [0, 1].map(i => P('napz', 1.2, 3, .3, () => { const c = glow('#a8e8ff', 1); return [box(c, .34, .08, .08, 0, .17, 0), box(c, .34, .08, .08, 0, -.17, 0), R(box(c, .42, .08, .08), 0, 0, .8)]; }));
  const bub = P('napb', .55, 1.9, .5, () => [ball(mat('#c8f4ff', { opacity: .5 }), .5, .5, .5, .1, 0, .2, 10)]);
  const roll = new THREE.Group(); roll.add(moon, face, cap, bub); g.add(base, roll, ...z);
  return { group: g, update(dt, t, { near }) { roll.rotation.z = S(t * 1.1) * .07; roll.position.y = S(t * 1.6) * .06; bub.scale.setScalar(.45 + (S(t * 1.6) * .5 + .5) * .75); z.forEach((q, i) => { const k = (t * .3 + i / 2) % 1; q.position.set(1.2 + k * .5 + S(k * 6) * .12, 2.7 + k * 1.4, .3); q.scale.setScalar(.3 + k * .9 - near * .2); }); } };
});

add('epic', 'thing', 'still', 0, 4.4, 'toadstool-carousel', 'Toadstool Carousel', 'One ride costs one shiny pebble. Beetles go free.', () => {
  const g = new THREE.Group(), y = glow('#ffe27a', 1);
  const top = P('caro', 0, 0, 0, () => [ball('#d83a4e', 4, 2, 4, 0, 3.1, 0, 14), cyl('#fff0d8', 1.75, 1.1, .5, 0, 2.9, 0, 14), [0, 1, 2, 3, 4, 5, 6, 7].map(i => ball(y, .28, .28, .28, C(i * .785) * 1.95, 3.0, S(i * .785) * 1.95, 7)), [0, 1, 2, 3, 4, 5].map(i => ball('#ffffff', .7, .3, .7, C(i * 1.05 + .4) * 1.25, 3.86, S(i * 1.05 + .4) * 1.25, 8)), ball('#ffffff', .8, .3, .8, 0, 4.06, 0, 8), cone('#ffd23c', .12, .4, 0, 4.2, 0, 5)]);
  const base = P('carob', 0, 0, 0, () => [cyl('#b87a4a', 1.9, 2.05, .3, 0, .15, 0, 14), cyl('#f4d8a8', 1.8, 1.8, .06, 0, .32, 0, 14), cyl('#fbf0d8', .45, .6, 2.7, 0, 1.6, 0, 9), [0, 1, 2].map(i => R(torus('#e87a9a', .55 - i * .03, .06, 0, .8 + i * .7, 0), PI / 2))]);
  const pole = (x) => cyl('#ffd23c', .045, .045, 2.6, 0, .35, 0, 5);
  const ride = [
    P('ride0', 0, 1.2, 0, () => [pole(), ball('#f4f4ff', .5, .5, .85), ball('#f4f4ff', .42, .42, .42, 0, .32, .42), box('#ffb8d0', .1, .5, .08, -.1, .7, .38), box('#ffb8d0', .1, .5, .08, .1, .7, .38), ball('#1c1a22', .46, .08, .08, 0, .36, .52, 6), ball('#fff', .24, .24, .24, 0, .05, -.45)]),
    P('ride1', 0, 1.2, 0, () => [pole(), ball('#5fb84a', .7, .42, .75), ball('#5fb84a', .55, .3, .4, 0, .15, .35), ball('#fff', .2, .2, .2, -.17, .34, .38, 7), ball('#fff', .2, .2, .2, .17, .34, .38, 7), ball('#1c1a22', .1, .1, .1, -.17, .35, .47, 6), ball('#1c1a22', .1, .1, .1, .17, .35, .47, 6), ball('#4a983a', .25, .2, .6, -.4, -.1, -.1), ball('#4a983a', .25, .2, .6, .4, -.1, -.1)]),
    P('ride2', 0, 1.2, 0, () => [pole(), ball('#7a5ad0', .62, .55, .85), box('#ffd23c', .64, .1, .3, 0, .22, 0), ball('#2b2440', .4, .4, .35, 0, .05, .48), ball('#fff', .13, .13, .1, -.1, .12, .64, 6), ball('#fff', .13, .13, .1, .1, .12, .64, 6), R(cone('#2b2440', .1, .5, 0, .35, .65, 5), .6)])];
  const spin = new THREE.Group(); spin.add(top); ride.forEach((q, i) => { const a = i * 2.094; q.position.set(C(a) * 1.35, 1.2, S(a) * 1.35); q.rotation.y = -a; spin.add(q); }); g.add(base, spin);
  return { group: g, update(dt, t, { near }) { spin.rotation.y -= dt * (.7 + near * .8); ride.forEach((q, i) => q.position.y = 1.35 + S(t * 2.4 + i * 2.1) * .32); } };
});

add('epic', 'monster', 'wander', 2, 4.4, 'fern-dragon', 'Fern Dragon', 'Breathes warm pollen. Everybody sneezes, nobody minds.', () => {
  const g = new THREE.Group(), w = gait(), c = '#3fae7a', d = '#2c8a68';
  const body = P('drag', 0, 0, 0, () => [ball(c, 1.35, 1.35, 1.9, 0, 1.25, 0, 11), ball('#e8f0a0', 1, 1.1, 1.3, 0, 1.12, .35, 10), [0, 1, 2, 3, 4].map(i => R(ball(c, .85 - i * .1, .8 - i * .09, .7, 0, 1.75 + i * .36, .75 + S(i * .8) * .28, 9), 0)), [0, 1, 2, 3].map(i => R(cone('#ffb54a', .13, .42, 0, 2.1 + i * .36, .45 + S(i * .8) * .25, 4), -1)), R(cone('#ffb54a', .16, .5, 0, 2, -.2, 4), -.3), R(cone('#ffb54a', .15, .45, 0, 1.8, -.65, 4), -.6)]);
  const head = P('dragh', 0, 3.4, 1, () => [ball(c, .95, .8, .9, 0, .1, 0, 10), ball(c, .7, .5, .75, 0, -.05, .5, 9), ball('#1f5f4a', .1, .08, .08, -.15, .08, .86, 6), ball('#1f5f4a', .1, .08, .08, .15, .08, .86, 6), eyes(.29, .34, .3, .4), [-1, 1].map(s => [[0, 1, 2].map(k => R(cone('#8ce06a', .12, .7 - k * .12, s * (.35 + k * .12), .55 - k * .22, -.25, 4), -.4, 0, s * (-.5 - k * .5)))])]);
  const wing = [-1, 1].map(s => P('dragw' + s, s * .5, 1.8, -.2, () => [R(cyl(d, .05, .09, 2, s * .75, .5, 0, 5), 0, 0, s * -.98), [0, 1, 2, 3, 4].map(k => R(cone(k % 2 ? '#8ce06a' : '#6fd070', .26, 1.25 - Math.abs(k - 1.5) * .16, s * (.3 + k * .33), .45 + k * .2 - .45, -.06, 4), PI, 0, s * (.1 + k * .14))), [0, 1, 2, 3].map(k => R(cone('#6fd070', .16, .6, s * (.4 + k * .36), .55 + k * .24, 0, 4), 0, 0, s * -.4))]));
  const tail = P('dragt', 0, 1.1, -.7, () => [[0, 1, 2, 3, 4].map(i => ball(c, .7 - i * .12, .65 - i * .11, .7, 0, -.1 + i * i * .06, -.3 - i * .42, 8)), [0, 1, 2].map(k => R(cone('#8ce06a', .18, .8, (k - 1) * .28, 1.2, -2.15, 4), -.5, 0, (k - 1) * -.7))]);
  const legs = [-1, 1].map(s => P('dragl', s * .5, .85, 0, () => [ball(d, .5, .8, .6, 0, -.25, 0, 8), ball(d, .48, .3, .75, 0, -.7, .15, 8)]));
  const pol = P('dragp', 0, 3.3, 2, () => [[0, 0, 0, .22], [.25, .2, .3, .16], [-.22, .1, .45, .18], [.1, -.2, .6, .14], [-.05, .3, .75, .12]].map(p => ball(glow('#fff07a', 1), p[3], p[3], p[3], p[0], p[1], p[2], 6)));
  g.add(body, head, ...wing, tail, ...legs, pol);
  return { group: g, update(dt, t, { moving, near }) { const a = w(dt, moving); legs[0].rotation.x = S(t * 6) * .55 * a; legs[1].rotation.x = -legs[0].rotation.x; const f = S(t * 2.6) * .28 + near * .25; wing[0].rotation.z = -f; wing[1].rotation.z = f; tail.rotation.y = S(t * 1.8) * .4; head.rotation.z = S(t * 1.2) * .14; head.rotation.x = S(t * .9) * .08; const k = t * .45 % 1; pol.position.z = 1.95 + k * .9; pol.position.y = 3.35 + k * .3; pol.rotation.z = t; pol.scale.setScalar(S(k * PI) * (1.2 + near * .5) + .01); } };
});

add('epic', 'monster', 'shy', 1.8, 5.2, 'hollow-hare', 'Hollow Hare', 'There is a whole night sky in there. Bring a coat.', () => {
  const g = new THREE.Group(), w = gait(), c = '#3b3560', c2 = '#554c86', sk = glow('#5a3fe0', .8), st = glow('#fff6b0', 1);
  const body = P('hare', 0, 0, 0, () => [ball(c, 2, 2.5, 1.5, 0, 1.6, 0, 12), ball(c, 1.3, 1.1, 1.1, 0, 2.7, 0, 10), ball(c2, .95, .4, 1.4, -.55, .2, .35, 8), ball(c2, .95, .4, 1.4, .55, .2, .35, 8), ball('#fff', .6, .6, .6, 0, .8, -.85, 8), torus(c2, .68, .1, 0, 1.55, .68), ball(sk, 1.35, 1.35, .35, 0, 1.55, .62, 14), [[-.3, .25, .13], [.28, .35, .1], [.1, -.05, .16], [-.35, -.25, .1], [.32, -.3, .13], [-.05, -.42, .09], [-.05, .45, .09]].map(p => R(box(st, p[2], p[2], .06, p[0], 1.55 + p[1], .8), 0, 0, .78))]);
  const planet = P('harep', 0, 1.55, .95, () => [ball('#ff9a5a', .34, .34, .34, 0, 0, 0, 9), R(torus('#ffe0a0', .28, .03), 1.2, .3, 0)]);
  const head = P('hareh', 0, 3.4, .1, () => [ball(c, 1.2, 1.05, 1, 0, 0, 0, 11), ball(c2, .55, .4, .4, 0, -.2, .42, 8), ball('#ff9ac0', .16, .12, .1, 0, -.08, .62, 6), box('#fff', .18, .2, .06, 0, -.38, .56), eyes(.3, .12, .4, .38), [-1, 1].map(s => [0, 1].map(k => R(box('#d8d0ff', .5, .025, .025, s * .5, -.2 - k * .1, .5), 0, 0, s * (.12 - k * .25))))]);
  const ear = [-1, 1].map(s => P('haree', s * .28, 3.8, 0, () => [ball(c, .4, 1.5, .26, 0, .6, 0, 8), ball('#8f7fe0', .22, 1.1, .12, 0, .6, .1, 8)]));
  const arm = [-1, 1].map(s => P('harea', s * .75, 2.5, .2, () => [ball(c2, .36, 1.05, .4, 0, -.42, .1, 8)]));
  g.add(body, planet, head, ...ear);
  return { group: g, update(dt, t, { moving, near }) { const a = w(dt, moving), h = Math.abs(S(t * 5)) * .35 * a; g.children.forEach(q => { q.userData.y ??= q.position.y; q.position.y = q.userData.y + h; }); planet.position.x = C(t * 1.3) * .36; planet.position.y += S(t * 1.3) * .3; planet.rotation.y = t; head.rotation.z = S(t * 1.1) * .08; ear[0].rotation.z = .12 + S(t * 1.7) * .1 + near * .5; ear[1].rotation.z = -.12 + S(t * 1.7 + 1) * .1 - near * .5; ear[1].rotation.x = Math.max(0, S(t * .7)) ** 6 * .7; } };
});

add('legendary', 'creature', 'wander', .7, 5.6, 'grove-tortoise', 'Grove Tortoise', 'The map is wrong because this part of the forest keeps walking.', () => {
  const g = new THREE.Group(), w = gait(), sk = '#c0a868', cy = glow('#5affd8', 1);
  const shell = P('tort', 0, 1.2, 0, () => [ball('#7a6248', 5, 3, 5.4, 0, .4, 0, 14), cyl('#5a4838', 2.6, 2.4, .5, 0, .25, 0, 14), ball('#5fae58', 4.5, 2.4, 4.8, 0, .95, 0, 13), [0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => R(rock('#9a7f58', .95, .75, .5, C(i * .698) * 2.4, .55, S(i * .698) * 2.6), 0, -i * .698 + PI / 2, 0)), [[-1, 2, -.6, 1.7, '#3a8f5e'], [.9, 2, -1, 1.4, '#4c9c58'], [.1, 2.1, .3, 1.1, '#5fb062']].map(p => [cyl('#6a4f3c', .12, .2, 1.1, p[0], p[1] + .3, p[2], 6), R(rock(p[4], p[3], p[3] * .85, p[3], p[0], p[1] + 1.3, p[2]), 1, p[0], 0), rock('#7cc765', p[3] * .7, p[3] * .55, p[3] * .7, p[0] + .1, p[1] + 1.8, p[2])]), [[1.45, .4], [1.2, 1.2], [-1.4, .9]].map((p, i) => R(box('#93a3a8', .4, 1.2, .28, p[0], 1.95, p[1]), .1, i, .1)), [[-.7, 1.3], [.5, 1.6], [1.6, -.4], [-1.7, -.2], [-.1, -1.7], [-1.1, 1.75]].map(p => [cyl('#efe6cf', .06, .08, .4, p[0], 2, p[1], 5), cone(cy, .26, .26, p[0], 2.25, p[1], 7)]), [0, 1, 2, 3, 4, 5].map(i => R(box(cy, .42, .1, .08, C(i * 1.047 + .5) * 2.52, .1, S(i * 1.047 + .5) * 2.7), 0, -i * 1.047 - .5 + PI / 2, .5))]);
  const head = P('torth', 0, 1.35, 2.5, () => [R(cyl(sk, .4, .55, 1.3, 0, .1, .3, 8), 1.1), ball(sk, 1.25, 1.1, 1.3, 0, .55, 1.05, 11), eyes(.38, .78, 1.45, .42), R(torus('#6a5230', .3, .04, 0, .42, 1.62, PI), 0, 0, PI), [-1, 1].map(s => R(box('#eef4e0', .42, .13, .15, s * .38, 1.12, 1.5), 0, 0, s * .2)), ball('#5fae58', .9, .3, .8, 0, 1.08, .9, 8), cyl('#4a9a62', .03, .03, .4, 0, 1.35, .9, 4), rock('#ffe066', .3, .25, .3, 0, 1.6, .9)]);
  const legs = [[-1.55, 1.5], [1.55, -1.5], [1.55, 1.5], [-1.55, -1.5]].map(p => P('tortl', p[0], 1.1, p[1], () => [cyl(sk, .5, .62, 1.1, 0, -.55, 0, 9), [-1, 0, 1].map(i => ball('#f4e8c0', .24, .2, .24, i * .3, -1, .55, 6))]));
  g.add(shell, head, ...legs);
  return { group: g, update(dt, t, { moving, near }) { const a = w(dt, moving); legs.forEach((l, i) => l.rotation.x = S(t * 2.6 + (i > 1 ? PI : 0)) * .35 * a); shell.rotation.z = S(t * 2.6) * .03 * a; shell.position.y = 1.2 + S(t * 1.2) * .05; head.rotation.y = S(t * .5) * .3 * (1 - near); head.position.z = 2.5 + S(t * .7) * .12 + near * .25; head.rotation.x = -near * .12; } };
});

add('legendary', 'creature', 'hover', 1.4, 6, 'firefly-whale', 'Firefly Whale', 'Swims above the brook at night, humming to the fireflies.', () => {
  const g = new THREE.Group(), n = '#24508c', f = glow('#f0ff70', 1);
  const body = P('whale', 0, 3.6, 0, () => { const r = rng(9), a = [ball(n, 3.1, 2.7, 5, 0, 0, .3, 14), ball('#a8d8e8', 2.7, 1.9, 4.2, 0, -.5, .6, 13), ball(n, 1.7, 1.5, 3, 0, .15, -2, 11), [-1, 1].map(s => [eye(s * 1.28, -.05, 1.75, .5, s * .1), ball('#ff9ac0', .3, .2, .3, s * 1.3, -.5, 1.9, 6)]), R(torus('#16345c', 1.15, .05, 0, -.35, 1.75, PI), PI / 2 + .25, 0, 0), [-3, -2, -1, 0, 1, 2, 3].map(i => box('#7cb8d0', .06, .06, 2.4, i * .3, -1.42 + Math.abs(i) * .06, .7))]; for (let i = 0; i < 46; i++) { const q = r() * PI * 2, z = r() * 1.7 - .95, k = Math.sqrt(1 - z * z * .95 * .95), y = Math.abs(S(q)) * 1.36 * k + .1; a.push(ball(f, .13 + r() * .1, .13 + r() * .1, .13, C(q) * 1.57 * k, y, .3 + z * 2.5, 6)); } return a; });
  const tail = P('whalet', 0, 3.8, -3.2, () => [ball(n, .9, .8, 1.6, 0, .1, -.4, 9), [-1, 1].map(s => [R(ball(n, 1.8, .22, .85, s * .75, .3, -1.25, 9), 0, s * .45, s * .15), ball(f, .18, .18, .18, s * 1.35, .5, -1.5, 6)])]);
  const fin = [-1, 1].map(s => P('whalef' + s, s * 1.35, 3, .9, () => [R(ball('#2f64a8', 1.9, .2, .85, s * .8, -.2, -.2, 9), 0, s * .35, s * -.25)]));
  const sp = P('whales', 0, 4.9, .8, () => [[0, .15, 0, .2], [-.18, .4, 0, .16], [.2, .45, .05, .17], [-.38, .7, 0, .14], [.42, .72, 0, .14], [0, .8, .1, .15], [-.62, .62, 0, .12], [.66, .6, 0, .12]].map(p => ball(f, p[3], p[3], p[3], p[0], p[1], p[2], 6)));
  g.add(body, tail, ...fin, sp);
  return { group: g, update(dt, t, { near }) { const b = S(t * 1.2) * .22; body.position.y = 3.6 + b; body.rotation.x = C(t * 1.2) * -.05; tail.position.y = 3.8 + b; tail.rotation.x = S(t * 1.8) * .35; fin[0].position.y = fin[1].position.y = 3 + b; fin[0].rotation.z = S(t * 1.5) * .35; fin[1].rotation.z = -fin[0].rotation.z; const k = t * .6 % 1; sp.position.y = 4.75 + b + k * .35; sp.scale.setScalar(.3 + S(k * PI) * (.9 + near * .4)); } };
});

add('legendary', 'creature', 'still', 0, 6, 'window-peacock', 'Window Peacock', 'Its tail is a church window that nobody ever built.', () => {
  const g = new THREE.Group(), K = [glow('#ff5a6a', .8), glow('#ffc23a', .85), glow('#3fd87a', .75), glow('#3aa8ff', .8)], ld = '#2a2a3c';
  const fan = P('pea', 0, 1.6, -.5, () => { const a = []; for (let i = 0; i < 11; i++) { const q = (i - 5) * .29, f = new THREE.Group(); f.add(box(ld, .12, 3.6, .1, 0, 1.9, 0), R(box(K[i % 4], .52, .9, .08, 0, 1.55, .02), 0, 0, 0), box(K[(i + 1) % 4], .72, .95, .08, 0, 2.6, .02), box(ld, .95, .1, .14, 0, 3.1, .02), box(ld, .75, .1, .14, 0, 2.06, .02), ball(ld, 1.12, 1.2, .1, 0, 3.7, 0, 12), ball(K[(i + 2) % 4], .92, 1, .16, 0, 3.7, .02, 12), ball('#ffffff', .5, .5, .14, 0, 3.7, .08, 10), ball('#1c1a22', .26, .3, .14, 0, 3.7, .13, 8)); f.rotation.z = q; f.position.z = i % 2 * .07; a.push(f); } return a; });
  const body = P('peab', 0, 0, 0, () => [ball('#2f6fd0', 1.3, 1.3, 1.6, 0, 1.45, .1, 11), R(cyl('#2f6fd0', .24, .45, 1.5, 0, 2.35, .6, 9), .2), [-1, 1].map(s => [R(ball('#3fb8b0', .3, .9, 1.3, s * .62, 1.5, 0, 9), .3), cyl('#ffb52e', .06, .06, .9, s * .28, .5, .1, 5), [-1, 0, 1].map(k => R(box('#ffb52e', .08, .07, .42, s * .28 + k * .1, .04, .26), 0, k * .5, 0))]), ball('#5fd8c8', .75, .8, .5, 0, 1.6, .7, 9)]);
  const head = P('peah', 0, 3.2, .75, () => [ball('#2f6fd0', .8, .75, .75, 0, 0, 0, 10), eyes(.2, .08, .26, .3), R(cone('#ffb52e', .13, .4, 0, -.1, .5, 5), PI / 2), [-1, 0, 1].map(k => [R(cyl(ld, .02, .025, .5, k * .16, .55, 0, 4), 0, 0, k * -.4), ball('#ffc23a', .17, .17, .17, k * .27, .82, 0, 7)])]);
  g.add(fan, body, head);
  return { group: g, update(dt, t, { near }) { const k = S(t * 1.3) * .03 + near * .06; fan.scale.set(1 + k, 1 + k * .6, 1); fan.rotation.z = S(t * .8) * .05; fan.rotation.x = -.08 + S(t * 9) * .012 * (.4 + near * 2); head.rotation.y = S(t * .9) * .5 * (1 - near); head.position.z = .75 + Math.max(0, S(t * 2)) * .1; } };
});

add('secret', 'thing', 'still', 0, 6, 'unzipped-night', 'The Unzipped Night', 'Somebody left the forest open. It is daytime on the other side.', () => {
  const g = new THREE.Group(), day = glow('#8fdcff', .85), sun = glow('#ffe05a', 1);
  const W = y => S(Math.max(0, Math.min(1, (y - .3) / 5)) * PI) ** .8 * 1.25;
  const hole = P('zip', 0, 0, 0, () => { const a = []; for (let i = 0; i < 22; i++) { const y = .42 + i * .225, k = W(y); a.push(box(day, k * 2, .23, .05, 0, y, -.06)); for (const s of [-1, 1]) { a.push(box('#2a2148', .34, .25, .16, s * (k + .16), y, 0)); if (i % 2) a.push(box('#ffd23c', .34, .13, .22, s * (k + .02), y, .05)); } } return [a, ball('#5fc84a', 1.9, 1.1, .06, 0, 1.5, -.02, 12), ball('#7bdc5a', 1.3, .7, .06, .3, 1.2, .01, 10), ball(sun, .75, .75, .06, .35, 3.85, 0, 12), ball('#fff', .9, .32, .06, -.4, 3.3, .01, 9), ball('#fff', .5, .3, .06, -.25, 3.45, .02, 9), box('#c9614a', .4, .3, .05, -.35, 2.1, .02), R(cone('#8a3a2a', .34, .3, -.35, 2.38, .02, 4), 0, .78, 0)]; });
  const pull = P('zipp', 0, 5.45, .12, () => [box('#ffd23c', .5, .55, .3), box('#c9962a', .3, .2, .34, 0, .1, .02)]);
  const tag = P('zipt', 0, 5.3, .32, () => [torus('#ffd23c', .16, .05, 0, -.1, 0), box('#ffd23c', .24, .75, .08, 0, -.55, 0), ball('#c9962a', .14, .14, .1, 0, -.78, .02, 6)]);
  const hands = [-1, 1].map(s => P('ziph' + s, s * .95, 2.3, .15, () => [[0, 1, 2, 3].map(i => ball('#ff9ad0', .5, .2, .24, s * .12, i * .2 - .3, .08, 7)), ball('#ff9ad0', .3, .85, .2, s * -.12, 0, 0, 8)]));
  const peek = P('zipe', 0, 2.75, .1, () => [ball('#ff9ad0', 1.25, 1.05, .3, 0, 0, 0, 12), eyes(.27, .1, .14, .42), ball('#a83a70', .24, .16, .1, 0, -.27, .14, 7), R(cone('#ff9ad0', .14, .4, -.35, .6, 0, 5), 0, 0, .3), R(cone('#ff9ad0', .14, .4, .35, .6, 0, 5), 0, 0, -.3)]);
  g.add(hole, pull, tag, ...hands, peek);
  return { group: g, update(dt, t, { near }) { tag.rotation.z = S(t * 2.2) * .4; const k = Math.max(0, S(t * .8)) * .5 + near * .5; peek.position.set(-.35 + k * .35, 2.2 + k * .55, .1); peek.scale.setScalar(.7 + k * .3); hands[0].position.y = 2.3 + S(t * 1.4) * .1; hands[1].position.y = 2.3 + C(t * 1.4) * .1; hole.scale.x = 1 + S(t * 1.4) * .03; hands[1].rotation.z = near * S(t * 9) * .25; } };
});

add('secret', 'monster', 'shy', 1.2, 5.8, 'other-photographer', 'The Other Photographer', 'It has a scrapbook too. You are on page one.', () => {
  const g = new THREE.Group(), w = gait(), cl = '#4a3a6a', red = glow('#ff4a5a', 1), pg = glow('#fff2c8', .55);
  const cloak = P('phot', 0, 0, 0, () => [cone(cl, 1.5, 3.6, 0, 2.7, -.35, 9), ball(cl, 1.9, 1.6, 1.8, 0, 3.85, -.2, 10), [0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => R(cone(i % 2 ? '#5d4a86' : cl, .42, 1, C(i * .698) * 1.12, .95, S(i * .698) * 1.12 - .35, 4), PI)), [[-.7, 4.4, .3], [.6, 4.6, -.2], [.9, 3.4, .3], [-1, 3.2, .2]].map(p => ball('#ffd23c', .16, .16, .16, ...p, 6))]);
  const cam = P('photc', 0, 3.75, .75, () => [box('#8a5230', 1.7, 1.3, .7), box('#6a3c22', 1.8, .16, .8, 0, .62, 0), box('#6a3c22', 1.8, .16, .8, 0, -.62, 0), R(cyl('#2a2430', .5, .62, .4, 0, 0, .48, 14), PI / 2), R(cyl('#ffd23c', .62, .62, .12, 0, 0, .4, 14), PI / 2), R(cyl('#ffd23c', .1, .1, .9, .62, .95, 0, 6), 0), R(cone('#e8e8f0', .5, .3, .62, 1.38, .12, 9), -1.9), ball(red, .17, .17, .12, -.62, .38, .36, 7)]);
  const iris = P('photi', 0, 3.75, 1.42, () => [ball('#ffffff', .86, .86, .3, 0, 0, 0, 12), ball('#2fb8a0', .52, .52, .16, 0, 0, .12, 10), ball('#1c1a22', .28, .28, .14, 0, 0, .18, 8), ball('#fff', .13, .13, .08, .13, .15, .22, 6)]);
  const flash = P('photx', .62, 5.1, .95, () => [ball(glow('#ffffff', 1.6), .5, .5, .5, 0, 0, 0, 8), [0, 1, 2, 3].map(i => R(box(glow('#ffffff', 1.6), .1, 1.5, .06), 0, 0, i * .785))]);
  const legs = P('photl', 0, 0, 0, () => [-1, 0, 1].map(s => R(cyl('#c98a4a', .08, .06, 1.6, s * .75, .7, s ? .1 : -.6, 5), 0, 0, s * .25)));
  const pics = P('photp', 0, 2.2, 0, () => [0, 1, 2, 3, 4].map(i => { const a = i * 1.257, q = new THREE.Group(); q.add(box(pg, .62, .74, .05), box(['#5fae58', '#3aa8ff', '#e8813a', '#8a5ae0', '#e2574c'][i], .48, .46, .07, 0, .07, 0), ball('#ffe0c0', .22, .24, .1, 0, .06, 0, 7), ball('#5a3a20', .24, .12, .1, 0, .17, 0, 7)); q.position.set(S(a) * 2, S(i * 2.3) * .7, C(a) * 2); q.rotation.y = a; return q; }));
  g.add(cloak, cam, iris, flash, legs, pics);
  return { group: g, update(dt, t, { moving, near }) { const a = w(dt, moving); cloak.rotation.z = S(t * 5) * .06 * a + S(t * 1.2) * .03; legs.rotation.x = S(t * 5) * .2 * a; cam.rotation.z = S(t * .9) * .14; iris.position.x = S(t * .8) * .12 * (1 - near); iris.scale.setScalar(.9 + near * .2 + S(t * 3) * .04); pics.rotation.y = t * .5; pics.position.y = 2.2 + S(t * 1.4) * .15; const k = t % (3.6 - near * 1.6); flash.scale.setScalar(k < .22 ? .3 + S(k / .22 * PI) * 1.2 : .001); flash.rotation.z = t; } };
});

export default {
  look: { sky: '#3a7f8c', fog: ['#35757f', 26, 125], hemi: ['#b4efe6', '#86ab84', 2.4], sun: ['#dcefff', 1.5, [-40, 60, 10]] },
  buildScenery,
  anomalies: list,
};
