// Deep Pine Woods: very tall bare trunks, needles, moonlight falling through, things people left behind.
import * as THREE from 'three';
import { layRoots, rng, noise, fbm, clamp, segD, pathSegs, stone, beam, batch, move, spread, deal, sheet, shafts } from './wild.js';

const LINES = [
  [[0, 80], [0, 62], [4, 48], [2, 34], [-5, 20], [-2, 4], [5, -12], [3, -30], [-2, -46], [0, -70]],
  [[2, 34], [14, 31], [22, 28]],
  [[-5, 20], [-18, 17], [-31, 13], [-46, 20]],
  [[5, -12], [20, -15], [35, -21], [48, -30]],
  [[3, -30], [-14, -33], [-28, -38]],
];
const PATHS = pathSegs(LINES, 1.45), MOON = [-.42, .82, -.4];
const OPEN = [[0, 70, 10], [23, 31, 9], [-33, 8, 11], [38, -24, 11], [0, -66, 17], [-32, -42, 11], [2, 0, 9], [-24, 46, 8], [46, 12, 8], [28, -52, 8]];
const flat = [[0, 70, 9], [23, 31, 6], [-33, 8, 6], [38, -24, 5], [0, -68, 9]];

export default {
  look: { sky: ['#04070d', '#121a22'], fog: ['#111921', .021], moon: ['#a8c0e2', 1, MOON], ambient: ['#5f7690', '#221c16', .8], mist: ['#8b9caa', .6], stars: .5, motes: .15, exposure: 1.3,
    ground: { textures: ['forest_leaves_02', 'forest_ground_04', 'stony_dirt_path'], scale: .24, sat: .6, tint: '#c4a184', bumps: 1, paths: PATHS, flat } },
  env: ['pine_a', 'pine_b', 'pine_c', 'dead_b', 'stump_a', 'stump_b', 'log_a', 'log_b', 'boulder_a', 'boulder_b', 'rock_c', 'branches_dry', 'grass_b', 'grass_low', 'fire_pit', 'crate_a', 'crate_b', 'barrel', 'bucket', 'lantern_old', 'spade'],
  build(E) {
    const group = new THREE.Group(), circles = [], boxes = [], hole = [], r = rng(97), H = E.height;
    const put = (n, l, o) => { const h = E.scatter(n, l, o); for (const c of h.colliders) circles.push(c); return h; }, loose = (n, l, o) => E.scatter(n, l, o);
    const path = (x, z) => Math.min(...PATHS.map(s => segD(x, z, s))), open = (x, z, k = 0) => OPEN.some(([a, b, q]) => Math.hypot(x - a, z - b) < q + k), hill = (x, z) => Math.abs(x) < 19 && z < -64;

    // ---- forest
    const inner = spread(r, 1500, 7, (x, z, d) => d < 79 && path(x, z) > 3.4 && !open(x, z)), edge = spread(r, 1800, 6, (x, z, d) => d > 80 && !(Math.abs(x) < 7 && z > 0) && !hill(x, z), 104, inner);
    const T = deal(r, inner, { pine_a: 5, pine_b: 5, dead_b: .45, pine_c: .8 }), Q = deal(r, edge, { pine_a: 3, pine_b: 2, pine_c: 3 });
    for (const n of ['pine_a', 'pine_b', 'pine_c', 'dead_b']) put(n, [...(T[n] || []), ...(Q[n] || [])].map(p => ({ ...p, s: p.s * 1.12, rx: (r() - .5) * .05, rz: (r() - .5) * .05 })), { far: 26, sink: .15 });

    const B = batch(E, group), wood = '#6d5c4a', grey = '#6f6e6b', iron = '#6e5f55';
    const RT = [], root = (x, z, a, l) => RT.push({ x, z, ry: -a + 1.57, s: l / 8.8 });
    [[2, 54, .2], [3.4, 44, -.3], [-3, 24, .3], [-4, 13, -.2], [2, -6, .3], [4.6, -20, -.3], [1, -40, .2], [-24, 16, 1.3], [26, -17, 1.4]].forEach(([x, z, a], i) => { root(x, z, a, 6 + r() * 2); root(x + .6, z + .9, a + .4 - r() * .8, 5); }); layRoots(E, group, RT);

    // ---- watchtower of real timber
    { const X = -33, Z = 7, h = 15, at = (sx, sz, y) => { const k = 3.3 - 1.1 * y / h; return [X + sx * k, y, Z + sz * k]; }, cs = [[-1, -1], [1, -1], [1, 1], [-1, 1]], o = { high: 5, dirt: .45, vary: .5 };
      cs.forEach(([a, b], i) => { B.add('wood', beam(at(a, b, -.4), at(a, b, h), .46, .46, i), wood, o); const [c, d] = cs[(i + 1) % 4]; for (let k = 0; k < 3; k++) { const y0 = k * 4.8 + .7, y1 = y0 + 4.4; B.add('wood', beam(at(a, b, y0), at(c, d, y1), .2, .16, i + k), wood, o); if (!(i === 2 && k === 0)) B.add('wood', beam(at(c, d, y0), at(a, b, y1), .2, .16, i * 3 + k), wood, o); B.add('wood', beam(at(a, b, y1 + .15), at(c, d, y1 + .15), .26, .26, k), wood, o); } circles.push({ x: X + a * 3.2, z: Z + b * 3.2, r: .6 }); });
      const W = 3.7; for (let i = 0; i < 17; i++) { const q = -W + (i + .5) * W * 2 / 17; if (i === 5) continue; B.add('wood', beam([X - W - r() * .3, h + .1, Z + q], [X + W + r() * .3, h + .1, Z + q], .1, .4, i), wood, o); }
      for (const s of [-1, 1]) for (const k of [0, 1]) for (const y of [.65, 1.35]) B.add('wood', beam(k ? [X - W, h + y, Z + s * W] : [X + s * W, h + y, Z - W], k ? [X + W, h + y - (s > 0 && y > 1 ? .5 : 0), Z + s * W] : [X + s * W, h + y, Z + W], .1, .16, y * 9), wood, o); for (const [a, b] of cs) B.add('wood', beam([X + a * W, h, Z + b * W], [X + a * W, h + 1.5, Z + b * W], .18), wood, o);
      const c = 2.3; for (let i = 0; i < 4; i++) for (let k = 0; k < 12; k++) { const q = -c + (k + .5) * c * 2 / 12, win = k > 3 && k < 9, s = i % 2 ? 1 : -1, pt = y => i < 2 ? [X + q, y, Z + s * c] : [X + s * c, y, Z + q]; if (i === 1 && k > 4 && k < 8) continue; const tp = 3.5 - r() * .08; B.add('wood', beam(pt(h + .1), pt(h + (win ? 1.4 : tp)), i < 2 ? .37 : .09, i < 2 ? .09 : .37, k + i * 13), '#5c4d3f', o); if (win && i !== 1) B.add('wood', beam(pt(h + 2.7), pt(h + tp), i < 2 ? .37 : .09, i < 2 ? .09 : .37, k), '#5c4d3f', o); }
      B.add('black', move(new THREE.BoxGeometry(c * 1.9, 3.3, c * 1.9), X, h + 1.75, Z), '#050505');
      for (const s of [-1, 1]) for (let i = 0; i < 18; i++) { const x = X - 3.1 + (i + .5) * 6.2 / 18; if (s > 0 && i === 12) continue; B.add('wood', beam([x, h + 5.2, Z], [x + (r() - .5) * .08, h + 3.25 - r() * .2, Z + s * (3.1 + r() * .25)], .33, .07, i), '#4e443a', o); }
      for (const s of [-1, 1]) for (let k = 0; k < 9; k++) { const x = X + s * c, q = -c + (k + .5) * c * 2 / 9; B.add('wood', beam([x, h + 3.4, Z + q], [x, h + 5.15 - Math.abs(q) * .66, Z + q], .08, .5, k), '#4e443a', o); }
      const la = y => Z + 4.4 - .9 * y / h; for (const s of [-.45, .45]) B.add('wood', beam([X + 1 + s, -.2, la(0)], [X + 1 + s, h + 1, la(h)], .14, .14, s), wood, o); for (let y = .6; y < h; y += .62) if (y < 3 || r() > .08) B.add('wood', beam([X + .5, y, la(y) + .03], [X + 1.5, y + (r() - .5) * .08, la(y) + .03], .1, .09, y), wood, o); }
    // ---- radio mast
    const mast = { x: 39, z: -25, h: 40 };
    { const { x, z, h } = mast, leg = (i, y) => [x + Math.cos(i * 2.094) * (.95 - .55 * y / h), y, z + Math.sin(i * 2.094) * (.95 - .55 * y / h)], o = { high: 4, dirt: .2, vary: .7 }; for (let i = 0; i < 3; i++) { B.add('metal', beam(leg(i, -.2), leg(i, h), .13, .13, i), iron, o); for (let y = .6, k = 0; y < h - 1; y += 1.7, k++) { B.add('metal', beam(leg(i, y), leg(i + 1, y), .06), iron, o); B.add('metal', beam(leg(i + (k & 1), y), leg(i + 1 - (k & 1), y + 1.7), .05), iron, o); } const a = i * 2.094 + .5, fx = x + Math.cos(a) * 11, fz = z + Math.sin(a) * 11; for (const y of [h * .5, h * .85]) B.add('metal', beam([fx, H(fx, fz) + .3, fz], [x, y, z], .045), '#4a4643', o); B.add('stone', move(stone(1, .8, 1, i, { box: .85, rough: .06, det: 2 }), fx, H(fx, fz) - .25, fz, a), grey); circles.push({ x: fx, z: fz, r: .7, low: true }); }
      B.add('stone', move(stone(3.2, .7, 3.2, 8, { box: .9, rough: .04, det: 3 }), x, -.35, z), grey); circles.push({ x, z, r: 1.5 }); B.add('metal', move(new THREE.BoxGeometry(1.3, 2.3, .9, 4, 6, 3), x - 2.6, 1.1, z + 1.6, .3), '#5f625c', { high: 2, dirt: .6, vary: .6 }); circles.push({ x: x - 2.6, z: z + 1.6, r: .85 });
      for (const y of [22, 29, 34]) B.add('metal', beam([x - 1.6, y, z], [x + 1.6, y + .1, z + .2], .07), iron, o); }
    // ---- cave: rock face around a dark mouth
    { const zf = -67, f = (u, v) => { const a = Math.PI * (1.04 - u * 1.08), s = v * 2 - 1, q = Math.abs(s), c = Math.cos(a), S = Math.sin(a), m = 1 + .22 * noise(c * 2 + 3, S * 2) + .1 * noise(c * 5, S * 5); let R, z; if (s < 0) { R = 3.7 * m * (1 - .4 * q); z = zf - 1 - q * 15; } else { R = 3.7 * m + 14 * q ** .85; z = zf - 1 + 1.6 * Math.sin(Math.min(1, q * 3) * 3.14) * .6 - 11 * q ** 1.9; } const x = c * R * (s > 0 ? 1.12 : 1), y = S * R * (s > 0 ? .82 : 1.02), k = s < 0 ? .5 : .5 + Math.min(1.5, q * 6) * (1 - .55 * q), n = fbm(x * .22, y * .3, z * .22) * k + Math.abs(noise(x * .55, y * .9, z * .5)) * k * .55 + .3 * fbm(x * 1.3, y * 1.3, z * 1.3) + k * .24 * noise(x * .18, y * 1.3 + x * .2, 4); return [x + c * n, y + S * n * .8, z + (s < 0 ? 0 : n * 1.3)]; };
      const g = sheet(120, 84, f); B.add('stone', g, '#55534f', { high: 4, dirt: .75, vary: .6 }); const p = g.attributes.position, c = g.attributes.color; for (let i = 0; i < p.count; i++) { const k = clamp((p.getZ(i) + 80) / 12); if (Math.hypot(p.getX(i), p.getY(i)) < 6) c.setXYZ(i, c.getX(i) * k, c.getY(i) * k, c.getZ(i) * k); }
      B.add('black', move(new THREE.PlaneGeometry(9, 9), 0, 2.5, -81), '#000000'); const dark = new THREE.MeshBasicMaterial({ color: '#020303', transparent: true, opacity: .24, fog: false, depthWrite: false }); for (let i = 0; i < 11; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(9, 8), dark); m.position.set(0, 3.2, -69.8 - i * .75); m.renderOrder = 4 - i * .05; hole.push(m); group.add(m); } for (const s of [-1, 1]) for (let k = 0; k < 6; k++) circles.push({ x: s * (5.2 + k * 2.4), z: zf - 1.4 - k * .9, r: 1.9 }); for (const s of [-1, 1]) circles.push({ x: s * 4.6, z: -71, r: 1.7 }); circles.push({ x: 0, z: -78, r: 4 }); }
    // ---- old camp: torn canvas over a pole
    { const X = 27.5, Z = 33.5, a = -.9, g = new THREE.Group(), K = batch(E, g); for (const s of [-1, 1]) K.add('cloth', sheet(16, 12, (u, v) => { const q = (u - .5) * 5.4, sag = Math.sin(v * 3.14) * .28 + Math.sin(u * 3.14) * .22 * (1 - v); return [q + .1 * noise(v * 4, s * 3), 2.75 * (1 - v) - sag * .7 + .05 * noise(u * 9, v * 5, s), s * (v * 2 - sag * .3 + .1 * noise(u * 5, v * 4, s + 4))]; }, { flip: s < 0 }), '#56503f', { high: 2.4, dirt: .8, vary: .9 });
      K.add('wood', beam([-3, 2.75, 0], [3, 2.7, 0], .13), wood); for (const s of [-1, 1]) K.add('wood', beam([s * 2.8, -.2, .1], [s * 2.75, 3, 0], .14), wood); K.done(); g.position.set(X, 0, Z); g.rotation.y = a; group.add(g); for (const k of [-1.8, 0, 1.8]) circles.push({ x: X + Math.cos(a) * k, z: Z - Math.sin(a) * k, r: 1.7 }); }
    put('fire_pit', [{ x: 21.5, z: 31.5, s: 1.1 }]); put('crate_a', [{ x: 25, z: 37, ry: .4, s: 1.3 }, { x: 24.9, z: 37.1, ry: .8, s: 1.1, y: .85 }]); put('crate_b', [{ x: 18, z: 36, ry: 1, s: 1.3 }]); put('barrel', [{ x: 27.6, z: 37.6, s: 1.15 }]); loose('bucket', [{ x: 19.4, z: 33, ry: 1 }]); loose('lantern_old', [{ x: 18, z: 36.1, y: 1, s: 1 }]); loose('spade', [{ x: 25.9, z: 36.1, rx: -.28, ry: .6, s: 1.3 }]);
    for (const [x, z, ry] of [[24.5, 26.6, .4], [16.6, 32.3, 1.5]]) { loose('log_b', [{ x, z, ry, s: .7 }]); for (const k of [-1.4, 0, 1.4]) circles.push({ x: x + Math.cos(ry) * k, z: z - Math.sin(ry) * k, r: .5, low: true }); }
    B.done();
    // ---- the split rocks, stumps, fallen trunks
    put('boulder_a', [{ x: -35, z: -46, s: 2, ry: .4 }, { x: -28.5, z: -47, s: 1.7, ry: 2 }, { x: -38, z: -38, s: 1.2, ry: 4 }, { x: -9.5, z: -65, s: 1.2, ry: 1 }, { x: 10, z: -64.5, s: 1.4, ry: 3 }], { sink: .4, far: 60 }); put('boulder_b', [{ x: -31.6, z: -50, s: 2, ry: 1 }, { x: 6.6, z: -63.4, s: .8, ry: 5 }], { sink: .3 });
    const stm = spread(r, 260, 17, (x, z, d) => d < 78 && path(x, z) > 3 && !open(x, z, -4) && Math.hypot(x, z - 70) > 13, 78), ST = deal(r, stm, { stump_a: 1, stump_b: 1, rock_c: 1.2, boulder_b: .5 }); for (const n in ST) put(n, ST[n], { sink: n === 'boulder_b' ? .55 : .2, draw: 60 });
    const logs = [[6, 2, .5], [-24, 49, 2], [30, -54, 1], [48, 14, .3], [-12, -20, 1.2]]; loose('log_a', logs.map(([x, z, ry]) => ({ x, z, ry })), { sink: .15 }); for (const [x, z, a] of logs) for (const k of [-2.6, -.9, .9, 2.6]) circles.push({ x: x + Math.cos(a) * k, z: z - Math.sin(a) * k, r: 1.1, low: true });
    const near = (a, b) => (x, z, d) => { const p = path(x, z); return d < 80 && p > a && p < b && !(Math.abs(x) < 12 && z < -65); };
    loose('grass_b', spread(r, 1500, 3, near(2.4, 10)).filter(p => noise(p.x * .08, p.z * .08) > -.05).map((p, i) => ({ ...p, s: p.s * (.45 + .4 * r()), tint: ['#f2e2b8', '#cfc498'][i % 2] })), { draw: 38, cast: false, sink: .12 }); loose('grass_low', spread(r, 2200, 1.7, near(1.6, 6)).map((p, i) => ({ ...p, tint: ['#eadcb0', '#c8bd92'][i % 2] })), { draw: 24, cast: false, sink: .06 });
    loose('branches_dry', spread(r, 400, 13, near(1.9, 8)), { draw: 28, cast: false }); loose('log_b', spread(r, 120, 24, near(4, 14)), { sink: .05, draw: 60 });

    // ---- light: moon shafts, the red lamp on the mast
    const sh = shafts([...OPEN.slice(1).filter(o => o[1] > -60).flatMap(([x, z, q]) => [0, 1, 2].map(k => ({ x: x + (r() - .5) * q * 1.5, z: z + (r() - .5) * q * 1.5, y: -.5, w: .9 + r() * 1.6, len: 24 + r() * 6 }))), ...[[3, 50], [-3, 14], [5, -22], [-14, -33], [18, -14], [-16, 17]].map(([x, z]) => ({ x: x + 3, z, y: -.5, w: 1.4, len: 26 }))].filter(q => Math.hypot(q.x + 33, q.z - 7) > 7), MOON, '#a9c0dc', .115); group.add(sh);
    const cv = document.createElement('canvas'); cv.width = cv.height = 64; const cx = cv.getContext('2d'), gr = cx.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,190,160,1)'); gr.addColorStop(.08, 'rgba(255,50,30,.8)'); gr.addColorStop(.3, 'rgba(200,20,12,.16)'); gr.addColorStop(1, 'rgba(120,0,0,0)'); cx.fillStyle = gr; cx.fillRect(0, 0, 64, 64);
    const lampM = new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(cv), blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true }), lamps = [mast.h + .4, mast.h * .5].map((y, i) => { const s = new THREE.Sprite(lampM); s.position.set(mast.x, y, mast.z); s.scale.setScalar(i ? 4 : 7); group.add(s); return s; });
    const red = new THREE.PointLight('#ff2a18', 0, 34, 1.4); red.position.set(mast.x, 9, mast.z + 1.5); group.add(red);
    return { group, circles, boxes, update(dt, t, p = E.cam.position) { const near = clamp((50 - Math.hypot(p.x, p.z + 68)) / 22); for (const m of hole) { m.visible = near > 0; m.material.opacity = .24 * near; } sh.material.uniforms.t.value = t; const k = Math.pow(.5 + .5 * Math.sin(t * 1.15), 3); lampM.opacity = .08 + .92 * k; red.intensity = 26 * k; } };
  },
};
