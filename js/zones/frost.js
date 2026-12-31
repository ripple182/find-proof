// Frosty Pines: snow, frozen lake and aurora, with 30 anomalies.
import * as THREE from 'three';
import { mat, box, ball, rock, cone, cyl, torus, disc, group, at, rng, bake } from '../kit.js';

const PI = Math.PI, sin = Math.sin, cos = Math.cos, abs = Math.abs, max = Math.max;
const S = '#f3f8ff', S2 = '#cfe2f6', INK = '#1b2440', WOOD = '#8a5a3c', DWOOD = '#5f3d2c', CARROT = '#ff8a2e';
const ICE = mat('#a9e2fb', { emissive: '#3a9fd8', ei: .35, rough: .3 });
const WARM = mat('#ffa838', { emissive: '#ff8a14', ei: .95 });
const CYAN = mat('#38cdf2', { emissive: '#12a8e0', ei: .65 });
const VIOLET = mat('#9a5cff', { emissive: '#7a35ff', ei: .6 });
const MINT = mat('#35dc8c', { emissive: '#14c070', ei: .6 });
const MIST = mat('#ffffff', { opacity: .55, emissive: '#9fb8d8', ei: .4 });

// Rotate a mesh in place.
const R = (m, x = 0, y = 0, z = 0) => { m.rotation.set(x, y, z); return m; };
// A stick between two points.
const UP = new THREE.Vector3(0, 1, 0), va = new THREE.Vector3(), vb = new THREE.Vector3();
const rod = (c, r, a, b, r2 = r, seg = 5) => {
  va.set(...a); vb.set(...b).sub(va); const l = vb.length();
  const m = cyl(c, r2, r, l, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, seg);
  m.quaternion.setFromUnitVectors(UP, vb.normalize()); return m;
};
// Two big eyes looking at +z.
const eyes = (w, y, z, s, iris = INK, white = '#ffffff') => [-1, 1].flatMap(k => [ball(white, s, s, s * .6, k * w, y, z, 8), ball(iris, s * .58, s * .58, s * .4, k * w * .93, y, z + s * .2, 8), ball('#ffffff', s * .2, s * .2, s * .2, k * w * .93 + s * .12, y + s * .14, z + s * .36, 6)]);
// Baked part, built once and shared by all copies.
const cache = new Map();
const P = (k, f) => { if (!cache.has(k)) cache.set(k, bake(group(...f()))); return cache.get(k).clone(); };
const put = (o, x, y, z) => { o.position.set(x, y, z); return o; };

/* ---------- scenery ---------- */
const PATHS = [
  [[0, 79], [0, 62], [-5, 50], [-8, 38], [-13, 24], [-18, 8], [-12, -10], [4, -20], [7, -38], [2, -55]],
  [[-13, 24], [-24, 25], [-34, 23]], [[-3, 54], [14, 50], [30, 40]], [[4, -20], [20, -22], [32, -28]], [[-12, -10], [-28, -20], [-44, -34]], [[-18, 8], [-2, 6], [10, 8]],
];
const segD = (x, z, a, b) => { const dx = b[0] - a[0], dz = b[1] - a[1], k = Math.min(1, max(0, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz))); return Math.hypot(x - a[0] - dx * k, z - a[1] - dz * k); };
const pathD = (x, z) => { let d = 99; for (const p of PATHS) for (let i = 1; i < p.length; i++) d = Math.min(d, segD(x, z, p[i - 1], p[i])); return d; };
const LAKE = [24, 8, 17];
const KEEP = [[0, 72, 12], [-40, 28, 10], [40, 36, 15], [42, -34, 12], [-52, -40, 18], [2, -64, 10], [-8, 38, 10], [LAKE[0], LAKE[1], LAKE[2] + 2]];

function tri(color, pts) { // flat triangles from a list of [x,y,z]
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts.flat(), 3)); g.computeVertexNormals();
  return new THREE.Mesh(g, color.isMaterial ? color : mat(color));
}
function ribbon(points, w, y) {
  const c = new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(p[0], 0, p[1]))), n = points.length * 7, v = [], L = [], Q = [], p = new THREE.Vector3(), d = new THREE.Vector3();
  for (let i = 0; i <= n; i++) { c.getPoint(i / n, p); c.getTangent(i / n, d); const k = w * (1 + .16 * sin(i * 1.7)); L.push([p.x + d.z * k, y, p.z - d.x * k]); Q.push([p.x - d.z * k, y, p.z + d.x * k]); }
  for (let i = 0; i < n; i++) v.push(L[i], Q[i], Q[i + 1], L[i], Q[i + 1], L[i + 1]);
  return [tri('#9dbde0', v), c];
}
const flake = () => { const c = document.createElement('canvas'); c.width = c.height = 32; const g = c.getContext('2d'), d = g.createRadialGradient(16, 16, 2, 16, 16, 15); d.addColorStop(0, '#fff'); d.addColorStop(.5, '#ffffffdd'); d.addColorStop(1, '#ffffff00'); g.fillStyle = d; g.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(c); };

function pineParts(kind) {
  const G1 = '#2f7472', G2 = '#275f68', out = [cyl(DWOOD, .22, .34, 1.6, 0, .7, 0, 6)];
  const tier = (r, h, y, c, seg = 7, ry = 0) => { const a = cone(c, r, h, 0, y + h / 2, 0, seg), b = cone(S, r * .72, h * .66, 0, y + h * .69, 0, seg); a.rotation.y = b.rotation.y = ry; out.push(a, b); };
  if (kind === 0) { tier(2.3, 2.8, 1.2, G2); tier(1.8, 2.5, 2.9, G1, 7, .4); tier(1.25, 2.3, 4.5, G1, 7, .9); }
  if (kind === 1) { tier(1.5, 2.6, 1, G2, 6); tier(1.3, 2.5, 2.6, G1, 6, .5); tier(1.05, 2.4, 4.2, G1, 6, 1); tier(.75, 2.4, 5.8, G1, 6, .3); }
  if (kind === 2) { tier(2.5, 2, .9, G2, 8); out.push(ball(S, 4, 1.7, 4, 0, 2.7, 0, 7), ball(S, 2.9, 1.7, 2.9, .3, 3.9, 0, 7)); tier(1.1, 1.9, 4.1, G1, 7); out.push(ball(S, 1.1, .9, 1.1, .15, 5.9, 0, 6)); }
  return out;
}

