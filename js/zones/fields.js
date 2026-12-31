// Hollow Fields: an abandoned farm in the last dusk light. Corn with lanes, an open barn, a wind pump, a hill with an empty post.
import * as THREE from 'three';
import { Build, rng, warmGlass } from '../arch.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), { sin, cos, abs, max, min, hypot, PI } = Math;
const PATHS = [
  [0, 82, 0, 58, 2.3], [0, 58, -3, 38, 2.2], [-3, 38, -2, 18, 2.2], [-2, 18, -2, -4, 2.4], [-2, -4, 5, -26, 2.1], [5, -26, 3, -48, 2], [3, -48, 9, -74, 2],   // the road
  [-2, -4, -12, -4, 2.4], [-34, -4, -46, -6, 1.7],                    // through the barn
  [-2, 17, 16, 20, 1.7], [16, 20, 34, 14, 1.7], [34, 14, 54, 0, 1.6], [54, 0, 50, -26, 1.6], [50, -26, 24, -24, 1.6], [24, -24, 5, -26, 1.7],   // wind pump, bales, hill
  [-3, 38, -28, 44, 1.6], [-28, 44, -54, 26, 1.6], [-54, 26, -46, -6, 1.6], [-46, -6, -40, -40, 1.6], [-40, -40, 3, -48, 1.7],                    // dead tree, behind the barn
];
const FLAT = [[0, 72, 10], [-22, -4, 15], [34, 14, 5], [-3, 6, 7], [38, -42, 12]];
const dSeg = (x, z, [a, b, c, d]) => { const X = c - a, Z = d - b, t = max(0, min(1, ((x - a) * X + (z - b) * Z) / (X * X + Z * Z))); return hypot(x - a - X * t, z - b - Z * t); };
const pathD = (x, z) => min(...PATHS.map(p => dSeg(x, z, p) - p[4]));
const BARN = { x: -22, z: -4, L: 24, W: 16 }, HILL = { x: 38, z: -42, r: 11, h: 4.6 }, PUMP = { x: 31, z: 24 }, TREE = { x: -31, z: 54 };
const barnD = (x, z) => max(abs(x - BARN.x) - BARN.L / 2, abs(z - BARN.z) - BARN.W / 2);
const CORN = [[8, 30, 40, 64], [-27, 22, -7, 36], [-22, 48, -7, 66], [-34, -76, -4, -53], [12, -72, 24, -34], [-74, -34, -50, 14], [-36, -36, -4, -18]];

