// Shared tools for the forest zones (woods, pines): random placing, natural geometry, merged meshes with dirt in the vertex colours.
import * as THREE from 'three';
import { mergeGeometries } from '../../vendor/addons/utils/BufferGeometryUtils.js';
const V3 = THREE.Vector3, C = THREE.Color;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const rng = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const h3 = (x, y, z) => { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); };
export const noise = (x, y, z = 0) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = t => t * t * (3 - 2 * t), u = f(x - i), v = f(y - j), w = f(z - k), L = (a, b, t) => a + (b - a) * t, r = c => L(L(h3(i, j, c), h3(i + 1, j, c), u), L(h3(i, j + 1, c), h3(i + 1, j + 1, c), u), v); return L(r(k), r(k + 1), w) * 2 - 1; };
export const fbm = (x, y, z) => noise(x, y, z) * .6 + noise(x * 2.1 + 7, y * 2.1, z * 2.1) * .28 + noise(x * 4.3, y * 4.3 + 3, z * 4.3) * .12;
export const segD = (x, z, [a, b, c, d]) => { const X = c - a, Z = d - b, t = clamp(((x - a) * X + (z - b) * Z) / (X * X + Z * Z || 1)); return Math.hypot(x - a - X * t, z - b - Z * t); };
// smooth walk line -> path pieces for look.ground.paths
export const pathSegs = (lines, w) => lines.flatMap(l => { const p = new THREE.CatmullRomCurve3(l.map(q => new V3(q[0], 0, q[1]))).getSpacedPoints(Math.max(4, l.length * 3)); return p.slice(1).map((q, i) => [p[i].x, p[i].z, q.x, q.z, w]); });

// a bent tube with bark-like irregular radius; rad(t, angle) -> radius
export function tube(pts, rad, { seg = 24, ring = 10, rough = .12, seed = 0, inside = false, squash = 1 } = {}) {
  const cv = new THREE.CatmullRomCurve3(pts.map(p => new V3(...p))), pos = [], idx = [], T = new V3(), S = new V3(), U = new V3(), p = new V3(), up = new V3(0, 1, 0);
  for (let i = 0; i <= seg; i++) { const t = i / seg; cv.getPoint(t, p); cv.getTangent(t, T); S.crossVectors(Math.abs(T.y) > .95 ? new V3(1, 0, 0) : up, T).normalize(); U.crossVectors(T, S);
    for (let j = 0; j <= ring; j++) { const a = j % ring / ring * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), r0 = rad(t, a), r = r0 * (1 + rough * 2 * fbm(c * 1.6 + seed, s * 1.6 + t * 2, t * seg * .35)); pos.push(p.x + (S.x * c + U.x * s * squash) * r, p.y + (S.y * c + U.y * s * squash) * r, p.z + (S.z * c + U.z * s * squash) * r); } }
  for (let i = 0; i < seg; i++) for (let j = 0; j < ring; j++) { const a = i * (ring + 1) + j, b = a + ring + 1; inside ? idx.push(a, b, a + 1, b, b + 1, a + 1) : idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); return smooth(g);
}
const smooth = g => { g.computeVertexNormals(); const n = g.attributes.normal, p = g.attributes.position, m = new Map(); for (let i = 0; i < p.count; i++) { const k = `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`, a = m.get(k) || m.set(k, [0, 0, 0, []]).get(k); a[0] += n.getX(i); a[1] += n.getY(i); a[2] += n.getZ(i); a[3].push(i); } for (const a of m.values()) { const l = Math.hypot(a[0], a[1], a[2]) || 1; a[3].forEach(i => n.setXYZ(i, a[0] / l, a[1] / l, a[2] / l)); } return g; };
// weathered stone: box = 0 round .. 1 square, foot on y = 0
export function stone(w, h, d, seed, { box = .6, rough = .16, det = 3, top = 1 } = {}) {
  const g = new THREE.IcosahedronGeometry(1, Math.round(det * 2)), p = g.attributes.position, v = new V3(); g.deleteAttribute('uv');
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const m = Math.max(Math.abs(v.x), Math.abs(v.y), Math.abs(v.z)), k = 1 + (1 / m - 1) * box, q = 1 + rough * (1.6 * noise(v.x * 1.3 + seed, v.y * 1.3, v.z * 1.3) + .8 * fbm(v.x * 3 + seed, v.y * 3, v.z * 3)), t = 1 - (1 - top) * (v.y * .5 + .5); p.setXYZ(i, v.x * k * q * w / 2 * t, (v.y * k * q * .5 + .5) * h, v.z * k * q * d / 2 * t); }
  return smooth(g);
}
// sawn or split timber from a to b
export function beam(a, b, w, h = w, seed = 0) {
  const A = new V3(...a), B = new V3(...b), len = A.distanceTo(B), g = new THREE.BoxGeometry(w, len, h, 1, Math.max(1, Math.round(len / 1.5)), 1), p = g.attributes.position; g.deleteAttribute('uv');
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) * (1 + .12 * noise(y * .7, seed)) + .1 * w * noise(y * .5, seed + 9)); p.setZ(i, p.getZ(i) * (1 + .12 * noise(y * .7, seed + 4)) + .1 * h * noise(y * .5, seed + 5)); }
  g.computeVertexNormals(); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new V3(0, 1, 0), B.clone().sub(A).normalize())); g.translate((A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2); return g;
}
export const move = (g, x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0) => g.applyMatrix4(new THREE.Matrix4().compose(new V3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), new V3(1, 1, 1)));
// collects geometry per material and makes one mesh of each; shade: dirt and moss near the ground
export function batch(E, group) {
  const by = {}; return {
    add(name, g, tint = '#6d6a64', { dirt = .5, low = 0, high = 1.6, vary = .3, wet } = {}) { const p = g.attributes.position, n = g.attributes.normal, c = new Float32Array(p.count * 3), a = new C(tint), m = new C(wet || '#2c3320'), k = new C(); for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), s = clamp((y - low) / high), v = 1 + vary * fbm(x * .7, y * .7, z * .7) * 1.6, g0 = clamp((1 - s) * .7 + Math.max(0, n.getY(i)) * .5 + noise(x * .5, y * .5, z * .5) * .5 - .15) * dirt; k.copy(a).lerp(m, g0).multiplyScalar(v * (.45 + .55 * s)); c.set([k.r, k.g, k.b], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.deleteAttribute('uv'); (by[name] ||= []).push(g.index ? g.toNonIndexed() : g); return g; },
    done(shadow = true) { for (const n in by) { const m = new THREE.Mesh(mergeGeometries(by[n]), E.mat(n, { vc: true })); m.castShadow = shadow; m.receiveShadow = true; group.add(m); } },
  };
}
// random places at least gap apart, ok(x, z) decides
export function spread(r, tries, gap, ok, R = 104, got = []) { const out = [], grid = new Map(), key = (a, b) => Math.floor(a / gap) + ',' + Math.floor(b / gap), put = p => { const k = key(p.x, p.z); (grid.get(k) || grid.set(k, []).get(k)).push(p); }; got.forEach(put);
  for (let i = 0; i < tries; i++) { const a = r() * 6.2832, d = Math.sqrt(r()) * R, x = Math.cos(a) * d, z = Math.sin(a) * d; if (!ok(x, z, d)) continue; let bad = false; for (let u = -1; u < 2 && !bad; u++) for (let v = -1; v < 2 && !bad; v++) for (const q of grid.get(key(x + u * gap, z + v * gap)) || []) if (Math.hypot(q.x - x, q.z - z) < gap) { bad = true; break; } if (bad) continue; const p = { x, z, d, ry: r() * 6.2832, s: .85 + r() * .35 }; put(p); out.push(p); } return out; }
