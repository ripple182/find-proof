// Hollow Fields: an abandoned farm at orange-violet twilight. Scenery first, then the 30 anomalies.
import * as THREE from 'three';
import { mat, box, ball, rock, cone, cyl, torus, disc, group, at, rng, bake } from '../kit.js';

const PI = Math.PI, { sin, cos, abs, max, min } = Math;
const glow = (c, ei = .9) => mat(c, { emissive: c, ei });
const R = (o, x = 0, y = 0, z = 0) => (o.rotation.set(x, y, z), o);
const two = f => [f(-1), f(1)];
const many = (n, f) => Array.from({ length: n }, (_, i) => f(i, i / n * PI * 2));
const INK = '#20182c';

// ---------------------------------------------------------------- scenery
// Pumpkin made of ribs, base at y
const pumpkin = (w, h, c, x = 0, y = 0, z = 0, n = 7) => [
  ...many(n, (i, a) => R(ball(c, w * .5, h, w * .62, x + sin(a) * w * .24, y + h / 2, z + cos(a) * w * .24, 8), 0, a, 0)),
  R(cyl('#5d7a35', w * .05, w * .08, h * .3, x, y + h * 1.03, z, 5), 0, 0, .25)];
const crow = () => [ball('#2a2438', .38, .4, .7, 0, .3, 0, 6), ball('#2a2438', .34, .34, .34, 0, .58, .28, 6), R(cone('#f0a030', .08, .28, 0, .56, .55, 4), PI / 2), box('#2a2438', .24, .06, .45, 0, .3, -.45), ...two(i => ball('#fff3c0', .09, .09, .06, i * .1, .63, .43, 5))];

const dot = () => { const c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d'), g = x.createRadialGradient(16, 16, 2, 16, 16, 16); g.addColorStop(0, '#fff'); g.addColorStop(.35, '#fff'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(c); };
function sky() {
  const geo = new THREE.SphereGeometry(90, 28, 18), p = geo.attributes.position, col = new Float32Array(p.count * 3), c = new THREE.Color();
  const C = h => new THREE.Color(h), warm = C('#ffa25a'), rose = C('#b9707f'), mid = C('#76509a'), top = C('#352f6e');
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i) / 90, y = max(0, p.getY(i) / 90), z = p.getZ(i) / 90, s = max(0, -x * .55 - z * .83);
    c.copy(rose).lerp(warm, s * s); if (y < .4) c.lerp(mid, (y / .4) ** .8); else c.copy(mid).lerp(top, (y - .4) / .6);
    c.toArray(col, i * 3);
  }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const opt = { fog: false, depthWrite: false, depthTest: false, toneMapped: false }, g = new THREE.Group();
  const dome = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, ...opt }));
  const moon = new THREE.Mesh(new THREE.CircleGeometry(6, 28), new THREE.MeshBasicMaterial({ color: '#ffe9b0', ...opt })); moon.position.set(20, 30, -80); moon.lookAt(0, 0, 0);
  const r = rng(3), sp = new Float32Array(120 * 3); for (let i = 0; i < 120; i++) { const a = r() * PI * 2, e = .35 + r() * 1.1; sp.set([sin(a) * cos(e) * 88, sin(e) * 88, cos(a) * cos(e) * 88], i * 3); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(sp, 3));
  const stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: '#fff2d8', size: 2, sizeAttenuation: false, ...opt }));
  [dome, stars, moon].forEach((m, i) => { m.renderOrder = -10 + i; m.frustumCulled = false; g.add(m); });
  return g;
}