function barn(E, B, r) {
  const { x: X, z: Z, L, W } = BARN, x0 = X - L / 2, x1 = X + L / 2, H = u => (u = abs(u)) > 5 ? 11 - (u - 5) / 3 * 4 : 14 - u / 5 * 3, tints = ['#61564c', '#6a5e53', '#574e46', '#70655a', '#5f483c'], tone = () => tints[r() * 5 | 0];
  const foot = v => .5 + .5 * min(1, max(0, v.y / 2));
  // gable walls: door 6 wide at the front (east), 4.4 at the back
  for (const [x, door, top] of [[x1, 3, 7.2], [x0, 2.2, 5.8]]) for (let u = -W / 2 + .4; u < W / 2; u += .8) {
    const y0 = abs(u) < door ? top : -.4, y1 = H(u) - .1; if (r() < .05 && abs(u) > 1) continue; const b = r() < .1 ? r() * 2.5 : 0, sx = (r() - .5) * .06;
    if (abs(u) < 1.6 && x === x1) { B.board('wood', V(x + sx, y0, Z + u), V(x + sx, 9, Z + u), .74, .1, tone(), { side: V(0, 0, 1), shade: foot }); B.board('wood', V(x + sx, 11, Z + u), V(x + sx, y1, Z + u), .74, .1, tone(), { side: V(0, 0, 1) }); }   // hay hatch
    else B.board('wood', V(x + sx, y0 + (y0 < 0 ? b : 0), Z + u + (r() - .5) * .05), V(x + sx, y1, Z + u), .74 + r() * .04, .1, tone(), { side: V(0, 0, 1), shade: foot });
  }
  for (const s of [-1, 1]) for (let x = x0 + .4; x < x1; x += .8) { if (r() < .05) continue; const b = r() < .12 ? r() * 2 : 0; B.board('wood', V(x + (r() - .5) * .08, -.4 + b, Z + s * W / 2), V(x, 7.1, Z + s * W / 2 + (r() - .5) * .08), .75, .1, tone(), { shade: foot }); }
  // frame, loft beams
  for (let i = 0; i <= 4; i++) { const x = x0 + .3 + i * (L - .6) / 4; for (const s of [-1, 1]) { B.board('wood', V(x, -.4, Z + s * 7.7), V(x, 7, Z + s * 7.7), .4, .4, '#5d4f43'); B.board('wood', V(x, 6.9, Z + s * 8), V(x, 10.9, Z + s * 5), .3, .3, '#54483d', {}); B.board('wood', V(x, 10.9, Z + s * 5), V(x, 13.8, Z), .3, .3, '#54483d'); if (i % 4) B.board('wood', V(x, -.4, Z + s * 4.4), V(x, 11, Z + s * 4.6), .42, .42, '#5d4f43'); } B.board('wood', V(x, 7.2, Z - 7.9), V(x, 7.2, Z + 7.9), .36, .4, '#54483d'); }
  for (let i = 0; i < 9; i++) if (i !== 4) B.board('wood', V(x0 + .4 + r(), 7.5, Z - 7.4 + i * .82), V(X - 2 + r() * 5, 7.5 + r() * .08, Z - 7.4 + i * .82), .76, .1, '#665648', { side: V(0, 0, 1) });
  // rusted sheets, some gone, some loose
  for (const s of [-1, 1]) for (let x = x0 - .4; x < x1 + .6; x += 1.25) { const c = ['#5f5650', '#695a4e', '#58554f', '#64503f'][r() * 4 | 0], o = () => (r() - .5) * .08; if (r() > .06) B.board('metal', V(x, 6.5, Z + s * 8.6), V(x + o(), 11.2 + o(), Z + s * 4.95), 1.32, .05, c, { wear: .02 }); if (r() > .1) B.board('metal', V(x + o(), 11 + o(), Z + s * 5.3), V(x, 14.12, Z - s * .1), 1.32, .05, c, { wear: .02 }); }
  // the front doors hang open, one crooked
  for (const [s, a, dy] of [[-1, 1.95, 0], [1, 2.35, -.25]]) { const hx = x1 + .15, hz = Z + s * 3.05, dx = sin(a) , dz = s * -cos(a), P = (k, y) => V(hx + dx * k, y + dy * k / 3, hz + dz * k), sd = V(dx, 0, dz); for (let i = 0; i < 4; i++) B.board('wood', P(.38 + i * .75, .12), P(.38 + i * .75, 6.9), .72, .1, tone(), { side: sd, shade: foot }); for (const y of [1, 6]) B.board('wood', P(0, y), P(3, y), .4, .22, '#54483d', { side: V(0, 1, 0) }); B.board('wood', P(.2, 1.2), P(2.8, 5.8), .34, .2, '#54483d', { side: sd }); }
}
function pump(E, B, r) {
  const { x, z } = PUMP, y = E.height(x, z), H = 17, c = (s, q, k) => V(x + s * (2.5 - 2.1 * k), y + H * k, z + q * (2.5 - 2.1 * k)), S = [[1, 1], [1, -1], [-1, -1], [-1, 1]];
  S.forEach(([a, b], i) => { const [p, q] = S[(i + 1) % 4]; B.board('wood', c(a, b, -.04), c(a, b, 1), .34, .34, '#5c534a'); for (let k = 0; k < 5; k++) { const u = k / 5, w = (k + 1) / 5; B.board('wood', c(a, b, w), c(p, q, w), .18, .14, '#574e45', { side: V(0, 1, 0) }); B.board('metal', c(a, b, u), c(p, q, w), .09, .05, '#5a4a40', { side: V(0, 1, 0), wear: .01 }); } });
  B.limb('metal', [V(x, y - .3, z), V(x, y + H + .8, z)], .1, .1, '#55483e', { seg: 7, rough: 0, ridge: 0, n: 3 }); for (let k = 0; k < 17; k++) B.board('wood', V(x + 2.5 - 2.1 * k / 18 + .02, y + H * k / 18 + .5, z - .35), V(x + 2.5 - 2.1 * k / 18, y + H * k / 18 + .5, z + .35), .1, .08, '#574e45', { side: V(0, 1, 0) });
  for (let i = 0; i < 20; i++) { const a = i / 20 * 6.283; B.board('wood', V(x - 5 + cos(a) * 1.7, y - .2, z + 1 + sin(a) * 1.7), V(x - 5 + cos(a) * 1.75, y + 2.5 + r() * .12, z + 1 + sin(a) * 1.75), .55, .1, '#544a41', { side: V(-sin(a), 0, cos(a)) }); }
  for (const h of [.5, 1.9]) B.limb('metal', Array.from({ length: 13 }, (_, i) => V(x - 5 + cos(i / 12 * 6.283) * 1.82, y + h, z + 1 + sin(i / 12 * 6.283) * 1.82)), .05, .05, '#5a4638', { seg: 5, rough: 0, ridge: 0, n: 24 }); B.add('black', new THREE.CircleGeometry(1.7, 20).rotateX(-PI / 2).translate(x - 5, y + 2.1, z + 1));
  // the wheel, three blades lost
  const head = new THREE.Group(), wheel = new THREE.Group(), W = new Build(E, 21), T = new Build(E, 22); head.position.set(x, y + H + .9, z); head.rotation.y = -.55; wheel.position.z = .9;
  for (let i = 0; i < 18; i++) { if ([4, 5, 12].includes(i)) continue; const a = i / 18 * 6.283, d = V(cos(a), sin(a), 0), t = V(-sin(a) * .82, cos(a) * .82, .56 + r() * .1); W.board('metal', d.clone().multiplyScalar(1.1), d.clone().multiplyScalar(3.1 + r() * .06), .62, .03, i % 3 ? '#77695d' : '#6b4c3b', { side: t, wear: .03 }); }
  for (const q of [1.3, 2.5]) W.limb('metal', Array.from({ length: 19 }, (_, i) => V(cos(i / 18 * 6.283) * q, sin(i / 18 * 6.283) * q, -.08)), .035, .035, '#55483e', { seg: 5, rough: 0, ridge: 0, n: 36 }); for (let i = 0; i < 6; i++) W.board('metal', V(0, 0, 0), V(cos(i * 1.047) * 2.9, sin(i * 1.047) * 2.9, -.05), .07, .05, '#55483e', { side: V(0, 0, 1), wear: 0 });
  T.board('metal', V(0, 0, 1), V(0, .05, -3), .12, .12, '#55483e'); T.board('metal', V(0, 0, -2.6), V(0, .1, -4.6), 1.5, .04, '#6b4c3b', { side: V(0, 1, 0), wear: .08 }); W.done(wheel); T.done(head); head.add(wheel); return { head, wheel };
}
// Coarse copy of a corn clump for the distance: about every third leaf
function thin(E, n, keep) { const M = E.env[n]; if (!M || M.far) return; M.far = M.parts.map(p => { const g = p.geometry.clone(); if (!g.index || p.material.name === 'straw') return p;   // the stalks stay whole
     const a = g.index.array, o = []; for (let i = 0; i < a.length; i += 12) if (sin(i * 12.9 + 3) * .5 + .5 < keep) o.push(...a.slice(i, i + 12)); g.setIndex(o); g.computeBoundingSphere(); return { geometry: g, material: p.material }; }); }

