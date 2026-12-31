// The gates: buildArch(E, { label, style }) -> { group, update(dt, t) }. Opening 5 wide and 5.5 tall, at the origin, front +z.
// style = woods | swamp | pines | frost | fields | lodge. Also exports Build: natural timber, limbs and stones made of E.mat materials (used by zones).
import * as THREE from 'three';
import { mergeGeometries } from '../vendor/addons/utils/BufferGeometryUtils.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), BASE = new URL('..', import.meta.url).href;
export const rng = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const h3 = (x, y, z) => { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); };
const n3 = (x, y, z) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = q => q * q * (3 - 2 * q), u = f(x - i), v = f(y - j), w = f(z - k), L = (a, b, t) => a + (b - a) * t; return L(L(L(h3(i, j, k), h3(i + 1, j, k), u), L(h3(i, j + 1, k), h3(i + 1, j + 1, k), u), v), L(L(h3(i, j, k + 1), h3(i + 1, j, k + 1), u), L(h3(i, j + 1, k + 1), h3(i + 1, j + 1, k + 1), u), v), w); };

// The photo materials are triplanar in local space, with the grain along local y. So pieces are sorted by their main direction into
// three meshes per material (y up, y along x, y along z): the grain then runs along every beam.
const AX = [new THREE.Quaternion(), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, -Math.PI / 2)), new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0))];
export class Build {
  constructor(E, seed = 7) { this.E = E; this.r = rng(seed); this.b = new Map(); }
  add(mat, geo, tint = '#777', dir = null, shade = null) {
    const a = dir ? [Math.abs(dir.y), Math.abs(dir.x), Math.abs(dir.z)] : [1, 0, 0], k = a.indexOf(Math.max(...a)), p = geo.attributes.position, c = new Float32Array(p.count * 3), t = new THREE.Color(tint), v = V(0, 0, 0), one = .82 + this.r() * .36;
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const s = one * (.72 + .5 * n3(v.x * .9, v.y * .5, v.z * .9)) * (shade ? shade(v) : 1); c[i * 3] = t.r * s; c[i * 3 + 1] = t.g * s; c[i * 3 + 2] = t.b * s; }
    geo.setAttribute('color', new THREE.BufferAttribute(c, 3)); geo.deleteAttribute('uv'); if (k) geo.applyQuaternion(AX[k].clone().invert()); if (geo.index) geo = geo.toNonIndexed();
    const id = mat + '|' + k; (this.b.get(id) || this.b.set(id, []).get(id)).push(geo); return this;
  }
  // squared timber or board from a to b; w along `side`, d across; worn edges, uneven
  board(mat, a, b, w, d, tint, { side = V(1, 0, 0), wear = .05, shade } = {}) {
    const y = b.clone().sub(a), L = y.length(); y.normalize(); const z = side.clone().cross(y).normalize(), x = y.clone().cross(z), n = Math.max(1, Math.min(8, Math.round(L / 1.6))), g = new THREE.BoxGeometry(w, L, d, 1, n, 1), p = g.attributes.position, s = this.r() * 99;
    for (let i = 0; i < p.count; i++) { const X = p.getX(i), Y = p.getY(i), Z = p.getZ(i), q = Math.round((Y / L + .5) * n), e = q === 0 || q === n ? 2.2 : 1; p.setXYZ(i, X + (h3(q, s, X > 0 ? 1 : 2) - .5) * wear * 2 * Math.min(1, w * 2), Y + (h3(X > 0 ? 3 : 4, s, Z > 0 ? 1 : 2) - .5) * wear * (e > 1 ? 4 : 0), Z + (h3(q, s + 5, Z > 0 ? 1 : 2) - .5) * wear * Math.min(1, d * 3)); }
    g.computeVertexNormals(); g.applyMatrix4(new THREE.Matrix4().makeBasis(x, y, z).setPosition(a.clone().add(b).multiplyScalar(.5))); return this.add(mat, g, tint, y, shade);
  }
  // round limb, trunk, rope or wire through points
  limb(mat, pts, r0, r1, tint, { seg = 10, rough = .22, ridge = .1, n = 0, flare = 0, shade } = {}) {
    const C = new THREE.CatmullRomCurve3(pts), L = C.getLength(); n ||= Math.max(2, Math.min(26, Math.round(L / .5))); const g = new THREE.TubeGeometry(C, n, 1, seg, false), p = g.attributes.position, q = V(0, 0, 0), v = V(0, 0, 0), s = this.r() * 50;
    for (let i = 0; i <= n; i++) { const t = i / n; C.getPointAt(t, q); const R = r0 + (r1 - r0) * t + flare * Math.exp(-t * L * 1.1); for (let j = 0; j <= seg; j++) { const k = i * (seg + 1) + j, a = (j % seg) / seg * 6.283; v.fromBufferAttribute(p, k).sub(q); const f = R * (1 + (n3(Math.cos(a) * 1.4 + s, t * L * .55, Math.sin(a) * 1.4) - .5) * rough * 2 + Math.sin(a * 5 + t * L * .6 + s) * ridge); p.setXYZ(k, q.x + v.x * f, q.y + v.y * f, q.z + v.z * f); } }
    g.computeVertexNormals(); const N = g.attributes.normal; for (let i = 0; i <= n; i++) { const a = i * (seg + 1), b = a + seg; v.fromBufferAttribute(N, a).add(q.fromBufferAttribute(N, b)).normalize(); N.setXYZ(a, v.x, v.y, v.z); N.setXYZ(b, v.x, v.y, v.z); }
    return this.add(mat, g, tint, pts[pts.length - 1].clone().sub(pts[0]).normalize(), shade);
  }
  // lump: field stone, snow cap, moss pad, soil
  lump(mat, x, y, z, w, h, d, tint, { rough = .35, det = 2, shade } = {}) {
    const g = new THREE.IcosahedronGeometry(.5, det), p = g.attributes.position, v = V(0, 0, 0), s = this.r() * 90; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const f = 1 + (n3(v.x * 2.6 + s, v.y * 2.6, v.z * 2.6) - .5) * rough * 2 + (n3(v.x * 7 + s, v.y * 7, v.z * 7) - .5) * rough * .5; p.setXYZ(i, v.x * f * w + x, v.y * f * h + y, v.z * f * d + z); }
    // smooth normals although the icosahedron has no index
    const m = new Map(); g.computeVertexNormals(); const N = g.attributes.normal, key = i => `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`; for (let i = 0; i < p.count; i++) { const k = key(i), q = m.get(k) || m.set(k, V(0, 0, 0)).get(k); q.x += N.getX(i); q.y += N.getY(i); q.z += N.getZ(i); } for (let i = 0; i < p.count; i++) { const q = m.get(key(i)).clone().normalize(); N.setXYZ(i, q.x, q.y, q.z); }
    return this.add(mat, g, tint, null, shade);
  }
  done(parent = new THREE.Group(), cast = true) { for (const [id, gs] of this.b) { const [mat, k] = id.split('|'), m = new THREE.Mesh(mergeGeometries(gs), this.E.mat(mat, { vc: true })); m.quaternion.copy(AX[+k]); m.castShadow = cast; m.receiveShadow = true; parent.add(m); } this.b.clear(); return parent; }
}