function buildScenery() {
  const r = rng(11), root = new THREE.Group(), colliders = [], boxes = [], cells = new Map();
  const rr = (a, b) => a + r() * (b - a);
  const put = (x, z, ry, s, ...ms) => {      // static pieces go into 16 regional chunks
    const k = min(3, max(0, (x + 80) / 40 | 0)) + '_' + min(3, max(0, (z + 80) / 40 | 0));
    if (!cells.has(k)) cells.set(k, new THREE.Group());
    cells.get(k).add(at(group(...ms.flat(9)), x, 0, z, ry, s));
  };
  const inst = (src, list) => {               // list of [x, z, scale, ry, tint]
    if (!list.length) return;
    const b = src.children[0], m = new THREE.InstancedMesh(b.geometry, b.material, list.length), o = new THREE.Object3D(), c = new THREE.Color();
    list.forEach(([x, z, s, ry, k], i) => { o.position.set(x, 0, z); o.rotation.set(0, ry, 0); o.scale.set(s, s, s); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c.setRGB(k, k * rr(.92, 1), k * .95)); });
    m.computeBoundingSphere(); root.add(m);
  };

  // ground
  const land = new THREE.Group();
  land.add(disc('#93803f', 140, 0, 0, 0, 48));
  many(60, () => { const a = r() * 6.28, d = Math.sqrt(r()) * 84; const m = disc(['#a08a45', '#84783c', '#9a7a44', '#8a8342'][r() * 4 | 0], rr(3, 9), sin(a) * d, .02 + r() * .015, cos(a) * d, 9); m.scale.z *= rr(.5, 1); m.rotation.y = r() * 3; land.add(m); });
  // paths: soft dark edge, light middle
  const lines = [[[0, 78], [-3, 60], [4, 44], [-3, 26], [2, 6], [-6, -14], [0, -34]], [[-3, 26], [-16, 23], [-34, 24], [-34, 14]], [[4, 44], [16, 37], [32, 33]], [[2, 6], [20, -4], [35, -12]], [[-6, -14], [-22, -22], [-36, -30]], [[-34, 0], [-32, -12], [-28, -26]]];
  const trail = [];
  for (const l of lines) { const cv = new THREE.CatmullRomCurve3(l.map(([x, z]) => new THREE.Vector3(x, 0, z))), n = cv.getLength() / 1.1 | 0; for (let i = 0; i <= n; i++) { const p = cv.getPoint(i / n); trail.push(p); land.add(disc('#8d6a42', 3.05 + r() * .06, p.x, .045, p.z, 14), disc('#c69a62', 2.45 + r() * .06, p.x, .06, p.z, 14)); } }
  const onPath = (x, z, d = 3.6) => trail.some(p => (p.x - x) ** 2 + (p.z - z) ** 2 < d * d);
  land.add(disc('#b08a58', 11, -33, .035, 24, 14), disc('#7a5a3a', 15, 28, .035, 51, 16));
  root.add(bake(land));

  // corn: walls with lanes between them
  const stalk = (() => { const g = group(cyl('#8f9a48', .06, .1, 4.2, 0, 2.1, 0, 4), cone('#dcb45c', .16, .9, 0, 4.5, 0, 4), R(cone('#f2c23e', .16, .85, .2, 2.3, .05, 4), 0, 0, -.35));
    [[.7, 0], [1.4, 2.2], [2.1, 4.3], [2.8, 1.1], [3.4, 3.3]].forEach(([y, a], i) => { const l = cone(i % 2 ? '#7f9440' : '#a3a04a', .17, 1.7, 0, .75, 0, 3); l.scale.z = .06; const h = group(R(l, 0, 0, 0)); h.position.y = y; h.rotation.set(0, a, -.85); g.add(h); }); return bake(g); })();
  const row = (x, z, w, d) => { boxes.push({ x, z, w, d }); const L = max(w, d), n = L / .85 | 0, out = [];
    for (let i = 0; i <= n; i++) for (const s of [-.55, .55]) { const k = -L / 2 + i * L / n + s * .4; out.push([x + (w > d ? k : s) + rr(-.15, .15), z + (w > d ? s : k) + rr(-.15, .15), rr(.88, 1.12), r() * 6.28, rr(.8, 1.1)]); } return out; };
  const field = rows => inst(stalk, rows.flatMap(a => row(...a)));
  field([[-16, 38, 2, 10], [-16, 53, 2, 8], [-24, 50, 2, 16], [-32, 40, 2, 12], [-32, 57, 2, 8], [-40, 51, 2, 18], [-48, 38, 2, 10], [-48, 52, 2, 9], [-56, 41, 2, 16]]);
  field([[45, -36, 34, 2], [36, -44, 16, 2], [57, -44, 10, 2], [42, -52, 26, 2], [32, -60, 14, 2]]);
  field([[-46, -50, 16, 2], [-30, -50, 6, 2], [-40, -58, 22, 2], [-32, -66, 14, 2]]);
  field([[54, 6, 2, 16], [54, 30, 2, 14], [62, 14, 2, 18], [62, 34, 2, 8], [70, 4, 2, 14]]);
  field([[-62, -16, 2, 14], [-62, 14, 2, 18], [-70, -4, 2, 20]]);
  // outer wall of tall corn, hedge trees and hills
  const ringA = [], ringB = [];
  for (const [d, n] of [[82.5, 250], [85.5, 210], [89, 190]]) for (let i = 0; i < n; i++) { const a = i / n * PI * 2 + rr(0, .012), x = sin(a) * d, z = cos(a) * d; if ((x * x + (z - 76) ** 2) > 90) (x < 0 ? ringA : ringB).push([x, z, rr(1.25, 1.7), r() * 6.28, rr(.62, .88)]); }
  inst(stalk, ringA); inst(stalk, ringB);
  const far = new THREE.Group();
  many(26, (i, a) => far.add(ball(['#6d5273', '#7a5a70', '#5f4a70'][i % 3], rr(34, 52), rr(16, 34), 34, sin(a) * 124, 0, cos(a) * 124, 8)));
  many(64, (i, a) => { const d = rr(95, 106), x = sin(a) * d, z = cos(a) * d, h = rr(9, 17); far.add(...i % 3 ? [cyl('#5a4456', .5, .8, h * .5, x, h * .25, z, 5), ...[[0, .62, .62], [.24, .42, .5], [-.22, .45, .46]].map(([k, y, s], j) => rock(['#6a6a48', '#75603f', '#5c5a4c'][(i + j) % 3], h * s, h * s * .95, h * s, x + z / d * k * h, h * y, z - x / d * k * h))] : [ cone('#4f5348', h * .2, h * 1.35, x, h * .6, z, 6)]); });
  root.add(bake(far));

  // red barn you can walk through (-34, 8), 18 wide, 16 deep
  const red = '#b8402f', red2 = '#a03528', cream = '#f0dfbd', wood = '#7d5836';
  put(-34, 8, 0, 1,
    two(i => [box(red, .6, 8, 16, i * 8.7, 4, 0), many(7, k => box(red2, .75, 6.8, .3, i * 8.7, 3.4, -6 + k * 2)), box(cream, .8, .5, 16.2, i * 8.7, .4, 0), R(box('#574a5e', 7.6, .5, 18, i * 6.4, 10, 0), 0, 0, -i * .72), R(box('#665670', 5.2, .5, 18, i * 2.2, 13.2, 0), 0, 0, -i * .32)]),
    two(k => { const z = k * 7.7; return [two(i => [box(red, 5.6, 8, .6, i * 6.1, 4, z), box(cream, .5, 8, .8, i * 3.4, 4, z), R(box(cream, .35, 7, .75, i * 6.1, 4, z), 0, 0, i * .62)]), box(red, 14.5, 3, .6, 0, 8.7, z), box(red, 9.4, 3, .6, 0, 11.3, z), box(cream, 7.2, .5, .85, 0, 7.4, z), box(cream, 3, 3, .7, 0, 10.6, z), box('#ffcf70', 2.3, 2.3, .85, 0, 10.6, z), box(cream, .25, 2.4, .95, 0, 10.6, z), box(cream, 2.4, .25, .95, 0, 10.6, z)]; }),
    disc('#8a6a3c', 8.4, 0, .07, 0, 8), many(5, i => R(cyl('#e0b850', 1.1, 1.1, 1.8, -6.6, 1.1 + (i > 2 ? 2 : 0), -5 + (i % 3) * 2.3 + (i > 2 ? 1.1 : 0), 10), 0, 0, PI / 2)), many(3, i => box('#d8ac48', 2.4, 1.3, 1.6, 6.6, .65 + i * 1.3, -4 + i * .3)), R(box(wood, .25, 5, .25, 7.6, 2.4, 3), 0, 0, -.2), R(box(wood, .25, 5, .25, 7.6, 2.4, 4.4), 0, 0, -.2));
  two(i => boxes.push({ x: -34 + i * 8.7, z: 8, w: .8, d: 16 })); two(i => two(k => boxes.push({ x: -34 + i * 6.1, z: 8 + k * 7.7, w: 5.8, d: .8 })));
  boxes.push({ x: -40.6, z: 5.3, w: 2.4, d: 8 }, { x: -27.4, z: 4, w: 2.6, d: 2.4 });
  // silo
  put(-50, 2, 0, 1, cyl('#c9b7a6', 4, 4, 17, 0, 8.5, 0, 14), many(5, i => cyl('#8d7a80', 4.12, 4.12, .4, 0, 2 + i * 3.4, 0, 14)), ball('#a5563f', 8.4, 6.5, 8.4, 0, 17, 0, 12), many(12, i => box('#5b4a55', 1.2, .15, .2, 0, 1 + i * 1.3, 4.2)), two(i => box('#5b4a55', .15, 16, .15, i * .6, 8, 4.2)));
  colliders.push({ x: -50, z: 2, r: 4.4 });
  // windmill
  put(38, 24, 0, 1, two(i => two(k => R(cyl(wood, .22, .34, 19, i * 1.7, 9.2, k * 1.7, 5), -k * .115, 0, i * .115))), many(5, i => { const w = 5.2 - i * .85, y = 2 + i * 3.4; return [two(k => box('#92683f', w, .25, .2, 0, y, k * w / 2)), two(k => box('#92683f', .2, .25, w, k * w / 2, y, 0))]; }), cyl('#7f6a86', 1.1, 1.1, 1.6, 0, 19, 0, 8), cone('#a5563f', 1.6, 1.4, 0, 20.4, 0, 8), many(3, i => ball('#9b8a7c', 1.6, .8, 1.6, 3.4 * cos(i * 2 + 1), .3, 3.4 * sin(i * 2 + 1), 6)));
  colliders.push({ x: 38, z: 24, r: 3.2, low: true });
  const rotor = at(bake(group(ball('#d9883a', 1.3, 1.3, 1, 0, 0, 0, 8), torus('#b98a5a', 3.4, .12), ...many(8, (i, a) => { const g = group(R(box(i % 2 ? '#f0dfbd' : '#d86b4a', 1.7, 4.6, .15, 0, 4.1, 0), 0, .35, 0), box(wood, .2, 6, .2, 0, 3, -.1)); g.rotation.z = a; return g; }))), 38, 19, 25.7);
  root.add(rotor);
  // scarecrow hill
  const scare = (c, hat, lean) => { const g = group(cyl(wood, .12, .15, 3.6, 0, 1.8, 0, 5), box(wood, 3.4, .16, .16, 0, 2.6, 0), box(c, 1.2, 1.5, .7, 0, 2.2, 0), ...two(i => [box(c, 1, .45, .45, i * 1, 2.6, 0), cone('#e8c65a', .3, .5, i * 1.7, 2.6, 0, 5)]).flat(), ball('#dcbf8f', 1, 1, 1, 0, 3.5, 0, 8), cyl(hat, .95, .95, .12, 0, 3.95, 0, 9), cone(hat, .55, 1, 0, 4.4, 0, 7), ...two(i => ball(INK, .2, .24, .12, i * .22, 3.55, .46, 6))); g.rotation.z = lean; return g; };
  put(46, -17, 0, 1, ball('#8f8a42', 21, 9, 18, 0, 0, 0, 14), ball('#a1964a', 13, 9.6, 11, 1, .3, 0, 12), at(scare('#6a7fc2', '#5a3a2a', .06), 0, 4.8, 0, -.8, 1.6), at(scare('#c25a4a', '#6b5a3a', -.12), -5.4, 3, 3.4, -.9), at(scare('#6fa35a', '#4a3a5a', .14), 5.4, 3, 3.2, -.3), at(scare('#c99a3a', '#7a3a3a', .1), -4.6, 3.1, -3.6, -1.9), many(16, i => cone('#d9b04e', .18, 1.4, 9.4 * cos(i * .39), 1, 8.2 * sin(i * .39), 4)));
  colliders.push({ x: 46, z: -17, r: 9 });
  // pumpkin patch with one giant
  put(30, 51, .4, 1, pumpkin(7, 4.8, '#e0762a', 0, -.2, 0, 9), R(cone('#5d7a35', .5, 2, .3, 5.6, 0, 5), 0, 0, -.5), many(4, i => R(ball('#6d8a3c', 2.4, .2, 1.8, 3.6 * cos(i * 1.6), .5, 3.6 * sin(i * 1.6), 6), .3, i, 0)));
  colliders.push({ x: 30, z: 51, r: 3.7 });
  for (let i = 0; i < 46; i++) { const x = rr(15, 43), z = rr(40, 61), w = rr(.7, 2.1); if (Math.hypot(x - 30, z - 51) < 5.5 || onPath(x, z)) continue; put(x, z, r() * 6, 1, pumpkin(w, w * rr(.65, .95), ['#e8862f', '#d96a28', '#f0a040', '#c9d08a'][r() * 4 | 0], 0, -.05, 0, 6), R(torus('#5f7d38', w * .8, .06, w * .7, 0, 0, PI), 0, r() * 3, 0), R(ball('#6d8a3c', w * .6, .08, w * .5, -w * .6, .2, .2, 5), .2, 0, .2)); if (w > 1.6) colliders.push({ x, z, r: w * .5 }); }
  // crop circle
  const wheat = bake(group(...many(5, (i, a) => R(cone(i % 2 ? '#e2b858' : '#cf9f48', .07, 1.5, sin(a) * .22, .72, cos(a) * .22, 3), cos(a) * .16, 0, -sin(a) * .16)), ...many(2, (i, a) => cone('#f2cf72', .1, .5, sin(a) * .2, 1.45, cos(a) * .2, 3))));
  const crop = [], CZ = -49, crops = new THREE.Group();
  for (let i = 0; i < 1500; i++) { const a = r() * 6.283, d = i < 800 ? rr(15, 21) : i < 1150 ? rr(6.4, 8) : rr(10.8, 12), x = sin(a) * d, z = CZ + cos(a) * d; if (Math.hypot(x, z) > 80 || onPath(x, z, 3.4) || (d < 14 && abs(sin(a * 2)) < .3)) continue; crop.push([x, z, rr(.8, 1.25), r() * 6, rr(.85, 1.1)]); }
  for (let i = 0; i < 420; i++) { const x = rr(-26, -12), z = rr(-12, -1); if (!onPath(x, z)) crop.push([x, z, rr(.8, 1.2), r() * 6, rr(.8, 1.05)]); }
  inst(wheat, crop);
  crops.add(disc('#d6ac55', 14.8, 0, .07, CZ, 32), disc('#b98d42', 10.4, 0, .085, CZ, 32), disc('#dcb560', 6, 0, .1, CZ, 28), ...many(4, (i, a) => disc('#e6c672', 2.4, sin(a) * 9.3, .115, CZ + cos(a) * 9.3, 18)));
  root.add(bake(crops));
  const lines2 = glow('#a8ffd0', .8), ring = bake(group(...[5.6, 13.4].map(d => { const g = torus(lines2, d, d * .012, 0, .12, CZ); return R(g, PI / 2); }), ...many(4, (i, a) => R(torus(lines2, 1.9, .06, sin(a) * 9.3, .14, CZ + cos(a) * 9.3), PI / 2)))); root.add(ring);
  // old tractor stuck in the ground
  put(-43, -36, .7, 1.25, box('#4f8a57', 1.8, 1.4, 3.4, 0, 2, .9), box('#3f7048', 2, .2, 3.5, 0, 2.75, .9), box('#f0c84a', 1.5, 1, .2, 0, 2, 2.65), two(i => [R(cyl('#3a3340', 1.7, 1.7, .8, i * 1.6, 1.5, -1.3, 12), 0, 0, PI / 2), R(cyl('#e0b43e', .8, .8, .9, i * 1.6, 1.5, -1.3, 8), 0, 0, PI / 2), R(cyl('#3a3340', .9, .9, .6, i * 1.3, .7, 2, 10), 0, 0, PI / 2), R(cyl('#e0b43e', .4, .4, .7, i * 1.3, .7, 2, 7), 0, 0, PI / 2), box('#3f7048', .15, 2.4, .15, i * .9, 3.7, -1.8), box('#3f7048', .15, 2.4, .15, i * .9, 3.7, -.2)]), box('#4f8a57', 2.4, .2, 2.4, 0, 4.9, -1), cyl('#6a5560', .12, .15, 1.6, .5, 3.5, 1.4, 6), box('#6b4a3a', 1.2, .3, 1, 0, 2.6, -1.3));
  colliders.push({ x: -43, z: -36, r: 3.4 });
  // well
  put(17, 9, .3, 1, many(12, (i, a) => rock(i % 2 ? '#a89a9c' : '#93858f', 1.2, 1.5, .9, sin(a) * 1.8, .6, cos(a) * 1.8)), disc('#2d2a4a', 1.7, 0, 1, 0, 12), two(i => box(wood, .28, 4, .28, i * 1.9, 2.4, 0)), two(i => R(box('#a5563f', 5, .2, 1.7, 0, 4.7, i * .7), i * .65, 0, 0)), R(cyl(wood, .16, .16, 3.8, 0, 3.4, 0, 6), 0, 0, PI / 2), cyl('#d8c090', .04, .04, 1.2, 0, 2.8, 0, 4), cyl('#8a6844', .42, .34, .6, 0, 2, 0, 8));
  colliders.push({ x: 17, z: 9, r: 2.5 });
  // crooked tree full of crows
  const limb = (x, y, z, len, th, rx, rz, d) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.set(rx, 0, rz); g.add(cyl('#6a4d5a', th * .6, th, len, 0, len / 2, 0, 6)); if (d) for (const [a, b, h] of [[.5, .6, .95], [-.4, -.75, .9], [.3, -.2, .7]]) g.add(limb(0, len * h, 0, len * .62, th * .55, a, b, d - 1)); return g; };
  put(20, -22, 0, 1, limb(0, 0, 0, 5.5, .95, 0, .12, 2), many(5, (i, a) => R(cone('#6a4d5a', .4, 2.4, sin(a), .3, cos(a), 5), cos(a) * 1.1, 0, -sin(a) * 1.1)), [[-2.6, 9.6, .4], [2.2, 9, 1.4], [.4, 6.2, .5]].map(([x, y, z], i) => at(group(...crow()), x, y, z, i, 1.2)));
  colliders.push({ x: 20, z: -22, r: 1.4 });
  // outhouse, bales, crates, wagon wheel
  put(-20, -34, .5, 1, box('#94704e', 3, 5, 3, 0, 2.5, 0), R(box('#6b5670', 3.8, .3, 3.8, 0, 5.2, 0), .15, 0, 0), box('#b08a5e', 1.9, 3.8, .2, 0, 2.1, 1.5), box('#ffcf70', .7, .7, .25, 0, 3.2, 1.55)); colliders.push({ x: -20, z: -34, r: 2.3 });
  for (const [x, z, a, k] of [[-20, 16, .4, 0], [-18, 28.5, 1, 1], [12, 24, .2, 0], [24, 18, 1.2, 1], [-50, -24, .3, 0], [-54, -30, 1.1, 0], [34, 2, .5, 0], [31, 5, 1.4, 1], [10, -14, 1, 0], [-8, 44, .7, 0], [46, 40, .4, 1], [-12, -70, .8, 0], [16, -70, .2, 0]]) {
    put(x, z, a, 1, k ? [box('#ddb14c', 2.6, 1.5, 1.7, 0, .75, 0), box('#cfa040', 2.4, 1.4, 1.7, .2, 2.15, .1), two(i => box('#7a5a8a', .1, 1.56, 1.76, i * .7, .76, 0))] : [R(cyl('#dfb550', 1.5, 1.5, 2, 0, 1.45, 0, 14), 0, 0, PI / 2), two(i => [R(torus('#b88a38', 1, .08, i * 1.02, 1.45, 0), 0, PI / 2, 0), R(torus('#b88a38', .5, .07, i * 1.02, 1.45, 0), 0, PI / 2, 0)])]); colliders.push({ x, z, r: 1.7 }); }
  // fences with crows
  const fence = (x, z, n, along) => { put(x, z, along ? PI / 2 : 0, 1, many(n + 1, i => R(box('#a07a54', .3, 2 + r() * .4, .3, (i - n / 2) * 3, 1, 0), 0, 0, rr(-.08, .08))), many(n, i => [.8, 1.5].map(y => r() < .14 ? null : R(box('#b48c62', 3.1, .22, .14, (i - n / 2 + .5) * 3, y, .1), 0, 0, rr(-.06, .06)))), many(n, i => r() < .4 ? at(group(...crow()), (i - n / 2) * 3, 2.1, 0, rr(-1, 1)) : null)); boxes.push(along ? { x, z, w: .5, d: n * 3 } : { x, z, w: n * 3, d: .5 }); };
  fence(14, 57, 3, 1); fence(27, 62, 6, 0); fence(43, 53, 4, 1); fence(-12, 14, 3, 1); fence(-44, 26, 3, 0); fence(8, -26, 2, 0); fence(28, 12, 3, 0); fence(-56, -8, 3, 1); fence(-24, -44, 3, 0); fence(60, -28, 4, 0);
  // small things everywhere
  const tuft = bake(group(...many(4, (i, a) => R(cone(i % 2 ? '#a9a24a' : '#8c9444', .1, rr(.6, 1.1), sin(a) * .16, .4, cos(a) * .16, 3), cos(a) * .35, 0, -sin(a) * .35)))), tufts = [[], [], [], []];
  for (let i = 0; i < 1500; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 81, x = sin(a) * d, z = cos(a) * d; if (!onPath(x, z, 2.7)) tufts[(x > 0) + 2 * (z > 0)].push([x, z, rr(.7, 1.6), r() * 6, rr(.8, 1.15)]); }
  tufts.forEach(l => inst(tuft, l));
  for (let i = 0; i < 230; i++) {
    const a = r() * 6.283, d = Math.sqrt(r()) * 78, x = sin(a) * d, z = cos(a) * d, k = i % 5; if (onPath(x, z, 2.6)) continue;
    put(x, z, r() * 6, rr(.7, 1.3), k === 0 ? rock('#a08f98', rr(.4, 1.1), rr(.3, .7), .7, 0, .15, 0) : k === 1 ? [cyl('#f0e0c8', .07, .1, .35, 0, .17, 0, 5), ball('#c26a8a', .5, .3, .5, 0, .4, 0, 6)] : k === 2 ? [0, 1, 2].map(j => [cyl('#7f8c44', .03, .03, .7, j * .35, .35, (j % 2) * .3, 3), ball(['#b48cf0', '#ffb04a', '#f5f0dc'][i % 3], .24, .16, .24, j * .35, .72, (j % 2) * .3, 5)]) : k === 3 ? [R(ball('#f2c23e', .24, .24, .8, 0, .14, 0, 6), 0, 1, 0), R(cone('#a3a04a', .16, .6, .3, .1, -.2, 3), PI / 2, 1, 0)] : [disc('#7a5c38', .9, 0, .07, 0, 7), many(3, j => ball('#8d6a42', .4, .24, .4, j * .4 - .4, .08, j % 2 * .3, 5))]);
  }
  cells.forEach(g => root.add(bake(g)));

  // moving: crows in the sky, fireflies
  const flock = many(5, i => { const c = bake(group(ball('#2a2438', .5, .4, 1.3, 0, 0, 0, 6), ...two(k => R(box('#332c46', 1.6, .08, .7, k * .9, .1, 0), 0, k * .25, 0)))); c.userData.a = i * 1.27; root.add(c); return c; });
  const N = 110, fp = new Float32Array(N * 3); for (let i = 0; i < N; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 74; fp.set([sin(a) * d, rr(.7, 4), cos(a) * d], i * 3); }
  const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.BufferAttribute(fp, 3));
  const flies = new THREE.Points(fg, new THREE.PointsMaterial({ color: '#ffe27a', size: .3, map: dot(), transparent: true, depthWrite: false })); root.add(flies);
  const dome = sky(); root.add(dome);
  return { group: root, colliders, boxes, update(dt, t, p) {
    rotor.rotation.z = -t * .7; ring.position.y = sin(t * 1.4) * .04;
    flies.position.set(sin(t * .3) * 2, sin(t * .7) * .5, cos(t * .23) * 2);
    for (const c of flock) { const a = t * .16 + c.userData.a; c.position.set(sin(a) * 26 - 6, 17 + sin(a * 3) * 2, cos(a) * 22 - 14); c.rotation.set(0, a + PI / 2, .25); c.scale.x = .75 + abs(sin(t * 5 + c.userData.a)) * .4; }
    if (p) dome.position.copy(p);
  } };
}