function buildScenery() {
  const root = group(), r = rng(41), colliders = [], boxes = [], chunks = new Map(), rnd = (a, b) => a + r() * (b - a);
  const put3 = (x, z, ...ms) => { const k = Math.min(2, max(0, (x + 81) / 54 | 0)) + ',' + Math.min(2, max(0, (z + 81) / 54 | 0)); if (!chunks.has(k)) chunks.set(k, group()); chunks.get(k).add(...ms); };
  const col = (x, z, rr) => colliders.push({ x, z, r: rr });
  // A landmark built around its own origin, facing +z, then turned and placed.
  const mark = (x, z, ry, ms, cs = []) => { put3(x, z, at(group(...ms), x, 0, z, ry)); for (const [cx, cz, cr] of cs) col(x + cx * cos(ry) + cz * sin(ry), z - cx * sin(ry) + cz * cos(ry), cr); };

  // Ground: flat snow with soft facets.
  { const pos = [], c3 = [], ca = new THREE.Color('#d3e4f6'), cb = new THREE.Color('#b9d0ec'), cc = new THREE.Color(), N = 40, rad = [0, 5, 11, 18, 26, 35, 45, 56, 68, 82, 100, 145];
    const pt = (i, j) => { const a = ((j % N) + (i % 2) * .5) / N * PI * 2; return [sin(a) * rad[i], 0, cos(a) * rad[i]]; };
    const t3 = (...p) => { cc.lerpColors(ca, cb, r()); for (const q of p) { pos.push(...q); c3.push(cc.r, cc.g, cc.b); } };
    for (let i = 0; i < rad.length - 1; i++) for (let j = 0; j < N; j++) { const a = pt(i, j), b = pt(i, j + 1), c = pt(i + 1, j), d = pt(i + 1, j + 1); if (i % 2) { t3(a, c, b); t3(b, c, d); } else { t3(a, c, d); t3(a, d, b); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c3, 3)); g.computeVertexNormals();
    root.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, side: THREE.DoubleSide }))); }

  // Paths, footprints and lamp posts.
  PATHS.forEach((p, n) => { const [m, c] = ribbon(p, n ? 1.7 : 2.4, n ? .035 : .045); put3(0, 0, m); const len = c.getLength(), q = new THREE.Vector3(), d = new THREE.Vector3();
    for (let s = 2, i = 0; s < len; s += 1.9, i++) { c.getPointAt(s / len, q); c.getTangentAt(s / len, d); const k = i % 2 ? .5 : -.5, f = disc('#7f9fce', .3, q.x + d.z * k, .07, q.z - d.x * k, 6); f.scale.set(.24, 1, .45); f.rotation.y = Math.atan2(d.x, d.z); put3(q.x, q.z, f); }
    for (let s = n ? 9 : 21, i = n; s < len - 3; s += 17, i++) { c.getPointAt(s / len, q); c.getTangentAt(s / len, d); const k = i % 2 ? 3.9 : -3.9, x = q.x + d.z * k, z = q.z - d.x * k;
      if (Math.hypot(x + 8, z - 38) < 9 || Math.hypot(x - LAKE[0], z - LAKE[1]) < LAKE[2] + 1) continue; col(x, z, .5);
      const w = -Math.sign(k); put3(x, z, cyl(DWOOD, .16, .24, 4.4, x, 2.2, z, 6), box(WOOD, 1.5, .18, .2, x + w * .5, 4.1, z), box(S, 1.5, .16, .3, x + w * .5, 4.27, z), ball(S, 1.4, .5, 1.4, x, .1, z, 7), box(WARM, .5, .65, .5, x + w * 1.05, 3.5, z), cone('#3a3f55', .5, .4, x + w * 1.05, 4, z, 4), box('#3a3f55', .6, .1, .6, x + w * 1.05, 3.14, z)); } });

  // Frozen lake with cracks, a fishing hut and a stuck rowing boat.
  { const [lx, lz, lr] = LAKE, L = [disc(mat('#6fb9e2', { rough: .25, emissive: '#1c6ea6', ei: .35 }), lr, 0, .06, 0, 28)];
    for (let i = 0; i < 9; i++) { const a = r() * 6.3, d = r() * lr * .75; const p = disc('#a5dcf4', rnd(1, 3.2), sin(a) * d, .075 + i * .002, cos(a) * d, 6); L.push(p); }
    for (let i = 0; i < 15; i++) { const a = r() * 6.3, d = r() * lr * .6; L.push(R(box('#eafaff', rnd(2, 7), .02, .09, sin(a) * d, .11, cos(a) * d), 0, r() * 3)); }
    for (let i = 0; i < 40; i++) { const a = i / 40 * PI * 2; L.push(ball(i % 3 ? S : S2, rnd(2, 3.6), rnd(.4, 1), rnd(2, 3), sin(a) * (lr + .4), 0, cos(a) * (lr + .4), 6)); }
    // hut
    L.push(box('#c8453d', 4.4, 4, 4.4, 5, 2, -5), box('#a83630', 4.5, .2, 4.5, 5, 1.2, -5), box(DWOOD, 1.5, 2.8, .15, 5, 1.4, -2.78), box(WARM, .9, .9, .12, 5, 3.3, -2.76), box(S, 5.4, .5, 3.2, 5, 4.7, -3.8), R(box(S, 5.4, .5, 3.3, 5, 4.6, -3.6), .5), R(box(S, 5.4, .5, 3.3, 5, 4.6, -6.4), -.5), cyl('#3a3f55', .28, .28, 2, 6.4, 5.8, -6), cone('#3a3f55', .5, .4, 6.4, 6.9, -6));
    boxes.push({ x: lx + 5, z: lz - 5, w: 4.6, d: 4.6 });
    L.push(disc('#16386a', 1.1, 1, .13, -2, 12), torus('#ffffff', 1.15, .16, 1, .12, -2).rotateX(PI / 2), rod(WOOD, .06, [-.6, .1, -3.4], [1, 2.2, -2.3]), rod('#ffffff', .02, [1, 2.2, -2.3], [1, .1, -2]), box('#3f74b8', .9, .8, .9, -1.2, .45, -4));
    const boat = group(box('#3d8f8a', 2.2, 1, 4.6, 0, .4, 0), box('#2b6a68', 1.6, .4, 4, 0, .95, 0), R(box('#3d8f8a', 1.56, 1, 1.56, 0, .4, 2.3), 0, PI / 4), box(WOOD, 2.2, .14, .6, 0, 1.05, .8), box(WOOD, 2.2, .14, .6, 0, 1.05, -1), ball(S, 1.8, .7, 1.8, 0, 1.1, -1.6, 7), rod(WOOD, .08, [1.2, .3, 1], [2.6, 2.6, -1])); boat.rotation.set(.12, .7, .16); boat.position.set(-7, 0, 6); L.push(boat); col(lx - 7, lz + 6, 2.2);
    put3(lx, lz, at(group(...L), lx, 0, lz)); }

  // Ice arch over the path.
  { const A = []; for (let i = 0; i <= 14; i++) { const a = i / 14 * PI, k = 1 + .25 * sin(i * 2.3), s = 2.3 + 1.3 * abs(cos(a)); const m = rock(i % 4 === 1 ? '#d7f2ff' : ICE, s * k, s * k * 1.1, s * k, cos(a) * 7, sin(a) * 9 + .4, sin(i * 5) * .4); m.rotation.set(i, i * 2, i * .7); A.push(m); if (sin(a) > .6) A.push(cone(ICE, .28, 1.6 + (i % 3) * .7, cos(a) * 6.6, sin(a) * 9 - 1.9, 0, 5).rotateX(PI)); if (sin(a) > .35) A.push(ball(S, 2.6, 1, 2.2, cos(a) * 7.4, sin(a) * 9 + 1.6, 0, 7)); }
    A.push(ball(S, 5, 1.6, 4.6, 7.4, 0, 0, 8), ball(S, 5, 1.6, 4.6, -7.4, 0, 0, 8)); mark(-8, 38, .15, A, [[7, 0, 2.2], [-7, 0, 2.2]]); }

  // Igloo with a warm doorway.
  { const A = [ball('#9cc3e6', 10.6, 10.2, 10.6, 0, 0, 0, 14)]; for (let i = 0; i < 6; i++) { const e = (i + .5) / 6 * PI / 2, n = max(3, Math.round(18 * cos(e))); for (let j = 0; j < n; j++) { const a = (j + (i % 2) * .5) / n * PI * 2; if (i < 2 && cos(a) > .87) continue; const m = box((i + j) % 3 ? '#eef6ff' : '#d9eafb', 5.3 * cos(e) * 6.28 / n * .93, 1.22, .7, sin(a) * cos(e) * 5.2, sin(e) * 5, cos(a) * cos(e) * 5.2); m.rotation.order = 'YXZ'; m.rotation.set(-e, a, 0); A.push(m); } }
    for (let i = 0; i < 7; i++) { const a = i / 6 * PI; A.push(R(box(i % 2 ? '#eef6ff' : '#d9eafb', .7, 1.15, 3, cos(a) * 1.9, sin(a) * 2.2 + .5, 5.8), 0, 0, a + PI / 2 + PI / 2)); }
    A.push(ball(WARM, 3.2, 4.2, .6, 0, .6, 5.2, 10), cyl('#c8453d', .05, .05, 2.4, 2, 5.6, 0), box('#ff6b5c', 1.1, .7, .08, 2.6, 6.4, 0), ball(S, 3, 1.2, 3, 4.5, 0, 4, 7), ball(S, 3, 1.4, 3, -4.6, 0, 3.6, 7)); mark(-40, 28, 2.1, A, [[0, 0, 5.8], [0, 5.6, 2.3]]); }

  // Snow fort: U shape, open to the west.
  { const A = [], wall = (x, z, w, d, h) => { boxes.push({ x: 40 + x, z: 36 + z, w, d }); const al = w > d, n = Math.round(max(w, d) / 2); for (let j = 0; j < 2; j++) for (let i = 0; i < n; i++) { const o = (i + .5) / n - .5; A.push(box((i + j) % 2 ? '#e6f1fd' : '#cbdff4', al ? w / n * .97 : w, h / 2 * .97, al ? d : d / n * .97, x + (al ? o * w : 0), h / 4 + j * h / 2, z + (al ? 0 : o * d))); } for (let i = 0; i < n; i += 2) { const o = (i + .5) / n - .5; A.push(box(S, al ? w / n * .9 : w, .9, al ? d : d / n * .9, x + (al ? o * w : 0), h + .42, z + (al ? 0 : o * d))); } };
    wall(9, 0, 2, 18, 3.4); wall(0, 9, 16, 2, 3.4); wall(0, -9, 16, 2, 3.4);
    for (const k of [-1, 1]) { A.push(cyl('#dcebfb', 1.9, 2.1, 5.4, 9, 2.7, k * 9, 9), cone('#4f7fd0', 2.4, 2.6, 9, 6.7, k * 9, 9), ball(S, .6, .6, .6, 9, 8.1, k * 9, 6)); col(49, 36 + k * 9, 2.3); }
    A.push(cyl(DWOOD, .1, .1, 8, 9, 5.5, 0), tri('#ff6b5c', [[9, 9.4, .1], [9, 7.6, .1], [9, 8.5, 3], [9, 9.4, .1], [9, 8.5, 3], [9, 7.6, .1]]));
    for (const [x, y, z] of [[0, 0, 0], [1.1, 0, 0], [2.2, 0, 0], [.55, 0, .95], [1.65, 0, .95], [.55, 0, -.95], [1.65, 0, -.95], [.6, .85, 0], [1.6, .85, 0], [1.1, .85, .7], [1.1, 1.7, .2]]) A.push(ball(S, 1.15, 1.15, 1.15, 3 + x, .5 + y, -5 + z, 8)); col(44, 31, 1.9);
    put3(40, 36, at(group(...A), 40, 0, 36)); }

  // Buried cabin: only the roof looks out.
  { const A = [box(WOOD, 9.6, 5, 9, 0, 1.2, 0)], g1 = [[-5, 2.9, 4.6], [5, 2.9, 4.6], [0, 7.4, 4.6]]; A.push(tri('#9a6a46', g1), tri('#9a6a46', g1.map(p => [p[0], p[1], -p[2]]).reverse()));
    for (let i = 0; i < 4; i++) A.push(box(DWOOD, 9.7, .12, .1, 0, .6 + i * .8, 4.55)); for (const k of [-1, 1]) A.push(R(box('#7a3f3a', 7.8, .4, 11, k * 2.9, 5, 0), 0, 0, -k * .74), R(box(S, 6.6, .7, 11.4, k * 2.6, 5.7, 0), 0, 0, -k * .74), box(WARM, 1.5, 1.4, .14, k * 2, 2.5, 4.6), box(DWOOD, .12, 1.5, .2, k * 2, 2.5, 4.64), box(DWOOD, 1.6, .12, .2, k * 2, 2.5, 4.64));
    A.push(cyl(WARM, .7, .7, .16, 0, 5, 4.6, 10).rotateX(PI / 2), box('#8d5a56', 1.4, 3.6, 1.4, 2.8, 7, -2), box(S, 1.7, .4, 1.7, 2.8, 8.8, -2)); for (const [x, z, s] of [[-5.5, 3, 6], [5.6, 2, 6], [0, 6, 5], [-5, -4, 6], [5, -4.6, 7], [0, -5.5, 6]]) A.push(ball(x > 0 ? S : '#e2eefb', s, s * .55, s, x, 0, z, 8));
    mark(42, -34, -.55, A, [[-2.6, 2.6, 4.2], [2.6, 2.6, 4.2], [-2.6, -2.6, 4.2], [2.6, -2.6, 4.2]]); }

  // Frozen waterfall.
  { const A = [], cs = []; for (let i = 0; i < 22; i++) { const x = -14 + (i % 11) * 2.8, up = i > 10, h = up ? rnd(6, 9) : rnd(9, 12); const m = rock(i % 3 ? '#5c7499' : '#6f8ab0', 6, h, 6, x, up ? 11.5 - abs(x) * .3 : 4, up ? -3.5 : -2); m.rotation.y = i; A.push(m); if (up) A.push(ball(S, 5.4, 2, 5.4, x, 15 - abs(x) * .32, -3.5, 7)); }
    for (let i = 0; i < 17; i++) { const x = -4.4 + i * .55, h = 15 - (i % 4) * 1.1; A.push(cyl(i % 3 === 1 ? '#d9f3ff' : ICE, .3, .62, h, x, h / 2, 1.4 + sin(i * 2) * .5, 6)); } for (let i = 0; i < 12; i++) A.push(cone(ICE, .4, 3 + (i % 3) * 1.4, (i < 6 ? -11 + i : 1 + i) * 1.02, 8.2 - (i % 3) * .6, 1.2, 5).rotateX(PI));
    A.push(disc(ICE, 6.5, 0, .09, 4.5, 14), ball(S, 12, 2.2, 5, 0, 0, 1.6, 9)); for (let i = 0; i < 12; i++) { const a = -1.7 + i * .31; A.push(ball(S, 2.4, .9, 2, sin(a) * 6.8, 0, 4.5 + cos(a) * 6.8, 6)); } for (let i = 0; i < 6; i++) cs.push([-13 + i * 5.2, -1.6, 4]);
    mark(-52, -42, .9, A, cs); }

  // Crystal garden.
  { const A = [], cs = [[0, 0, 3]]; for (let i = 0; i < 15; i++) { const a = i * 2.4, d = i ? 1.2 + i * .3 : 0, h = i ? rnd(2.5, 6.5) : 11; const g = group(cyl(i % 3 === 1 ? VIOLET : i % 3 ? CYAN : ICE, .85, .6, h * .75, 0, h * .37, 0, 6), cone(i % 3 === 1 ? VIOLET : i % 3 ? CYAN : ICE, .85, h * .3, 0, h * .9, 0, 6)); g.scale.setScalar(i ? .9 : 1.7); if (!i) g.scale.y = 1; at(g, sin(a) * d, -.3, cos(a) * d); g.rotation.set(cos(a) * d * .1, 0, -sin(a) * d * .1); A.push(g); } A.push(ball(S, 11, 1.4, 11, 0, 0, 0, 9)); mark(2, -65, 0, A, cs); col(2, -65, 5); }

  // Ski lift that nobody switched off.
  { const a = [-66, 2], b = [-24, -58], ry = Math.atan2(b[0] - a[0], b[1] - a[1]), A = []; for (const [x, z] of [a, b]) { col(x, z, 1); put3(x, z, at(group(cyl('#d9a23a', .35, .55, 13, 0, 6.5, 0, 6), box('#d9a23a', 5, .4, .5, 0, 12.8, 0), box(S, 5, .3, .7, 0, 13.1, 0), ball(S, 3, 1, 3, 0, 0, 0, 7)), x, 0, z, ry)); }
    for (const s of [-2.3, 2.3]) { const ox = cos(ry) * s, oz = -sin(ry) * s; A.push(rod('#3a3f55', .06, [a[0] + ox, 12.6, a[1] + oz], [b[0] + ox, 12.6, b[1] + oz])); for (const k of [.2, .5, .8]) { const x = a[0] + (b[0] - a[0]) * k + ox, z = a[1] + (b[1] - a[1]) * k + oz; A.push(at(group(cyl('#3a3f55', .06, .06, 3, 0, 11, 0), box('#ff6b5c', 2, .2, .9, 0, 9.4, 0), box('#ff6b5c', 2, 1, .15, 0, 10, -.45), box(S, 1.9, .25, .8, 0, 9.6, 0)), x, 0, z, ry)); } } put3(-45, -28, ...A); }

  // Trees.
  const V = [0, 1, 2].map(k => bake(group(...pineParts(k))).children[0]), inst = new Map(), dm = new THREE.Object3D();
  const tree = (k, x, z, s) => { const q = k + '_' + ((Math.atan2(x, z) / (PI * 2) + .5) * 5 | 0) % 5; if (!inst.has(q)) inst.set(q, []); dm.position.set(x, 0, z); dm.rotation.set(0, r() * 6.3, 0); dm.scale.set(s, s * rnd(.9, 1.2), s); dm.updateMatrix(); inst.get(q).push(dm.matrix.clone()); };
  for (let i = 0; i < 300; i++) { const a = i / 300 * PI * 2 * 3, d = 84 + (i / 100 | 0) * 9 + r() * 5; if (Math.hypot(sin(a) * d, cos(a) * d - 76) < 15) continue; tree(r() * 2.6 | 0, sin(a + r() * .05) * d, cos(a + r() * .05) * d, rnd(1.5, 2.3)); }
  const spots = [], free = (x, z, pd, gap) => Math.hypot(x, z) < 78 && pathD(x, z) > pd && KEEP.every(k => Math.hypot(x - k[0], z - k[1]) > k[2]) && spots.every(s => Math.hypot(x - s[0], z - s[1]) > gap);
  for (let i = 0; i < 1500 && spots.length < 92; i++) { const x = rnd(-78, 78), z = rnd(-78, 78); if (!free(x, z, 5, 6.4)) continue; spots.push([x, z]); const s = rnd(.9, 1.55); tree(r() * 3 | 0, x, z, s); col(x, z, 1.35 * s); }
  for (const [q, list] of inst) { const m = V[+q[0]], im = new THREE.InstancedMesh(m.geometry, m.material, list.length); list.forEach((x, i) => im.setMatrixAt(i, x)); root.add(im); }

  // Hills and mountains behind the trees.
  for (let i = 0; i < 26; i++) { const a = i / 26 * PI * 2, x = sin(a) * 124, z = cos(a) * 124, h = rnd(24, 42); put3(x, z, R(cone('#6d8fc0', 19, h, x, h / 2 - 2, z, 6), 0, i), R(cone(S, 9.6, h * .5, x, h * .75 - 1.6, z, 6), 0, i)); }
  // Small ground detail.
  for (let i = 0; i < 420; i++) { const x = rnd(-80, 80), z = rnd(-80, 80); if (Math.hypot(x, z) > 81 || pathD(x, z) < 3 || KEEP.some(k => Math.hypot(x - k[0], z - k[1]) < k[2] - 1)) continue; const k = i % 9, s = rnd(.7, 1.3);
    if (k < 3) put3(x, z, ball(k ? S : '#e4effc', rnd(2.5, 6), rnd(.4, 1), rnd(2, 4.5), x, 0, z, 6));
    else if (k < 5) put3(x, z, ...[-1, 0, 1].map(j => R(cone('#7fb3b8', .13 * s, 1 * s, x + j * .2, .45 * s, z, 4), 0, 0, -j * .35)));
    else if (k === 5) put3(x, z, R(rock('#7288ad', 1.5 * s, 1.1 * s, 1.3 * s, x, .3, z), 0, i), ball(S, 1.2 * s, .5 * s, 1.1 * s, x, .75 * s, z, 6));
    else if (k === 6) put3(x, z, rod('#6b4a3c', .05, [x, 0, z], [x + .3, 1.3 * s, z]), rod('#6b4a3c', .04, [x, .2, z], [x - .5, 1.1 * s, z + .2]), ...[[.3, 1.3], [-.5, 1.1], [.1, .8]].map(p => ball('#e8455a', .24, .24, .24, x + p[0], p[1] * s, z, 6)));
    else if (k === 7) put3(x, z, cyl(WOOD, .5 * s, .6 * s, .9 * s, x, .4 * s, z, 7), ball(S, 1.2 * s, .5 * s, 1.2 * s, x, .95 * s, z, 7));
    else put3(x, z, R(cone('#bfeaff', .22 * s, 1.3 * s, x, .55 * s, z, 5), .15, 0, .2), R(cone('#9fdcf8', .17 * s, .9 * s, x + .35, .35 * s, z, 5), 0, 0, -.35)); }
  for (const g of chunks.values()) root.add(bake(g));

  // Sky: dome, stars, moon and aurora. They follow the player so they never get closer.
  const sky = group(); root.add(sky);
  { const g = new THREE.SphereGeometry(165, 24, 14), p = g.attributes.position, c = [], lo = new THREE.Color('#5583b4'), mid = new THREE.Color('#274a86'), hi = new THREE.Color('#101f52'), q = new THREE.Color(); for (let i = 0; i < p.count; i++) { const h = max(0, p.getY(i) / 165); h < .35 ? q.lerpColors(lo, mid, h / .35) : q.lerpColors(mid, hi, (h - .35) / .65); c.push(q.r, q.g, q.b); } g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, fog: false, depthWrite: false, toneMapped: false })); m.renderOrder = -10; sky.add(m);
    const sp = []; for (let i = 0; i < 260; i++) { const a = r() * 6.3, e = .25 + r() * 1.2; sp.push(sin(a) * cos(e) * 160, sin(e) * 160, cos(a) * cos(e) * 160); } const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)); const st = new THREE.Points(sg, new THREE.PointsMaterial({ color: '#e8f4ff', size: 2.6, sizeAttenuation: false, fog: false, depthWrite: false, toneMapped: false })); st.renderOrder = -9; sky.add(st);
    const moon = new THREE.Mesh(new THREE.CircleGeometry(9, 24), new THREE.MeshBasicMaterial({ color: '#fff6da', transparent: true, fog: false, depthWrite: false, toneMapped: false })); moon.position.set(-80, 62, -120); moon.lookAt(0, 0, 0); moon.renderOrder = -2; sky.add(moon); }
  const SEG = 56, aur = [['#35f08a', '#2fb0d8', 34, 34, PI, 2.5, 140, 0], ['#4fe89a', '#9a4df0', 48, 40, PI + .5, 2.1, 128, 2], ['#e85cd0', '#6a45e8', 40, 30, .2, 2.4, 135, 4]].map(([c1, c2, y, h, mida, span, rad, ph], n) => {
    const g = new THREE.BufferGeometry(), pos = new Float32Array((SEG + 1) * 9), c = new Float32Array((SEG + 1) * 12), idx = [], a = new THREE.Color(c1), b = new THREE.Color(c2);
    for (let i = 0; i <= SEG; i++) { const e = sin(i / SEG * PI) ** .6; c.set([a.r, a.g, a.b, 0, a.r, a.g, a.b, .72 * e, b.r, b.g, b.b, 0], i * 12); if (i < SEG) for (const k of [0, 1]) { const v = i * 3 + k; idx.push(v, v + 1, v + 3, v + 1, v + 4, v + 3); } }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 4)); g.setIndex(idx);
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, side: THREE.DoubleSide, fog: false, depthWrite: false, toneMapped: false })); m.frustumCulled = false; m.renderOrder = -7 + n; sky.add(m); return { pos, g, y, h, mida, span, rad, ph }; });
  const wave = t => { for (const q of aur) { for (let i = 0; i <= SEG; i++) { const k = i / SEG, a = q.mida + (k - .5) * q.span, w = sin(k * 17 + t * .5 + q.ph) * 6 + sin(k * 7 - t * .3 + q.ph) * 8, R0 = q.rad + w, y = q.y + sin(k * 5 + t * .2 + q.ph) * 6, h = q.h * (1 + .35 * sin(k * 23 + t * .7 + q.ph)), x = sin(a) * R0, z = cos(a) * R0; q.pos.set([x, y - 4, z, x, y + 3, z, x * 1.02, y + h, z * 1.02], i * 9); } q.g.attributes.position.needsUpdate = true; } };
  wave(0);

  // Falling snow in a box around the player.
  const N = 520, B = 44, H = 20, sp = new Float32Array(N * 3), sd = new Float32Array(N); for (let i = 0; i < N; i++) { sp[i * 3] = r() * B; sp[i * 3 + 1] = r() * H; sp[i * 3 + 2] = r() * B; sd[i] = 1.4 + r() * 1.8; }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(sp, 3)); const snow = new THREE.Points(sg, new THREE.PointsMaterial({ color: '#ffffff', size: .24, map: flake(), transparent: true, opacity: .95, depthWrite: false })); snow.frustumCulled = false; root.add(snow);
  // Chimney smoke of the buried cabin.
  const puffs = [0, 1, 2].map(() => { const m = ball(MIST, 1, 1, 1, 0, 0, 0, 7); root.add(m); return m; }), cxs = 42 + 2.8 * cos(-.55) - 2 * sin(-.55), czs = -34 - 2.8 * sin(-.55) - 2 * cos(-.55);
  let odd = 0;
  return { group: root, colliders, boxes, update(dt, t, cam) {
    sky.position.set(cam.x, 0, cam.z); if (odd ^= 1) wave(t);
    for (let i = 0; i < N; i++) { const j = i * 3; let x = sp[j] + sin(t * .8 + i) * dt * .8 + dt * .5, y = sp[j + 1] - sd[i] * dt, z = sp[j + 2]; if (y < 0) y += H; x -= Math.floor((x - cam.x) / B + .5) * B; z -= Math.floor((z - cam.z) / B + .5) * B; sp[j] = x; sp[j + 1] = y; sp[j + 2] = z; }
    sg.attributes.position.needsUpdate = true;
    for (let i = 0; i < 3; i++) { const k = (t * .16 + i / 3) % 1; puffs[i].position.set(cxs + k * 2.5, 9.2 + k * 7, czs + sin(k * 5) * .5); puffs[i].scale.setScalar(.7 + 2.4 * sin(k * PI)); }
  } };
}