// ---------- the sign: routed letters with old paint on real wood
let woodImg; const wood = () => woodImg ||= new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = BASE + 'assets/mat/wood_d.webp'; });
let fontP; const font = () => fontP ||= (async () => { try { const f = new FontFace('Gate Sign', `url(${BASE}fonts/barlow-condensed-700.woff2)`); document.fonts.add(await f.load()); } catch { /* a system font then */ } })();
function signTex(label, frost) {
  const W = 1024, H = 400, mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; }, cv = mk(), em = mk(), map = new THREE.CanvasTexture(cv), glow = new THREE.CanvasTexture(em); map.colorSpace = glow.colorSpace = THREE.SRGBColorSpace; map.anisotropy = glow.anisotropy = 8;
  const g = cv.getContext('2d'); g.fillStyle = '#3a2f25'; g.fillRect(0, 0, W, H);
  Promise.all([wood(), font()]).then(([img]) => { const r = rng(label.length * 77 + 5), words = label.toUpperCase().split(' '), lines = words.length > 1 ? [words.slice(0, -1).join(' '), words.at(-1)] : words;
    for (let b = 0; b < 3; b++) { const y = b * H / 3; if (img) { g.save(); g.beginPath(); g.rect(0, y, W, H / 3); g.clip(); g.translate(W / 2, y + H / 6); g.rotate(Math.PI / 2); g.drawImage(img, -300 + b * 60, -W / 2, 600, W); g.restore(); } g.fillStyle = `rgba(${b === 1 ? '22,16,10' : '14,11,8'},${.42 + r() * .14})`; g.fillRect(0, y, W, H / 3); g.fillStyle = 'rgba(0,0,0,.8)'; g.fillRect(0, y - 2, W, 4); }
    const L = mk(), l = L.getContext('2d'); l.textAlign = 'center'; l.textBaseline = 'middle'; lines.forEach((s, i) => { let z = lines.length > 1 ? 205 : 270; l.font = `700 ${z}px "Gate Sign", sans-serif`; const w = l.measureText(s).width; if (w > W - 110) { z *= (W - 110) / w; l.font = `700 ${z}px "Gate Sign", sans-serif`; } l.fillStyle = '#fff'; l.fillText(s, W / 2 + (r() - .5) * 14, lines.length > 1 ? 108 + i * 188 : H / 2 + 8); });
    const tint = c => { const q = mk(), x = q.getContext('2d'); x.drawImage(L, 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = c; x.fillRect(0, 0, W, H); return q; };
    g.drawImage(tint('rgba(0,0,0,.9)'), -5, -6); g.drawImage(tint('rgba(150,125,92,.5)'), 3, 4);     // cut edge: shadow above, light below
    l.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 900; i++) { l.globalAlpha = .25 + r() * .6; const w = 6 + r() * 60; l.fillRect(r() * W, r() * H, w, .6 + r() * 1.8); } for (let i = 0; i < 260; i++) { l.globalAlpha = r() * .7; l.beginPath(); l.ellipse(r() * W, r() * H, 2 + r() * 10, 1 + r() * 4, 0, 0, 7); l.fill(); }
    g.drawImage(tint(frost ? '#c9d3da' : '#cbbd9c'), 0, 0);
    for (let i = 0; i < 26; i++) { const x = r() * W, w = 6 + r() * 26, q = g.createLinearGradient(0, 0, 0, H); q.addColorStop(0, 'rgba(8,6,4,.42)'); q.addColorStop(.3 + r() * .6, 'rgba(8,6,4,0)'); g.fillStyle = q; g.fillRect(x, 0, w, H); }
    const e = em.getContext('2d'); e.fillStyle = '#000'; e.fillRect(0, 0, W, H); e.drawImage(tint('#a3977c'), 0, 0); map.needsUpdate = glow.needsUpdate = true; });
  return { map, glow };
}

