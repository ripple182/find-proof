// Whispering Woods: old oaks, dead leaves, roots over the path, low mist.
import * as THREE from 'three';
import { layRoots, rng, noise, fbm, clamp, segD, pathSegs, stone, batch, move, spread, deal, brook, sheet } from './wild.js';

const LINES = [
  [[0, 80], [0, 64], [-3, 52], [-2, 40], [2, 28], [3, 18], [-4, 6], [-8, -10], [-3, -28], [4, -44], [2, -64]],
  [[-2, 50], [14, 47], [28, 40], [37, 34]],
  [[-4, 6], [-18, 6], [-32, 2], [-46, -4]],
  [[-8, -10], [10, -14], [26, -17], [36, -18.5], [43, -22], [43, -28]],
  [[-3, -28], [-18, -36], [-32, -44]],
];
const PATHS = pathSegs(LINES, 1.5);
const BROOK = [[-104, 30], [-70, 24], [-44, 27], [-20, 20], [0, 22], [18, 17], [40, 10], [66, 14], [104, 4]];
const WATER = pathSegs([BROOK], 2.6);
// places without trees: [x, z, r]
const OPEN = [[0, 70, 10], [-2, 40, 8], [15, 3, 9], [-37, 0, 13], [38, 33, 9], [42, -28, 12], [-34, -46, 10], [3, -58, 10], [-22, 44, 8], [-52, 28, 7], [20, -52, 8]];
const flat = [[0, 70, 9], [-2, 40, 5], [38, 33, 4], [-37, 0, 8], [42, -28, 7]];
for (const s of WATER) flat.push([s[0], s[1], 4.5]);