export default {
  look: {
    sky: ['#10131f', '#2b2526'], fog: ['#2a2626', .02], moon: ['#d9956a', .5, [-.5, .1, -.85]], ambient: ['#77788e', '#40342a', 1.6], mist: ['#a3948c', .55], stars: .25, motes: .25, exposure: 1.5,
    ground: { textures: ['dry_mud_field_001', 'forest_ground_04', 'stony_dirt_path'], scale: .24, sat: .7, tint: '#d8c7ac', paths: PATHS, flat: FLAT, bumps: 1 },
  },
  env: ['corn_a', 'corn_b', 'grass_a', 'grass_b', 'grass_low', 'hay_round', 'hay_box', 'fence_a', 'fence_b', 'well', 'dead_a', 'dead_b', 'oak_c', 'pine_c', 'barrel', 'crate_a', 'bucket', 'ladder', 'lantern_old', 'tyre', 'spade', 'rocks_small', 'rock_c', 'branches_dry', 'stump_a'],
  build(E) {
    const group = new THREE.Group(), r = rng(4711), B = new Build(E, 3), circles = [], boxes = [], S = (n, l, o = {}) => { const h = E.scatter(n, l, { ...o, parent: group }); circles.push(...h.colliders); return h; };
    const clear = (x, z, m = 0) => pathD(x, z) > m && barnD(x, z) > 1.5 && hypot(x, z - 70) > 9 && hypot(x - HILL.x, z - HILL.z) > HILL.r + 1 && hypot(x - PUMP.x, z - PUMP.z) > 7 && hypot(x - TREE.x, z - TREE.z) > 5 && hypot(x + 3, z - 6) > 6;
    barn(E, B, r); const fan = pump(E, B, r); group.add(fan.head);
    { const g = new THREE.PlaneGeometry(BARN.L - .3, BARN.W - .3, 24, 16).rotateX(-PI / 2).translate(BARN.x, 0, BARN.z), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const e = abs(p.getX(i) - BARN.x) > BARN.L / 2 - .4; p.setY(i, e ? -.05 : .05 + r() * .09); if (e) p.setX(i, p.getX(i) + (r() - .5) * 1.6 * (abs(p.getZ(i) - BARN.z) < 2.2 ? 1 : 0)); } g.computeVertexNormals(); B.add('straw', g, '#5e5036'); }
    { const { x, z, L, W } = BARN; for (const s of [-1, 1]) { boxes.push({ x, z: z + s * W / 2, w: L, d: .7 }, { x: x + L / 2, z: z + s * 5.5, w: .7, d: 5 }, { x: x - L / 2, z: z + s * 5.1, w: .7, d: 5.8 }); } for (const i of [1, 2, 3]) for (const s of [-1, 1]) circles.push({ x: x - L / 2 + .3 + i * (L - .6) / 4, z: z + s * 4.4, r: .4 }); }
    for (const a of [-1, 1]) for (const b of [-1, 1]) circles.push({ x: PUMP.x + a * 2.5, z: PUMP.z + b * 2.5, r: .5 }); circles.push({ x: PUMP.x - 5, z: PUMP.z + 1, r: 2 });

    // the hill and its empty post
    { const { x, z, r: R, h } = HILL, g = new THREE.CircleGeometry(R, 40, 0, PI * 2), seg = new THREE.PlaneGeometry(R * 2, R * 2, 28, 28).rotateX(-PI / 2), p = seg.attributes.position; g.dispose(); for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + x, hillY(p.getX(i) + x, p.getZ(i) + z), p.getZ(i) + z); seg.computeVertexNormals(); B.add('moss', seg, '#5c5240');
      const y = hillY(x, z); // a forked trunk, rags and straw still tied to it (no cross shape)
      B.limb('bark', [V(x, y - .6, z), V(x + .1, y + 1.8, z), V(x - .05, y + 3.6, z + .1)], .24, .19, '#7a6c5e', { seg: 9 }); B.limb('bark', [V(x - .05, y + 3.4, z + .1), V(x - .8, y + 4.7, z), V(x - 1.3, y + 6.6, z + .2)], .17, .07, '#7a6c5e', { seg: 8 }); B.limb('bark', [V(x - .05, y + 3.4, z + .1), V(x + .6, y + 4.4, z + .1), V(x + 1.7, y + 5.3, z - .1)], .15, .06, '#7a6c5e', { seg: 8 });
      for (const [k, q, l] of [[-1.05, 5.4, 1.5], [-.8, 4.7, 1], [1.3, 5, 1.2], [.8, 4.6, .7], [.05, 3.7, 1.3], [-.15, 3.5, .9]]) B.limb('sack', [V(x + k, y + q, z + .15), V(x + k + .12, y + q - l * .5, z + .24), V(x + k - .06, y + q - l, z + .2)], .13, .02, '#7d6c50', { seg: 6, rough: .8, n: 8 }); for (let i = 0; i < 4; i++) B.limb('sack', Array.from({ length: 7 }, (_, j) => V(x + cos(j) * .26, y + 3.1 + i * .11 + j * .01, z + .08 + sin(j) * .28)), .045, .045, '#8d7a5c', { seg: 5, rough: 0, ridge: 0, n: 12 }); circles.push({ x, z, r: R - 1.5, low: true }); }
    function hillY(x, z) { const d = hypot(x - HILL.x, z - HILL.z) / HILL.r, k = max(0, 1 - d * d); return -.25 + (HILL.h + .25) * k * k * (3 - 2 * k) + (sin(x * 1.3) * cos(z * 1.1) * .18 + sin(x * .5 + z * .7) * .25) * min(1, k * 2); }
    { const l = [], q = []; for (let i = 0; i < 420; i++) { const a = r() * 6.28, d = sqrt(r()) * HILL.r, x = HILL.x + cos(a) * d, z = HILL.z + sin(a) * d; if (d > .8) (i % 3 ? l : q).push({ x, z, y: hillY(x, z) - .1, s: .4 + r() * .5, ry: r() * 6, tint: '#cfc3ac' }); } S('grass_b', l, { cast: false, draw: 60 }); S('grass_a', q, { cast: false, draw: 60 }); }

    // dry leaves do not shine: without this the low sun turns the cards into flat pink shapes
    for (const n of ['corn_a', 'corn_b', 'grass_a', 'grass_b', 'grass_low']) E.env[n]?.parts.forEach(p => { if (/foliage/.test(p.material.name)) p.material.roughness = 1; });
    // corn in rows, with lanes where the paths run
    thin(E, 'corn_a', .22); thin(E, 'corn_b', .26); const ca = [], cb = [];
    for (const [a, b, c, d] of CORN) for (let x = a; x < c; x += 2.5) for (let z = b; z < d; z += 2) { const X = x + (r() - .5) * .5, Z = z + (r() - .5) * .7, p = pathD(X, Z); if (hypot(X, Z) > 79 || !clear(X, Z, 1.5) || r() < .07) continue; (r() < .68 ? ca : cb).push({ x: X, z: Z, s: .92 + r() * .3, ry: r() * 6.28, rx: (r() - .5) * .16, rz: (r() - .5) * .16, tint: ['#cdbfa6', '#b3a58c', '#9a8d76'][r() * 3 | 0] }); }
    S('corn_a', ca, { draw: 52, far: 3 }); S('corn_b', cb, { draw: 52, far: 3 });

    // grass: thick along the road, thin elsewhere
    const ga = [], gb = [], gl = []; for (let i = 0; i < 8200; i++) { const x = (r() - .5) * 164, z = (r() - .5) * 164, d = pathD(x, z); if (hypot(x, z) > 82 || !clear(x, z, .1) || (d > 5 && r() < .72)) continue; const k = r(), o = { x, z, s: .55 + r() * .6, ry: r() * 6.28, tint: ['#ffffff', '#d9cdb8', '#b9b09c'][r() * 3 | 0] }; if (d < .9 || k < .45) gl.push(o); else if (k < .8) gb.push(o); else ga.push(o); }
    S('grass_low', gl, { cast: false, draw: 36, sink: .1 }); S('grass_b', gb, { cast: false, draw: 55 }); S('grass_a', ga, { cast: false, draw: 45 });

    // fences beside the road, gaps and fallen pieces
    const fa = [], fb = []; const run = (x0, z0, x1, z1, gap = .16) => { const L = hypot(x1 - x0, z1 - z0), n = Math.floor(L / 4), ux = (x1 - x0) / L, uz = (z1 - z0) / L; for (let i = 0; i < n; i++) { const x = x0 + ux * (i * 4 + 2), z = z0 + uz * (i * 4 + 2), q = r(); if (q < gap || pathD(x, z) < .9) continue; const down = q > .9; (q > .55 ? fb : fa).push({ x, z, ry: Math.atan2(-uz, ux) + (r() - .5) * .07, rx: down ? 1.2 : (r() - .5) * .22, s: 1, tint: ['#8d847a', '#7b736b', '#988c7e'][r() * 3 | 0], y: E.height(x, z) - (down ? 0 : .08) }); if (!down) for (const k of [-1.35, 0, 1.35]) circles.push({ x: x + ux * k, z: z + uz * k, r: .55, low: true }); } };
    run(4.2, 60, 1.4, 38); run(-4.4, 58, -7, 42); run(2.6, 34, 2.8, 22); run(-6.6, 34, -5.6, 14); run(8, 28, 26, 30); run(58, 6, 56, -30); run(-58, 24, -51, -4); run(9, -30, 8, -46); run(-10, 17, -36, 17, .3); S('fence_a', fa, { draw: 60 }); S('fence_b', fb, { draw: 60 });

    // bales on the mown field, the yard, the barn
    S('hay_round', [[44, 18], [47, -8], [40, -4], [62, 12], [64, -16], [44, -17], [28, -6], [20, 3], [60, -34], [-62, 34], [-44, 44]].map(([x, z]) => ({ x, z, ry: r() * 6, s: 1.1, y: E.height(x, z) - .12, tint: '#75694f' })), { draw: 75 });
    const hb = [], bale = (x, y, z, ry = 0) => hb.push({ x, z, y, ry: ry + (r() - .5) * .16, s: 1, tint: '#a4977a' }); for (let i = 0; i < 4; i++) { bale(-31 + i * 2.55, 0, -10.6); if (i < 3) bale(-30 + i * 2.55, 1, -10.5); if (i < 2) bale(-29 + i * 2.6, 2, -10.6); } bale(-13.5, 0, 2.2, 1.5); bale(-16.4, 0, 2.5); bale(-15, 1, 2.4); bale(-7.6, 0, 7.4, .7); S('hay_box', hb, { draw: 60 });
    S('well', [{ x: 5.4, z: 5, ry: .5 }]); S('barrel', [{ x: -8.6, z: 3.2 }, { x: -8.2, z: 4.6, s: .95 }, { x: 27.2, z: 21.6 }]); S('crate_a', [{ x: -31.6, z: 2.2, ry: .4 }, { x: -31.5, z: 2.1, y: .7, ry: 1 }]); S('bucket', [{ x: 7.3, z: 6.6 }, { x: -18, z: -10.4 }]); S('tyre', [{ x: -8.7, z: -12.2, rx: -.3, ry: .4 }]); S('ladder', [{ x: -20.5, z: 2.6, s: 1.6 }]);
    S('rocks_small', [{ x: 3.4, z: 48 }, { x: -7, z: 24, ry: 2 }, { x: 11, z: -20 }, { x: 36, z: 7 }], { sink: .08 }); S('branches_dry', [{ x: -26, z: 50 }, { x: -35, z: 50, ry: 2 }, { x: -29, z: 58.5, ry: 4 }]); S('stump_a', [{ x: -40, z: 32 }, { x: 13, z: -30 }]);
    S('dead_a', [{ x: TREE.x, z: TREE.z, s: 1.12, ry: 1 }, { x: -62, z: -14, s: .9, ry: 3 }], { sink: .15 }); S('dead_b', [{ x: 62, z: -42, s: .95 }, { x: 24, z: 70, ry: 2 }], { sink: .15 });
    { const y = 4.7, l = warmGlass(E.prop('lantern_old')); l.position.set(-22, y, -4); group.add(l); B.limb('metal', [V(-22, 7.1, -4), V(-22, y + .95, -4)], .025, .025, '#4a4038', { seg: 5, rough: 0, ridge: 0 }); }
    const glow = new THREE.PointLight('#ffab66', 55, 30, 1.6); glow.position.set(-22, 5.2, -4); group.add(glow);

    // leaning poles with slack wires follow the road
    { const P = [[5.2, 66], [4.6, 44], [4.6, 24], [5, 13.5], [10.5, -14], [10, -34], [9, -56]].map(([x, z], i) => { const y = E.height(x, z), lx = (r() - .5) * .9, lz = (r() - .5) * .7; B.limb('wood', [V(x, y - .5, z), V(x + lx, y + 11, z + lz)], .24, .16, '#6a5d52', { seg: 8, rough: .06, ridge: .03 }); B.board('wood', V(x + lx - 1.3, y + 10.2, z + lz), V(x + lx + 1.3, y + 10.3 + (r() - .5) * .3, z + lz), .2, .16, '#6a5d52', { side: V(0, 1, 0) }); B.board('wood', V(x + lx * .9 - .95, y + 9.1, z + lz * .9), V(x + lx * .9 + .95, y + 9.05, z + lz * .9), .18, .15, '#6a5d52', { side: V(0, 1, 0) }); for (const q of [-1.15, -.6, .6, 1.15]) B.lump('stone', x + lx + q, y + 10.5, z + lz, .16, .28, .16, '#6d7570', { rough: .05, det: 1 }); circles.push({ x, z, r: .35 }); return V(x + lx, y + 10.35, z + lz); });
      for (let i = 0; i < P.length - 1; i++) for (const s of [-1.15, 1.15]) { if (i === 3 && s > 0) continue; const a = P[i].clone(), b = P[i + 1].clone(); a.x += s; b.x += s; const m = a.clone().lerp(b, .5); m.y -= 1.5; B.limb('black', [a, m, b], .025, .025, '#fff', { seg: 3, rough: 0, ridge: 0, n: 10 }); } }

    // the edge of the world: a black tree line
    const e = { oak_c: [], pine_c: [], dead_b: [] }; for (let i = 0; i < 150; i++) { const a = i / 150 * 6.283 + (r() - .5) * .05, d = 82 + (i % 3) * 7 + r() * 5, x = sin(a) * d, z = cos(a) * d; if (abs(x) < 7 && z > 60 && d < 88) continue; const k = r(); (k < .5 ? e.oak_c : k < .88 ? e.pine_c : e.dead_b).push({ x, z, y: 0, s: .8 + r() * .45, ry: r() * 6.28 }); } for (const n in e) E.scatter(n, e[n], { draw: 80, far: 4, sink: .3, cast: false, parent: group });
    B.done(group);
    return { group, circles, boxes, update(dt, t) { fan.wheel.rotation.z += dt * (.22 + .2 * sin(t * .23)); fan.head.rotation.y = -.55 + sin(t * .11) * .12; glow.intensity = 52 + sin(t * 7.1) * sin(t * 3.3) * 8; } };
  },
};
const sqrt = Math.sqrt;