// ---------- fog that fills the gate: seven torn sheets, darker than the air around it
const FOG = `varying vec3 p; varying float dv, sd; uniform float time; uniform vec3 col, lam;
  float h(vec2 q){ return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5); } float n(vec2 q){ vec2 i = floor(q), f = fract(q); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
  float fb(vec2 q){ return n(q) * .5 + n(q * 2.1 + 3.) * .3 + n(q * 4.3 + 7.) * .2; }
  void main(){ vec2 q = p.xy * vec2(.42, .5) + vec2(sd * 3.7 + time * .05 * (mod(sd, 2.) * 2. - 1.), sd - time * .07); float k = fb(q + fb(q * 1.6 - time * .04) * 1.3);
    float o = step(.8, abs(p.z)), e = smoothstep(2.95, 2.1 - o, abs(p.x) + (k - .5) * o) * mix(smoothstep(6.3, 4.2, p.y + (k - .5) * 1.6), smoothstep(2.1, .1, p.y + (k - .5) * 2.4) * smoothstep(-.2, .25, p.y) * .75, o), a = e * smoothstep(.2, .66, k + (1. - p.y / 6.) * .22) * .56 * smoothstep(.2, 1.4, dv);
    gl_FragColor = vec4(col * mix(.22, 2.3, smoothstep(.38, .74, k)) * (1.25 - p.y * .1) + lam * smoothstep(.35, .75, k) / (1. + dv * dv * .03), a);
    #include <colorspace_fragment>
  }`;