// gives every place one of the names by weight: { name: [places] }
export const deal = (r, list, w) => { const sum = Object.values(w).reduce((a, b) => a + b), o = {}; for (const p of list) { let q = r() * sum; for (const n in w) if ((q -= w[n]) <= 0) { (o[n] ||= []).push(p); break; } } return o; };
// dark flowing water along a line, soft edges
export function brook(line, width, y = .07) {
  const N = 64, D = new Uint8Array(N * N * 4), hh = (x, z) => { let s = 0; for (const [a, b, c, k] of [[1, 2, 0, 1], [3, 1, 2, .6], [2, -3, 4, .5], [5, 4, 1, .3], [-6, 5, 3, .22]]) s += k * Math.sin((a * x + b * z) / N * 6.2832 + c); return s; };
  for (let i = 0; i < N * N; i++) { const x = i % N, z = Math.floor(i / N); D.set([128 + (hh(x + 1, z) - hh(x - 1, z)) * 60, 128 + (hh(x, z + 1) - hh(x, z - 1)) * 60, 255, 255], i * 4); }
  const nm = new THREE.DataTexture(D, N, N); nm.wrapS = nm.wrapT = THREE.RepeatWrapping; nm.magFilter = THREE.LinearFilter; nm.minFilter = THREE.LinearMipmapLinearFilter; nm.generateMipmaps = true; nm.anisotropy = 8; nm.needsUpdate = true;
  const p = new THREE.CatmullRomCurve3(line.map(q => new V3(q[0], 0, q[1]))).getSpacedPoints(120), pos = [], uv = [], col = [], idx = [], nor = [];
  p.forEach((q, i) => { const a = p[Math.max(0, i - 1)], b = p[Math.min(120, i + 1)], l = Math.hypot(b.x - a.x, b.z - a.z), nx = -(b.z - a.z) / l, nz = (b.x - a.x) / l; for (let j = 0; j < 5; j++) { const s = (j - 2) / 2, w = width * (1 + .35 * noise(i * .3, j > 2 ? 5 : 1)); pos.push(q.x + nx * s * w, y, q.z + nz * s * w); nor.push(0, 1, 0); uv.push(s * w * .22, i * .3); col.push(1, 1, 1, [0, .85, .96, .85, 0][j]); if (i && j) { const k = i * 5 + j; idx.push(k - 6, k - 5, k - 1, k - 5, k, k - 1); } } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4)); g.setIndex(idx);
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: '#0b0e0c', roughness: .12, metalness: 0, normalMap: nm, normalScale: new THREE.Vector2(.2, .2), envMapIntensity: 2.2, vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide })); m.receiveShadow = true; m.flow = t => nm.offset.set(Math.sin(t * .2) * .02, -t * .12); return m;
}
// free surface: f(u, v) -> [x, y, z], u closed when loop
export function sheet(nu, nv, f, { loop = false, flip = false } = {}) { const pos = [], id = [], w = nu + 1; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) pos.push(...f(loop && i === nu ? 0 : i / nu, j / nv)); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * w + i, b = a + w; flip ? id.push(a, b, a + 1, b, b + 1, a + 1) : id.push(a, a + 1, b, b, a + 1, b + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(id); return smooth(g); }
// moonlight falling through the crowns: list = [{ x, z, y, w, len }], dir = towards the moon. One draw.
export function shafts(list, dir, color = '#a9c0dc', power = .16) {
  const d = new V3(...dir).normalize(), c = [], q = [], id = []; list.forEach((s, i) => { for (const [u, v] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { c.push(s.x, s.y, s.z); q.push(u * s.w, v * s.len, u, v + i * 7); } const k = i * 4; id.push(k, k + 1, k + 2, k, k + 2, k + 3); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(c, 3)); g.setAttribute('q', new THREE.Float32BufferAttribute(q, 4)); g.setIndex(id);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { ax: { value: d }, col: { value: new C(color) }, pw: { value: power }, t: { value: 0 } },
    vertexShader: 'attribute vec4 q; uniform vec3 ax; varying vec2 w; varying float ds; varying float id; void main(){ vec3 sd = normalize(cross(ax, cameraPosition - position)); vec3 p = position + ax * q.y + sd * q.x * (1. - .35 * mod(q.w, 7.)); id = floor(q.w / 7. + .01); w = vec2(q.z, q.w - id * 7.); vec4 mv = viewMatrix * vec4(p, 1.); ds = -mv.z; gl_Position = projectionMatrix * mv; }',
    fragmentShader: 'varying vec2 w; varying float ds; varying float id; uniform vec3 col; uniform float pw, t; void main(){ float e = 1. - w.x * w.x; e *= e; float s = .62 + .38 * sin(w.x * 7. + id * 2.1 + t * .11) * sin(w.x * 3.1 - t * .07 + id); float a = pw * e * s * smoothstep(0., .22, w.y) * smoothstep(1., .55, w.y) * smoothstep(1.5, 9., ds) * exp(-ds * .021); gl_FragColor = vec4(col * a, 1.);\n#include <colorspace_fragment>\n}' })); m.frustumCulled = false; m.renderOrder = 5; return m;
}
// roots over the path: modelled upright (so the bark runs along them), then laid down. list = [{ x, z, ry, s }]
export function layRoots(E, group, list) { const O = new THREE.Object3D(); O.rotation.order = 'YXZ'; for (let v = 0; v < 3; v++) { const L = list.filter((_, i) => i % 3 === v), P = []; if (!L.length) continue; for (let i = 0; i <= 9; i++) { const t = i / 9 * 2 - 1; P.push([noise(i * .55, v * 9) * .9, t * 4.4, .06 + .16 * noise(i * .8, v * 5 + 3) - Math.abs(t) ** 5 * .55]); }
  const K = {}, tmp = new THREE.Group(), b = batch({ mat: () => K }, tmp); b.add('bark', tube(P, t => .27 - .17 * t, { seg: 34, ring: 9, rough: .15, seed: v * 7 }), '#5d5044', { low: -9, high: 1, dirt: .5, vary: .6 }); b.done(); const m = new THREE.InstancedMesh(tmp.children[0].geometry, E.mat('bark', { vc: true }), L.length);
  L.forEach((q, i) => { O.position.set(q.x, E.height(q.x, q.z), q.z); O.rotation.set(-Math.PI / 2, q.ry, 0); O.scale.setScalar(q.s); O.updateMatrix(); m.setMatrixAt(i, O.matrix); }); m.castShadow = m.receiveShadow = true; m.computeBoundingSphere(); group.add(m); } }