// ---------------------------------------------------------------- anomaly helpers
const cache = new Map();
const part = (key, f) => { if (!cache.has(key)) cache.set(key, bake(group(...[f()].flat(9)))); return cache.get(key).clone(); };
// parts: { name: [x, y, z, () => meshes, parentName] }. anim(P, time, walk 0..1, near 0..1, dt)
const A = (rarity, kind, id, name, move, speed, height, blurb, parts, anim) => ({
  id: 'fields-' + id, name, rarity, kind, move, speed, height, blurb,
  build() {
    const g = new THREE.Group(), root = new THREE.Group(), P = { root, k: 0 }, ph = Math.random() * 20; g.add(root); let w = 0;
    for (const n in parts) { const [x, y, z, f, par] = parts[n], o = part(id + '/' + n, f); o.position.set(x, y, z); (P[par] || root).add(o); P[n] = o; }
    return { group: g, update(dt, t, s) { w += ((s && s.moving ? 1 : 0) - w) * min(1, dt * 5); anim(P, t + ph, w, (s && s.near) || 0, dt); } };
  } });
const eyes = (y, z, gap, s = .3, white = '#fffaf0') => two(i => [ball(white, s, s * 1.12, s * .6, i * gap, y, z, 8), ball(INK, s * .52, s * .62, s * .3, i * gap * .9, y, z + s * .24, 7)]);
const smile = (y, z, w = .2, c = INK) => R(torus(c, w, w * .2, 0, y, z, PI), 0, 0, PI);
// two leg sets that shuffle in turn (a, b have their origin on the ground)
const shuffle = (a, b, t, w, s = .3, f = 9) => { const k = sin(t * f), q = cos(t * f); a.position.z = k * s * w; b.position.z = -k * s * w; a.position.y = max(0, q) * s * w; b.position.y = max(0, -q) * s * w; };