function fogSheets(E) {
  const gs = []; for (let i = 0; i < 7; i++) { const g = new THREE.PlaneGeometry(6, 6.4, 1, 1).translate(0, 3.15, (i - 3) * .24), s = new Float32Array(4).fill(i + 1); g.setAttribute('s', new THREE.BufferAttribute(s, 1)); gs.push(g); }
  for (const z of [-1.9, -1.35, -.95, .95, 1.35, 1.9]) { const g = new THREE.PlaneGeometry(6.4, 2.6).translate(0, 1.1, z); g.setAttribute('s', new THREE.BufferAttribute(new Float32Array(4).fill(11 + z * 2), 1)); gs.push(g); }   // it creeps out over the ground
  const u = { time: { value: 0 }, col: { value: new THREE.Color() }, lam: { value: new THREE.Color() } }, m = new THREE.Mesh(mergeGeometries(gs), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: u, fragmentShader: FOG, vertexShader: 'attribute float s; varying vec3 p; varying float dv, sd; void main(){ p = position; sd = s; vec4 m = modelViewMatrix * vec4(position, 1.); dv = -m.z; gl_Position = projectionMatrix * m; }' }));
  m.renderOrder = 6; return { mesh: m, update(dt) { u.time.value += dt; u.col.value.copy(E.scene.fog.color).multiplyScalar(.62); const L = E.lantern; u.lam.value.set(L.color).lerp(u.col.value.clone().setScalar(.62), .55).multiplyScalar(.085 * L.k * L.power); } };
}