/* ---------- anomalies ---------- */
const A = [];
const add = (id, name, rarity, kind, move, speed, height, blurb, build) => A.push({ id: 'frost-' + id, name, rarity, kind, move, speed, height, blurb, build });
const twig = (a, b, c = '#6b4632') => { const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .1, (a[2] + b[2]) / 2], q = [b[0] - a[0], b[1] - a[1]]; return [rod(c, .07, a, b, .05), rod(c, .045, m, [m[0] + q[0] * .25 - q[1] * .25, m[1] + q[1] * .25 + q[0] * .3 + .1, m[2]]), rod(c, .045, b, [b[0] + q[0] * .2 - .12, b[1] + q[1] * .2 + .22, b[2]]), rod(c, .045, b, [b[0] + q[0] * .25 + .1, b[1] + q[1] * .2 - .08, b[2] + .1])]; };

add('upside-downman', 'Upside Downman', 'common', 'creature', 'wander', 1.6, 3.7, 'Built from the top. Nobody dares to tell him.', () => {
  const g = group(), tip = group(), body = P('ud', () => [cyl('#2b2f4a', .55, .5, .42, 0, .22, 0, 10), cyl('#2b2f4a', .85, .85, .1, 0, .46, 0, 12), cyl('#e8455a', .57, .57, .14, 0, .36, 0, 10), ball(S, 1.15, 1.05, 1.1, 0, .98, 0), ...eyes(.22, .82, .48, .3), R(cone(CARROT, .13, .7, 0, 1, .82, 6), PI / 2), ...[-2, -1, 0, 1, 2].map(i => ball(INK, .1, .1, .1, i * .12, 1.3 - abs(i) * .05, .47, 6)), torus('#3fbf8f', .48, .15, 0, 1.52, 0).rotateX(PI / 2), box('#3fbf8f', .28, .8, .12, .4, 1.9, .55), ball(S, 1.6, 1.3, 1.55, 0, 2, 0), ball(S, 1.95, 1.5, 1.9, 0, 2.78, 0, 12), ...[1.85, 2.25, 2.7].map((y, i) => ball(INK, .16, .16, .16, 0, y, [.77, .76, .95][i], 6))]);
  const l = put(P('udl', () => twig([0, 0, 0], [-1, -.95, .1])), -.7, 2.1, 0), r = put(P('udr', () => twig([0, 0, 0], [1, -.95, .1])), .7, 2.1, 0); tip.add(body, l, r); g.add(tip);
  return { group: g, update(dt, t, { moving, near }) { tip.rotation.z = sin(t * 2.2) * (moving ? .13 : .06); tip.position.y = moving ? abs(sin(t * 5)) * .18 : 0; l.rotation.z = sin(t * 3) * .15 - near * .9; r.rotation.z = -sin(t * 3 + 1) * .15 + near * .9; } };
});
add('gutter-crawler', 'Gutter Crawler', 'common', 'monster', 'wander', 2.4, 1.9, 'It left the roof to see where the drips go.', () => {
  const g = group(), b = P('gc', () => [box('#4d6fa8', 1.1, .35, 4, 0, 1.2, 0), box('#3b568a', .9, .12, 4.1, 0, 1.4, 0), ball(S, 1.15, .7, 1.9, 0, 1.5, -1, 8), ball(S, 1.05, .6, 1.6, 0, 1.48, .4, 8), box('#5d82bf', 1.25, .7, .5, 0, 1.25, 1.95), ...eyes(.32, 1.55, 2.1, .52, '#2b7de0'), box(INK, .7, .08, .06, 0, 1.08, 2.22)]);
  const leg = o => () => [0, 1, 2, 3].flatMap(i => [-1, 1].filter(k => (i + (k > 0 ? 1 : 0)) % 2 === o).map(k => R(cone(ICE, .2, 1.2, k * .42, .6, -1.5 + i, 5), PI, 0, 0)));
  const l1 = P('gcl0', leg(0)), l2 = P('gcl1', leg(1)); g.add(b, l1, l2);
  return { group: g, update(dt, t, { moving }) { const w = t * (moving ? 11 : 3), a = moving ? .22 : .04; l1.position.set(0, max(0, sin(w)) * a, cos(w) * a); l2.position.set(0, max(0, -sin(w)) * a, -cos(w) * a); b.rotation.z = sin(w) * a * .15; b.position.y = abs(sin(w)) * a * .3; } };
});
add('mitten-crab', 'Mitten Crab', 'common', 'creature', 'wander', 3, 1.8, 'If you lost a mitten here, ask him nicely.', () => {
  const g = group(), K = '#e8455a', b = P('mc', () => [ball(K, 1.7, .95, 1.2, 0, .75, 0, 12), torus('#fff1dc', .72, .1, 0, .78, 0).rotateX(PI / 2), ...eyes(.3, 1.35, .3, .36), rod(K, .08, [-.28, 1, .2], [-.3, 1.3, .25]), rod(K, .08, [.28, 1, .2], [.3, 1.3, .25]), ...[-1, 1].flatMap(k => [0, 1, 2].flatMap(i => [rod('#b8303f', .08, [k * .6, .7, -.3 + i * .3], [k * 1.1, .75, -.5 + i * .4]), rod('#b8303f', .08, [k * 1.1, .75, -.5 + i * .4], [k * 1.3, 0, -.6 + i * .5], .04)]))]);
  const mit = k => () => [cyl('#fff1dc', .3, .3, .25, 0, .1, 0, 9), ball(K, .72, .95, .4, 0, .65, 0), R(ball(K, .3, .6, .3, -k * .38, .5, 0, 8), 0, 0, k * .6), box('#fff1dc', .3, .08, .42, 0, .75, 0), box('#fff1dc', .08, .3, .42, 0, .75, 0)];
  const l = put(P('mcl', mit(-1)), -.95, .75, .6), r = put(P('mcr', mit(1)), .95, .75, .6); g.add(b, l, r);
  return { group: g, update(dt, t, { moving, near }) { l.rotation.z = .35 + sin(t * 3) * .15 + near * sin(t * 9) * .3; r.rotation.z = -.35 - sin(t * 3 + 1) * .15 - near * sin(t * 9) * .3; b.position.y = moving ? abs(sin(t * 12)) * .1 : 0; b.rotation.z = moving ? sin(t * 12) * .06 : 0; } };
});
add('cocoa-snail', 'Cocoa Snail', 'common', 'creature', 'wander', .8, 2.6, 'Always warm at home. Never invites anyone.', () => {
  const g = group(), b = P('cs', () => [ball('#f0b48c', 1, .6, 3, 0, .3, .1, 10), ball('#f0b48c', .85, 1, .85, 0, .75, 1.3, 9), ...eyes(.3, 1.65, 1.5, .4, '#7a4a2a'), rod('#f0b48c', .09, [-.2, 1.1, 1.35], [-.3, 1.5, 1.45]), rod('#f0b48c', .09, [.2, 1.1, 1.35], [.3, 1.5, 1.45]), ball('#ff8f8f', .2, .12, .1, -.32, .75, 1.65, 6), ball('#ff8f8f', .2, .12, .1, .32, .75, 1.65, 6), box('#a0553a', .3, .05, .05, 0, .7, 1.72)]);
  const mug = put(P('csm', () => [cyl('#3f8fd8', .85, .75, 1.5, 0, .75, 0, 14), cyl('#ffffff', .87, .86, .25, 0, .95, 0, 14), cyl('#6b3a22', .74, .74, .06, 0, 1.5, 0, 14), torus('#3f8fd8', .42, .12, 0, .75, -.95).rotateY(PI / 2), box('#fff6ea', .35, .28, .35, .2, 1.58, .1), R(box('#fff6ea', .32, .28, .32, -.25, 1.57, -.15), 0, .6)]), 0, .4, -.35);
  const st = [0, 1, 2].map(i => ball(MIST, .4, .4, .4, 0, 2, -.35, 7)); g.add(b, mug, ...st);
  return { group: g, update(dt, t, { near }) { b.scale.z = 1 + sin(t * 2) * .05; mug.rotation.z = sin(t * 1.5) * .06; for (let i = 0; i < 3; i++) { const k = (t * .4 + i / 3) % 1; st[i].position.set(sin(k * 6 + i) * .25, 2 + k * .55, -.35); st[i].scale.setScalar(.45 * sin(k * PI) * (1 + near * .5) + .01); } } };
});
add('drawer-penguin', 'Drawer Penguin', 'common', 'creature', 'still', 0, 3.4, 'Sock drawer: 9 socks, 1 penguin, 0 answers.', () => {
  const g = group(), b = P('dp', () => { const o = [box('#c98a52', 2.4, 2.3, 1.3, 0, 1.35, -.1), box('#e0a468', 2.6, .2, 1.5, -0, 2.5, -.1)]; for (let i = 0; i < 2; i++) o.push(box('#e0a468', 2.1, .6, .1, 0, .6 + i * .7, .57), ball('#ffe08a', .2, .2, .2, -.5, .6 + i * .7, .68, 6), ball('#ffe08a', .2, .2, .2, .5, .6 + i * .7, .68, 6)); o.push(box(INK, 2, .5, .1, 0, 2.1, .56)); for (const x of [-1, 1]) o.push(box('#8a5a3c', .25, .3, .25, x, .1, .4), box('#8a5a3c', .25, .3, .25, x, .1, -.6)); o.push(ball(S, 1.2, .35, 1.1, -.7, 2.6, -.2, 7), ball(S, 3.4, .5, 2.2, 0, 0, -.1, 9)); return o; });
  const d = P('dpd', () => [box('#e0a468', 2.1, .55, .12, 0, 2.05, 1.3), box('#a86f40', 2, .1, 1, 0, 1.85, .8), box('#a86f40', .1, .4, 1, -1, 2, .8), box('#a86f40', .1, .4, 1, 1, 2, .8), ball('#ffe08a', .2, .2, .2, -.5, 2.05, 1.42, 6), ball('#ffe08a', .2, .2, .2, .5, 2.05, 1.42, 6), box('#e8455a', .35, .6, .1, .7, 2.05, 1.4)]);
  const p = P('dpp', () => [ball('#2d3a5c', 1, 1.5, .85, 0, 0, 0), ball('#ffffff', .75, 1.1, .5, 0, -.05, .22), ...eyes(.2, .32, .4, .28), R(cone('#ffab2e', .13, .35, 0, .12, .6, 5), PI / 2), R(ball('#2d3a5c', .2, .8, .4, -.55, .1, 0, 7), 0, 0, -.7), R(ball('#2d3a5c', .2, .8, .4, .55, .1, 0, 7), 0, 0, .7)]); g.add(b, d, p); p.position.z = .8;
  return { group: g, update(dt, t, { near }) { const k = Math.min(1, max(0, sin(t * .9) * 1.6 + .6)) * (1 - near * .15); p.position.y = 1.75 + k * .85; p.rotation.y = sin(t * 2) * .35; d.position.z = -.35 + k * .35; p.position.z = .55 + k * .25; } };
});
add('hot-toaster', 'Homesick Toaster', 'common', 'thing', 'wander', 2, 2.7, 'It is 40 below zero. Breakfast is ready.', () => {
  const g = group(), b = P('ht', () => [box('#ff7a59', 1.9, 1.15, 1.1, 0, .85, 0), cyl('#ff7a59', .55, .55, 1.9, 0, 1.1, 0, 12).rotateZ(PI / 2), box('#dfe7f0', 1.95, .2, 1.2, 0, .32, 0), box(WARM, 1.3, .06, .22, 0, 1.64, .2), box(WARM, 1.3, .06, .22, 0, 1.64, -.2), ...eyes(.38, 1, .56, .42), R(torus(INK, .2, .04, 0, .72, .57, PI), 0, 0, PI), box('#2b2f4a', .2, .5, .16, 1.02, 1, 0), ...[[-.7, -.35], [.7, -.35], [-.7, .35], [.7, .35]].map(p => cyl('#2b2f4a', .14, .1, .25, p[0], .12, p[1], 6))]);
  const toast = z => () => [box('#c47a35', 1, .8, .16, 0, 0, z), ball('#c47a35', 1.12, .5, .16, 0, .4, z, 8), box('#ffdf9e', .8, .7, .18, 0, .05, z), ball(INK, .1, .14, .1, -.18, .2, z + .09, 6), ball(INK, .1, .14, .1, .18, .2, z + .09, 6)];
  const t1 = P('ht1', toast(.2)), t2 = P('ht2', toast(-.2)), pd = P('htp', () => [disc('#6d8f6a', 1.5, 0, .03, 0, 10), disc('#7fc4e8', 1.75, 0, .02, 0, 12)]); g.add(pd, b, t1, t2);
  return { group: g, update(dt, t, { moving }) { const h = moving ? abs(sin(t * 6)) * .2 : 0; b.position.y = h; b.rotation.z = moving ? sin(t * 6) * .08 : sin(t * 20) * .008; t1.position.y = 1.45 + h + max(0, sin(t * 2.4)) ** 2 * .5; t2.position.y = 1.45 + h + max(0, sin(t * 2.4 + 2)) ** 2 * .5; t1.rotation.y = max(0, sin(t * 2.4)) * .3; } };
});
add('scarf-eel', 'Scarf Eel', 'common', 'creature', 'hover', 2.5, 2.8, 'Swims through cold air. Tickles your neck.', () => {
  const g = group(), seg = []; for (let i = 0; i < 7; i++) seg.push(P('se' + (i === 0 ? 'h' : i === 6 ? 't' : i % 2), () => i === 0 ? [box('#7c4dd6', 1.15, .5, 1, 0, 0, 0), box('#ffd23c', 1.18, .52, .25, 0, 0, -.35), ...eyes(.36, .32, .35, .5), box('#ff6b8a', .5, .08, .3, 0, -.1, .52)] : i === 6 ? [box('#ffd23c', 1, .22, .5, 0, 0, .2), ...[-2, -1, 0, 1, 2].map(k => box('#7c4dd6', .13, .14, .7, k * .21, 0, -.35))] : [box(i % 2 ? '#ffd23c' : '#7c4dd6', 1.05, .24, .78, 0, 0, 0)])); g.add(...seg);
  return { group: g, update(dt, t, { moving }) { const s = moving ? 4.5 : 2.5; for (let i = 0; i < 7; i++) { const p = t * s - i * .8; seg[i].position.set(sin(p * .5) * .35, 1.75 + sin(p) * .5, 2 - i * .7); seg[i].rotation.set(-cos(p) * .6, 0, sin(p * .5) * .25); } } };
});
add('sled-dog', 'Sled Dog', 'common', 'creature', 'wander', 4, 2.4, 'Half sled, half dog, all good boy.', () => {
  const g = group(), b = P('sd', () => [...[-.45, 0, .45].map(x => box(x ? '#d9a05c' : '#c48a48', .4, .14, 3, x, .85, -.2)), ...[-1, 1].flatMap(k => [box('#e8455a', .12, .14, 3.2, k * .6, .1, -.2), R(torus('#e8455a', .42, .08, k * .6, .5, 1.4, PI), 0, PI / 2, -PI / 2), box(DWOOD, .12, .8, .12, k * .6, .45, -1.2), box(DWOOD, .12, .8, .12, k * .6, .45, .6)]), box('#3f74b8', 1, .2, 1.2, 0, 1, -.7), box('#ffe08a', 1.02, .22, .15, 0, 1, -.7)]);
  const h = put(P('sdh', () => [ball('#8a6a58', 1.15, 1.05, 1, 0, .3, 0), ball('#fff4e6', .75, .6, .8, 0, .1, .4, 9), ball(INK, .28, .22, .2, 0, .25, .8, 7), ...eyes(.27, .5, .42, .32), R(cone('#6b4f42', .26, .6, -.38, .85, 0, 4), 0, 0, .3), R(cone('#6b4f42', .26, .6, .38, .85, 0, 4), 0, 0, -.3), box('#ff7d95', .24, .45, .08, .08, -.3, .62), cyl('#e8455a', .45, .5, .2, 0, -.2, -.1, 9), rod('#8a6a58', .35, [0, 0, -.1], [0, -.5, -.6])]), 0, 1.2, 1.2);
  const tail = put(P('sdt', () => [rod('#8a6a58', .15, [0, 0, 0], [0, .6, -.5], .22), ball('#fff4e6', .45, .5, .45, 0, .75, -.6, 7)]), 0, .9, -1.6); g.add(b, h, tail);
  return { group: g, update(dt, t, { moving, near }) { tail.rotation.z = sin(t * (8 + near * 8)) * .7; h.rotation.z = sin(t * 1.6) * .15; h.rotation.x = moving ? sin(t * 9) * .1 : 0; b.rotation.x = moving ? sin(t * 9) * .03 : 0; h.position.y = 1.2 + (moving ? abs(sin(t * 9)) * .1 : 0); } };
});
add('deep-snowman', 'Deep Snowman', 'common', 'creature', 'still', 0, 1.9, 'Nobody knows how far down he goes.', () => {
  const g = group(), m = P('ds', () => [ball('#e4effc', 3.6, .7, 3.2, 0, 0, 0, 12), ball(S, 2.4, .8, 2.2, 0, .1, 0, 10)]), h = P('dsh', () => [ball(S, 1.7, 1.5, 1.6, 0, .2, 0, 12), ...eyes(.32, .5, .66, .42), R(cone(CARROT, .2, 1.5, 0, .22, 1.35, 7), PI / 2), ball('#ffb3c0', .28, .18, .1, -.58, .2, .62, 6), ball('#ffb3c0', .28, .18, .1, .58, .2, .62, 6), cyl('#4a9a5c', 1, 1, .12, 0, .85, 0, 12), cyl('#4a9a5c', .55, .65, .5, 0, 1.12, 0, 10), cyl('#ffd23c', .66, .66, .14, 0, .97, 0, 10)]);
  const l = put(P('dsl', () => twig([0, -.3, 0], [-.25, .8, 0])), -1.35, .3, .4), r = put(P('dsr', () => twig([0, -.3, 0], [.25, .8, 0])), 1.35, .3, .4); g.add(m, h, l, r);
  return { group: g, update(dt, t, { near }) { h.position.y = .42 + sin(t * 1.3) * .1 - near * .35; h.rotation.y = sin(t * .7) * .5; l.rotation.z = sin(t * 4) * .2 * (1 + near); r.rotation.z = -sin(t * 4 + .6) * .2 * (1 + near); } };
});
add('lost-cactus', 'Lost Cactus', 'common', 'thing', 'still', 0, 3.5, 'Took the wrong bus. Is too proud to ask.', () => {
  const g = group(), C = '#4fae5a', D = '#3a8c48', b = P('lc', () => [cyl(C, .5, .58, 2.6, 0, 1.4, 0, 9), ball(C, 1.02, .9, 1.02, 0, 2.7, 0, 9), ...[0, 1, 2, 3, 4, 5, 6, 7].map(i => box(D, .07, 2.4, .07, sin(i * .785 + .4) * .54, 1.4, cos(i * .785 + .4) * .54)), rod(C, .28, [-.3, 1.2, 0], [-1.05, 1.3, 0]), rod(C, .28, [-1.05, 1.2, 0], [-1.05, 2.1, 0], .24, 8), ball(C, .5, .5, .5, -1.05, 2.1, 0, 7), rod(C, .25, [.3, 1.6, 0], [1, 1.7, 0]), rod(C, .25, [1, 1.6, 0], [1, 2.4, 0], .22, 8), ball(C, .46, .46, .46, 1, 2.4, 0, 7), box(INK, .42, .28, .1, -.25, 2.55, .52), box(INK, .42, .28, .1, .25, 2.55, .52), box(INK, .3, .08, .1, 0, 2.62, .52), box('#ffffff', .12, .06, .02, -.32, 2.6, .58), box('#ffffff', .12, .06, .02, .18, 2.6, .58), R(box('#1f5a30', .35, .07, .06, 0, 2.2, .57), 0, 0, .1), torus('#ff7db0', .6, .07, 0, 2.75, 0, PI), ball('#ff7db0', .3, .55, .55, -.6, 2.65, 0, 8), ball('#ff7db0', .3, .55, .55, .6, 2.65, 0, 8), ...[0, 1, 2, 3, 4].map(i => ball('#ffd23c', .22, .16, .22, sin(i * 1.26) * .16, 3.2, cos(i * 1.26) * .16, 6)), ball('#ff6b3c', .18, .18, .18, 0, 3.26, 0, 6)]);
  const s = P('lcs', () => [ball('#f0cf8a', 3.4, .5, 2.8, 0, 0, 0, 10), rock('#d9a85c', .5, .4, .5, 1, .2, .9), ball('#ffffff', .4, .3, .3, -1, .3, .8, 7)]); g.add(s, b);
  return { group: g, update(dt, t, { near }) { const k = max(0, sin(t * 1.4)) > .3 ? 1 : .15; b.position.x = sin(t * 42) * .035 * k; b.rotation.y = near * sin(t * 1.2) * .3; b.rotation.z = sin(t * 38) * .012 * k; } };
});
add('fish-cube', 'Walking Fish Cube', 'common', 'creature', 'wander', 2.2, 2.5, 'The fish steers. The feet do not listen.', () => {
  const g = group(), top = group(), cube = P('fc', () => [box(mat('#9adcfb', { opacity: .26, emissive: '#3a9fd8', ei: .3, rough: .15 }), 2, 1.8, 1.8, 0, 1.45, 0), ball(S, 1.7, .35, 1.5, 0, 2.35, 0, 8), box('#ffffff', .1, 1.7, .1, -1, 1.45, .9), box('#ffffff', .1, 1.7, .1, 1, 1.45, .9), box('#ffffff', 2, .08, .1, 0, .57, .9)]);
  const f = put(P('fcf', () => [ball('#ff8a2e', 1.15, .85, .55, .05, 0, 0), R(cone('#ff6a1e', .4, .5, -.7, 0, 0, 4), 0, 0, -PI / 2), cone('#ff6a1e', .25, .4, 0, .5, 0, 4), box('#fff4e0', .14, .75, .57, .05, 0, 0), ball('#ffffff', .32, .32, .6, .38, .12, 0, 8), ball(INK, .17, .17, .66, .42, .12, 0, 7)]), 0, 1.45, .2);
  const foot = () => [ball('#ffb52e', .7, .28, .95, 0, .14, .2, 8), cyl('#ffb52e', .12, .12, .5, 0, .35, 0, 6)], l = P('fcl', foot), r = P('fcl', foot); top.add(cube, f); g.add(top, l, r);
  return { group: g, update(dt, t, { moving, near }) { const w = t * 8, a = moving ? 1 : 0; l.position.set(-.5, max(0, sin(w)) * .25 * a, cos(w) * .3 * a); r.position.set(.5, max(0, -sin(w)) * .25 * a, -cos(w) * .3 * a); top.rotation.z = sin(w) * .07 * a; f.position.x = sin(t * 1.5) * .25; f.position.y = 1.45 + sin(t * 2.3) * .15; f.rotation.y = -.35 + sin(t * 1.5) * .3 - near * .6; } };
});
add('yeti-kid', 'Yeti Kid', 'common', 'monster', 'shy', 2.4, 3, 'Tells his mum that people are real.', () => {
  const g = group(), b = P('yk', () => { const o = [ball(S, 1.9, 2, 1.6, 0, 1.45, 0, 11), ball(S, 1.6, 1.35, 1.4, 0, 2.1, .05, 10)]; for (let i = 0; i < 16; i++) { const a = i * 2.4, y = .8 + (i / 16) * 1.3; o.push(R(cone('#dbe9f8', .24, .55, sin(a) * .85, y, cos(a) * .7 - .12, 4), PI + cos(a) * .4, 0, -sin(a) * .4)); } o.push(ball('#6fa8e8', 1.15, .85, .4, 0, 2.05, .62, 10), ...eyes(.27, 2.18, .78, .4), box('#ffffff', .1, .14, .08, -.14, 1.8, .83), box('#ffffff', .1, .14, .08, .14, 1.8, .83), box('#2b4a80', .5, .07, .05, 0, 1.87, .81), R(cone('#ffd98a', .14, .5, -.5, 2.75, 0, 6), 0, 0, .35), R(cone('#ffd98a', .14, .5, .5, 2.75, 0, 6), 0, 0, -.35), ball('#6fa8e8', .9, .8, .3, 0, 1.2, .72, 9)); return o; });
  const l = put(P('ykl', () => [ball(S, .5, 1.2, .5, 0, -.45, 0, 8), ball('#6fa8e8', .42, .4, .42, 0, -1.05, 0, 7)]), -.95, 1.75, 0), r = put(P('ykr', () => [ball(S, .5, 1.2, .5, 0, -.45, 0, 8), ball('#e8455a', .55, .6, .4, 0, -1.1, 0, 8), ball('#e8455a', .2, .35, .2, -.27, -1, .05, 6), cyl('#fff1dc', .25, .25, .16, 0, -.82, 0, 8)]), .95, 1.75, 0);
  const foot = () => [ball('#6fa8e8', .75, .4, 1.05, 0, .2, .2, 8), ball(S, .6, .6, .6, 0, .45, 0, 7)], f1 = P('ykf', foot), f2 = P('ykf', foot); g.add(b, l, r, f1, f2);
  return { group: g, update(dt, t, { moving, near }) { const w = t * 8, a = moving ? 1 : 0; f1.position.set(-.45, max(0, sin(w)) * .25 * a, cos(w) * .3 * a); f2.position.set(.45, max(0, -sin(w)) * .25 * a, -cos(w) * .3 * a); b.rotation.z = sin(w) * .06 * a + sin(t * 1.5) * .03; l.rotation.x = sin(w) * .5 * a; l.rotation.z = -.25; r.rotation.x = -sin(w) * .5 * a; r.rotation.z = .25 + near * (2.1 + sin(t * 9) * .35); } };
});
add('backwards-clock', 'Frozen Clock', 'rare', 'thing', 'still', 0, 4.6, 'Runs backwards. It is nearly last winter.', () => {
  const g = group(), b = P('bc', () => [box('#7a4634', 1.5, 2.6, .9, 0, 1.6, 0), box('#5b3226', 1.8, .5, 1.1, 0, .35, 0), box('#8d5440', 1.9, 1.7, 1.05, 0, 3.2, 0), R(box('#5b3226', 1.35, 1.35, 1, 0, 3.75, 0), 0, 0, PI / 4), cyl('#fff6d8', .72, .72, .1, 0, 3.2, .55, 16).rotateX(PI / 2), ...Array.from({ length: 12 }, (_, i) => box(INK, .07, .14, .04, sin(i * PI / 6) * .58, 3.2 + cos(i * PI / 6) * .58, .62)).map((m, i) => R(m, 0, 0, -i * PI / 6)), box('#2b1a20', .9, 1.8, .06, 0, 1.75, .45), ...[[-1, .9, .3, 1.7], [1, .7, .4, 1.4], [.9, 1.2, -.3, 2], [-.8, .8, -.4, 1.8], [-.3, .35, .6, 1], [.4, .3, .7, .9]].map((p, i) => R(rock(ICE, p[3] * .7, p[3] * 1.2, p[3] * .7, p[0], p[1], p[2]), i, i * 2, 0)), ...[-.8, -.4, 0, .5, .85].map((x, i) => R(cone(ICE, .11, .5 + (i % 3) * .2, x, 2.1 - (i % 3) * .08, .5, 5), PI)), ball(S, 1.3, .4, 1, 0, 4.35, 0, 8)]);
  const h1 = put(P('bc1', () => [box(INK, .1, .5, .04, 0, .22, 0)]), 0, 3.2, .66), h2 = put(P('bc2', () => [box('#e8455a', .07, .62, .04, 0, .28, 0), ball('#e8455a', .14, .14, .08, 0, 0, 0, 7)]), 0, 3.2, .69), pn = put(P('bcp', () => [box('#ffe08a', .07, 1.2, .05, 0, -.6, 0), cyl(WARM, .28, .28, .08, 0, -1.25, 0, 12).rotateX(PI / 2)]), 0, 2.6, .52); g.add(b, h1, h2, pn);
  return { group: g, update(dt, t, { near }) { h2.rotation.z = t * (1.5 + near * 8); h1.rotation.z = t * .25 * (1 + near * 4); pn.rotation.z = sin(t * 2.5) * .28; } };
});
add('flake-spider', 'Flake Spider', 'rare', 'monster', 'wander', 2.6, 3.4, 'Knits snowflakes. No two are ever the same.', () => {
  const g = group(), b = P('fs', () => [ball('#3b3f9a', 1.2, .95, 1.1, 0, 1.05, .1, 10), ball('#5a5fd0', .85, .75, .75, 0, 1.15, .75, 9), ...eyes(.2, 1.25, 1.06, .32), ball('#ffffff', .18, .18, .12, -.4, 1.42, .95, 6), ball('#ffffff', .18, .18, .12, .4, 1.42, .95, 6), ball(INK, .1, .1, .1, -.4, 1.42, 1.01, 6), ball(INK, .1, .1, .1, .4, 1.42, 1.01, 6), cone('#ffffff', .07, .2, -.1, .86, 1.05, 4).rotateX(PI), cone('#ffffff', .07, .2, .1, .86, 1.05, 4).rotateX(PI)]);
  const fl = put(P('fsf', () => { const o = [cyl('#ffffff', .3, .3, .16, 0, 0, 0, 6).rotateX(PI / 2)]; for (let i = 0; i < 6; i++) { const a = i * PI / 3, p = (d, k) => [sin(a + k) * d, cos(a + k) * d, 0]; o.push(rod(CYAN, .08, [0, 0, 0], p(1.35, 0)), rod(CYAN, .06, p(.65, 0), p(1, .42)), rod(CYAN, .06, p(.65, 0), p(1, -.42)), rod(CYAN, .05, p(1, 0), p(1.3, .25)), rod(CYAN, .05, p(1, 0), p(1.3, -.25))); } return o; }), 0, 2, -.45);
  const legs = o => () => [-1, 1].flatMap(k => [0, 1, 2, 3].filter(i => (i + (k > 0 ? 1 : 0)) % 2 === o).flatMap(i => { const z = -.7 + i * .5, u = [k * 1.15, 1.6, z * 1.5]; return [rod('#5a5fd0', .09, [k * .4, 1.05, z * .5], u), rod('#a9e2fb', .09, u, [k * 1.75, 0, z * 2], .03)]; })); const l1 = P('fsl0', legs(0)), l2 = P('fsl1', legs(1)); g.add(b, fl, l1, l2);
  return { group: g, update(dt, t, { moving, near }) { fl.rotation.z = t * (.5 + near * 2); const w = t * 10, a = moving ? .2 : 0; l1.position.set(0, max(0, sin(w)) * a, cos(w) * a); l2.position.set(0, max(0, -sin(w)) * a, -cos(w) * a); b.position.y = sin(t * 2) * .06; } };
});
add('runaway-chimney', 'Runaway Chimney', 'rare', 'monster', 'shy', 3, 4.4, 'The house still looks for it every evening.', () => {
  const g = group(), top = group(), b = P('rc', () => { const o = [box('#d8b9a8', 1.6, 2.6, 1.3, 0, 2, 0)]; for (let j = 0; j < 6; j++) for (let i = 0; i < 3; i++) o.push(box((i + j) % 3 ? '#b5493f' : '#cc6350', .5, .37, 1.4, -.55 + i * .55 + (j % 2 ? .08 : -.04), .95 + j * .43, 0)); o.push(box('#8f3a34', 2, .35, 1.7, 0, 3.45, 0), ball(S, 1.9, .4, 1.6, 0, 3.65, 0, 8), cyl('#4a3a44', .4, .4, .4, 0, 3.75, 0, 8), box('#2b1a20', 1.1, .75, .1, 0, 1.45, .7), R(cone(WARM, .2, .6, -.28, 1.4, .76, 5), 0), R(cone(WARM, .24, .75, .03, 1.45, .77, 5), 0), R(cone(WARM, .18, .5, .32, 1.36, .76, 5), 0), ...eyes(.35, 2.5, .76, .52, '#7a2a1e')); return o; });
  const leg = () => [cyl('#4a3a44', .13, .13, .8, 0, .5, 0, 6), box('#6b4632', .5, .28, .85, 0, .14, .15)], l = P('rcl', leg), r = P('rcl', leg), pf = [0, 1].map(() => ball(MIST, .5, .5, .5, 0, 4, 0, 7)); top.add(b); g.add(top, l, r, ...pf);
  return { group: g, update(dt, t, { moving, near }) { const w = t * 9, a = moving ? 1 : 0; l.position.set(-.45, max(0, sin(w)) * .3 * a, cos(w) * .35 * a); r.position.set(.45, max(0, -sin(w)) * .3 * a, -cos(w) * .35 * a); top.rotation.z = sin(w) * .07 * a; top.scale.y = 1 + sin(t * 3) * .02 - near * .06; for (let i = 0; i < 2; i++) { const k = (t * .5 + i / 2) % 1; pf[i].position.set(sin(k * 4) * .2, 3.9 + k * .6, -k * .7); pf[i].scale.setScalar(.8 * sin(k * PI) + .01); } } };
});
add('aurora-moth', 'Aurora Moth', 'rare', 'creature', 'hover', 2.5, 3.9, 'Eats starlight. Leaves green dust on hats.', () => {
  const g = group(), b = P('am', () => [ball('#f4ecff', .8, 1, .75, 0, .45, .05, 9), ball('#8a78c8', .6, 1.7, .6, 0, -.6, 0, 8), torus('#f4ecff', .28, .08, 0, -.4, 0).rotateX(PI / 2), torus('#f4ecff', .25, .08, 0, -.8, 0).rotateX(PI / 2), ...eyes(.24, .65, .32, .42, '#3a1f7a'), rod('#f4ecff', .05, [-.15, .9, .1], [-.6, 1.6, .3]), rod('#f4ecff', .05, [.15, .9, .1], [.6, 1.6, .3]), ball(MINT, .26, .26, .26, -.6, 1.6, .3, 6), ball(MINT, .26, .26, .26, .6, 1.6, .3, 6)]);
  const wing = k => () => [R(ball(MINT, 2.2, 1.5, .1, k * 1.15, .65, 0, 9), 0, 0, k * .45), R(ball(VIOLET, 1.5, 1.6, .1, k * .85, -.55, -.03, 9), 0, 0, -k * .5), ball('#1f3f78', .7, .7, .16, k * 1.4, .8, 0, 8), ball('#fff3b8', .36, .36, .22, k * 1.4, .8, 0, 7), ball('#ff9be0', .5, .5, .16, k * .95, -.7, 0, 7)];
  const l = P('aml', wing(-1)), r = P('amr', wing(1)); g.add(b, l, r);
  return { group: g, update(dt, t, { moving, near }) { const y = 2.1 + sin(t * 2) * .15, f = sin(t * (moving ? 9 : 5)) * .55; b.position.y = l.position.y = r.position.y = y; l.rotation.y = -f - .1; r.rotation.y = f + .1; b.rotation.z = sin(t * 3) * .1 * near; } };
});
add('ski-heron', 'Ski Heron', 'rare', 'creature', 'wander', 5, 5.2, 'Never learned to stop. Bows at every tree.', () => {
  const g = group(), b = P('sh', () => [R(ball('#2fa7b8', 1.25, 1.1, 2, 0, 3, -.1, 10), -.25), R(ball('#1f7f94', .3, .8, 1.7, -.6, 3.05, -.25, 7), -.25), R(ball('#1f7f94', .3, .8, 1.7, .6, 3.05, -.25, 7), -.25), R(cone('#1f7f94', .4, 1, 0, 2.7, -1.3, 5), -PI / 2 - .3), rod('#2fa7b8', .24, [0, 3.2, .7], [0, 3.7, 1.15], .19, 7), rod('#2fa7b8', .19, [0, 3.65, 1.15], [0, 4.5, .85], .17, 7), torus('#ffd23c', .24, .1, 0, 3.8, 1.1).rotateX(PI / 2), box('#ffd23c', .2, .7, .1, .2, 3.45, 1.35)]);
  const h = put(P('shh', () => [ball('#2fa7b8', .75, .7, .8, 0, 0, 0, 9), cone('#ffb52e', .16, 1.5, 0, -.08, 1, 6).rotateX(PI / 2), ...eyes(.24, .1, .28, .34), ball('#e8455a', .82, .5, .82, 0, .27, -.05, 9), torus('#ffffff', .36, .09, 0, .18, -.05).rotateX(PI / 2), ball('#ffffff', .28, .28, .28, 0, .55, -.05, 7)]), 0, 4.6, .85);
  const leg = () => [rod('#ffb52e', .08, [0, 2.7, 0], [0, 1.4, -.3]), rod('#ffb52e', .08, [0, 1.4, -.3], [0, .15, 0]), ball('#ffb52e', .24, .24, .24, 0, 1.4, -.3, 6), box('#e8455a', .34, .1, 3.2, 0, .06, .1), R(box('#e8455a', .34, .1, .6, 0, .22, 1.88), -.6), box('#ffffff', .35, .11, .3, 0, .07, .9)], l = P('shl', leg), r = P('shl', leg); l.position.x = -.4; r.position.x = .4; g.add(b, h, l, r);
  return { group: g, update(dt, t, { moving, near }) { const w = sin(t * 4), a = moving ? .6 : .08; l.position.z = w * a; r.position.z = -w * a; b.position.y = sin(t * 2) * .05; h.position.y = 4.6 + sin(t * 2) * .05 - near * .1; h.rotation.x = moving ? w * .12 : sin(t) * .08 + near * .4; h.rotation.y = sin(t * .9) * .4; } };
});
add('snow-angel', 'Stood-Up Snow Angel', 'rare', 'creature', 'wander', 1.8, 3.5, 'Someone made her in 1962. Then she got up.', () => {
  const g = group(), body = m => (k, z) => [cyl(m, .48 * k, .48 * k, .16, 0, 2.75, z, 14).rotateX(PI / 2), ...[-2, -1, 0, 1, 2].map(i => R(box(m, .62 * k, 1.9, .16, i * .28, 1.2, z), 0, 0, i * .17)), box(m, .9 * k, .7, .16, 0, 2.05, z), ...[-2, -1, 0, 1, 2].map(i => ball(m, .55 * k, .55 * k, .16, i * .45, .33, z, 8))];
  const b = P('sa', () => [...body('#eaf4ff')(1, .06), ...body(CYAN)(1.22, -.06), box(INK, .2, .05, .04, -.17, 2.82, .16), box(INK, .2, .05, .04, .17, 2.82, .16), ball('#ff9fb4', .16, .1, .05, -.28, 2.66, .15, 6), ball('#ff9fb4', .16, .1, .05, .28, 2.66, .15, 6), R(torus(INK, .1, .025, 0, 2.66, .16, PI), 0, 0, PI)]);
  const wing = k => () => [0, 1, 2, 3, 4].flatMap(i => { const a = .15 + i * .3, d = 1.55 - i * .12; return [R(ball('#eaf4ff', d, .42, .14, k * cos(a - .6) * d * .5, sin(a - .6) * d * .5, .05, 8), 0, 0, k * (a - .6)), R(ball(CYAN, d + .22, .56, .1, k * cos(a - .6) * d * .5, sin(a - .6) * d * .5, -.05, 8), 0, 0, k * (a - .6))]; });
  const l = put(P('sal', wing(-1)), -.35, 2, 0), r = put(P('sar', wing(1)), .35, 2, 0); g.add(b, l, r);
  return { group: g, update(dt, t, { moving, near }) { const f = sin(t * (3 + near * 3)) * .4 + .15; l.rotation.z = -f; r.rotation.z = f; b.position.y = moving ? abs(sin(t * 6)) * .12 : 0; l.position.y = r.position.y = 2 + b.position.y; } };
});
add('candle-walrus', 'Candle Walrus', 'rare', 'creature', 'wander', 1, 3.1, 'It is always his birthday. Always.', () => {
  const g = group(), b = P('cw', () => [ball('#a5718a', 2.6, 2, 3.4, 0, .95, -.3, 12), ball('#a5718a', 1.9, 1.7, 1.6, 0, 1.45, 1.1, 11), ball('#d8a8b8', .85, .7, .7, -.38, 1.1, 1.75, 8), ball('#d8a8b8', .85, .7, .7, .38, 1.1, 1.75, 8), ball(INK, .4, .28, .25, 0, 1.42, 1.98, 7), ...eyes(.45, 1.8, 1.72, .4), R(cone(ICE, .16, 1.3, -.35, .5, 1.95, 6), PI - .1), R(cone(ICE, .16, 1.3, .35, .5, 1.95, 6), PI - .1), ...[-1, 1].flatMap(k => [R(ball('#8a5a72', 1.5, .25, .8, k * 1.4, .15, .5, 8), 0, k * .5), R(ball('#8a5a72', 1, .22, .6, k * .5, .2, -2.1, 7), 0, k * .8)]), ball('#fff1dc', 1.8, .5, 2.1, 0, 1.85, -.5, 9), ...[0, 1, 2, 3, 4, 5].map(i => ball('#ff8fb3', .4, .3, .4, sin(i * 1.05) * .8, 1.85, cos(i * 1.05) * .95 - .5, 6)), ...[[-.45, 0], [.45, 0], [0, -.5], [-.4, -1], [.4, -1]].map((p, i) => cyl(['#5cc3ff', '#ffd23c', '#7fdc7a', '#c98bff', '#ff8a5c'][i], .1, .1, .6, p[0], 2.3, p[1], 6))]);
  const f = put(P('cwf', () => [[-.45, 0], [.45, 0], [0, -.5], [-.4, -1], [.4, -1]].flatMap(p => [ball(WARM, .22, .24, .22, p[0], .12, p[1], 6), cone(WARM, .1, .28, p[0], .3, p[1], 6)])), 0, 2.6, 0); g.add(b, f);
  return { group: g, update(dt, t, { moving, near }) { f.scale.y = 1 + sin(t * 13) * .15 + sin(t * 7.3) * .12 - near * .3; const w = moving ? sin(t * 5) : sin(t * 1.5) * .2; b.rotation.x = f.rotation.x = w * .05; b.position.y = f.position.y - 2.6; f.position.y = 2.6 + abs(w) * .1; } };
});
add('globe-town', 'Globe Town', 'rare', 'thing', 'still', 0, 3.7, 'Look closely. The tiny lodge has a tiny you.', () => {
  const g = group(), b = P('gt', () => [cyl('#8f3a4a', 1.25, 1.55, .5, 0, .25, 0, 14), cyl('#ffd98a', 1.3, 1.3, .16, 0, .56, 0, 14), box('#ffd98a', .9, .24, .1, 0, .25, 1.42), ball(S, 2.4, 1, 2.4, 0, .8, 0, 12), box('#a86a42', .95, .6, .7, 0, 1.55, 0), R(box('#c8453d', .75, .12, .95, -.27, 2, 0), 0, 0, .7), R(box('#c8453d', .75, .12, .95, .27, 2, 0), 0, 0, -.7), box('#a86a42', .55, .4, .68, 0, 1.85, 0), box(WARM, .2, .22, .05, -.25, 1.6, .37), box(WARM, .2, .22, .05, .25, 1.6, .37), box(DWOOD, .18, .36, .05, 0, 1.45, .37), ...[[-.8, 0, 1], [.78, .15, .8], [-.45, -.7, 1.2], [.5, -.65, .9]].flatMap(p => [cone('#2f7472', .25, .7 * p[2], p[0], 1.55, p[1], 6), cone(S, .16, .35 * p[2], p[0], 1.75, p[1], 6)])]);
  const s = put(P('gts', () => Array.from({ length: 26 }, (_, i) => { const a = i * 2.4, y = (i / 26 - .4) * 1.9, d = Math.sqrt(max(.05, 1.45 - y * y)) * (.5 + (i % 3) * .22); return ball('#ffffff', .1, .1, .1, sin(a) * d, y, cos(a) * d, 5); })), 0, 2.05, 0), gl = P('gtg', () => [ball(mat('#cdefff', { opacity: .24, rough: .05, emissive: '#5fb8e8', ei: .4, smooth: true }), 3.1, 3.1, 3.1, 0, 2.05, 0, 20)]), sh = P('gtsh', () => [R(ball('#ffffff', .25, .8, .08, -.85, 2.75, 1.02, 7), -.4, -.6, -.5), ball('#ffffff', .18, .18, .1, -1.1, 2.15, 1.05, 6)]); g.add(b, s, gl, sh);
  return { group: g, update(dt, t, { near }) { s.rotation.y = t * (.5 + near); s.rotation.x = sin(t * .6) * .4; b.rotation.y = sin(t * .4) * .25; } };
});
add('frost-jelly', 'Chandeljelly', 'epic', 'creature', 'hover', 1.6, 4.8, 'A frozen jellyfish. The sea is 300 miles away.', () => {
  const g = group(), b = P('fj', () => [ball(mat('#4a9cff', { opacity: .68, emissive: '#1c6cff', ei: .6, rough: .2 }), 2.9, 2, 2.9, 0, 0, 0, 14), ...Array.from({ length: 10 }, (_, i) => ball(CYAN, .4, .4, .4, sin(i * PI / 5) * 1.4, -.25, cos(i * PI / 5) * 1.4, 7)), ball(VIOLET, 1.1, .9, 1.1, 0, .1, 0, 8), ...eyes(.42, -.05, 1.35, .55)]);
  const T = i => () => { const o = [], a = i * PI / 2 + .4; for (let k = 0; k < 3; k++) { const q = a + k * .5, x = sin(q) * (1.1 - k * .3), z = cos(q) * (1.1 - k * .3); for (let j = 0; j < 4; j++) o.push(cone(k === 1 ? VIOLET : ICE, .17 - j * .025, .75, x, -.55 - j * .6, z, 5).rotateX(PI)); } return o; };
  const tn = [0, 1].map(i => put(P('fjt' + i, () => [...T(i)(), ...T(i + 2)()]), 0, 3.3, 0)); g.add(b, ...tn);
  return { group: g, update(dt, t, { moving, near }) { const k = sin(t * (moving ? 3.5 : 2)), y = 3.45 + k * .2; b.position.y = y; b.scale.set(1 + k * .07, 1 - k * .1, 1 + k * .07); for (let i = 0; i < 2; i++) { tn[i].position.y = y - .15; tn[i].rotation.x = sin(t * 1.6 + i * 2) * .14; tn[i].rotation.z = cos(t * 1.3 + i * 2) * .14; tn[i].scale.y = 1 - k * .08 - near * .12; } } };
});
add('yarn-mammoth', 'Yarn Mammoth', 'epic', 'monster', 'wander', 1.6, 4.3, 'Knitted by grandma. The grandma was huge.', () => {
  const yarn = (c, c2, s, x, y, z) => [ball(c, s, s * .95, s, x, y, z, 11), ...[0, 1, 2, 3].map(i => R(torus(c2, s * .49, s * .035, x, y, z), i * .8 + .3, i * 1.1, 0))];
  const g = group(), b = P('ym', () => [...yarn('#e0559a', '#ff8cc4', 2.9, 0, 2.3, -.5), ...yarn('#f0a53a', '#ffcf7a', 1.6, 0, 3.3, -1.1), rod('#ff8cc4', .06, [0, 2.4, -1.9], [.3, 1.2, -2.3]), ball('#3fbfb0', .4, .5, .4, .3, 1, -2.3, 7)]);
  const h = put(P('ymh', () => [...yarn('#3fbfb0', '#8ff0e0', 1.9, 0, 0, 0), ...eyes(.42, .3, .82, .5), R(cyl('#2b8f86', .75, .75, .22, -1.05, .2, -.2, 10), 0, .5, PI / 2), R(cyl('#2b8f86', .75, .75, .22, 1.05, .2, -.2, 10), 0, -.5, PI / 2), ...[-1, 1].flatMap(k => [rod('#ffe9b8', .09, [k * .5, -.5, .7], [k * .85, -.7, 2.1], .06, 6), ball('#e8455a', .3, .3, .3, k * .85, -.7, 2.15, 7)]), ball('#ffcf7a', .8, .6, .8, 0, .95, 0, 8)]), 0, 2.75, 1.25);
  const tr = put(P('ymt', () => [0, 1, 2, 3, 4].map(i => torus(i % 2 ? '#3fbfb0' : '#ffffff', .24 - i * .02, .13, 0, -.2 - i * .3, i * i * .035).rotateX(PI / 2))), 0, 2.5, 2.15);
  const leg = o => () => [[-.8, .5, 0], [.8, .5, 1], [-.8, -1.4, 1], [.8, -1.4, 0]].filter(p => p[2] === o).flatMap(p => [0, 1, 2, 3].map(i => torus(i % 2 ? '#ff8cc4' : '#8a4fc0', .36, .17, p[0], .18 + i * .28, p[1]).rotateX(PI / 2)).concat(cyl('#8a4fc0', .3, .3, 1.1, p[0], .6, p[1], 7))); const l1 = P('yml0', leg(0)), l2 = P('yml1', leg(1)); g.add(b, h, tr, l1, l2);
  return { group: g, update(dt, t, { moving, near }) { const w = t * 5, a = moving ? 1 : 0; l1.position.set(0, max(0, sin(w)) * .2 * a, cos(w) * .25 * a); l2.position.set(0, max(0, -sin(w)) * .2 * a, -cos(w) * .25 * a); tr.rotation.x = -.15 + sin(t * 1.4) * .2 - near * .9; tr.rotation.z = sin(t * 1.1) * .2; h.rotation.y = sin(t * .8) * .12; b.position.y = abs(sin(w)) * .08 * a; } };
});
add('summer-door', 'Summer Door', 'epic', 'thing', 'still', 0, 4.8, 'You can hear seagulls behind it.', () => {
  const g = group(), b = P('sdr', () => { const sky = mat('#7fdcff', { emissive: '#35b8ff', ei: .8 }), sand = mat('#ffe39a', { emissive: '#ffb93c', ei: .75 }); return [box('#f4f0e4', .4, 4.2, .6, -1.4, 2.1, 0), box('#f4f0e4', .4, 4.2, .6, 1.4, 2.1, 0), box('#f4f0e4', 3.4, .45, .7, 0, 4.3, 0), ball(S, 3.3, .45, .9, 0, 4.55, 0, 8), box(sky, 2.4, 2.7, .1, 0, 2.75, -.1), box('#2a8fd0', 2.4, .55, .12, 0, 1.55, -.09), box(sand, 2.4, 1.3, .12, 0, .65, -.08), cyl(sand, .42, .42, .08, -.6, 3.3, 0, 14).rotateX(PI / 2), rod('#8a5a3c', .1, [.55, .9, .1], [.75, 2.6, .1], .07), ...[0, 1, 2, 3, 4].map(i => R(box('#3fae5a', .95, .22, .08, .75 + cos(i * .75 + .1) * .42, 2.65 + sin(i * .75 + .1) * .3 - .05, .14), 0, 0, i * .75 + .1)), disc(sand, 2.1, 0, .05, 1, 12), disc('#6faf5a', 2.5, 0, .03, 1, 12), ball('#ff5c5c', .7, .7, .7, -.85, .36, 1.5, 9), ball('#ffffff', .72, .3, .72, -.85, .36, 1.5, 9), R(box('#ffd23c', .3, .08, .6, .6, .1, 1.7), 0, .4), R(box('#ffd23c', .3, .08, .6, 1, .1, 1.6), 0, .2)]; });
  const d = put(P('sdrd', () => [box('#ff8a5c', 2.35, 4, .16, 1.18, 2.05, 0), box('#e06a40', 1.7, 1.4, .2, 1.18, 3, 0), box('#e06a40', 1.7, 1.2, .2, 1.18, 1.2, 0), ball('#ffe08a', .24, .24, .5, 2.1, 2.05, 0, 7), torus('#4fae5a', .42, .12, 1.18, 3, .14)]), -1.18, 0, .32); g.add(b, d);
  return { group: g, update(dt, t, { near }) { d.rotation.y = -1.5 - sin(t * .9) * .3 - near * .35; } };
});
add('blizzard-bob', 'Pocket Blizzard', 'epic', 'monster', 'wander', 3.5, 4.8, 'Collects hats. Has never once said sorry.', () => {
  const g = group(), n = 5, ring = []; for (let i = 0; i < n; i++) ring.push(P('pb' + i, () => { const r0 = .3 + i * .33, c = i % 2 ? '#dcefff' : '#8fc4f0'; return [cyl(c, r0 + .28, r0, .72, 0, 0, 0, 9), torus(S, r0 + .26, .16, .08, .3, 0).rotateX(PI / 2), ...[0, 1, 2].map(k => ball(i % 2 ? '#8fc4f0' : S, .4 + i * .06, .3, .4 + i * .06, sin(k * 2.1) * (r0 + .22), 0, cos(k * 2.1) * (r0 + .22), 6))]; }));
  const f = P('pbf', () => [...eyes(.55, 3.35, 1.8, .85, '#2b5fd0'), R(box('#3b6fb0', .75, .16, .1, -.55, 3.95, 2), 0, 0, -.25), R(box('#3b6fb0', .75, .16, .1, .55, 3.95, 2), 0, 0, .25), ball(INK, .55, .42, .3, 0, 2.55, 1.6, 8)]);
  const o = P('pbo', () => [cyl('#e8455a', .4, .45, .45, 2.2, 3.4, 0, 8), cyl('#e8455a', .75, .75, .1, 2.2, 3.2, 0, 10), R(cyl('#4a9a5c', .35, .4, .4, -1.6, 2, 1.1, 8), .4), R(cyl('#4a9a5c', .65, .65, .1, -1.63, 1.8, 1.02, 10), .4), R(cone(CARROT, .16, .9, .3, 1.3, -1.6, 6), 1, 0, 1), ball('#ffd23c', .8, .6, .8, -1.3, 4, -1.5, 8), ball('#ffffff', .3, .3, .3, -1.3, 4.35, -1.5, 6), R(box(WOOD, .3, .1, 1.5, 1.2, 2.4, -1.5), .3, .8, .4)]); g.add(...ring, f, o);
  return { group: g, update(dt, t, { moving, near }) { for (let i = 0; i < n; i++) { const p = t * 3 - i * .7, a = .1 + i * .035; ring[i].position.set(sin(p) * a, .4 + i * .78, cos(p) * a); ring[i].rotation.y = -t * (7 - i * .8); } f.position.set(sin(t * 3 - 2.6) * .2, sin(t * 2) * .06, 0); f.rotation.z = sin(t * 2.4) * .06; o.rotation.y = t * (1.6 + near * 2 + (moving ? .6 : 0)); o.position.y = sin(t * 1.7) * .2; } };
});
add('chandelier-elk', 'Chandelier Elk', 'epic', 'creature', 'shy', 2.6, 6, 'The ballroom went dark the day he walked out.', () => {
  const g = group(), b = P('ce', () => [ball('#3a4f94', 1.6, 1.5, 2.7, 0, 2.3, -.4, 11), rod('#3a4f94', .55, [0, 2.6, .5], [0, 3.6, 1.2], .38, 8), ball('#ffd98a', 1, 1.1, .8, 0, 2.7, .85, 8), ...[0, 1, 2, 3, 4, 5].map(i => ball('#c9d8ff', .2, .2, .2, (i % 2 ? .62 : -.62), 2.75 + (i % 3) * .08, -1.2 + i * .28, 6)), ball('#c9d8ff', .4, .5, .4, 0, 2.6, -1.75, 7)]);
  const h = put(P('ceh', () => { const o = [ball('#4a63b4', .85, .85, 1, 0, 0, 0, 9), ball('#6f8ad8', .55, .5, .8, 0, -.15, .5, 8), ball(INK, .25, .2, .15, 0, -.05, .9, 6), ...eyes(.33, .12, .35, .36), R(ball('#4a63b4', .7, .25, .2, -.65, .15, -.1, 6), 0, 0, -.3), R(ball('#4a63b4', .7, .25, .2, .65, .15, -.1, 6), 0, 0, .3)]; const Gd = '#ffc94a';
    for (const k of [-1, 1]) { const J = [[k * .2, .35, 0], [k * .7, .9, 0], [k * 1.6, .95, .1], [k * 1.9, 1.35, .1]]; for (let i = 0; i < 3; i++) o.push(rod(Gd, .08, J[i], J[i + 1])); o.push(rod(Gd, .07, [k * .7, .9, 0], [k * .75, 1.45, 0]), rod(Gd, .07, [k * 1.2, .93, 0], [k * 1.25, 1.35, .3])); for (const p of [[k * 1.9, 1.35, .1], [k * .75, 1.45, 0], [k * 1.25, 1.35, .3]]) o.push(cyl(Gd, .2, .1, .12, p[0], p[1], p[2], 7), cyl('#fff6e0', .08, .08, .3, p[0], p[1] + .2, p[2], 6), ball(WARM, .24, .34, .24, p[0], p[1] + .5, p[2], 6)); for (const [x, y] of [[1.6, .95], [1.15, .92], [.72, .85]]) o.push(rock(CYAN, .2, .42, .2, k * x, y - .4, .05), rod(Gd, .02, [k * x, y, .05], [k * x, y - .25, .05])); } return o; }), 0, 3.9, 1.35);
  const leg = o => () => [[-.5, .5, 0], [.5, .5, 1], [-.5, -1.3, 1], [.5, -1.3, 0]].filter(p => p[2] === o).flatMap(p => [rod('#2b3a74', .16, [p[0], 2, p[1]], [p[0], 0, p[1]], .1, 6), cyl('#ffc94a', .13, .17, .3, p[0], .15, p[1], 6)]); const l1 = P('cel0', leg(0)), l2 = P('cel1', leg(1)); g.add(b, h, l1, l2);
  return { group: g, update(dt, t, { moving, near }) { const w = t * 6, a = moving ? 1 : 0; l1.position.set(0, max(0, sin(w)) * .22 * a, cos(w) * .3 * a); l2.position.set(0, max(0, -sin(w)) * .22 * a, -cos(w) * .3 * a); h.rotation.x = sin(t * 1.2) * .06 + near * .2; h.rotation.z = sin(t * .9) * .07; b.position.y = abs(sin(w)) * .06 * a; } };
});
add('aurora-whale', 'Aurora Whale', 'legendary', 'creature', 'hover', 2.4, 6.2, 'She paints the sky at night, then forgets where.', () => {
  const g = group(), b = P('aw', () => [ball('#24357f', 3, 2.5, 5, 0, 0, .4, 14), ball('#24357f', 1.5, 1.2, 2.6, 0, .15, -2.3, 9), ball(MINT, 2.75, 2.1, 4.7, 0, -.32, .5, 12), ...[-2, -1, 0, 1, 2].map(i => R(box('#d8ffe8', .1, .1, 2.6, i * .4, -1.3 + abs(i) * .09, 1.1), -.1)), ...eyes(1.22, .15, 1.85, .62, '#4a2a9a'), ...Array.from({ length: 16 }, (_, i) => { const a = -1.1 + (i % 5) * .55, z = 2 - i * .24, k = Math.sqrt(max(.1, 1 - ((z - .4) / 2.5) ** 2)); return rock('#fff6c8', .2, .2, .2, sin(a) * 1.48 * k, cos(a) * 1.24 * k, z); }), cyl('#24357f', .3, .4, .3, 0, 1.25, .8, 8)]);
  const fin = k => () => [R(ball('#3a52b0', 2.2, .22, 1, k * 1, 0, -.2, 8), 0, k * .35), R(ball(VIOLET, 1.9, .16, .3, k * 1.1, .02, -.6, 7), 0, k * .35)], l = put(P('awl', fin(-1)), -1.3, 3, .9), r = put(P('awr', fin(1)), 1.3, 3, .9);
  const tl = put(P('awt', () => [...[-1, 1].flatMap(k => [R(ball('#3a52b0', 1.9, .25, .9, k * .8, .1, -.55, 8), 0, k * .5), R(ball('#a070ff', 1.6, .18, .25, k * .85, .12, -1, 7), 0, k * .5)]), ball('#24357f', .7, .6, 1.4, 0, 0, .1, 7)]), 0, 3.2, -3.4);
  const sp = P('aws', () => Array.from({ length: 12 }, (_, i) => rock(i % 2 ? '#fff6c8' : '#b8ffe0', .24, .24, .24, sin(i * 2.4) * (.15 + i * .07), .1 + i * .1, .8 + cos(i * 2.4) * (.15 + i * .07)))); g.add(b, l, r, tl, sp);
  return { group: g, update(dt, t, { moving, near }) { const w = t * (moving ? 2 : 1.3), y = 3 + sin(w * .5) * .25; b.position.y = y; b.rotation.x = sin(w * .5 + 1) * .06; l.position.y = r.position.y = y - .4; l.rotation.z = sin(w) * .4; r.rotation.z = -sin(w) * .4; tl.position.y = y + .25 + sin(w - 1) * .15; tl.rotation.x = sin(w - .6) * .35; const k = (t * .4) % 1; sp.position.y = y + 1.2 + k * .5; sp.scale.setScalar(.3 + sin(k * PI) * (.7 + near * .4)); } };
});
add('sleepy-mountain', 'Sleepy Mountain', 'legendary', 'monster', 'wander', .8, 5.6, 'Not on any map, because he keeps moving.', () => {
  const g = group(), b = P('sm', () => [R(cone('#5068b4', 2.7, 4.6, 0, 3, 0, 8), 0, .2), R(cone('#3f559c', 1.6, 2.6, -1.7, 1.9, -.4, 6), 0, .6), R(cone('#3f559c', 1.5, 2.2, 1.75, 1.7, -.5, 6), 0, .2), R(cone(S, 1.5, 2.45, 0, 4.3, 0, 8), 0, .2), ...[0, 1, 2, 3, 4, 5, 6, 7].map(i => R(cone(S, .38, .9, sin(i * .785 + .2) * 1.22, 2.95, cos(i * .785 + .2) * 1.22, 4), PI)), cone(S, .85, 1.1, -1.7, 2.7, -.4, 6), cone(S, .75, 1, 1.75, 2.35, -.5, 6), R(ball('#8ea3d8', .75, .7, .6, 0, 1.9, 2, 8), .3), ...[[-1.5, 1.25, 1.35], [-1.9, 1, .9], [1.75, .95, 1.1], [1.35, .9, 1.7]].flatMap(p => [cyl(DWOOD, .07, .07, .3, p[0], p[1], p[2], 5), cone('#2f8a72', .3, .8, p[0], p[1] + .45, p[2], 6), cone(S, .18, .4, p[0], p[1] + .72, p[2], 6)]), box('#c8453d', .5, .45, .45, 1.55, 1.95, .55), R(box(S, .52, .52, .55, 1.55, 2.2, .55), 0, 0, PI / 4), box(WARM, .18, .2, .06, 1.55, 1.95, .8), R(ball(INK, .8, .4, .3, 0, 1.25, 2.3, 8), .3)]);
  const lid = P('sml', () => [-1, 1].flatMap(k => [ball('#ffffff', .9, .9, .6, k * .62, 2.55, 1.5, 9), ball(INK, .44, .44, .34, k * .6, 2.42, 1.72, 8), ball('#ffffff', .14, .14, .14, k * .6 + .1, 2.52, 1.88, 5)])), cap = P('smc', () => [-1, 1].map(k => ball('#8ea3d8', 1.02, .55, .76, k * .62, 0, 1.5, 9)));
  const foot = () => [ball('#4a5c94', 1.3, .9, 1.6, 0, .4, .2, 8), ...[-1, 0, 1].map(k => ball(S, .36, .28, .36, k * .36, .25, .95, 6))], f1 = P('smf', foot), f2 = P('smf', foot), z = [0, 1].map(() => P('smz', () => [box('#fff6c8', .5, .1, .1, 0, .22, 0), R(box('#fff6c8', .6, .1, .1, 0, 0, 0), 0, 0, .75), box('#fff6c8', .5, .1, .1, 0, -.22, 0)])); g.add(b, lid, cap, f1, f2, ...z);
  return { group: g, update(dt, t, { moving, near }) { const w = t * 3.4, a = moving ? 1 : 0, s = 1 + sin(t * 1.3) * .025; b.scale.y = s; lid.scale.y = s; cap.position.y = 2.78 + sin(t * 1.3) * .05 + near * .2; f1.position.set(-1, max(0, sin(w)) * .35 * a, cos(w) * .35 * a); f2.position.set(1, max(0, -sin(w)) * .35 * a, -cos(w) * .35 * a); b.rotation.z = lid.rotation.z = cap.rotation.z = sin(w) * .035 * a; for (let i = 0; i < 2; i++) { const k = (t * .3 + i / 2) % 1; z[i].position.set(1 + k * 1.1, 3.9 + k * 1.7, .8); z[i].scale.setScalar(sin(k * PI) * (1 - near) + .01); } } };
});
add('glacier-worm', 'Glacier Worm', 'legendary', 'monster', 'wander', 1.4, 5.4, 'Three loops above the snow. Nine more below.', () => {
  const D = mat('#3fa8e8', { emissive: '#1468c8', ei: .45, rough: .25 }), g = group();
  const loop = (r0, tb) => () => { const o = [torus(D, r0, tb, 0, 0, 0, PI)]; for (let i = 0; i < 6; i++) { const a = (i + .5) / 6 * PI; o.push(R(cone('#d2f2ff', .2, .8, cos(a) * (r0 + tb + .2), sin(a) * (r0 + tb + .2), 0, 4), 0, 0, a - PI / 2)); o.push(R(torus('#e4f6ff', tb * 1.02, .07, cos(a + .25) * r0, sin(a + .25) * r0, 0), PI / 2, 0, 0).rotateY(-(a + .25))); } o.push(ball(S, tb * 4, .7, tb * 4, r0, 0, 0, 7), ball(S, tb * 4, .7, tb * 4, -r0, 0, 0, 7)); return o; };
  const h = P('gwh', () => [rod(D, .75, [0, -.6, -.5], [0, 2.4, 0], .62, 9), rod(D, .62, [0, 2.3, 0], [0, 3.5, .35], .6, 9), ball(D, 1.9, 1.5, 2.2, 0, 4, .8, 11), ball('#e4f6ff', 1.45, .7, 1.7, 0, 3.55, 1, 9), ball(INK, .16, .1, .1, -.22, 4.05, 1.88, 5), ball(INK, .16, .1, .1, .22, 4.05, 1.88, 5), ...eyes(.6, 4.45, 1.2, .7, '#0d3f8a'), ...[-1, 1].map(k => R(cone(CYAN, .24, 1.2, k * .7, 5, .1, 5), -.6, 0, -k * .5)), R(cone(CYAN, .24, .9, 0, 4.95, .2, 5), -.5), ...[0, 1, 2].map(i => R(cone(CYAN, .2, .8, 0, 3.6 - i * .9, -.55 - i * .1, 4), -1.3)), ...[-1, 1].map(k => ball('#ffa8d8', .3, .2, .15, k * .8, 3.95, 1.5, 6)), ball(S, 3, .8, 3, 0, 0, -.3, 8)]);
  const a = put(P('gw1', loop(1.25, .58)), 0, 0, -2.4), c = put(P('gw2', loop(.85, .42)), 0, 0, -5); a.rotation.y = c.rotation.y = PI / 2; h.position.z = 1.2; a.position.z = -1.4; c.position.z = -4; g.add(h, a, c);
  return { group: g, update(dt, t, { moving, near }) { const w = t * (moving ? 3 : 1.4); h.rotation.y = sin(t * .8) * .25 * (1 - near); h.rotation.z = sin(t * 1.1) * .06; h.position.y = sin(w) * .15 - .15; a.position.y = sin(w - 1.4) * .28 - .15; c.position.y = sin(w - 2.8) * .28 - .15; } };
});
add('lost-sun', 'Lost Summer Sun', 'secret', 'creature', 'hover', 1.2, 6.2, 'So this is where summer goes.', () => {
  const SUN = mat('#ffd23c', { emissive: '#ff9a00', ei: .85 }), g = group(), b = P('ls', () => [ball(SUN, 2.7, 2.7, 2.5, 0, 0, 0, 16), ...eyes(.5, .15, 1.02, .66, '#a0441a'), ball('#ff7a5c', .5, .3, .2, -.85, -.3, .92, 7), ball('#ff7a5c', .5, .3, .2, .85, -.3, .92, 7), R(torus('#a0441a', .32, .07, 0, -.35, 1.2, PI), 0, 0, PI), ball('#3f8fe0', 2.3, 1.3, 2.2, 0, .95, -.1, 12), torus('#ffffff', 1.05, .24, 0, .82, -.1).rotateX(PI / 2), ball('#ffffff', .7, .7, .7, 0, 1.75, -.1, 8)]);
  const ry = P('lsr', () => Array.from({ length: 12 }, (_, i) => { const a = i * PI / 6, l = i % 2 ? .65 : 1; return R(cone(SUN, .28, l, sin(a) * (1.55 + l / 2), cos(a) * (1.55 + l / 2), 0, 4), 0, 0, -a); }));
  const m = P('lsm', () => [disc('#6fbf5a', 2.6, 0, .05, 0, 14), disc('#8fd8f4', 3, 0, .03, 0, 14), ...Array.from({ length: 9 }, (_, i) => { const a = i * 2.4, d = .6 + (i % 4) * .5, x = sin(a) * d, z = cos(a) * d; return group(cyl('#3f9a4a', .05, .05, .7, x, .35, z, 4), ball(['#ff6b8a', '#ffffff', '#c98bff'][i % 3], .42, .16, .42, x, .72, z, 7), ball('#ffd23c', .18, .2, .18, x, .78, z, 5)); })]);
  const mit = P('lsa', () => [-1, 1].flatMap(k => [ball('#3f8fe0', .6, .7, .45, k * 1.65, -.35, .7, 8), ball('#3f8fe0', .22, .4, .22, k * 1.36, -.2, .75, 6), cyl('#ffffff', .24, .24, .18, k * 1.65, -.7, .65, 8)])); g.add(m, ry, b, mit);
  return { group: g, update(dt, t, { near }) { const y = 3.45 + sin(t * 1.3) * .2; b.position.y = ry.position.y = y; mit.position.y = y + near * abs(sin(t * 7)) * .5; ry.rotation.z = t * .35; ry.scale.setScalar(1 + sin(t * 3) * .05 + near * .08); b.rotation.z = sin(t * .9) * .1; m.rotation.y = t * .05; } };
});
add('snow-you', 'Snow You', 'secret', 'creature', 'shy', 2.6, 3.8, 'It has a scrapbook too. You are on page one.', () => {
  const g = group(), H = '#dff0ff', b = P('sy', () => [cyl('#ffffff', .62, .85, 1.5, 0, 1.55, 0, 10), box(H, 1.25, 1.3, .6, 0, 1.75, -.72), box('#c2dcf5', .9, .5, .25, 0, 1.45, -1.1), ball(H, 1.2, .35, .6, 0, 2.45, -.72, 8), ball('#ffffff', 1.35, 1.3, 1.25, 0, 2.85, 0, 12), cyl(H, .95, 1, .14, 0, 3.22, 0, 14), cyl(H, .5, .62, .5, 0, 3.5, 0, 12), cyl('#a9c8ea', .64, .64, .13, 0, 3.33, 0, 12), ball(CYAN, .28, .38, .16, -.25, 2.85, .56, 8), ball(CYAN, .28, .38, .16, .25, 2.85, .56, 8), box('#8fb0d8', .3, .05, .05, 0, 2.5, .6), torus(H, .58, .16, 0, 2.25, 0).rotateX(PI / 2)]);
  const la = put(P('syl', () => [rod('#ffffff', .2, [0, 0, 0], [-.45, .3, .7], .17, 7), ball(H, .42, .42, .42, -.45, .3, .75, 7), rod('#8fb0d8', .04, [-.45, .2, .85], [-.45, -.15, .9]), box(CYAN, .4, .5, .4, -.45, -.45, .9), cone('#8fb0d8', .36, .3, -.45, -.08, .9, 4), box('#8fb0d8', .48, .1, .48, -.45, -.74, .9)]), -.6, 2.1, 0);
  const ra = put(P('syr', () => [rod('#ffffff', .2, [0, 0, 0], [-.05, -.1, .8], .17, 7), ball(H, .4, .4, .4, -.05, -.1, .85, 7), box('#b8d4f0', .85, .6, .4, -.15, .05, 1.1), cyl('#5f86b8', .22, .26, .3, -.15, .05, 1.4, 10).rotateX(PI / 2), box('#8fb0d8', .3, .16, .3, .05, .42, 1.1)]), .6, 2.05, 0);
  const fl = P('syfl', () => [...Array.from({ length: 6 }, (_, i) => R(cone(mat('#ffffff', { emissive: '#ffffff', ei: 1 }), .13, .8, sin(i * PI / 3) * .4, cos(i * PI / 3) * .4, 0, 4), 0, 0, -i * PI / 3))]); fl.position.set(-.1, .6, 1.2); ra.add(fl);
  const leg = () => [cyl('#ffffff', .27, .25, .9, 0, .5, 0, 8), ball(H, .58, .38, .85, 0, .18, .14, 8)], l = P('syg', leg), r = P('syg', leg); g.add(b, la, ra, l, r);
  return { group: g, update(dt, t, { moving, near }) { const w = t * 7, a = moving ? 1 : 0; l.position.set(-.35, max(0, sin(w)) * .25 * a, cos(w) * .3 * a); r.position.set(.35, max(0, -sin(w)) * .25 * a, -cos(w) * .3 * a); b.position.y = abs(sin(w)) * .06 * a; la.rotation.z = sin(t * 1.5) * .05; ra.rotation.x = -near * .5 + sin(t * 1.2) * .04; const k = (t * .45) % 1; fl.scale.setScalar(k < .1 ? .3 + sin(k * 31.4) * 1.1 : .001); } };
});
export default {
  look: { sky: '#5583b4', fog: ['#5583b4', 32, 150], hemi: ['#d5e8ff', '#7f9fd0', 1.55], sun: ['#dfe9ff', 1.35, [-45, 60, 40]] },
  buildScenery, anomalies: A,
};