const anomalies = [
  A('common', 'creature', 'howdy-crow', 'Howdy Hopper', 'wander', 2.2, 3.7, 'Hired to scare birds. Now he just says howdy to everyone.', {
    body: [0, 0, 0, () => [cyl('#7d5836', .1, .13, 1.3, 0, .65, 0, 6), box('#4f86d6', 1.15, 1.15, .75, 0, 1.75, 0), box('#f0c84a', .4, .4, .1, .25, 1.6, .37), box('#d8583f', .34, .34, .1, -.3, 1.95, .37), many(8, (i, a) => R(cone('#ecc95a', .13, .6, sin(a) * .42, 1.1, cos(a) * .28, 4), PI + cos(a) * .2, 0, 0))]],
    head: [0, 2.35, 0, () => [ball('#e6c795', 1.05, .95, .95, 0, .38, 0, 10), eyes(.45, .4, .23, .3), smile(.3, .47, .2, '#8a4a3a'), R(cone('#f08a3a', .09, .4, 0, .34, .6, 5), PI / 2), cyl('#7a4a34', .95, .95, .1, 0, .75, 0, 10), cone('#7a4a34', .5, .75, 0, 1.05, 0, 8), box('#d8583f', .85, .14, .85, 0, .85, 0), many(5, i => R(cone('#ecc95a', .1, .4, (i - 2) * .2, .02, .1, 4), PI))]],
    armL: [-.5, 2.15, 0, () => [box('#4f86d6', .95, .42, .42, -.45, 0, 0), many(3, i => R(cone('#ecc95a', .1, .6, -1.1, (i - 1) * .13, 0, 4), 0, 0, PI / 2 + (i - 1) * -.35))]],
    armR: [.5, 2.15, 0, () => [box('#4f86d6', .95, .42, .42, .45, 0, 0), many(3, i => R(cone('#ecc95a', .1, .6, 1.1, (i - 1) * .13, 0, 4), 0, 0, -PI / 2 + (i - 1) * .35))]],
  }, (P, t, w, n) => { P.root.position.y = abs(sin(t * 6)) * .45 * w; P.root.rotation.z = sin(t * 1.6) * .05; P.head.rotation.z = sin(t * 1.3) * .12; P.armL.rotation.z = sin(t * 1.6) * .1 + .1; P.armR.rotation.z = .5 + n * .3 + sin(t * (4 + n * 4)) * .35; }),

  A('common', 'creature', 'pumpkin-tot', 'Pumpkin Tot', 'wander', 2.4, 1.8, 'Learned to walk last Tuesday. Falls over on Wednesdays.', {
    body: [0, .35, 0, () => [pumpkin(1.7, 1.15, '#f0812c'), eyes(.68, .8, .34, .36), two(i => ball('#ff9f7a', .24, .14, .1, i * .56, .45, .74, 6)), box(INK, .3, .1, .1, 0, .42, .88), box('#fffaf0', .1, .12, .12, .06, .4, .9), R(ball('#7fae48', .7, .1, .4, .35, 1.25, 0, 6), 0, 0, .4), R(torus('#5d7a35', .16, .04, -.2, 1.35, 0, 4.5), 0, 0, 1)]],
    legL: [-.32, .4, 0, () => [cyl('#5d7a35', .09, .09, .35, 0, -.16, 0, 5), ball('#7a4a9a', .34, .22, .5, 0, -.3, .07, 6)]],
    legR: [.32, .4, 0, () => [cyl('#5d7a35', .09, .09, .35, 0, -.16, 0, 5), ball('#7a4a9a', .34, .22, .5, 0, -.3, .07, 6)]],
  }, (P, t, w, n) => { const k = sin(t * 9); P.legL.rotation.x = k * .8 * w; P.legR.rotation.x = -k * .8 * w; P.body.rotation.z = k * .14 * w + sin(t * 1.7) * .06; P.body.position.y = .35 + abs(k) * .08 * w + n * abs(sin(t * 7)) * .12; }),

  A('common', 'creature', 'centi-hen', 'Centi-Hen', 'wander', 2.6, 2.3, 'Ten legs, one egg a week. She is still doing the maths.', {
    body: [0, 0, 0, () => [many(4, i => ball(i % 2 ? '#fbeed2' : '#eacb98', 1.15, 1.1, 1.05, 0, 1.15 + (i === 0 ? .08 : 0), -1.25 + i * .75, 8)), two(k => [R(ball('#c98a4a', .25, .6, 1.2, k * .56, 1.25, -.7, 7), 0, 0, k * .2), R(ball('#c98a4a', .25, .6, 1.2, k * .56, 1.25, .55, 7), 0, 0, k * .2)]), many(5, i => R(cone(i % 2 ? '#c98a4a' : '#8a4a3a', .2, 1.1, (i - 2) * .16, 1.75, -1.75, 4), -.6, 0, (i - 2) * -.25))]],
    head: [0, 1.4, 1.2, () => [R(cyl('#fbeed2', .3, .45, .8, 0, .15, .1, 8), .3), ball('#fbeed2', .72, .7, .7, 0, .55, .25, 8), eyes(.62, .5, .2, .26), R(cone('#f0a030', .13, .4, 0, .46, .75, 4), PI / 2), many(3, i => ball('#e0402f', .14, .3, .22, 0, .95 - i * .04, .4 - i * .2, 6)), ball('#e0402f', .14, .26, .12, 0, .24, .6, 6)]],
    legsA: [0, 0, 0, () => many(5, i => { const s = i % 2 ? 1 : -1, z = -1.4 + i * .7; return [cyl('#f0a030', .06, .06, .75, s * .32, .4, z, 5), box('#f0a030', .3, .08, .4, s * .32, .05, z + .08)]; })],
    legsB: [0, 0, 0, () => many(5, i => { const s = i % 2 ? -1 : 1, z = -1.4 + i * .7; return [cyl('#e08a28', .06, .06, .75, s * .32, .4, z, 5), box('#e08a28', .3, .08, .4, s * .32, .05, z + .08)]; })],
  }, (P, t, w, n) => { shuffle(P.legsA, P.legsB, t, w, .24, 12); P.body.rotation.z = sin(t * 5) * .04 * (w + .4); P.head.position.z = 1.2 + max(0, sin(t * 6)) * .2 * (w + .3); P.head.rotation.y = sin(t * .9) * .5 * (1 - n); P.head.rotation.x = n * -.2; }),

  A('common', 'thing', 'hay-roller', 'Dizzy Hay Bale', 'wander', 2.6, 2.3, 'Rolls everywhere. Regrets it every time.', {
    roll: [0, 1.15, 0, () => [R(cyl('#e8bd52', 1.15, 1.15, 1.9, 0, 0, 0, 16), 0, 0, PI / 2), two(i => [1, .68, .34].map(q => R(torus('#b98a34', q, .06, i * .96, 0, 0), 0, PI / 2, 0))), two(i => R(torus('#d8583f', 1.17, .05, i * .72, 0, 0), 0, PI / 2, 0)), eyes(.25, 1.08, .32, .48), two(i => R(torus('#8a5a2a', .1, .03, i * .3, .27, 1.36, 5), 0, 0, i)), ball(INK, .34, .22, .14, 0, -.28, 1.12, 8), many(14, i => R(cone('#f4d778', .06, .5, rr2(i) * .8, sin(i * 2.4) * 1.18, cos(i * 2.4) * 1.18, 3), i * -2.4 + 2, 0, rr2(i + 5) * .5))]],
  }, (P, t, w, n, dt) => { P.k = w > .3 ? P.k + dt * 2.3 * w : P.k + (Math.round(P.k / 6.2832) * 6.2832 - P.k) * min(1, dt * 3); P.roll.rotation.x = P.k + sin(t * 1.8) * .16 * (1 - w); P.roll.rotation.z = n * sin(t * 9) * .05; }),

  A('common', 'monster', 'fork-stork', 'Fork Stork', 'wander', 2, 3.6, 'Stands on three legs because four would be a rake.', {
    body: [0, 0, 0, () => [[-1, 0, 1].map(i => [cyl('#a3a9c8', .11, .06, 1.1, i * .42, .55, 0, 6)]), box('#8a8fa8', 1.02, .14, .16, 0, 1.12, 0), cyl('#b07a44', .14, .14, 1.7, 0, 1.95, 0, 6), ball('#e8bd52', .95, .75, .85, 0, 1.4, -.05, 7), many(6, i => R(cone('#f4d778', .09, .6, (i - 2.5) * .15, 1.4, -.5, 4), -1.9, 0, 0))]],
    head: [0, 2.8, 0, () => [ball('#c58d52', .72, .72, .72, 0, .3, 0, 9), eyes(.4, .27, .2, .34), R(cone('#e0503f', .15, 1.3, 0, .2, .9, 5), PI / 2 + .12), many(3, i => R(cone('#d8583f', .07, .45, (i - 1) * .14, .75, -.08, 4), -.3, 0, (1 - i) * .4))]],
    wingL: [-.35, 1.65, 0, () => [R(ball('#d8583f', .9, .5, .2, -.35, -.1, 0, 7), 0, 0, .4), many(4, i => R(ball('#d8583f', .5, .16, .16, -.75, -.42 + i * .16, 0, 5), 0, 0, .5 - i * .25))]],
    wingR: [.35, 1.65, 0, () => [R(ball('#d8583f', .9, .5, .2, .35, -.1, 0, 7), 0, 0, -.4), many(4, i => R(ball('#d8583f', .5, .16, .16, .75, -.42 + i * .16, 0, 5), 0, 0, -.5 + i * .25))]],
  }, (P, t, w, n) => { const f = sin(t * 8); P.root.position.y = max(0, f) * .4 * w; P.root.rotation.z = sin(t * 4) * .13 * w; P.wingL.rotation.z = -.1 - (w * .5 + n * .4 + .1) * f; P.wingR.rotation.z = .1 + (w * .5 + n * .4 + .1) * f; P.head.rotation.x = max(0, sin(t * 1.4)) * .5; P.head.rotation.y = sin(t * .7) * .5 * (1 - n); }),

  A('common', 'creature', 'corn-popper', 'Corn Popper', 'wander', 2.2, 2.3, 'Gets excited and pops. Smells amazing.', {
    body: [0, 0, 0, () => [ball('#ffd23c', .95, 1.75, .95, 0, 1.1, 0, 10), many(5, k => many(9, (i, a) => sin(a) * .0 + cos(a) < .55 || k > 3 || k < 1 ? ball('#ffe27a', .2, .22, .2, sin(a + k * .35) * .46 * sin(.6 + k * .5), .55 + k * .3, cos(a + k * .35) * .46 * sin(.6 + k * .5), 5) : null)), many(5, (i, a) => R(ball('#7fae48', .7, 1, .16, sin(a + .63) * .52, .5, cos(a + .63) * .52, 7), .28, a + .63, 0)), eyes(1.45, .42, .2, .34), ball(INK, .26, .22, .1, 0, 1.12, .48, 7), two(i => ball('#5d7a35', .34, .2, .5, i * .26, .1, .1, 6))]],
    hair: [0, 1.95, 0, () => many(6, (i, a) => [ball('#fff6dc', .32, .3, .32, sin(a) * .26, .05, cos(a) * .26, 6), ball('#ffe9b0', .24, .24, .24, sin(a + .5) * .16, .22, cos(a + .5) * .16, 5)])],
    p1: [0, 2, 0, () => [ball('#fff6dc', .24, .22, .24, 0, 0, 0, 6), ball('#ffe9b0', .2, .2, .2, .1, .08, 0, 5), ball('#fff6dc', .18, .18, .18, -.08, .1, .05, 5)]],
    p2: [0, 2, 0, () => [ball('#fff6dc', .24, .22, .24, 0, 0, 0, 6), ball('#ffe9b0', .2, .2, .2, .1, .08, 0, 5), ball('#fff6dc', .18, .18, .18, -.08, .1, .05, 5)]],
  }, (P, t, w, n) => { const a = (t * .9) % 1, b = (t * .9 + .5) % 1; P.p1.position.set(sin(t * .3) * a * 1.1, 2 + sin(a * PI) * 1.1 - a * .9, a * .7); P.p2.position.set(-cos(t * .4) * b * 1.1, 2 + sin(b * PI) * 1.3 - b * .9, -b * .5); P.root.position.y = abs(sin(t * 8)) * .22 * max(w, n * .7); P.root.rotation.z = sin(t * 4) * .08; P.hair.scale.setScalar(1 + abs(sin(t * 2.8)) * .1); }),

  A('common', 'creature', 'peek-turnip', 'Peekaboo Turnip', 'still', 0, 1.5, 'You did not see it. It is quite sure about that.', {
    hole: [0, 0, 0, () => [cone('#7a4f34', 1.15, .4, 0, .16, 0, 9), many(7, (i, a) => rock('#96643f', .4, .3, .36, sin(a) * .95, .14, cos(a) * .95))]],
    bulb: [0, 0, 0, () => [ball('#f6eef4', 1.15, 1, 1.1, 0, .5, 0, 10), ball('#b45cc0', 1.12, .7, 1.08, 0, .72, 0, 10), eyes(.62, .5, .24, .36), many(5, i => R(ball(i % 2 ? '#7fae48' : '#97c457', .26, .95, .1, (i - 2) * .17, 1.35, 0, 6), 0, 0, (2 - i) * .32))]],
    worm: [.85, .1, .35, () => [cyl('#ff9f9a', .09, .09, .5, 0, .2, 0, 6), ball('#ff9f9a', .22, .22, .22, 0, .48, 0, 6), two(i => ball(INK, .05, .06, .04, i * .05, .5, .1, 5))]],
  }, (P, t, w, n) => { const up = .5 + .5 * sin(t * .9); P.bulb.position.y = -.42 + up * .34 - n * .22 * up; P.bulb.rotation.y = sin(t * 1.7) * .4; P.bulb.rotation.z = sin(t * 2.3) * .05; P.worm.position.y = -.35 + max(0, sin(t * .9 + 2.6)) * .5; P.worm.rotation.z = sin(t * 5) * .2; }),

  A('common', 'creature', 'boot-snail', 'Boot Snail', 'shy', .9, 2, 'Somewhere a farmer has one cold foot.', {
    body: [0, 0, 0, () => [ball('#f0a8a0', .85, .5, 2.6, 0, .24, .05, 10), ball('#f7bdb2', .7, .75, .75, 0, .5, 1.05, 8), smile(.42, 1.42, .14, '#a04a50'), cone('#f0a8a0', .3, .7, 0, .2, -1.4, 6)].map((m, i) => i === 3 ? R(m, -PI / 2) : m)],
    boot: [0, .42, -.2, () => [cyl('#e0402f', .46, .42, 1.25, 0, .85, -.15, 10), cyl('#fff0d8', .5, .5, .16, 0, 1.45, -.15, 10), cyl('#4a2a3a', .38, .38, .02, 0, 1.54, -.15, 10), ball('#e0402f', .86, .66, 1.35, 0, .28, .2, 9), box('#5a3040', .8, .16, 1.4, 0, .02, .15), box('#fff0d8', .5, .1, .06, 0, .4, .85)]],
    eyeL: [-.2, .75, 1.2, () => [cyl('#f7bdb2', .06, .08, .7, 0, .35, 0, 5), ball('#fffaf0', .32, .32, .32, 0, .78, 0, 8), ball(INK, .16, .18, .1, 0, .78, .13, 6)]],
    eyeR: [.2, .75, 1.2, () => [cyl('#f7bdb2', .06, .08, .7, 0, .35, 0, 5), ball('#fffaf0', .32, .32, .32, 0, .78, 0, 8), ball(INK, .16, .18, .1, 0, .78, .13, 6)]],
  }, (P, t, w, n) => { P.body.scale.z = 1 + sin(t * 4) * .06 * (w + .3); P.boot.rotation.z = sin(t * 2) * .06; P.boot.rotation.x = -.15 + sin(t * 4) * .04 * w; const s = 1 - n * .55; P.eyeL.scale.y = s; P.eyeR.scale.y = s; P.eyeL.rotation.z = .22 + sin(t * 1.3) * .15; P.eyeR.rotation.z = -.22 + sin(t * 1.7) * .15; }),

  A('common', 'creature', 'barrow-pup', 'Wheelbarrow Pup', 'wander', 3, 1.8, 'Fetches sticks. Also bricks, logs and the neighbours.', {
    body: [0, 0, 0, () => [R(box('#3fa38f', 1.35, .2, 1.9, 0, .72, 0), -.06), two(i => R(box('#2f8a7a', .16, .75, 2, i * .72, 1.05, 0), 0, 0, -i * .22)), R(box('#3fa38f', 1.5, .85, .16, 0, 1.08, .98), .2), R(box('#2f8a7a', 1.5, .7, .16, 0, 1, -.98), -.2), ball('#7a4f34', 1.2, .5, 1.7, 0, 1.25, 0, 8), eyes(1.22, 1.1, .32, .4), two(i => [box('#b07a44', .13, .13, 1.5, i * .5, .75, -1.35), cyl('#4a4458', .07, .09, .7, i * .5, .35, -.75, 5)]), [[-.3, .3], [.25, -.1], [-.1, -.5]].map(([x, z]) => [cyl('#7fae48', .03, .03, .5, x, 1.6, z, 4), ball('#fff6dc', .3, .1, .3, x, 1.84, z, 7), ball('#ffc23a', .13, .14, .13, x, 1.88, z, 5)])]],
    ears: [0, 1.4, .85, () => two(i => R(ball('#c9a26a', .3, .7, .12, i * .84, -.15, 0, 6), 0, 0, i * .35))],
    wheel: [0, .42, 1.45, () => [R(torus('#3a3348', .36, .11), 0, PI / 2, 0), R(cyl('#e0503f', .16, .16, .3, 0, 0, 0, 8), 0, 0, PI / 2), two(i => box('#e0b43e', .06, i < 0 ? .7 : .08, i < 0 ? .08 : .7))]],
    tongue: [0, .72, 1.05, () => R(ball('#ff7a8a', .26, .5, .1, 0, -.12, .1, 7), -.3)],
  }, (P, t, w, n, dt) => { P.wheel.rotation.x += dt * 6 * w; P.root.rotation.z = sin(t * 7) * .06 * (w + n); P.root.rotation.x = -max(0, sin(t * 6)) * .05 * w; P.root.rotation.y = sin(t * 11) * .1 * n; P.ears.rotation.x = sin(t * 7) * .25 * (w + .3); P.tongue.rotation.z = sin(t * 8) * .2; }),

  A('common', 'monster', 'can-crab', 'Milk Can Crab', 'wander', 2.2, 2.6, 'Guards the last fresh milk in the county.', {
    body: [0, 0, 0, () => [cyl('#c3cddb', .72, .78, 1.1, 0, 1.1, 0, 12), cyl('#a9b4c6', .4, .72, .35, 0, 1.82, 0, 12), cyl('#dfe7f0', .52, .45, .25, 0, 2.1, 0, 12), two(i => cyl('#7f8aa3', .8, .8, .08, 0, 1.1 + i * .42, 0, 12)), two(i => [R(cyl('#e0503f', .05, .06, .6, i * .26, 2.05, .5, 5), .5, 0, -i * .2)]), box('#4f86d6', .7, .45, .08, 0, 1.02, .76), ball('#fffaf0', .24, .3, .06, 0, 1.02, .81, 6)]],
    eye: [0, 2.35, .65, () => eyes(0, 0, .3, .38)],
    legsA: [0, 0, 0, () => [-1, 1, -1].map((s, i) => [R(cyl('#e0503f', .1, .1, .8, s * .95, .75, -.45 + i * .45, 5), 0, 0, s * 1), R(cone('#b83a30', .11, .8, s * 1.32, .36, -.45 + i * .45, 5), PI, 0, s * .15)])],
    legsB: [0, 0, 0, () => [1, -1, 1].map((s, i) => [R(cyl('#e0503f', .1, .1, .8, s * .95, .75, -.45 + i * .45, 5), 0, 0, s * 1), R(cone('#b83a30', .11, .8, s * 1.32, .36, -.45 + i * .45, 5), PI, 0, s * .15)])],
    clawL: [-.75, 1.2, .5, () => [R(cyl('#e0503f', .12, .12, .8, -.3, .1, .3, 5), 1.2, 0, .6), ball('#e0503f', .55, .5, .7, -.55, .3, .75, 7), two(i => R(cone('#ff8066', .15, .6, -.55 + i * .16, .45, 1.15, 5), PI / 2 - .3, 0, -i * .2))]],
    clawR: [.75, 1.2, .5, () => [R(cyl('#e0503f', .12, .12, .8, .3, .1, .3, 5), 1.2, 0, -.6), ball('#e0503f', .75, .65, .9, .6, .35, .75, 7), two(i => R(cone('#ff8066', .2, .8, .6 + i * .2, .5, 1.25, 5), PI / 2 - .3, 0, -i * .2))]],
  }, (P, t, w, n) => { shuffle(P.legsA, P.legsB, t, w, .22, 11); P.body.rotation.z = sin(t * 5) * .06 * w; P.eye.position.y = 2.35 + sin(t * 2) * .05; P.eye.rotation.y = sin(t * .8) * .4 * (1 - n); P.clawL.rotation.x = -.25 * n + sin(t * 3) * .15; P.clawR.rotation.x = -.6 * n - abs(sin(t * 2.2)) * .25; }),

  A('common', 'thing', 'dizzy-vane', 'Dizzy Weathercock', 'still', 0, 3.8, 'Points at tomorrow\'s weather. It is always "maybe".', {
    pole: [0, 0, 0, () => [cone('#8a7480', .6, .5, 0, .25, 0, 6), cyl('#4a4060', .07, .09, 2, 0, 1, 0, 6), box('#4a4060', 1.7, .08, .08, 0, 1.35, 0), box('#4a4060', .08, .08, 1.7, 0, 1.35, 0), two(i => [ball('#ffc23a', .24, .24, .24, i * .9, 1.35, 0, 6), ball('#ffc23a', .24, .24, .24, 0, 1.35, i * .9, 6)])]],
    cock: [0, 2, 0, () => [R(cyl('#ffc23a', .06, .06, 2.8, 0, .1, 0, 5), PI / 2), R(cone('#ffc23a', .26, .6, 0, .1, 1.6, 4), PI / 2), box('#ffc23a', .08, .6, .5, 0, .1, -1.4), ball('#4fc0a8', .22, .9, 1.3, 0, .72, 0, 10), R(ball('#4fc0a8', .2, .9, .5, 0, 1.05, .45, 8), .3), ball('#4fc0a8', .3, .5, .5, 0, 1.38, .6, 8), many(4, i => R(ball('#2f8f88', .14, 1.05, .28, 0, 1.0 + i * .02, -.55 - i * .13, 7), -.3 - i * .35)), many(3, i => ball('#e0503f', .14, .26, .2, 0, 1.68 - i * .05, .72 - i * .18, 5)), R(cone('#ff9a3a', .1, .34, 0, 1.34, .98, 4), PI / 2), two(i => [ball('#fffaf0', .1, .3, .3, i * .15, 1.44, .62, 8), ball(INK, .08, .14, .14, i * .2, 1.44, .64, 6)])]],
  }, (P, t, w, n) => { P.cock.rotation.y = t * 1.1 + sin(t * 2.1) * 1.3 + n * sin(t * 6) * .3; P.cock.position.y = 2 + abs(sin(t * 3)) * .06; P.pole.rotation.z = sin(t * 3) * .02; }),

  A('common', 'monster', 'bucket-boo', 'Bucket Boo', 'hover', 1.8, 2.7, 'A ghost who lost his sheet privileges and got a bucket.', {
    body: [0, .3, 0, () => { const g = mat('#cfeee6', { emissive: '#7fd8c8', ei: .35 }); return [ball(g, 1.35, 1.5, 1.2, 0, 1, 0, 10), many(7, (i, a) => cone(g, .27, .75, sin(a) * .4, .22 + (i % 2) * .1, cos(a) * .36, 6)).map(m => R(m, PI)), two(i => ball('#ff9fa8', .22, .12, .1, i * .42, .82, .5, 6)), ball(INK, .2, .24, .1, 0, .62, .58, 7), eyes(.98, .56, .27, .44)]; }],
    bucket: [0, 1.98, 0, () => [cyl('#8f9bb8', .62, .84, .95, 0, .1, 0, 12), cyl('#dfe7f0', .88, .88, .12, 0, -.35, 0, 12), cyl('#dfe7f0', .66, .66, .1, 0, .58, 0, 12), R(torus('#5a5a78', .85, .05, 0, -.25, .1, PI), PI / 2 - .5), box('#e0503f', .5, .3, .05, 0, .12, .74)]],
    hands: [0, 1.2, 0, () => { const g = mat('#cfeee6', { emissive: '#7fd8c8', ei: .35 }); return two(i => R(ball(g, .6, .3, .35, i * .8, 0, .25, 7), 0, 0, i * .5)); }],
  }, (P, t, w, n) => { P.root.position.y = sin(t * 2) * .13; P.root.rotation.x = w * .14; P.root.rotation.z = sin(t * 1.4) * .07; P.bucket.position.y = 1.98 + n * .22 + abs(sin(t * 4)) * .05; P.bucket.rotation.z = sin(t * 2.6) * .1; P.hands.position.y = 1.2 + sin(t * 3 + 1) * .1 + n * .3; }),

  A('rare', 'creature', 'hover-cow', 'Hover Cow', 'hover', 1.4, 3.3, 'She stopped believing in the ground, and it worked.', {
    body: [0, 1.9, 0, () => [ball('#fffaf0', 1.5, 1.35, 2.5, 0, 0, 0, 12), [[.5, .3, .3, .8], [-.55, .1, -.5, .9], [.45, -.1, -.85, .7], [-.4, .4, .55, .6]].map(([x, y, z, s]) => ball('#3a3048', s * .75, s, s * 1.1, x, y, z, 8)), ball('#ffa8b0', .6, .4, .6, 0, -.62, -.5, 8), R(cyl('#fffaf0', .05, .05, 1.1, 0, .15, -1.4, 5), .9), ball('#3a3048', .24, .4, .24, 0, -.2, -1.85, 6)]],
    head: [0, 2.35, 1.25, () => [ball('#fffaf0', .95, 1, .9, 0, .1, .1, 10), ball('#ffb8b8', .85, .5, .55, 0, -.2, .5, 9), two(i => [ball(INK, .1, .12, .06, i * .18, -.16, .77, 5), R(cone('#f0dfbd', .11, .45, i * .32, .75, 0, 6), 0, 0, -i * .3), R(ball('#3a3048', .55, .26, .16, i * .66, .3, -.05, 7), 0, 0, -i * .25)]), eyes(.28, .46, .23, .34), torus('#e0503f', .42, .07, 0, -.4, -.05), ball('#ffc23a', .34, .36, .34, 0, -.78, .3, 8)]],
    legs: [0, 1.5, 0, () => two(i => two(k => [cyl('#fffaf0', .17, .14, .75, i * .42, -.3, k * .75, 7), cyl('#3a3048', .16, .18, .2, i * .42, -.72, k * .75, 7)]))],
    rings: [0, .3, 0, () => { const m = glow('#8affc8', 1); return [.95, .6].map((q, i) => R(torus(m, q, .06, 0, i * .22, 0), PI / 2)); }],
  }, (P, t, w, n) => { const y = sin(t * 1.5) * .16; P.root.rotation.z = sin(t * .9) * .09; P.body.position.y = 1.9 + y; P.head.position.y = 2.35 + y; P.legs.position.y = 1.5 + y; P.head.rotation.y = sin(t * .6) * .5 * (1 - n); P.head.rotation.x = sin(t * 5) * .05; P.legs.rotation.x = sin(t * 3) * (.12 + w * .2); P.rings.scale.setScalar(.8 + ((t * .6) % 1) * .4); P.rings.rotation.y = t; }),

  A('rare', 'thing', 'manta-quilt', 'Grandma\'s Manta', 'hover', 2.4, 2.4, 'The warmest thing in the sky. Please do not iron.', {
    mid: [0, 1.7, 0, () => [quilt(-1, 1, 0), eyes(.24, 1.25, .34, .42), R(cone('#c25a8a', .1, 1.6, 0, 0, -2, 5), -PI / 2), smile(.02, 1.3, .16)]],
    wl: [-.75, 1.7, 0, () => [quilt(0, 1, -1), R(cone('#ffc23a', .2, .6, -1.75, 0, .2, 4), 0, 0, PI / 2)]],
    wr: [.75, 1.7, 0, () => [quilt(0, 1, 1), R(cone('#ffc23a', .2, .6, 1.75, 0, .2, 4), 0, 0, -PI / 2)]],
  }, (P, t, w, n) => { const f = sin(t * (2.2 + w)); P.root.position.y = -f * .14; P.wl.rotation.z = -f * .42 - n * .1; P.wr.rotation.z = f * .42 + n * .1; P.mid.rotation.x = cos(t * 2.2) * .08; }),

  A('rare', 'creature', 'tumble-shy', 'Bashful Tumbleweed', 'shy', 2.6, 2.1, 'Has been avoiding small talk since 1954.', {
    cage: [0, 1.05, 0, () => [many(7, i => R(torus(i % 2 ? '#b58a55' : '#94683e', .92, .045), i * 1.3, i * .9, i * .4)), many(26, i => { const y = 1 - (i + .5) / 13, q = Math.sqrt(max(0, 1 - y * y)), a = i * 2.4, d = new THREE.Vector3(cos(a) * q, y, sin(a) * q), c = cone(i % 3 ? '#a57a48' : '#cfa468', .05, .55, d.x * .98, d.y * .98, d.z * .98, 3); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); return c; })]],
    face: [0, 1.05, 0, () => [ball('#4a3050', 1.1, 1.05, 1, 0, 0, 0, 10), eyes(.1, .42, .27, .46), two(i => ball('#ff9fa8', .2, .11, .08, i * .36, -.2, .42, 6))]],
  }, (P, t, w, n, dt) => { P.k += dt * 2.6 * w; P.cage.rotation.x = P.k; P.cage.rotation.z = sin(t * 1.2) * .2; P.root.position.y = abs(sin(t * 5)) * .25 * w; P.face.rotation.y = sin(t * 1.1) * .5 * (1 - n) + n * .9; P.face.position.y = 1.05 + sin(t * 9) * .02 * n; }),
  A('rare', 'thing', 'nowhere-door', 'Door to Nowhere', 'still', 0, 4.4, 'The barn is over there. This door disagrees.', {
    frame: [0, 0, 0, () => [two(i => box('#f0dfbd', .35, 4, .5, i * 1.2, 2, 0)), R(box('#f0dfbd', 3.1, .4, .6, 0, 4.1, 0), 0, 0, .04), box('#8a7480', 3, .22, 1.3, 0, .11, .1), ...[-1, 1].map(i => cone('#8c9444', .16, .8, i * 1.5, .4, .3, 4)), box(glow('#5b3fd0', .75), 2.05, 3.7, .08, 0, 2.05, -.12)]],
    stars: [0, 0, 0, () => many(12, i => rock(glow('#ffe9a0', 1.2), .1 + (i % 3) * .05, .1 + (i % 3) * .05, .06, rr2(i * 3 + 1) * .9, 2.1 + rr2(i * 5 + 2) * 1.6, -.05))],
    peek: [.5, 2.2, .02, () => [ball('#2b1a5a', 1, 1.1, .1, 0, 0, -.03, 10), eyes(.1, .06, .22, .34), smile(-.2, .06, .14, '#ffe9a0')]],
    door: [-1.02, .22, .15, () => [box('#d0453a', 2.02, 3.65, .16, 1.02, 1.85, 0), two(i => box('#f0dfbd', 2.04, .22, .24, 1.02, 1.85 + i * 1.6, 0)), two(i => box('#f0dfbd', .22, 3.6, .24, 1.02 + i * .9, 1.85, 0)), box('#f0dfbd', 1.8, .2, .23, 1.02, 1.85, 0), two(i => R(box('#f0dfbd', .18, 2.2, .22, 1.02, 1.85 + i * .8, 0), 0, 0, i * .85)), ball('#ffc23a', .24, .24, .3, 1.75, 1.7, .2, 7)]],
  }, (P, t, w, n) => { const o = .75 + sin(t * .8) * .3 - n * .35; P.door.rotation.y = -max(.12, o); P.peek.position.x = .5 + sin(t * .8) * .12 + n * .35; P.peek.position.y = 2.2 + sin(t * 2) * .08; P.stars.position.y = sin(t * .5) * .1; P.stars.rotation.z = sin(t * .3) * .04; }),

  A('rare', 'creature', 'can-goat', 'Tin Can Goat', 'wander', 2.8, 3.3, 'You are what you eat. He is proof.', {
    body: [0, 0, 0, () => [R(cyl('#c3cddb', .62, .62, 1.9, 0, 1.45, -.1, 12), PI / 2), R(cyl('#e0503f', .65, .65, 1.1, 0, 1.45, -.1, 12), PI / 2), two(i => R(cyl('#f0f4fa', .67, .67, .08, 0, 1.45, -.1 + i * .92, 12), PI / 2)), two(i => ball('#ffe27a', .06, .6, .6, i * .64, 1.5, -.1, 9)), R(cyl('#8f9bb8', .3, .34, .8, 0, 1.95, .95, 9), .5), many(4, i => torus('#8f9bb8', .12, .03, 0, 1.75 + i * .1, -1.1 - i * .07))]],
    head: [0, 2.25, 1.15, () => [R(cyl('#f0c84a', .4, .4, .95, 0, .1, .15, 11), PI / 2), R(cyl('#f0f4fa', .43, .43, .08, 0, .1, .6, 11), PI / 2), eyes(.24, .62, .19, .28), ball(INK, .26, .12, .08, 0, -.1, .65, 7), two(i => [R(torus('#8f9bb8', .42, .09, i * .32, .5, -.35, 3.6), 0, PI / 2, 0), R(cyl('#dfe7f0', .24, .24, .05, i * .55, .3, -.1, 9), 0, 0, PI / 2 + i * .4)]), many(4, i => R(cone('#7a4a34', .06, .5, (i - 1.5) * .1, -.45, .45, 4), PI))]],
    legsA: [0, 0, 0, () => [[-.38, .6], [.38, -.75]].map(([x, z]) => [cyl('#6fb06a', .19, .19, .5, x, .7, z, 9), cyl('#dfe7f0', .15, .15, .45, x, .25, z, 9), cyl('#8f9bb8', .2, .2, .07, x, .46, z, 9)])],
    legsB: [0, 0, 0, () => [[.38, .6], [-.38, -.75]].map(([x, z]) => [cyl('#4f86d6', .19, .19, .5, x, .7, z, 9), cyl('#dfe7f0', .15, .15, .45, x, .25, z, 9), cyl('#8f9bb8', .2, .2, .07, x, .46, z, 9)])],
  }, (P, t, w, n) => { shuffle(P.legsA, P.legsB, t, w, .3, 10); P.body.position.y = abs(sin(t * 10)) * .05 * w; P.head.rotation.x = sin(t * 1.5) * .15 + n * .3 * abs(sin(t * 4)); P.head.rotation.z = sin(t * 7) * .07; P.head.rotation.y = sin(t * .8) * .4 * (1 - n); }),

  A('rare', 'creature', 'bean-giraffe', 'Beanstalk Giraffe', 'wander', 1.6, 5.6, 'Somebody planted a giraffe seed. Somebody should say sorry.', {
    body: [0, 0, 0, () => [ball('#6fb84e', 1.1, 1.05, 2.1, 0, 2.1, 0, 10), many(4, i => ball('#8fd06a', .8, .62, .5, 0, 2.42, -.75 + i * .5, 7)), R(torus('#4f8a3a', .3, .06, 0, 2.3, -1.25, 4.6), 0, PI / 2, 0), two(i => R(ball('#4f8a3a', .9, .1, .5, i * .75, 2.35, -.3, 7), 0, 0, i * .5))]],
    legsA: [0, 0, 0, () => [[-.36, .65], [.36, -.65]].map(([x, z]) => [R(cyl('#5da344', .11, .13, 1.9, x, .95, z, 6), 0, 0, x * .15), ball('#8fd06a', .32, .32, .32, x, 1, z, 6), ball('#7a5238', .36, .22, .42, x, .1, z + .04, 6)])],
    legsB: [0, 0, 0, () => [[.36, .65], [-.36, -.65]].map(([x, z]) => [R(cyl('#5da344', .11, .13, 1.9, x, .95, z, 6), 0, 0, x * .15), ball('#8fd06a', .32, .32, .32, x, 1, z, 6), ball('#7a5238', .36, .22, .42, x, .1, z + .04, 6)])],
    neck: [0, 2.4, .75, () => [many(6, i => ball(i % 2 ? '#8fd06a' : '#6fb84e', .5 - i * .02, .62, .5 - i * .02, sin(i * 1.2) * .09, .15 + i * .42, i * .08, 7)), many(4, i => R(ball('#4f8a3a', .75, .08, .36, (i % 2 ? 1 : -1) * .5, .5 + i * .55, i * .1, 6), 0, 0, (i % 2 ? 1 : -1) * .45)), [[.25, .8], [-.25, 1.6]].map(([x, y]) => many(5, (i, a) => ball('#ff9fd0', .16, .16, .1, x + sin(a) * .13, y + cos(a) * .13, .35, 5)))]],
    head: [0, 2.55, .5, () => [ball('#8fd06a', .72, .68, .8, 0, .1, 0, 9), ball('#b8e58a', .56, .42, .6, 0, -.05, .42, 8), eyes(.26, .3, .24, .3), smile(-.05, .72, .12), two(i => [cyl('#4f8a3a', .04, .05, .4, i * .18, .55, -.1, 5), ball('#ff9fd0', .2, .2, .2, i * .18, .78, -.1, 6), R(ball('#4f8a3a', .6, .1, .3, i * .55, .28, -.15, 6), 0, 0, i * .3)])], 'neck'],
  }, (P, t, w, n) => { shuffle(P.legsA, P.legsB, t, w, .32, 6); P.neck.rotation.z = sin(t * .9) * .1; P.neck.rotation.x = .05 + sin(t * .7) * .07 + n * .35; P.head.rotation.x = -n * .3 + sin(t * 1.4) * .08; P.head.rotation.y = sin(t * .6) * .5 * (1 - n); }),

  A('rare', 'monster', 'coat-crows', 'Three Crows in a Coat', 'shy', 2.2, 4.1, 'Just a normal tall gentleman, buying normal seeds.', {
    coat: [0, 0, 0, () => [cyl('#c99a5c', .55, 1, 2.5, 0, 1.65, 0, 9), cyl('#a87a42', 1.02, 1.05, .16, 0, .45, 0, 9), many(3, i => ball('#4a3050', .17, .17, .1, .22, .85 + i * .75, .92 - i * .16, 6)), two(i => R(box('#e0b478', .5, .75, .12, i * .32, 2.65, .52), -.2, 0, i * .5)), two(i => [cyl('#f0a030', .07, .07, .4, i * .3, .22, 0, 5), many(3, k => R(box('#f0a030', .09, .08, .5, i * .3 + (k - 1) * .12, .05, .18), 0, (k - 1) * .4, 0))]), two(i => R(cyl('#c99a5c', .2, .3, 1.4, i * .85, 1.95, .1, 7), 0, 0, i * .32)), two(i => many(3, k => R(cone('#2f2844', .1, .5, i * 1.1 + (k - 1) * .1, 1.15, .1, 4), PI, 0, (k - 1) * .3)))]],
    top: [0, 3, 0, () => [ball('#342c4c', .85, .85, .85, 0, .1, 0, 9), eyes(.22, .38, .2, .3, '#ffe27a'), R(cone('#f0a030', .16, .75, 0, .02, .7, 5), PI / 2), cyl('#5a4470', .72, .72, .08, 0, .45, -.05, 11), cyl('#5a4470', .42, .46, .5, 0, .72, -.05, 11), cyl('#e0503f', .47, .47, .12, 0, .56, -.05, 11)]],
    midd: [0, 1.95, .72, () => [ball('#342c4c', .6, .55, .5, 0, 0, 0, 8), eyes(.08, .2, .14, .22, '#ffe27a'), R(cone('#f0a030', .1, .42, 0, -.06, .4, 5), PI / 2)]],
    low: [0, 1.05, .85, () => [ball('#342c4c', .6, .55, .5, 0, 0, 0, 8), eyes(.08, .2, .14, .22, '#ffe27a'), R(cone('#f0a030', .1, .42, 0, -.06, .4, 5), PI / 2)]],
  }, (P, t, w, n) => { P.root.rotation.z = sin(t * 6) * .09 * w + sin(t * 1.2) * .03; P.top.rotation.y = sin(t * .9) * .7 * (1 - n); P.top.position.x = sin(t * 1.2) * .06; P.midd.position.z = .62 + max(0, sin(t * 1.3)) * .3 - n * .25; P.midd.rotation.z = sin(t * 2.3) * .2; P.low.position.z = .76 + max(0, sin(t * 1.1 + 2)) * .3 - n * .25; P.low.rotation.z = -sin(t * 2) * .2; }),

  A('rare', 'creature', 'rain-sheep', 'Rain Sheep', 'hover', 1.5, 3.2, 'Count her and you will not fall asleep. You will get wet.', {
    body: [0, 2.2, 0, () => [ball('#d8e4ff', 1.9, 1.3, 1.6, 0, 0, 0, 9), many(9, (i, a) => ball(i % 2 ? '#eef4ff' : '#b9c9f2', .95, .85, .95, sin(a) * .95, (i % 3) * .16 - .1, cos(a) * .7, 7)), many(4, (i, a) => ball('#ffffff', .85, .7, .8, sin(a) * .4, .6, cos(a) * .35, 7)), two(i => two(k => cyl('#4a4a78', .1, .08, .5, i * .45, -.75, k * .4, 5)))]],
    head: [0, 2.3, 1.05, () => [ball('#4a4a78', .75, .85, .7, 0, 0, .1, 9), ball('#eef4ff', .7, .4, .55, 0, .42, 0, 7), eyes(.08, .42, .19, .28), ball('#ff9fa8', .16, .1, .08, 0, -.2, .45, 5), two(i => R(ball('#4a4a78', .5, .2, .16, i * .55, .15, 0, 6), 0, 0, -i * .4))]],
    r1: [0, 1.2, 0, () => many(8, (i, a) => cone(glow('#5cb8ff', .7), .07, .34, sin(a) * .75, (i % 3) * .2, cos(a) * .55, 5))],
    r2: [0, 1.2, 0, () => many(7, (i, a) => cone(glow('#5cb8ff', .7), .07, .34, sin(a + .4) * .45, (i % 3) * .2, cos(a + .4) * .35, 5))],
    pool: [0, .03, 0, () => [disc('#5a9ad8', 1.1, 0, .02, 0, 14), disc('#8cc8f4', .7, 0, .035, 0, 12)]],
  }, (P, t, w, n) => { const y = sin(t * 1.6) * .12; P.body.position.y = 2.2 + y; P.head.position.y = 2.3 + y; P.body.scale.x = 1 + sin(t * 2) * .03; P.head.rotation.z = sin(t * 1.1) * .15; P.head.rotation.y = sin(t * .7) * .4 * (1 - n); const a = (t * 1.3) % 1, b = (t * 1.3 + .5) % 1; P.r1.position.y = 1.3 - a * 1.3; P.r2.position.y = 1.3 - b * 1.3; P.r1.scale.y = 1 - a * .5; P.r2.scale.y = 1 - b * .5; const s = .85 + a * .2; P.pool.scale.set(s, 1, s); }),

  A('epic', 'thing', 'flip-house', 'Upside-Down Farmhouse', 'hover', .8, 4.6, 'Everyone inside insists that you are the wrong way up.', {
    house: [0, 2.6, 0, () => [R(group(...[box('#f0dfbd', 2.1, 1.7, 1.9, 0, 0, 0), many(4, i => box('#d8c49a', 2.14, .06, 1.94, 0, -.6 + i * .4, 0)), two(i => R(box('#4f6fc2', 1.75, .18, 2.3, i * .68, 1.35, 0), 0, 0, -i * .78)), box('#f0dfbd', 1.1, .8, 1.84, 0, 1.05, 0), box('#d0453a', .55, 1.05, .1, -.45, -.33, .96), box('#a5563f', .4, 1, .4, .6, 1.7, -.3), box('#8a7480', 2.4, .25, 2.2, 0, -.95, 0), rock('#7a4f34', 2.1, 1.1, 1.9, 0, -1.3, 0), many(7, (i, a) => cone('#7fae48', .1, .45, sin(a) * 1, -.75, cos(a) * .95 + .02, 4)), [[.45, .05, .96], [.45, .05, -.96]].map(([x, y, z]) => box(glow('#ffd060', 1), .6, .6, .1, x, y, z)), box(glow('#ffd060', 1), .4, .35, .1, 0, 1.05, .94), box('#8a5a3a', .07, .6, .14, .45, .05, .98), box('#8a5a3a', .6, .07, .14, .45, .05, .98)].flat(9)), 0, 0, PI)]],
    cat: [-.45, 2.52, 1.02, () => [ball('#3a3048', .34, .3, .1, 0, 0, 0, 8), two(i => [cone('#3a3048', .08, .18, i * .1, .17, 0, 4), ball('#ffe27a', .1, .1, .06, i * .08, .02, .05, 6)])]],
    s1: [-.6, .5, -.3, () => [ball('#cfc0dc', .5, .4, .5, 0, 0, 0, 7), ball('#e4d8ee', .34, .3, .34, .2, .1, 0, 6)]],
    s2: [-.6, .5, -.3, () => [ball('#cfc0dc', .5, .4, .5, 0, 0, 0, 7), ball('#e4d8ee', .34, .3, .34, .2, .1, 0, 6)]],
  }, (P, t, w, n) => { const y = sin(t * 1.1) * .16; P.house.position.y = 2.6 + y; P.house.rotation.z = sin(t * .8) * .08; P.house.rotation.x = sin(t * .6) * .05; P.cat.position.set(-.45 + sin(t * .7) * .9, 2.52 + y, 1.04); const a = (t * .35) % 1, b = (t * .35 + .5) % 1; P.s1.position.y = .75 - a * .6; P.s1.position.x = -.6 - a * .7; P.s1.scale.setScalar(.3 + sin(a * PI) * .9); P.s2.position.y = .75 - b * .6; P.s2.position.x = -.6 - b * .7; P.s2.scale.setScalar(.3 + sin(b * PI) * .9); }),

  A('epic', 'creature', 'gourd-pillar', 'Gourdipillar', 'wander', 2.2, 2.7, 'Will turn into a very round butterfly one day.', Object.assign({
    head: [0, .35, 1.6, () => [pumpkin(1.75, 1.45, '#ff8f2e', 0, 0, 0, 8), eyes(.95, .82, .36, .48), two(i => [R(cyl('#5d7a35', .05, .06, .75, i * .4, 1.75, .1, 5), 0, 0, -i * .35), ball(glow('#c8ff6a', 1), .32, .32, .32, i * .54, 2.15, .1, 8), ball('#ff9f7a', .24, .14, .1, i * .62, .6, .78, 6)]), R(torus(INK, .24, .06, 0, .55, .9, PI), 0, 0, PI)]],
  }, Object.fromEntries(['#f0a83a', '#d9c04a', '#a9bf52', '#7fae5c', '#5f9a72'].map((c, i) => ['s' + i, [0, .3, .55 - i * .85, () => [pumpkin(1.4 - i * .14, 1.15 - i * .13, c, 0, 0, 0, 6), two(k => cone('#7a4a9a', .14, .4, k * (.42 - i * .04), .02, 0, 5)).map(m => R(m, PI)), i === 4 ? R(cone('#5d7a35', .14, .9, 0, .5, -.6, 5), -PI / 2 + .5) : null]]]))),
  (P, t, w, n) => { const a = .12 + w * .24; for (let i = 0; i < 5; i++) { const s = P['s' + i]; s.position.y = .32 + max(0, sin(t * 5 + i * 1.1)) * a; s.position.x = sin(t * 2.5 + i * .8) * .16; s.rotation.z = sin(t * 2.5 + i * .8) * .1; } P.head.position.y = .36 + max(0, sin(t * 5 - 1.1)) * a + n * .3; P.head.rotation.y = sin(t * 1.1) * .3 * (1 - n); P.head.rotation.z = sin(t * 2) * .08; }),

  A('epic', 'monster', 'tractor-bull', 'Tractor Bull', 'wander', 3, 3.9, 'Runs on grass. Both meanings.', {
    body: [0, 0, 0, () => [box('#c8362f', 1.3, 1.15, 2.4, 0, 1.75, .3), box('#e0503f', 1.4, .22, 2.5, 0, 2.38, .3), ball('#c8362f', 1.9, 1.5, 1.5, 0, 2.1, -.9, 9), two(i => [R(box('#e0503f', .75, .16, 1.9, i * 1.2, 2.72, -1.1), 0, 0, -i * .1), many(4, k => box('#ffd9a0', .06, .12, .4, i * .68, 1.45 + k * .2, .5))]), box('#4a3a4a', .9, .25, .8, 0, 2.95, -1.1), box('#4a3a4a', .9, .8, .2, 0, 3.3, -1.5), cyl('#5a4a60', .12, .15, 1.3, .42, 3, .6, 8), R(cyl('#4a3a4a', .05, .05, 1.4, 0, 2.2, -2.1, 5), -.7), ball('#4a3a4a', .28, .45, .28, 0, 1.75, -2.6, 6)]],
    back: [0, 1.25, -.95, () => two(i => [R(cyl('#3a3348', 1.25, 1.25, .55, i * 1.2, 0, 0, 14), 0, 0, PI / 2), many(8, (k, a) => R(box('#4f465e', .6, .3, .25, i * 1.2, sin(a) * 1.22, cos(a) * 1.22), -a, 0, 0)), R(cyl('#ffc23a', .6, .6, .62, i * 1.2, 0, 0, 6), 0, 0, PI / 2)])],
    front: [0, .6, 1.05, () => two(i => [R(cyl('#3a3348', .6, .6, .4, i * .95, 0, 0, 11), 0, 0, PI / 2), R(cyl('#ffc23a', .28, .28, .46, i * .95, 0, 0, 5), 0, 0, PI / 2)])],
    head: [0, 1.95, 1.65, () => [box('#d8443a', 1.5, 1.1, .7, 0, .1, .1), box('#f0c8a0', 1.15, .6, .5, 0, -.35, .45), two(i => [ball('#5a2a30', .2, .24, .1, i * .28, -.3, .72, 6), R(cyl('#e8d2a8', .2, .26, .8, i * 1.05, .5, .1, 8), 0, 0, -i * 1.35), R(cyl('#fff0d0', .13, .21, .6, i * 1.52, .78, .1, 8), 0, 0, -i * .55), R(cone('#fff0d0', .135, .65, i * 1.62, 1.32, .1, 8), 0, 0, i * .12), ball(glow('#ffe58a', 1.2), .5, .5, .3, i * .42, .28, .42, 9), ball(INK, .18, .22, .1, i * .38, .28, .59, 6), R(box('#8a2a2a', .6, .14, .2, i * .42, .6, .45), 0, 0, i * .3)]), R(torus('#ffc23a', .22, .05, 0, -.62, .72), .3)]],
    puff: [.42, 3.7, .6, () => [ball('#e4d8ee', .4, .35, .4, 0, 0, 0, 7), ball('#cfc0dc', .28, .26, .28, .16, .12, 0, 6)]],
  }, (P, t, w, n, dt) => { P.back.rotation.x += dt * 2.2 * w; P.front.rotation.x += dt * 4.4 * w; P.body.position.y = sin(t * 18) * .025; P.head.rotation.x = sin(t * 1.4) * .12 + n * .2; P.head.rotation.z = sin(t * 2.1) * .08; P.head.position.y = 1.95 + sin(t * 18 + 1) * .02; const a = (t * .8) % 1; P.puff.position.set(.42, 3.65 + a * .7, .6 - a * .6); P.puff.scale.setScalar(sin(a * PI) + .05); }),

  A('epic', 'monster', 'eye-flower', 'The Sunwatcher', 'still', 0, 5.3, 'When the sun sets, it looks for something else to watch.', {
    stem: [0, 0, 0, () => [many(6, i => R(cyl('#5d9a45', .2 - i * .012, .22 - i * .012, .72, sin(i * .9) * .16, .33 + i * .6, 0, 7), 0, 0, -cos(i * .9) * .2)), many(5, (i, a) => R(cone('#4f7f3a', .22, 1.5, sin(a) * .55, .12, cos(a) * .55, 5), cos(a) * 1.4, 0, -sin(a) * 1.4))]],
    leafL: [-.1, 1.9, 0, () => [R(ball('#7fbe55', 1.7, .14, .8, -.95, .1, 0, 8), 0, 0, -.2), many(3, i => ball('#7fbe55', .45, .14, .18, -1.85, .28, (i - 1) * .24, 5))]],
    leafR: [.1, 1.5, 0, () => [R(ball('#6fae48', 1.7, .14, .8, .95, .1, 0, 8), 0, 0, .2), many(3, i => ball('#6fae48', .45, .14, .18, 1.85, .28, (i - 1) * .24, 5))]],
    head: [.1, 3.75, .15, () => [R(cyl('#7a4a34', .95, .8, .35, 0, 0, 0, 16), PI / 2), ball('#fffaf0', 1.5, 1.5, .8, 0, 0, .15, 14), ball(glow('#a05cff', .8), .82, .82, .3, 0, 0, .46, 12), ball(INK, .4, .52, .16, 0, 0, .6, 9), ball('#ffffff', .16, .16, .08, .16, .2, .66, 6)]],
    petals: [0, 0, -.05, () => [many(13, (i, a) => { const m = R(ball('#ffc931', .48, 1.05, .14, 0, 1.05, 0, 7)), g = group(m); g.rotation.z = a; return g; }), many(13, (i, a) => { const g = group(ball('#ff9a2e', .46, 1.2, .1, 0, 1.0, -.1, 6)); g.rotation.z = a + .24; return g; })], 'head'],
    lid: [0, 0, .15, () => [R(ball('#8a5a3a', 1.62, .7, .95, 0, .62, 0, 12), .15)], 'head'],
  }, (P, t, w, n) => { P.petals.rotation.z = t * .25; P.petals.scale.setScalar(1 + sin(t * 1.5) * .04 + n * .08); const s = sin(t * .5); P.head.rotation.y = s * .8 * (1 - n); P.head.rotation.x = sin(t * .4) * .15 + n * .25; P.lid.position.y = (sin(t * 1.3) > .96 ? -.5 : 0) + .1 + n * .14; P.leafL.rotation.z = sin(t * 1.2) * .2 - n * .5; P.leafR.rotation.z = -sin(t * 1.2 + .6) * .2 + n * .5; }),

  A('epic', 'thing', 'veggie-saucer', 'Veggie Collector', 'hover', 2, 5.3, 'Travelled nine million miles for a decent carrot.', {
    ship: [0, 3.7, 0, () => [ball('#8f7fd0', 3.5, .75, 3.5, 0, 0, 0, 16), ball('#b9acf0', 2.7, .7, 2.7, 0, .2, 0, 14), cyl('#5a4a94', .8, .5, .35, 0, -.4, 0, 12), many(10, (i, a) => ball(glow(i % 2 ? '#ffd23c' : '#5cffc0', 1), .3, .24, .3, sin(a) * 1.62, 0, cos(a) * 1.62, 7))]],
    pilot: [0, 4.05, 0, () => [R(cone('#ff8f2e', .42, 1, 0, .35, 0, 9), PI), many(4, (i, a) => R(cone('#7fbe55', .08, .5, sin(a) * .08, 1.02, cos(a) * .08, 4), cos(a) * .4, 0, -sin(a) * .4)), eyes(.62, .34, .17, .28)]],
    glass: [0, 4.15, 0, () => ball(mat('#bff4ff', { opacity: .3, emissive: '#5ab8d0', ei: .4 }), 1.7, 1.75, 1.7, 0, .05, 0, 14)],
    beam: [0, 0, 0, () => cyl(mat('#a8ffd8', { opacity: .28, emissive: '#6affc0', ei: .8 }), .5, 1.35, 3.3, 0, 1.68, 0, 14)],
    veg: [0, 1.4, 0, () => [ball('#f6eef4', .5, .45, .5, .4, .2, 0, 7), ball('#b45cc0', .48, .3, .48, .4, .32, 0, 7), cone('#7fbe55', .1, .35, .4, .6, 0, 4), ball('#e0503f', .42, .4, .42, -.4, .8, .2, 7), cone('#7fbe55', .1, .14, -.4, 1.05, .2, 4), R(cone('#ff8f2e', .15, .7, 0, -.4, -.4, 6), .7, 0, 2.4), pumpkin(.55, .4, '#f0812c', .05, -.55, .4, 5)]],
  }, (P, t, w, n) => { const y = sin(t * 1.7) * .14; P.ship.position.y = 3.7 + y; P.ship.rotation.y = t * 1.2; P.pilot.position.y = 4.02 + y; P.glass.position.y = 4.15 + y; P.pilot.rotation.y = sin(t) * .6 * (1 - n); P.pilot.rotation.z = sin(t * 5) * .15 * n; P.root.rotation.z = sin(t * 1.1) * .05 + w * .03; P.veg.rotation.y = t * .9; P.veg.position.y = 1.4 + sin(t * 1.2) * .35; const s = 1 + sin(t * 6) * .05; P.beam.scale.set(s, 1, s); }),

  A('legendary', 'monster', 'straw-king', 'The Straw King', 'hover', 1.2, 6.3, 'Ruler of every scarecrow. His royal guard is afraid of crows.', {
    robe: [0, 0, 0, () => [cyl('#7a3fa8', .7, 1.65, 3.1, 0, 2.2, 0, 10), cyl('#5a2c86', 1.68, 1.75, .3, 0, .72, 0, 10), many(12, (i, a) => R(cone('#ecc95a', .2, .85, sin(a) * 1.35, .4, cos(a) * 1.35, 4), PI)), box('#ffc23a', .3, 2.8, .1, 0, 2.2, 1.2), many(3, i => ball('#e0503f', .3, .3, .2, 0, 1.4 + i * .8, 1.5 - i * .27, 7)), many(9, (i, a) => R(cone('#fff0d0', .3, .9, sin(a) * .78, 3.72, cos(a) * .7, 5), cos(a) * 1.1, 0, -sin(a) * 1.1))].flat(9).map((m, i) => i === 14 ? R(m, -.3) : m)],
    head: [0, 4.05, 0, () => [ball('#e6c795', 1.35, 1.3, 1.2, 0, .45, 0, 11), two(i => [ball(INK, .46, .5, .2, i * .3, .55, .5, 8), ball(glow('#ffb52e', 1.3), .24, .28, .14, i * .3, .55, .59, 7)]), R(torus('#7a4a34', .34, .05, 0, .28, .58, PI), 0, 0, PI), many(5, i => box('#7a4a34', .05, .17, .06, (i - 2) * .15, .02 + abs(i - 2) * .05, .6)), cyl('#d9a42e', .72, .66, .3, 0, 1.12, 0, 12), many(7, (i, a) => [cone('#ffc931', .17, .95, sin(a) * .6, 1.65, cos(a) * .6, 5), ball(glow('#ffb52e', 1.3), .2, .24, .2, sin(a) * .62, 2.08, cos(a) * .62, 6)])]],
    armL: [-.7, 3.35, 0, () => [R(cyl('#8f52c0', .22, .42, 1.5, -.7, 0, 0, 7), 0, 0, PI / 2), many(4, i => R(cone('#ecc95a', .1, .85, -1.75, (i - 1.5) * .15, 0, 4), 0, 0, PI / 2 - (i - 1.5) * .25))]],
    armR: [.7, 3.35, 0, () => [R(cyl('#8f52c0', .22, .42, 1.5, .7, 0, 0, 7), 0, 0, PI / 2 + PI), many(4, i => R(cone('#ecc95a', .1, .85, 1.75, (i - 1.5) * .15, 0, 4), 0, 0, -PI / 2 + (i - 1.5) * .25)), cyl('#7a4a34', .08, .08, 3.4, 1.6, .2, .2, 6), ball('#ffd23c', .5, 1.1, .5, 1.6, 2.2, .2, 8), two(i => R(ball('#7fae48', .3, .9, .3, 1.6 + i * .24, 1.75, .2, 6), 0, 0, -i * .3))]],
    low: [0, 2.3, .5, () => two(i => [R(cyl('#8f52c0', .16, .28, 1.1, i * 1.05, 0, .35, 6), .8, 0, i * 1.1), many(3, k => R(cone('#ecc95a', .08, .6, i * 1.55, -.1 + k * .12, .75, 4), 1, 0, -i * 1.2))])],
  }, (P, t, w, n) => { P.root.position.y = .1 + sin(t * 1.2) * .1; P.robe.rotation.y = sin(t * .8) * .15; P.robe.rotation.x = w * .08; P.head.rotation.z = sin(t * .9) * .12; P.head.rotation.x = n * .3; P.head.rotation.y = sin(t * .5) * .4 * (1 - n); P.armL.rotation.z = -.35 + sin(t * 1.4) * .25 - n * .4; P.armR.rotation.z = -.05 + sin(t * 1.1) * .08; P.low.rotation.x = sin(t * 2.2) * .18; }),

  A('legendary', 'creature', 'mill-dragonfly', 'Windmill Dragonfly', 'hover', 3, 4.4, 'When it lands, every windmill in the valley starts to spin.', {
    body: [0, 3, 0, () => [ball('#2f9a94', 1.2, 1.15, 1.7, 0, 0, .2, 10), many(6, i => ball(i % 2 ? '#ffc23a' : '#2f9a94', .72 - i * .06, .68 - i * .06, .8, 0, -.05 - i * i * .035, -.95 - i * .58, 8)), two(i => many(3, k => R(cyl('#5a3f3a', .05, .04, .9, i * .55, -.65, .7 - k * .4, 4), 0, 0, i * .5))), two(i => [cyl('#7a4a34', .1, .14, .7, i * .5, .6, k0(i), 6)]), ball(glow('#ffe58a', 1.1), .55, .6, .8, 0, -.95, -4, 8)]],
    head: [0, 3.05, 1.35, () => [ball('#3fb8ac', .95, .85, .8, 0, 0, 0, 9), two(i => [ball(glow('#ff8f3a', .8), .85, .95, .75, i * .5, .2, .15, 9), ball(INK, .28, .36, .14, i * .52, .2, .53, 7), ball('#ffffff', .12, .12, .06, i * .52 + .08, .34, .6, 5), R(cyl('#5a3f3a', .03, .04, .7, i * .2, .7, .1, 4), .3, 0, -i * .4)]), smile(-.12, .4, .18)]],
    r1: [-.75, 3.95, .2, () => vane('#fff0d0', '#e0503f')],
    r2: [.75, 3.95, .2, () => vane('#ffd98a', '#e0503f')],
  }, (P, t, w, n) => { const y = sin(t * 1.9) * .2; P.root.position.y = y; P.r1.rotation.set(0, t * 7, 0); P.r2.rotation.set(0, -t * 7 + .7, 0); P.root.rotation.x = w * .1 + sin(t * 1.1) * .05; P.root.rotation.z = sin(t * 1.3) * .08; P.head.rotation.y = sin(t * .9) * .45 * (1 - n); P.head.rotation.z = n * sin(t * 4) * .2; P.body.rotation.x = sin(t * 2.4) * .05; }),

  A('legendary', 'monster', 'gourd-manor', 'The Walking Manor', 'wander', 1.3, 6.3, 'Nine rooms, four legs, and nobody has ever paid rent.', {
    body: [0, 1.7, 0, () => [pumpkin(4, 3, '#e8702a', 0, 0, 0, 9), [[-.8, 1.85, 1.75, .62], [.8, 1.85, 1.75, .62]].map(([x, y, z, s]) => [box('#5a3040', s * 1.5, s * 1.7, .3, x, y, z), box(glow('#ffdc5a', 1.1), s * 1.2, s * 1.4, .3, x, y, z + .06), box('#5a3040', .08, s * 1.4, .36, x, y, z + .06), box('#5a3040', s * 1.2, .08, .36, x, y, z + .06)]), box('#5a3040', 1.15, 1.1, .4, 0, .75, 1.8), box(glow('#ffdc5a', 1.1), .9, .85, .4, 0, .75, 1.86), two(i => box('#fff0d0', .2, .24, .46, i * .2, 1.06, 1.88)), box('#fff0d0', .2, .24, .46, .05, .45, 1.88), two(i => [box(glow('#ffdc5a', 1.1), .3, .6, .6, i * 1.88, 1.6, .2), R(cone('#6b4a8a', .75, 1.3, i * 1.15, 3.15, -.5, 6), 0, 0, -i * .25)]), cone('#6b4a8a', 1.35, 1.7, 0, 3.55, .1, 7), box('#8a7480', .45, 1.2, .45, .85, 3.55, .3), box('#5a3040', 1.8, .14, .7, 0, .2, 2)]],
    legsA: [0, 0, 0, () => [[-1, 1], [1, -1]].map(([x, z]) => root4(x, z))],
    legsB: [0, 0, 0, () => [[1, 1], [-1, -1]].map(([x, z]) => root4(x, z))],
    puff: [.85, 6, .3, () => [ball('#e4d8ee', .5, .42, .5, 0, 0, 0, 7), ball('#cfc0dc', .36, .34, .36, .2, .15, 0, 6)]],
    bat: [0, 5, 0, () => [ball('#4a3a6a', .3, .3, .3, 2.6, 0, 0, 6), two(i => R(box('#5a4a80', .6, .05, .34, 2.6 + i * .38, .08, 0), 0, 0, i * .35)), ball('#4a3a6a', .3, .3, .3, -2.4, .5, .6, 6), two(i => R(box('#5a4a80', .6, .05, .34, -2.4 + i * .38, .58, .6), 0, 0, i * .35))]],
  }, (P, t, w, n) => { shuffle(P.legsA, P.legsB, t, w, .5, 4.5); P.body.position.y = 1.7 + sin(t * 1.6) * .08 + abs(sin(t * 4.5)) * .14 * w; P.body.rotation.z = sin(t * 4.5) * .06 * w + sin(t * .9) * .03; P.body.rotation.x = n * .1; P.bat.rotation.y = t * .9; P.bat.position.y = 4.9 + sin(t * 3) * .2; const a = (t * .5) % 1; P.puff.position.set(.85 + a * .4, 5.7 + a * .7, .3 - a * .5); P.puff.scale.setScalar(sin(a * PI) + .05); }),

  A('secret', 'creature', 'star-hare', 'The Midnight Hare', 'shy', 3.4, 5.9, 'Farmers plant by the stars. The stars planted her.', {
    body: [0, 0, 0, () => { const d = mat('#2b3a9a', { emissive: '#1f2c86', ei: .55 }), s = glow('#fff0a8', 1.3);
      const pts = [[-.55, 1.1, 1.0], [.1, .8, 1.32], [.6, 1.35, 1.05], [.3, 2.0, 1.0], [-.35, 1.95, 1.0], [1.12, 1.2, -.1], [1.05, 1.9, -.4], [.95, .8, -.9], [-1.12, 1.2, -.1], [-1.05, 1.9, -.4], [-.95, .8, -.9]];
      return [ball(d, 2.2, 2.5, 2.5, 0, 1.4, -.1, 12), ball(d, 1.05, 1.2, 1.7, -.9, .7, -.3, 9), ball(d, 1.05, 1.2, 1.7, .9, .7, -.3, 9), two(i => [ball(d, .55, .4, 1.4, i * .8, .2, .7, 8), ball(d, .42, .95, .45, i * .45, 1.1, 1, 7)]), ball(s, .75, .75, .75, 0, 1, -1.5, 8), pts.map(p => rock(s, .2, .2, .2, ...p)), [[0, 1], [1, 2], [2, 3], [3, 4], [4, 0], [5, 6], [5, 7], [8, 9], [8, 10]].map(([a, b]) => line(s, pts[a], pts[b]))]; }],
    head: [0, 3, .45, () => { const d = mat('#2b3a9a', { emissive: '#1f2c86', ei: .55 }), s = glow('#fff0a8', 1.3); return [ball(d, 1.35, 1.25, 1.35, 0, .1, .1, 11), ball(d, .8, .6, .6, 0, -.15, .65, 8), two(i => [ball(s, .36, .44, .2, i * .38, .28, .64, 8), rock(s, .12, .12, .1, i * .3, -.12, .92)]), ball(s, .18, .13, .12, 0, .02, .95, 6)]; }],
    earL: [-.32, .6, 0, () => ear(-1), 'head'], earR: [.32, .6, 0, () => ear(1), 'head'],
  }, (P, t, w, n) => { const h = abs(sin(t * 4)); P.root.position.y = h * .7 * w; P.root.rotation.x = -cos(t * 4) * sin(t * 4) * .2 * w; P.body.scale.y = 1 + sin(t * 1.6) * .02; P.head.position.y = 3 + sin(t * 1.6) * .05; P.head.rotation.y = sin(t * .7) * .5 * (1 - n); P.earL.rotation.z = .12 + sin(t * 1.3) * .08 + max(0, sin(t * .9)) * .3; P.earR.rotation.z = -.12 - sin(t * 1.5) * .08; P.earR.rotation.x = -n * .25; P.earL.rotation.x = -n * .25; }),

  A('secret', 'thing', 'circle-keeper', 'Keeper of the Circles', 'hover', 1, 5.8, 'It signs its name in the wheat. The name is very long.', {
    core: [0, 3.2, 0, () => [ball('#fff6e0', 1.7, 1.7, 1.7, 0, 0, 0, 14), ball(glow('#3fe0b0', .9), 1.05, 1.05, .5, 0, 0, .64, 12), ball(INK, .3, .72, .2, 0, 0, .86, 9), ball('#ffffff', .18, .18, .1, .2, .28, .9, 6), many(8, (i, a) => R(cone('#ffb52e', .13, .6, sin(a) * 1.0, cos(a) * 1.0, -.1, 5), 0, 0, -a))]],
    r1: [0, 3.2, 0, () => [torus('#f0b93a', 1.7, .1), many(20, (i, a) => R(ball('#ffdc7a', .17, .46, .17, sin(a) * 1.83, cos(a) * 1.83, 0, 5), 0, 0, -a + .5))]],
    r2: [0, 3.2, 0, () => [torus('#d98a2e', 2.15, .09), many(6, (i, a) => [torus('#f0b93a', .3, .06, sin(a) * 2.15, cos(a) * 2.15, 0), ball('#fff0c0', .24, .24, .24, sin(a) * 2.15, cos(a) * 2.15, 0, 6)])]],
    r3: [0, 3.2, 0, () => [torus(glow('#a8ffd0', 1), 2.6, .05), many(4, (i, a) => rock(glow('#a8ffd0', 1), .4, .4, .4, sin(a) * 2.6, cos(a) * 2.6, 0))]],
    mark: [0, .06, 0, () => { const m = glow('#a8ffd0', 1); return [2.1, 1.3].map(q => R(torus(m, q, .05), PI / 2)).concat(many(6, (i, a) => R(torus(m, .3, .05, sin(a) * 1.7, 0, cos(a) * 1.7), PI / 2))); }],
  }, (P, t, w, n) => { const y = 3.2 + sin(t * 1.1) * .16; for (const k of ['core', 'r1', 'r2', 'r3']) P[k].position.y = y; P.core.rotation.y = sin(t * .6) * .6 * (1 - n); P.core.rotation.x = sin(t * .8) * .15 * (1 - n) + n * .1; P.r1.rotation.set(t * .8, .4, t * .5); P.r2.rotation.set(1.1, t * .6, t * .3); P.r3.rotation.set(t * .35, t * .45 + 1, 0); P.mark.rotation.y = -t * .5; P.mark.scale.setScalar(1 + sin(t * 2) * .06); }),
];
// fixed pseudo random -1..1 for part builders
function rr2(i) { return ((i * 7919 % 97) / 97) * 2 - 1; }
// patchwork: columns of 4 patches from x0 (side 0 = middle piece)
function quilt(x0, n, side) {
  const c = ['#e0503f', '#4f86d6', '#ffc23a', '#6fb06a', '#fff0d8', '#b45cc0', '#f08a3a', '#4fc0a8'], out = [], cols = side ? [0, 1] : [-.5, .5];
  cols.forEach((q, i) => { for (let k = 0; k < 4; k++) { const x = side ? side * (.4 + q * .75) : q * .75, s = side && q ? .72 : 1; if (side && q && (k === 0 || k === 3)) continue; out.push(box(c[(k * 3 + i * 2 + (side + 1) * 3) % 8], .76, .14, .72 * s, x, 0, -1.05 + k * .7), box('#fffaf0', .1, .16, .1, x + .2, 0, -.9 + k * .7)); } });
  return out;
}