// ---------- one look per place
const both = f => { f(-1); f(1); }, damp = v => .45 + .55 * Math.min(1, Math.max(0, v.y / 2.2));   // dark, wet foot
const STYLES = {
  // two old trees bent over the path until their crowns grew into each other
  woods(B, r) {
    both(s => {
      B.limb('bark', [V(s * 3.5, -.5, 0), V(s * 3.2, 1.4, .1 * s), V(s * 3.35, 3.8, -.15), V(s * 3.3, 6.2, .1), V(s * 2.2, 8.2, .15 * s), V(s * -.6, 9.1, .35 * s), V(s * -3.2, 8.7, .5 * s)], .62, .2, '#84766a', { seg: 14, flare: .55, shade: damp });
      for (let i = 0; i < 6; i++) { const a = i / 6 * 6.28 + r(), k = 1.3 + r() * 1.1, ox = Math.cos(a) * k * (Math.cos(a) * s < 0 ? .5 : 1); B.limb('bark', [V(s * 3.45, .75, 0), V(s * 3.45 + ox * .5, .32, Math.sin(a) * k * .5), V(s * 3.45 + ox, -.2, Math.sin(a) * k)], .3, .08, '#6a5c4e', { seg: 7, n: 6 }); }
      for (let i = 0; i < 7; i++) { const x = s * (3.3 - i * .75), y = 6.6 + Math.min(2.2, i * .7), d = r() * 2 - 1; B.limb('bark', [V(x, y, 0), V(x + s * (.7 + r()), y + 1 + r(), d), V(x + s * (1 + r() * 2), y + 1.8 + r() * 1.8, d * 2)], .16, .025, '#6e6257', { seg: 6, n: 7 }); }
      B.limb('moss', [V(s * 3.5, -.5, 0), V(s * 3.2, 1.4, .1 * s), V(s * 3.35, 3.8, -.15), V(s * 3.3, 6.2, .1), V(s * 2.2, 8.2, .15 * s), V(s * -.6, 9.1, .35 * s)], .6, .27, '#565c3a', { seg: 18, flare: .5, rough: .42, ridge: .05, n: 40, shade: damp });   // the same trunk in moss: it shows where the bark lies lower
    });
    return ['fern_a', E => both(s => { put(E, this_, 'fern_a', s * 4.4, 0, .9, 1.1); put(E, this_, 'fern_a', s * 4.1, 0, -1.1, .9); })];
  },
  swamp(B, r) {
    both(s => {
      for (let i = 0; i < 4; i++) { const p = []; for (let k = 0; k <= 7; k++) { const h = k / 7, a = i * 1.57 + h * 4.6, w = .95 * (1 - h) ** 2 + .3; p.push(V(s * (3.3 - Math.max(0, h - .75) * 4) + Math.cos(a) * w * .6 + s * (1 - h) * .25, h * 8.8 - .5, Math.sin(a) * w)); } B.limb('bark', p, .34, .17, ['#5d5a48', '#6b6450', '#4e5040', '#625a48'][i], { seg: 9, shade: damp }); }
      B.limb('bark', [V(s * 3, 7.6, 0), V(s * 1.4, 8.5, .1), V(s * -1.4, 8.6, -.1), V(s * -3.4, 8.2, .1)], .3, .14, '#5d5a48'); for (let i = 0; i < 4; i++) B.limb('bark', [V(s * 3.3, 7 + i * .4, 0), V(s * (4.2 + r()), 8 + r(), r() - .5), V(s * (4.6 + r() * 1.6), 8.6 + r() * 1.4, r() * 3 - 1.5)], .15, .025, '#55513f', { seg: 6 });
    });
    for (const [x, y, z, k] of [[-3.4, 7.9, .3, 1.1], [-1.9, 8.5, -.2, .8], [2.2, 8.5, .25, .8], [3.6, 7.9, -.2, 1.2], [4.5, 8.3, .3, 1], [-4.6, 8.3, .3, 1]]) for (let i = 0; i < 7; i++) { const a = r() * .5 - .25, b = r() * .3 - .15, l = k * (.7 + r() * 1.5); B.limb('moss', [V(x + a, y, z + b), V(x + a * 1.3, y - l * .5, z + b * 1.4), V(x + a * .9 + r() * .1, y - l, z + b)], .06, .008, '#5c6248', { seg: 5, rough: .8, n: 7 }); }
    return [() => {}];
  },
  // peeled logs, notched and tied
  pines(B, r) {
    both(s => { B.limb('bark', [V(s * 3.05, -.5, 0), V(s * 3, 4, .05), V(s * 3.08, 9, 0)], .52, .4, '#8a7565', { seg: 14, rough: .1, ridge: .03, shade: damp }); B.limb('bark', [V(s * 2.9, 6.7, 0), V(s * 1.6, 8.25, 0)], .2, .18, '#7a6758', { seg: 8, rough: .1 }); B.limb('bark', [V(s * 5.2, -.4, 0), V(s * 3.2, 5.6, 0)], .27, .2, '#7a6758', { seg: 9, rough: .12, shade: damp });
      for (let i = 0; i < 4; i++) B.limb('sack', Array.from({ length: 9 }, (_, k) => V(s * 3.05 + Math.cos(k / 8 * 6.283) * .52, 8.05 + i * .13 + k * .012, Math.sin(k / 8 * 6.283) * .52)), .06, .06, '#8d7a5c', { seg: 5, n: 14 }); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.28; B.lump('stone', s * 3.1 + Math.cos(a) * .8, .08 + r() * .12, Math.sin(a) * .8, .6 + r() * .4, .45 + r() * .3, .6 + r() * .3, '#7d7a74'); } });
    B.limb('bark', [V(-4.7, 8.35, 0), V(0, 8.25, .03), V(4.6, 8.45, 0)], .4, .34, '#8a7565', { seg: 12, rough: .1, ridge: .03 }); return [() => {}];
  },
  frost(B, r) { frame(B, r, '#7c7a77'); both(s => { B.lump('snow', s * 3.2, -.12, 0, 3, 1.1, 2.4, '#cfd8e2', { rough: .3, det: 4 }); B.lump('snow', s * 3, 9.04, 0, 1.1, .4, 1.05, '#dfe6ee', { rough: .2 }); }); for (let i = 0; i < 9; i++) B.lump('snow', -3.8 + i * .95, 8.66, (r() - .5) * .1, 1.5, .3 + r() * .22, .82, '#dfe6ee', { rough: .22 }); return ['icicles', E => { for (const x of [-2.6, .2, 2.7]) for (const z of [.3, -.3]) put(E, this_, 'icicles', x, 7.96, z, .8 + Math.abs(x) * .06); }]; },
  fields(B, r) { frame(B, r, '#746a5e'); both(s => { for (let i = 0; i < 5; i++) B.board('wood', V(s * 3.4, .9 + i * .03 + (i % 3) * .75, .1), V(s * (5.4 + r() * .9), .7 + (i % 3) * .72 + r() * .3, .12 + r() * .1), .1, .32, '#7e7466', { side: V(0, 0, 1) }); });
    return ['corn_a', 'corn_b', 'grass_b', E => both(s => { put(E, this_, 'corn_a', s * 5, 0, -.9, 1, s); put(E, this_, 'corn_b', s * 5.9, 0, .8, 1, s * 2); put(E, this_, 'corn_a', s * 7, 0, -.3, 1.05, s * 3); put(E, this_, 'grass_b', s * 4, 0, .9, .7); })]; },
  lodge(B, r) { frame(B, r, '#6c5c4c'); both(s => { for (let i = 0; i < 12; i++) { const a = i / 6 * 6.28 + (i > 5 ? .5 : 0); B.lump('stone', s * 3.1 + Math.cos(a) * .62, .2 + (i > 5 ? .5 : 0), Math.sin(a) * .62, .6 + r() * .35, .5 + r() * .2, .6 + r() * .3, ['#77756f', '#66655f', '#837d72'][i % 3], { rough: .6 }); } B.board('wood', V(s * 3, 5.1, .4), V(s * 3, 5.05, 1.5), .14, .16, '#6d5d4c'); }); return ['lantern_old', E => both(s => { put(E, this_, 'lantern_old', s * 3, 4.0, 1.35, 1); warmGlass(this_.children.at(-1)); })]; },
};
// squared old barn timber: two posts, lintel, braces, iron straps
function frame(B, r, tint) { both(s => { B.board('wood', V(s * 3.08, -.6, 0), V(s * 3 + (r() - .5) * .16, 9, (r() - .5) * .14), .92, .86, tint, { wear: .06, shade: damp }); B.board('wood', V(s * 2.75, 6.6, 0), V(s * 1.45, 8.05, 0), .3, .3, tint); B.board('metal', V(s * 2.56, 8.3, .45), V(s * 3.44, 8.3, .45), .3, .05, '#5c4c40', { side: V(0, 1, 0), wear: .01 }); B.board('metal', V(s * 2.56, 8.3, -.45), V(s * 3.44, 8.3, -.45), .3, .05, '#5c4c40', { side: V(0, 1, 0), wear: .01 }); }); B.board('wood', V(-4.6, 8.32, 0), V(4.5, 8.24, 0), .7, .74, tint, { side: V(0, 1, 0), wear: .07 }); }
// the panes of the scanned lantern are white: this makes them look like old amber glass
export const warmGlass = o => { o?.traverse(m => { if (m.isMesh) { m.material = m.material.clone(); m.material.color?.set('#a8693a'); } }); return o; };
let this_ = null; const put = (E, parent, n, x, y, z, s = 1, ry = 0) => { if (!E.env[n]) return; const o = E.prop(n); o.position.set(x, y, z); o.rotation.y = ry; o.scale.setScalar(s); parent.add(o); };