export default {
  look: { sky: ['#04070c', '#141c1f'], fog: ['#131b1d', .021], moon: ['#a5bcd8', .75, [-.45, .75, -.55]], ambient: ['#62788c', '#241e16', .85], mist: ['#8b9ca3', .6], stars: .35, motes: .15, exposure: 1.4,
    ground: { textures: ['forest_leaves_02', 'forest_leaves_03', 'stony_dirt_path'], scale: .24, sat: .6, tint: '#cfc4b2', bumps: 1, paths: PATHS, flat } },
  env: ['oak_a', 'oak_b', 'oak_c', 'dead_a', 'roots_a', 'stump_a', 'log_a', 'log_b', 'rock_a', 'rock_b', 'rock_c', 'rocks_small', 'branches_dry', 'grass_a', 'grass_low', 'sorrel', 'well', 'bucket'],
  build(E) {
    const group = new THREE.Group(), circles = [], boxes = [], r = rng(41), H = E.height;
    const put = (n, l, o) => { const h = E.scatter(n, l, o); for (const c of h.colliders) circles.push(c); return h; };
    const loose = (n, l, o) => E.scatter(n, l, o); // walk through
    const path = (x, z) => Math.min(...PATHS.map(s => segD(x, z, s))), water = (x, z) => Math.min(...WATER.map(s => segD(x, z, s))), open = (x, z, k = 0) => OPEN.some(([a, b, q]) => Math.hypot(x - a, z - b) < q + k);

    // ---- forest
    const inner = spread(r, 900, 9.5, (x, z, d) => d < 79 && path(x, z) > 4.6 && water(x, z) > 4.6 && !open(x, z)), edge = spread(r, 1600, 7, (x, z, d) => d > 80 && !(Math.abs(x) < 7 && z > 0), 104, inner);
    const T = deal(r, inner, { oak_a: 4, oak_b: 1.2, oak_c: 4, dead_a: .8 }), Q = deal(r, edge, { oak_a: 3, oak_c: 4 });
    for (const n of ['oak_a', 'oak_b', 'oak_c', 'dead_a']) put(n, [...(T[n] || []), ...(Q[n] || []).map(p => ({ ...p, s: p.s * 1.15 }))], { far: 13, sink: .15 });
    // the great oak
    put('oak_b', [{ x: 15, z: 3, s: 1.35, ry: 1 }], { far: 60, sink: .2 });
    put('roots_a', [{ x: 12.6, z: 5.6, s: .8, ry: 2.4 }, { x: -9, z: 33, s: .8, ry: 1 }], { far: 60, sink: .25 });

    // ---- own shapes
    const B = batch(E, group), bark = '#6a5a49', grey = '#77746c';
    // roots across the path
    const RT = [], root = (x, z, a, l) => RT.push({ x, z, ry: -a + 1.57, s: l / 8.8 });
    [[-2, 57, .2, 9], [-2.5, 54.6, -.3, 8], [2, 30, .3, 9], [0, 12, -.4, 10], [-2, 9.5, .1, 9], [-7, -6, .3, 9], [-7.6, -13, -.2, 9], [-4, -24, .3, 9], [1, -37, -.3, 9], [22, 43, 1.2, 8], [-22, 5, 1.4, 8], [18, -16, 1.3, 9]].forEach(([x, z, a, l], i) => { root(x, z, a, l); root(x + 1, z + .8, a + .5 - r(), l * .75); }); layRoots(E, group, RT);
    // the hollow trunk: walk through it. Built upright, then laid down, so that the bark runs along it
    { const cx = -2.2, cz = 40, L = 7, g = new THREE.Group(), K = batch(E, g), ca = Math.cos, sa = Math.sin;
      const end = (a, e) => (e ? 1 : -1) * (.9 * noise(ca(a) * 1.7 + 4, sa(a) * 1.7, e * 5) + .55 * noise(ca(a) * 6, sa(a) * 6, e * 5 + 2) + .14 * noise(ca(a) * 9, sa(a) * 9, e) + .07 * noise(ca(a) * 24, sa(a) * 24, e) - (e ? .4 : 1.5) * Math.max(0, noise(ca(a) * 1.2, sa(a) * 1.2, e * 3 + 9)) * 1.6);
      const P = (a, t, k) => { const y = (t * 2 - 1) * L + end(a, t > .5 ? 1 : 0) * Math.abs(t * 2 - 1) ** 2, big = 1 + .1 * noise(ca(a) * 1.1 + 2, sa(a) * 1.1, y * .16) + .05 * noise(ca(a) * 2.5, sa(a) * 2.5, y * .4), R = (3.65 + .5 * t * t) * big + (k ? (-.62 - .2 * noise(ca(a) * 3, sa(a) * 3, y * .3) - .16 * Math.abs(noise(ca(a) * 6, sa(a) * 6, y * .2))) * (1 - .2 * Math.abs(t * 2 - 1) ** 5) : .17 * Math.abs(noise(ca(a) * 5 + y * .1, sa(a) * 5, y * .2)) + .13 * fbm(ca(a) * 9, sa(a) * 9, y * .5)); return [ca(a) * R * 1.04 + .4 * sa(y * .28), y, sa(a) * R * .94]; };
      const T2 = Math.PI * 2, n = 120, moss = g => { const p = g.attributes.position, c = g.attributes.color, m = new THREE.Color('#39431f'), k = new THREE.Color(); for (let i = 0; i < p.count; i++) { const w = clamp(-p.getZ(i) / 3 + 1.4 * noise(p.getX(i) * .8, p.getY(i) * .6, p.getZ(i) * .8) - .1) * .85; k.fromBufferAttribute(c, i).lerp(m, w); c.setXYZ(i, k.r, k.g, k.b); } };
      { const o = sheet(n, 30, (u, v) => P(-u * T2, v, 0), { loop: true }); K.add('bark', o, bark, { low: -20, high: 1, dirt: .3, vary: .5 }); } K.add('wood', sheet(n, 24, (u, v) => P(-u * T2, v, 1), { loop: true, flip: true }), '#2e251b', { low: -20, high: 1, dirt: .35, vary: .6 });
      for (const e of [0, 1]) K.add('wood', sheet(n, 2, (u, v) => { const a = -u * T2, A = P(a, e, 0), D = P(a, e, 1), q = (e ? 1 : -1) * (.12 + .16 * noise(ca(a) * 8, sa(a) * 8, e + 7)) * Math.sin(v * Math.PI); return A.map((x, i) => x + (D[i] - x) * v + (i === 1 ? q : 0)); }, { loop: true, flip: !e }), '#54442f', { low: -20, high: 1, dirt: .5, vary: .9 });
      K.done(); g.children.forEach(m => m.material.name === 'bark' && moss(m.geometry)); const ry = -.2, w = new THREE.Group(); g.rotation.x = Math.PI / 2; w.add(g); w.rotation.y = ry; w.position.set(cx, 2.15, cz); group.add(w);
      for (let k = -6.4; k <= 6.5; k += 1.6) for (const s of [-1, 1]) circles.push({ x: cx + ca(ry) * s * 3.75 + sa(ry) * k, z: cz - sa(ry) * s * 3.75 + ca(ry) * k, r: 1.1 }); }
    // standing stones
    for (let i = 0; i < 8; i++) { const a = i / 8 * 6.2832 + .2, R = 7.6 + r(); if (i === 0) continue; const x = -37 + Math.cos(a) * R, z = Math.sin(a) * R, h = i === 4 ? 6.4 : 3.6 + r() * 1.6; B.add('stone', move(stone(1.9 + r() * .5, h, 1 + r() * .3, i * 5, { box: .72, rough: .15, det: 4, top: .72 }), x, H(x, z) - .35, z, -a + 1.57, (r() - .5) * .22, (r() - .5) * .22), grey, { high: 3.4, dirt: .9 }); circles.push({ x, z, r: 1.15 }); }
    B.add('stone', move(stone(4.2, .9, 2.4, 77, { box: .7, det: 4 }), -37, -.2, 0, .4), grey, { high: 1.6, dirt: .9 }); circles.push({ x: -37, z: 0, r: 2, low: true });
    // ruined wall: a corner of an old house, stone on stone
    const wall = (x0, z0, x1, z1, hh) => { const len = Math.hypot(x1 - x0, z1 - z0), a = Math.atan2(z1 - z0, x1 - x0); for (let y = 0, row = 0; y < 4.4; y += .52, row++) for (let u = (row % 2) * .5; u < len;) { const w = .8 + r() * .7; if (y < hh((u + w / 2) / len) + .55 * noise((u + w / 2) * .8, len)) B.add('stone', move(stone(w * 1.16, .6 + r() * .16, .95 + r() * .4, r() * 99, { box: .62, rough: .24, det: 1.5 }), x0 + Math.cos(a) * (u + w / 2) + (r() - .5) * .16, y - .14 + (r() - .5) * .1, z0 + Math.sin(a) * (u + w / 2) + (r() - .5) * .16, -a + (r() - .5) * .25, (r() - .5) * .14, (r() - .5) * .16), grey, { high: 3, dirt: .7, vary: .5 }); u += w; } for (let u = .6; u < len; u += 1.2) if (hh(u / len) > .3) circles.push({ x: x0 + Math.cos(a) * u, z: z0 + Math.sin(a) * u, r: .75, low: hh(u / len) < 1.4 }); };
    wall(37, -33, 49, -33, t => 3.9 - Math.abs(t - .45) * 3 - (Math.abs(t - .62) < .07 ? 2.2 : 0)); wall(37, -32.4, 37, -22, t => 3.2 - t * 3.4); wall(49, -32.4, 49, -26, t => 2.4 - t * 2);
    for (let i = 0; i < 16; i++) { const x = 36 + r() * 14, z = -30 + r() * 9; if (path(x, z) > 2) B.add('stone', move(stone(.6 + r() * .6, .45, .6 + r() * .4, i * 3, { box: .7, det: 1 }), x, H(x, z) - .1, z, r() * 6), grey, { dirt: .9 }); }
    B.done();
    // the well, grown over
    put('well', [{ x: 38, z: 33, s: 1.15, ry: .5 }], { far: 60, sink: .08 }); loose('bucket', [{ x: 35.7, z: 34.6, rz: 1.45, y: .35, ry: .7 }], { draw: 40 });
    const ring = (cx, cz, a, b, n) => Array.from({ length: n }, () => { const q = r() * 6.2832, d = a + r() * (b - a); return { x: cx + Math.cos(q) * d, z: cz + Math.sin(q) * d, ry: r() * 6.28, s: .7 + r() * .6 }; }).filter(p => path(p.x, p.z) > 1.9);
    // brook
    const W = brook(BROOK, 2.3); group.add(W);
    for (let i = 0; i < WATER.length; i++) { const [x, z] = WATER[i]; if (Math.hypot(x, z) < 80 && path(x, z) > 3.4) for (const k of [0, .5]) { const a = x + (WATER[i][2] - x) * k, b = z + (WATER[i][3] - z) * k; if (path(a, b) > 3.4) circles.push({ x: a, z: b, r: 2, low: true }); } }
    const bank = []; for (const s of WATER) for (let k = 0; k < 1; k++) { const q = r() < .5 ? -1 : 1, x = s[0] + (r() - .5) * 5, z = s[1] + q * (2.6 + r() * .8); if (path(x, z) > 2.6) bank.push({ x, z, ry: r() * 6.28, s: .45 + r() * .5 }); }
    loose('rock_b', bank.filter((_, i) => i % 2), { sink: .25, draw: 45 }); loose('rocks_small', bank.filter((_, i) => !(i % 2)), { sink: .1, draw: 32 });
    // fallen trunks, stumps, stones
    put('stump_a', [{ x: 8, z: 55, s: 1.1, ry: 1 }, { x: -30, z: -40, ry: 2 }, { x: 18, z: -50, s: 1.2 }, { x: -20, z: 47, ry: 4 }], { sink: .1 });
    const logs = [[-36, -49, .5], [-24, 40, 2.2], [22, -55, 1.1], [54, 24, .2]]; loose('log_a', logs.map(([x, z, ry]) => ({ x, z, ry })), { sink: .15 }); for (const [x, z, a] of logs) for (const k of [-2.6, -.9, .9, 2.6]) circles.push({ x: x + Math.cos(a) * k, z: z - Math.sin(a) * k, r: 1.1, low: true });
    const rk = spread(r, 260, 17, (x, z, d) => d < 78 && path(x, z) > 3.6 && water(x, z) > 5 && !open(x, z, -3) && Math.hypot(x, z - 70) > 13, 78, inner.map(p => ({ ...p })).slice(0, 0)), RK = deal(r, rk, { rock_a: 1, rock_c: 1 }); for (const n in RK) put(n, RK[n], { sink: .3 });
    // small growth, most of it beside the paths
    const near = (a, b) => (x, z, d) => { const p = path(x, z); return d < 80 && p > a && p < b && water(x, z) > 2.4; };
    loose('grass_a', [...spread(r, 2600, 1.9, near(2.1, 9)), ...ring(38, 33, 1.8, 3.6, 16), ...ring(-37, 0, 5, 10, 26), ...ring(43, -28, 3, 9, 26)].map((p, i) => ({ ...p, s: p.s * (.55 + .5 * r()), tint: ['#fff0c8', '#dccfa0', '#cfd0a8'][i % 3] })), { draw: 40, cast: false, sink: .12 }); loose('grass_low', spread(r, 2600, 1.6, near(1.7, 6)).map((p, i) => ({ ...p, tint: ['#f5e6bc', '#d2c89c'][i % 2] })), { draw: 24, cast: false, sink: .06 });
    loose('branches_dry', spread(r, 300, 15, near(1.9, 7)), { draw: 26, cast: false }); loose('sorrel', spread(r, 160, 20, near(1.8, 4)), { draw: 20, cast: false });
    loose('log_b', spread(r, 100, 24, near(4, 14)), { sink: .05, draw: 60 });
    return { group, circles, boxes, update(dt, t) { W.flow(t); } };
  },
};