const k0 = i => i * .0 + .2;
const vane = (a, b) => [ball('#7a4a34', .4, .3, .4, 0, 0, 0, 7), ...many(4, (i, q) => { const g = group(box('#7a4a34', .1, .08, 2.7, 0, 0, 1.35), box(i % 2 ? a : b, .75, .07, 1.9, .3, .02, 1.75)); g.rotation.set(0, q, 0); return g; })];
const root4 = (x, z) => [R(cyl('#7a5238', .3, .46, 1.7, x * 1.15, 1.45, z * 1.0, 7), -z * .7, 0, x * .7), R(cyl('#8f6444', .16, .32, 1.3, x * 1.72, .6, z * 1.5, 7), PI - z * -.12, 0, x * -.1), ...[-1, 0, 1].map(k => R(cone('#8f6444', .15, .8, x * 1.75 + k * .28, .1, z * 1.5 + .3 * (z > 0 ? 1 : -1), 5), z * PI / 2, 0, -k * .5 * z))];
const line = (m, a, b) => { const p = new THREE.Vector3(...a), q = new THREE.Vector3(...b), d = q.clone().sub(p), c = cyl(m, .025, .025, d.length(), 0, 0, 0, 4); c.position.copy(p).addScaledVector(d, .5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return c; };
const ear = i => [ball(mat('#2b3a9a', { emissive: '#1f2c86', ei: .55 }), .5, 2.1, .32, 0, 1, 0, 9), ball(glow('#8f9bff', .7), .26, 1.5, .1, 0, .95, .14, 8)];

export default {
  look: { sky: '#b9707f', fog: ['#b9707f', 34, 150], hemi: ['#f0d0f4', '#a87850', 1.55], sun: ['#ffbe86', 1.7, [-50, 60, 45]] },
  buildScenery, anomalies,
};
