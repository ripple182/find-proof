// Misty Swamp: black still water, mangroves with hanging moss, a rotten boardwalk, a half-sunk boat, a leaning hut on stilts.
import * as THREE from 'three';
import { mergeGeometries } from '../../vendor/addons/utils/BufferGeometryUtils.js';
const { sin, cos, PI, hypot, abs, max, min, sqrt, floor } = Math, V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------- helpers, also used by frost.js
export const rng = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const segD = (x, z, [a, b, c, d]) => { const dx = c - a, dz = d - b, t = max(0, min(1, ((x - a) * dx + (z - b) * dz) / (dx * dx + dz * dz || 1))); return hypot(x - a - dx * t, z - b - dz * t); };
export const chain = (w, ...p) => p.slice(1).map((q, i) => [...p[i], ...q, w]);
// collects geometry in world space, one mesh per material; tint goes into the vertex colours
export function builder(E, seed = 5) {
  const bins = {}, r = rng(seed), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), c = new THREE.Color();
  const B = {
    r, base: new THREE.Matrix4(),
    add(mat, g, m, tint, dark = 0) { g = g.index ? g.toNonIndexed() : g; g.deleteAttribute('uv'); if (m) g.applyMatrix4(m); g.applyMatrix4(B.base); const n = g.attributes.position.count, a = new Float32Array(n * 3); c.set(tint).multiplyScalar(.8 + r() * .4); for (let i = 0; i < n; i++) { const k = 1 - dark * r() * .5; a.set([c.r * k, c.g * k, c.b * k], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); (bins[mat] ||= []).push(g); },
    // sawn plank or beam from a to b, w wide, t thick, a little warped and worn
    beam(mat, a, b, w, t, tint, roll = 0) { const d = V().subVectors(b, a), L = d.length(), g = new THREE.BoxGeometry(w, L, t, 1, 3, 1), p = g.attributes.position, h = {}; for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map(q => q.toFixed(2)).join(), o = h[k] ||= [r() - .5, r() - .5, r() - .5]; p.setXYZ(i, p.getX(i) + o[0] * w * .16, p.getY(i) + o[1] * w * .25, p.getZ(i) + o[2] * t * .35); } g.computeVertexNormals(); Q.setFromUnitVectors(V(0, 1, 0), d.normalize()).multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), roll)); B.add(mat, g, M.clone().compose(V().addVectors(a, b).multiplyScalar(.5), Q, V(1, 1, 1)), tint); },
    // round pole or log
    pole(mat, a, b, r1, r2, tint, n = 9) { const d = V().subVectors(b, a), L = d.length(), g = new THREE.CylinderGeometry(r2, r1, L, n, max(2, floor(L / 1.2))), p = g.attributes.position, s = r() * 9; for (let i = 0; i < p.count; i++) { const y = p.getY(i), k = 1 + .1 * sin(y * 2.3 + s) + .07 * sin(Math.atan2(p.getZ(i), p.getX(i)) * 3 + s); p.setXYZ(i, p.getX(i) * k + sin(y * .7 + s) * r1 * .22, y, p.getZ(i) * k + cos(y * .6 + s) * r1 * .22); } g.computeVertexNormals(); Q.setFromUnitVectors(V(0, 1, 0), d.normalize()); B.add(mat, g, M.clone().compose(V().addVectors(a, b).multiplyScalar(.5), Q, V(1, 1, 1)), tint); },
    // free surface: f(u, v) -> [x, y, z]
    sheet(mat, f, nu, nv, tint, flip) { const p = [], ix = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) p.push(...f(i / nu, j / nv)); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, d = a + nu + 1, e = d + 1; ix.push(...(flip ? [a, d, b, b, d, e] : [a, b, d, b, e, d])); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); B.add(mat, g, null, tint); },
    done(group) { for (const k in bins) { const mt = E.mat(k, k === 'wood' ? { vc: true, color: '#fffffe' } : { vc: true }); if (k === 'wood') mt.roughness = 1.8; const m = new THREE.Mesh(mergeGeometries(bins[k]), mt); m.castShadow = m.receiveShadow = true; group.add(m); } },
  };
  return B;
}
// random places that keep away from paths, landmarks (keep = [[x, z, r]]) and each other
export function spots(r, n, { rad = 78, rmin = 0, paths, path = 4, pathMax = 1e9, keep = [], gap = 0, s = [.85, 1.2], used = [] }) {
  const out = []; for (let i = 0; i < n * 14 && out.length < n; i++) { const a = r() * PI * 2, d = sqrt(rmin * rmin + r() * (rad * rad - rmin * rmin)), x = cos(a) * d, z = sin(a) * d; let D = 1e9; for (const p of paths) D = min(D, segD(x, z, p) - p[4]); if (D < path || D > pathMax || keep.some(k => hypot(x - k[0], z - k[1]) < k[2]) || (gap && used.some(u => hypot(x - u.x, z - u.z) < gap))) continue; const o = { x, z, s: s[0] + r() * (s[1] - s[0]), ry: r() * 6.28 }; out.push(o); if (gap) used.push(o); } return out;
}
const GN = 'float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float nn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hh(i), hh(i + vec2(1, 0)), f.x), mix(hh(i + vec2(0, 1)), hh(i + vec2(1, 1)), f.x), f.y); }';
export const surface = (m, key, time, head, body, rough, normal, end = '') => { m.onBeforeCompile = s => { s.uniforms.uT = time; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float k; varying float vK; varying vec3 vWp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvK = k; vWp = (modelMatrix * vec4(position, 1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying float vK; varying vec3 vWp; uniform float uT; ${GN}\n${head}`).replace('#include <map_fragment>', body).replace('#include <roughnessmap_fragment>', rough).replace('#include <normal_fragment_maps>', normal).replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + end); }; m.customProgramCacheKey = () => key; return m; };
// disc with k = 1 inside, 0 at the edge
export const poolGeo = (list, y) => mergeGeometries(list.map(([x, z, R]) => { const g = new THREE.RingGeometry(.01, R, 40, 8).rotateX(-PI / 2), p = g.attributes.position, k = new Float32Array(p.count); for (let i = 0; i < p.count; i++) k[i] = 1 - hypot(p.getX(i), p.getZ(i)) / R; g.setAttribute('k', new THREE.BufferAttribute(k, 1)); g.deleteAttribute('uv'); g.translate(x, y, z); return g; }));

// ---------- the zone
const PATHS = [
  ...chain(1.9, [0, 84], [0, 60], [-6, 44], [4, 28], [0, 10], [-8, -8], [4, -26], [0, -48], [-4, -68]),
  ...chain(1.5, [-6, 44], [-28, 38], [-48, 26], [-50, 2], [-48, -30]), ...chain(1.5, [4, 28], [24, 24], [42, 10], [44, -16], [28, -34], [4, -26]), ...chain(1.5, [-8, -8], [-30, -14], [-48, -30]),
];
const POOLS = [[17, 46, 11], [-20, 18, 13], [23, 3, 13], [-26, -38, 13], [24, -58, 12], [-26, -64, 9], [66, 4, 13], [-68, 10, 12], [-24, 62, 9], [-68, -34, 9], [58, 36, 10]];
const CLEAR = [[0, 70, 11], [0, -50, 8], [44, -16, 8], [-48, 28, 8], [-48, -30, 9]];
export default {
  look: { sky: ['#070b0b', '#1f2b28'], fog: ['#1c2724', .027], moon: ['#9fbfb4', .75, [-.45, .6, -.6]], ambient: ['#5c7a70', '#1c1f16', .85], mist: ['#8fa79c', .95], stars: .12, motes: .25, exposure: 1.45,
    ground: { textures: ['brown_mud_leaves_01', 'forest_ground_04', 'stony_dirt_path'], scale: .24, sat: .55, tint: '#d2d5c6', bumps: 1, paths: PATHS, flat: [[0, 70, 9], ...POOLS.map(p => [p[0], p[1], p[2] - 2]), [44, -16, 5], [-48, 28, 5], [-48, -30, 6], [0, -50, 5]] } },
  env: ['mangrove_a', 'mangrove_b', 'dead_a', 'dead_b', 'reeds_a', 'reeds_b', 'moss_hang', 'pier', 'grass_a', 'grass_low', 'fern_a', 'log_a', 'log_b', 'stump_a', 'branches_dry', 'rocks_small', 'barrel', 'oil_lamp', 'crate_a', 'bucket'],
  build(E) {
    const group = new THREE.Group(), r = rng(21), circles = [], used = [], time = { value: 0 }, B = builder(E, 9);
    const put = (n, l, o) => { circles.push(...E.scatter(n, l, o).colliders); return l; }, pools = (g) => POOLS.map(p => [p[0], p[1], p[2] + g]);
    // water: deep pools, plus a thin sheet that floods every natural hollow
    const wm = surface(new THREE.MeshStandardMaterial({ color: '#07090a', roughness: .1, transparent: true, depthWrite: false }), 'swampwater', time, '', `
      float ed = vK * 6. - .75 + (nn(vWp.xz * .55) - .5) * 1.3 + (nn(vWp.xz * 2.1) - .5) * .35; float al = smoothstep(.25, 1.1, ed); if (al < .01) discard;
      float sc = smoothstep(.56, .7, nn(vWp.xz * .32 + 4.) * .7 + nn(vWp.xz * 1.7) * .3) * (.45 + .55 * nn(vWp.xz * 9.)); sc *= smoothstep(3.6, .8, ed) * .85 + .15;
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.045, .055, .026), sc); diffuseColor.a = al * .97;`, 'float roughnessFactor = mix(.07, .4, sc);',
      `vec2 wq = vWp.xz * 1.6; float wt = uT * .22; vec2 wn = vec2(nn(wq + wt) - nn(wq + vec2(.35, 0.) + wt), nn(wq + 7. - wt) - nn(wq + vec2(0., .35) + 7. - wt)) * .025; normal = normalize(mat3(viewMatrix) * vec3(wn.x, 1., wn.y));
       vec3 rv = reflect(normalize(vWp - cameraPosition), normalize(vec3(wn.x * .7, 1., wn.y * .7))); float az = atan(rv.z, rv.x) + (vWp.x + vWp.z) * .004; float line = .16 + .28 * nn(vec2(az * 9., 1.)) + .22 * nn(vec2(az * 31., 5.)); float open = smoothstep(line - .05, line + .12, rv.y);`, 'reflectedLight.indirectSpecular *= mix(.3, 1.15, open); reflectedLight.directSpecular *= .6;');
    const pool = new THREE.Mesh(poolGeo(POOLS, .07), wm); pool.receiveShadow = true; pool.renderOrder = 1; group.add(pool);
    { const n = 120, g = new THREE.PlaneGeometry(200, 200, n, n).rotateX(-PI / 2), p = g.attributes.position, k = new Float32Array(p.count); for (let i = 0; i < p.count; i++) k[i] = max(0, min(.6, (-.05 - E.height(p.getX(i), p.getZ(i))) * 3.2)); g.setAttribute('k', new THREE.BufferAttribute(k, 1)); g.translate(0, -.05, 0); const m = new THREE.Mesh(g, wm); m.receiveShadow = true; m.renderOrder = 1; group.add(m); }
    for (const p of POOLS) circles.push({ x: p[0], z: p[1], r: p[2] - 2.6, low: true });

    // trees: some stand in the water's edge
    const K = [...CLEAR, ...pools(-1.5), [-20, 26, 9], [-54, -24, 7]], P = { paths: PATHS, used };
    const ma = [{ x: -13, z: 53, s: 1.05, ry: 1 }, { x: 13, z: 32.5, s: 1.1, ry: 3 }, { x: -15, z: -20, s: 1.15, ry: 2 }, { x: 14, z: -42, s: 1.1, ry: 5 }]; used.push(...ma, { x: 11, z: 60 }); const dark = l => l.map(o => ({ ...o, tint: '#8c8c7d' }));
    const mb = spots(r, 26, { ...P, path: 3.6, keep: K, gap: 10, s: [.8, 1.15] }); ma.push(...spots(r, 14, { ...P, path: 4.5, keep: K, gap: 11, s: [.9, 1.2] }));
    put('mangrove_a', dark(ma), { far: 26 }); put('mangrove_b', dark(mb), { far: 24 });
    put('dead_b', [{ x: 11, z: 60, s: .8, ry: 2 }, { x: -9, z: -50, s: 1.1, ry: 0 }, ...spots(r, 12, { ...P, path: 3.5, keep: K, gap: 8, s: [.6, 1.1] })].map(o => ({ ...o, tint: '#8a8f86' })), { far: 24 });
    put('dead_a', spots(r, 8, { ...P, path: 4, keep: K, gap: 8, s: [.6, 1] }).map(o => ({ ...o, tint: '#8a8f86' })), { far: 24 });
    const ring = (n, a0) => Array.from({ length: n }, (_, i) => { const a = (i + r() * .7) / n * PI * 2 + a0, d = 84 + r() * 19; return { x: cos(a) * d, z: sin(a) * d, s: .9 + r() * .45, ry: r() * 6 }; }).filter(t => abs(t.x) > 9 || t.z < 0);
    E.scatter('mangrove_b', dark(ring(56, 0)), { far: 14, draw: 75 }); E.scatter('mangrove_a', dark(ring(40, .05)), { far: 14, draw: 75 }); E.scatter('dead_b', ring(24, .1), { far: 14, draw: 70 });
    // moss curtains low enough to see, under the mangroves
    E.scatter('moss_hang', [...ma, ...mb].flatMap(t => Array.from({ length: 3 }, () => { const a = r() * 6.28, d = 1.2 + r() * 3.6; return { x: t.x + cos(a) * d, z: t.z + sin(a) * d, y: (7.2 + r() * 3.5) * t.s, s: 1 + r() * 1.1, ry: r() * 6, tint: '#5f6349' }; })), { draw: 45, cast: false });

    // water edges and ground cover
    const rim = (n, a, b) => POOLS.flatMap(p => Array.from({ length: Math.round(p[2] * n) }, () => { const t = r() * 6.28, c = sin(t * 3 + p[0]) * .5 + .5, d = p[2] * (a + r() * (b - a)); return c < r() * .8 ? null : { x: p[0] + cos(t) * d, z: p[1] + sin(t) * d, y: 0, s: .75 + r() * .6, ry: r() * 6 }; })).filter(q => q && !PATHS.some(p => segD(q.x, q.z, p) < p[4] + .8));
    const dry = l => l.map(o => ({ ...o, s: o.s * .58, tint: '#666b54' })); E.scatter('reeds_a', dry(rim(1.5, .74, .96)), { draw: 48 }); E.scatter('reeds_b', dry(rim(1.8, .7, 1)), { draw: 36 });
    E.scatter('grass_a', spots(r, 640, { paths: PATHS, path: .3, pathMax: 9, keep: pools(-1), s: [.6, 1.15] }).map(o => ({ ...o, tint: '#b4b690' })), { draw: 34, cast: false });
    E.scatter('grass_low', spots(r, 1100, { paths: PATHS, path: -.1, pathMax: 7, keep: pools(-1), s: [.7, 1.4] }).map(o => ({ ...o, tint: '#a9ac86' })), { draw: 26, cast: false });
    E.scatter('fern_a', spots(r, 34, { paths: PATHS, path: .4, pathMax: 5, keep: pools(0), s: [.7, 1.2] }).map(o => ({ ...o, tint: '#d0d2b4' })), { draw: 26 });
    E.scatter('branches_dry', spots(r, 26, { paths: PATHS, path: .2, pathMax: 5, keep: pools(-1) }), { draw: 30 });
    put('stump_a', spots(r, 12, { ...P, path: 1.6, pathMax: 8, keep: K, gap: 4 }), { draw: 50, sink: .1 }); E.scatter('log_b', spots(r, 14, { ...P, path: 2.6, pathMax: 9, keep: K, gap: 4 }).map(o => { const c = cos(o.ry) * 2.7 * o.s, q = -sin(o.ry) * 2.7 * o.s, a = E.height(o.x + c, o.z + q), b = E.height(o.x - c, o.z - q); return { ...o, y: (a + b) / 2, rz: Math.atan2(a - b, 5.4 * o.s) }; }), { draw: 40, sink: .22 });
    E.scatter('log_a', [{ x: 25, z: 7, y: -.55, s: 1.1, ry: .5, rz: .1 }, { x: -29, z: -36, y: -.6, s: 1.2, ry: 1.9, rz: -.08 }, { x: -48, z: 38, y: -.1, s: 1, ry: .3 }].map(o => ({ ...o, tint: '#94958a' })), { draw: 60 });

    // rotten boardwalk on the wet middle part of the main path, and one that ends in the pool
    const walk = []; for (const [x1, z1, x2, z2] of chain(0, [0, 58], [-6, 44], [4, 28], [0, 10])) { const L = hypot(x2 - x1, z2 - z1), n = floor(L / 4); for (let i = 0; i < n; i++) { const t = (i + .5) / n; walk.push({ x: x1 + (x2 - x1) * t, z: z1 + (z2 - z1) * t, y: -.42 - r() * .08, ry: Math.atan2(x2 - x1, z2 - z1) + (r() - .5) * .1, rz: (r() - .5) * .07, rx: (r() - .5) * .03 }); } }
    walk.push({ x: 7.6, z: 46, y: -.3, ry: PI / 2 }, { x: 11.5, z: 46.1, y: -.36, ry: PI / 2 + .05, rz: .07 }, { x: 15.2, z: 46.6, y: -.75, ry: PI / 2 - .12, rx: .13, rz: -.12 }); E.scatter('pier', walk, { draw: 60 });

    // half-sunk boat
    const boat = (x, z, ry, tilt, roll, y) => { B.base.compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, ry, roll, 'YXZ')), V(1, 1, 1)); const L = 3.4, hull = o => (u, v) => { const t = u * 2 - 1, e = 1 - abs(t) ** 2.6, w = (1.25 * e ** .75 + .03) - o, a = (v * 2 - 1) * 1.45, h = 1.05 + .45 * t * t; const k = .035 * sin(v * PI * 14); return [sin(a) * w * 1.02 + sin(a) * k, h - cos(a) * (h - o) * (.55 + .45 * e) + (abs(a) > 1.3 ? .06 : 0), t * (L - o)]; };
      B.sheet('wood', hull(0), 22, 28, '#2c2a25', true); B.sheet('wood', hull(.09), 22, 28, '#2a261f'); for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const q = j => { const t = (j / 9) * 1.9 - .95, e = 1 - abs(t) ** 2.6; return V(s * (1.25 * e ** .75), .96 + .45 * t * t, t * L); }; if (s > 0 && i === 6) continue; B.beam('wood', q(i), q(i + 1), .16, .09, '#3f392f', PI / 2); }
      for (const t of [-1.7, .1, 1.7]) B.beam('wood', V(-1.05, .78, t), V(1.05, .74, t + .08), .1, .42, '#443e33', 0); for (let i = -4; i <= 4; i++) B.beam('wood', V(-.75, .22, i * .55), V(.75, .22, i * .55), .06, .1, '#443d33'); };
    boat(19.5, 49.5, 1.15, -.17, .3, -.42); boat(-54, -24, 2.4, .02, -.42, min(E.height(-54, -24), E.height(-52, -26), E.height(-56, -22)) - .5); circles.push({ x: -54, z: -24, r: 2.4, low: true });

    // leaning hut on stilts, over the pool, seen from the boardwalk
    { const F = 2.7, W = 3.1, D = 2.6, H = 3.5; B.base.compose(V(-17.5, -.15, 19), new THREE.Quaternion().setFromEuler(new THREE.Euler(.03, 1.25, .1, 'YXZ')), V(1, 1, 1));
      for (const x of [-W, 0, W]) for (const z of [-D, D]) B.pole('bark', V(x * 1.12 + (r() - .5) * .4, -1.2, z * 1.15), V(x * .96, F + .1, z * .96), .2, .15, '#5a5145'); B.beam('wood', V(-W, .5, D * 1.08), V(0, F - .2, D), .2, .1, '#4b4439'); B.beam('wood', V(W, .4, D * 1.08), V(0, F - .1, D), .2, .1, '#4b4439');
      for (let i = 0; i < 17; i++) { const x = -W - .2 + i * .4; if (i === 12) continue; B.beam('wood', V(x, F + .05, -D - .2), V(x + (r() - .5) * .08, F, D + 1.3 + r() * .25), .37, .09, '#5b5345', 0); }
      const wall = (a, b, n, skip, top) => { for (let i = 0; i < n; i++) { const t = (i + .5) / n, x = a.x + (b.x - a.x) * t, z = a.z + (b.z - a.z) * t, h = top(t), ry = a.z === b.z ? 0 : PI / 2; if (skip(t)) { if (skip(t) === 2) { B.beam('wood', V(x, F, z), V(x, F + 1.15, z), .36, .07, '#534b3f', ry); B.beam('wood', V(x, F + 2.35, z), V(x, F + h, z), .36, .07, '#534b3f', ry); } continue; } B.beam('wood', V(x + (r() - .5) * .05, F - r() * .35, z), V(x + (r() - .5) * .1, F + h, z), .37 + r() * .04, .07, r() < .2 ? '#3f3a31' : '#5a5144', ry); } };
      const gable = t => H + (1 - abs(t * 2 - 1)) * 1.7; wall(V(-W, 0, D), V(W, 0, D), 16, t => t > .56 && t < .76 ? 1 : t > .18 && t < .37 ? 2 : 0, gable); wall(V(-W, 0, -D), V(W, 0, -D), 16, () => 0, gable); wall(V(-W, 0, -D), V(-W, 0, D), 13, t => t > .4 && t < .62 ? 2 : 0, () => H); wall(V(W, 0, -D), V(W, 0, D), 13, t => t > .7 && t < .78, () => H);
      for (const s of [-1, 1]) for (let i = 0; i < 8; i++) for (let j = 0; j < 5; j++) { if (s > 0 && i === 6 && j > 1 && j < 4) continue; const z = -D - .5 + i * .83 + (r() - .5) * .1, u = j / 5, v = (j + 1.25) / 5, y = q => F + H + 1.95 - q * 2.25; B.beam('wood', V(s * u * (W + .7), y(u) + .05, z), V(s * v * (W + .7), y(v) + (r() - .5) * .08 + .09, z), .8, .06, r() < .3 ? '#39382d' : '#4c463a', 0); }
      for (let i = 0; i < 6; i++) B.beam('wood', V(W * .45 - .5, .1 + i * .45, D + 2.3 - i * .17), V(W * .45 + .5, .12 + i * .45, D + 2.3 - i * .17), .09, .22, '#5b5345'); for (const s of [-.5, .5]) B.beam('wood', V(W * .45 + s, -.5, D + 2.55), V(W * .45 + s, F, D + 1.35), .12, .1, '#4b4439');
      const inn = new THREE.BoxGeometry(W * 1.9, 3.2, D * 1.7); B.add('black', inn, new THREE.Matrix4().makeTranslation(0, F + 1.75, -.35), '#ffffff'); }
    const lamp = new THREE.PointLight('#d8a45c', 5, 13, 1.7); lamp.position.set(-14.6, 5.2, 20.9); group.add(lamp); const ol = E.prop('oil_lamp'); ol.position.set(-14.9, 2.75, 21.6); ol.scale.setScalar(.8); group.add(ol);
    E.scatter('moss_hang', Array.from({ length: 9 }, (_, i) => ({ x: -19.5 + r() * 5, z: 16 + i * .8, y: 5.9 + r() * .5, s: .7 + r() * .6, ry: r() * 6, tint: '#5f6349' })), { draw: 50, cast: false });

    // small camp of someone who left: crates and barrel by the far landing
    put('barrel', [{ x: -46, z: 31, s: 1, ry: 1 }, { x: 10, z: 51.5, s: 1, ry: 0, rx: 1.45, y: .45 }].map(o => ({ ...o, tint: '#77756a' })), { draw: 45 }); put('crate_a', [{ x: -47.8, z: 32, s: 1.1, ry: .6 }, { x: 47, z: -12, s: 1.1, ry: 2 }], { draw: 45 }); E.scatter('bucket', [{ x: -45, z: 29.6, s: 1, ry: 1 }], { draw: 30 });
    // old mooring posts beside the ways, as waymarks
    B.base.identity(); for (const p of PATHS) { const L = hypot(p[2] - p[0], p[3] - p[1]); for (let d = 4; d < L; d += 9) { const t = d / L, s = r() < .5 ? -1 : 1, nx = (p[3] - p[1]) / L * s * (p[4] + 1), nz = -(p[2] - p[0]) / L * s * (p[4] + 1), x = p[0] + (p[2] - p[0]) * t + nx, z = p[1] + (p[3] - p[1]) * t + nz; if (z > 62) continue; const y = E.height(x, z); B.pole('bark', V(x, y - .4, z), V(x + (r() - .5) * .5, y + 1.1 + r() * .9, z + (r() - .5) * .5), .14, .11, '#4a463c', 7); } }
    B.done(group);
    return { group, circles, boxes: [], update(dt, t) { time.value = t; lamp.intensity = 4.6 + sin(t * 7.3) * .4 + sin(t * 17.1) * .3; } };
  },
};