export function buildArch(E, { label = '', style = 'lodge' } = {}) {
  const group = new THREE.Group(), S = STYLES[style] || STYLES.lodge, r = rng(style.length * 31 + style.charCodeAt(0)), B = new Build(E, 11 + style.length), rest = S(B, r); B.done(group);
  const names = rest.filter(n => typeof n === 'string'), after = rest.at(-1); let gone = false; E.loadEnv(names).then(() => { if (gone) return; this_ = group; after(E); }).catch(() => {});
  // the sign hangs on two chains and moves a little
  const sign = new THREE.Group(), SB = new Build(E, 5), T = signTex(label, style === 'frost'), top = { woods: 8.75, swamp: 8.5 }[style] || 8.0; sign.position.y = top;
  const y = 6.62 - top, w = 5.1, h = 2; for (let i = 0; i < 3; i++) SB.board('wood', V(-w / 2 - .06 - r() * .1, y + (i - 1) * h / 3, 0), V(w / 2 + .06 + r() * .1, y + (i - 1) * h / 3 + (r() - .5) * .03, 0), h / 3 - .02, .2, '#5d5044', { side: V(0, 1, 0), wear: .02 });
  both(s => { for (let k = 0, n = Math.ceil((-y - h / 2) / .2); k <= n; k++) { const g = new THREE.TorusGeometry(.085, .026, 5, 8); g.scale(.75, 1.35, 1); if (k % 2) g.rotateY(Math.PI / 2); g.translate(s * 1.9, -k * .19 + .05, 0); SB.add('metal', g, '#4a4038'); } }); SB.done(sign);
  const fm = new THREE.MeshStandardMaterial({ map: T.map, emissiveMap: T.glow, emissive: '#ffffff', emissiveIntensity: .22, roughness: .92 }), fg = new THREE.PlaneGeometry(w, h); for (const s of [1, -1]) { const m = new THREE.Mesh(fg, fm); m.position.set(0, y, s * .125); m.rotation.y = s > 0 ? 0 : Math.PI; m.receiveShadow = true; sign.add(m); } group.add(sign);
  const fog = fogSheets(E); group.add(fog.mesh); let c = label.length;
  return { group, update(dt) { c += dt; fog.update(dt); sign.rotation.x = Math.sin(c * .9) * .025 + Math.sin(c * 2.3) * .008; sign.rotation.z = Math.sin(c * .6) * .006; }, dispose() { gone = true; T.map.dispose(); T.glow.dispose(); fm.dispose(); } };
}
