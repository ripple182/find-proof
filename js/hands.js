// First-person hands: old lantern on the left, camera on the right. Real hands (assets/env/hand_*.glb, made by art/hands.py).
// They have their own light rig in the shader (flame, moon, soft fill, a small room for reflections): the game's lantern sits
// 40 cm away and would burn them out. Everything is small (scale .45) and close to the eye, so it does not poke through walls.
import * as THREE from 'three';
import { GLTFLoader } from '../vendor/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from '../vendor/addons/utils/BufferGeometryUtils.js';

const V3 = THREE.Vector3, V2 = THREE.Vector2, C = THREE.Color, TAU = Math.PI * 2, clamp = THREE.MathUtils.clamp;
// ---- shapes (all plain geometries, merged per material)
const T = (g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { g.applyMatrix4(new THREE.Matrix4().compose(new V3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new V3(1, 1, 1))); return g; };
const lathe = (pts, n = 28) => new THREE.LatheGeometry(pts.map(p => new V2(p[0], p[1])), n);
const tube = (pts, r, n = 24, closed = false) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new V3(...p)), closed), n, r, 7, closed);
const cyl = (r, h, x, y, z, rx = 0, rz = 0, r2 = r, n = 24) => T(new THREE.CylinderGeometry(r, r2, h, n), x, y, z, rx, 0, rz);
const knurl = (r, h, x, y, z, rx = 0) => { const s = new THREE.Shape(), n = 28; for (let i = 0; i < n * 2; i++) { const a = i / n / 2 * TAU, q = i % 2 ? r : r * .94; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q); } return T(new THREE.ExtrudeGeometry(s, { depth: h * .8, bevelEnabled: true, bevelSize: r * .06, bevelThickness: h * .1, bevelSegments: 1 }).translate(0, 0, -h * .4), x, y, z, rx - Math.PI / 2); };
function slab(w, h, d, r, x = 0, y = 0, z = 0, b = .012) { // rounded in plan (seen from above), so a camera body
  const s = new THREE.Shape(), X = w / 2 - b, Z = d / 2 - b, q = Math.min(r, Z * .98, X); s.moveTo(-X + q, -Z); s.lineTo(X - q, -Z); s.quadraticCurveTo(X, -Z, X, -Z + q); s.lineTo(X, Z - q); s.quadraticCurveTo(X, Z, X - q, Z); s.lineTo(-X + q, Z); s.quadraticCurveTo(-X, Z, -X, Z - q); s.lineTo(-X, -Z + q); s.quadraticCurveTo(-X, -Z, -X + q, -Z);
  return T(new THREE.ExtrudeGeometry(s, { depth: h - b * 2, bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelSegments: 2, curveSegments: 6 }).translate(0, 0, -h / 2 + b), x, y, z, -Math.PI / 2);
}
const plate = (w, h, d, r, x, y, z, b = .006) => { const s = new THREE.Shape(), X = w / 2 - b, Y = h / 2 - b, q = Math.min(r, X, Y); s.moveTo(-X + q, -Y); s.lineTo(X - q, -Y); s.quadraticCurveTo(X, -Y, X, -Y + q); s.lineTo(X, Y - q); s.quadraticCurveTo(X, Y, X - q, Y); s.lineTo(-X + q, Y); s.quadraticCurveTo(-X, Y, -X, Y - q); s.lineTo(-X, -Y + q); s.quadraticCurveTo(-X, -Y, -X + q, -Y); return T(new THREE.ExtrudeGeometry(s, { depth: Math.max(.001, d - b * 2), bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelSegments: 2, curveSegments: 5 }).translate(0, 0, -d / 2 + b), x, y, z); };

export function buildHands(E) {
  // ---- light rig
  const U = { uLP: { value: new V3(-.58, -.1, -.75) }, uLC: { value: new C('#ffb870') }, uFill: { value: new C('#ffd9b0').multiplyScalar(.6) }, uMoon: { value: new C('#8fb0dc').multiplyScalar(.55) }, uAmb: { value: new C('#8a7f78').multiplyScalar(.75) }, uK: { value: 1 } };
  const room = new THREE.Scene(), rb = (c, i, w, h, p) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new C(c).multiplyScalar(i), side: 2 })); m.position.set(...p); m.lookAt(0, 0, 0); room.add(m); };
  room.add(new THREE.Mesh(new THREE.SphereGeometry(20, 16, 10), new THREE.MeshBasicMaterial({ color: '#0b0d10', side: 1 }))); rb('#ffb46a', 9, 3, 4, [-6, -1, 1]); rb('#9fbce0', 1.6, 9, 4, [2, 8, -3]); rb('#ffdcb4', 1.1, 5, 5, [5, 3, 7]); rb('#3a2c1e', 1, 14, 14, [0, -8, 0]);
  const pm = new THREE.PMREMGenerator(E.renderer), env = pm.fromScene(room, .03).texture; pm.dispose();
  const rig = (m, o = {}) => { const n = m.clone(), prev = m.onBeforeCompile; n.fog = false; n.envMap = env; n.envMapIntensity = o.env ?? .9; if (o.metal != null) n.metalness = o.metal; if (o.rough != null) n.roughness = o.rough; if (o.color) n.color.set(o.color); if (o.tint) n.color.multiply(new C(o.tint)); if (o.side != null) n.side = o.side; if (m.isMeshPhysicalMaterial || o.plain) n.name = 'x';
    n.onBeforeCompile = (s, r) => { prev.call(m, s, r); Object.assign(s.uniforms, U); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uLP, uLC, uFill, uMoon, uAmb; uniform float uK;').replace('#include <lights_fragment_begin>', `
      vec3 geometryPosition = - vViewPosition, geometryNormal = normal, geometryViewDir = normalize( vViewPosition ), geometryClearcoatNormal = vec3( 0. ); IncidentLight directLight; directLight.visible = true;
      { vec3 l = uLP - geometryPosition; float q = dot( l, l ); directLight.direction = normalize( l ); directLight.color = uLC * uK * min( .62 / ( q + .06 ), 5.5 ); RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight ); }
      directLight.direction = normalize( vec3( -.35, .75, .62 ) ); directLight.color = uFill; RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
      directLight.direction = normalize( vec3( .7, .6, -.55 ) ); directLight.color = uMoon * 2.; RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
      vec3 iblIrradiance = vec3( 0. ), irradiance = uAmb * ( .75 + .25 * normal.y ), radiance = vec3( 0. ), clearcoatRadiance = vec3( 0. );`); };
    const key = m.name || 'std'; n.customProgramCacheKey = () => 'hand-' + (['wood', 'metal', 'leather', 'cloth', 'skin', 'bark'].includes(key) ? 'tri' : 'std'); return n; };
  const std = (color, rough, metal, o = {}) => { const m = new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal, ...o }); m.name = 'std'; return rig(m, { env: metal > .5 ? 1.1 : .6 }); };
  const tri = (n, color, o = {}) => rig(E.mat(n, { color, scale: o.scale || 3 }), o);
  const M = {
    rust: tri('metal', '#7a4a30', { metal: .35, rough: 1, env: .5 }), iron: tri('metal', '#33343a', { metal: .7, rough: .75 }), steel: tri('metal', '#a9adb2', { metal: .92, rough: .5 }), chrome: std('#c9ccd0', .22, 1), brass: tri('metal', '#c08a3a', { metal: .95, rough: .5, env: 1.2 }), gold: std('#d9a441', .26, 1),
    red: tri('metal', '#7c2219', { metal: .25, rough: .55 }), green: tri('metal', '#4a5638', { metal: .2, rough: .8 }), blue: tri('metal', '#34506a', { metal: .3, rough: .6 }), blackM: tri('metal', '#26272a', { metal: .3, rough: .7 }), wood: tri('wood', '#8a6038', { rough: .8 }), darkwood: tri('wood', '#4a2f1c', { rough: .7 }),
    leather: tri('leather', '#4a3222', { rough: .8, scale: 5 }), blackL: tri('leather', '#26221f', { rough: .75, scale: 5 }), wine: tri('leather', '#4e1f1c', { rough: .75, scale: 5 }), rubber: std('#131415', .85, 0), hole: std('#040404', .3, 0), lens: std('#0a0d14', .05, .2),
    glass: rig(Object.assign(new THREE.MeshStandardMaterial({ color: '#ffe9c8', roughness: .06, metalness: 0, transparent: true, opacity: .16, depthWrite: false, side: THREE.DoubleSide }), { name: 'std' }), { env: 2.4 }),
  };
  const glow = (c, k = 1, o = {}) => new THREE.MeshBasicMaterial({ color: new C(c).multiplyScalar(k), fog: false, ...o });
  // photo-like flame: soft gradient on a card that always faces the eye
  const flameTex = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 128; const g = c.getContext('2d'), im = g.createImageData(64, 128); for (let y = 0; y < 128; y++) for (let x = 0; x < 64; x++) { const v = 1 - y / 127, u = (x / 63 - .5) * 2, w = Math.pow(Math.sin(Math.min(1, v * 1.02 + .02) * Math.PI) , .75) * (1.1 - v * .85) * .78 + .001, k = clamp(1.15 - Math.abs(u) / w, 0, 1), a = k * k * (3 - 2 * k) * clamp(v * 9, 0, 1), i = (y * 64 + x) * 4, core = clamp(k * 1.5 - .3, 0, 1); im.data[i] = 255; im.data[i + 1] = 110 + 135 * core * clamp(1.3 - v, 0, 1); im.data[i + 2] = 20 + 160 * core * clamp(1 - v * 1.1, 0, 1); im.data[i + 3] = 255 * a; } g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = 'srgb'; return t; })();
  const haloTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,190,110,.55)'); r.addColorStop(.25, 'rgba(255,150,70,.2)'); r.addColorStop(1, 'rgba(255,120,40,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = 'srgb'; return t; })();
  const flame = (y, h, tint = '#ffffff') => { const g = new THREE.Group(), a = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex, color: new C(tint).multiplyScalar(2.2), fog: false, depthWrite: false, blending: THREE.AdditiveBlending })), b = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex, color: tint, fog: false, depthWrite: false, blending: THREE.AdditiveBlending })); a.scale.set(h * .5, h, 1); a.center.set(.5, .06); b.scale.setScalar(h * 4.2); b.position.y = h * .4; a.renderOrder = 5; b.renderOrder = 6; g.position.y = y; g.add(a, b); g.userData.flame = a; g.userData.h = h; return g; };
  const make = parts => { const g = new THREE.Group(), by = new Map(); for (const [m, ...gs] of parts) { const k = by.get(m) || by.set(m, []).get(m); gs.flat().forEach(q => { q = q.index ? q.toNonIndexed() : q; for (const n in q.attributes) if (n !== 'position' && n !== 'normal' && n !== 'uv') q.deleteAttribute(n); k.push(q); }); } by.forEach((gs, m) => { const o = new THREE.Mesh(mergeGeometries(gs), M[m]); o.frustumCulled = false; if (m === 'glass') o.renderOrder = 7; g.add(o); }); return g; };

  // ---- lanterns: hang from (0,0,0), the bail runs left-right through the fist
  const bail = (w, drop, r = .011) => tube([[-w, -drop, 0], [-w * .96, -drop * .5, 0], [-w * .62, -.03, 0], [-.1, 0, 0], [.1, 0, 0], [w * .62, -.03, 0], [w * .96, -drop * .5, 0], [w, -drop, 0]], r, 40);
  function hurricane(body, trim, { s = 1, tint, cage = true, tall = 1 } = {}) { // cold-blast oil lantern, about 26 cm
    const y0 = -.98 * tall, g = make([[body, lathe([[0, y0], [.2, y0], [.215, y0 + .015], [.215, y0 + .12], [.2, y0 + .15], [.12, y0 + .185], [.085, y0 + .2], [.085, y0 + .23], [0, y0 + .23]]), lathe([[.17, -.42], [.175, -.4], [.12, -.36], [.115, -.3], [.13, -.29], [.13, -.265], [.09, -.24], [.05, -.215], [0, -.21]]), ...[-1, 1].map(k => tube([[k * .11, -.3, 0], [k * .2, -.31, 0], [k * .235, -.38, 0], [k * .24, -.6, 0], [k * .235, y0 + .2, 0], [k * .19, y0 + .1, 0]], .021, 26))],
      [trim, bail(.245, .4), lathe([[.1, y0 + .23], [.13, y0 + .24], [.13, y0 + .26], [.06, y0 + .275], [.045, y0 + .31], [0, y0 + .31]]), lathe([[.2175, y0 + .05], [.221, y0 + .055], [.2175, y0 + .06]]), cyl(.03, .03, .13, y0 + .175, .1, 0), ...[-1, 1].map(k => cyl(.02, .03, k * .25, -.4, 0, 0, Math.PI / 2)), ...(cage ? [-.52, -.64].map(y => T(new THREE.TorusGeometry(.168, .006, 5, 28), 0, y * tall, 0, Math.PI / 2)) : []), ...(cage ? [0, 1, 2, 3].map(i => { const a = i * TAU / 4 + .78; return tube([[Math.cos(a) * .12, y0 + .25, Math.sin(a) * .12], [Math.cos(a) * .17, -.64 * tall, Math.sin(a) * .17], [Math.cos(a) * .168, -.52 * tall, Math.sin(a) * .168], [Math.cos(a) * .14, -.4, Math.sin(a) * .14]], .006, 12); }) : [])],
      ['glass', lathe([[.1, y0 + .26], [.145, y0 + .33], [.158, -.6 * tall], [.145, -.5], [.115, -.41]])]]); g.add(flame(y0 + .3, .17, tint)); g.scale.setScalar(s); g.userData.y = (y0 + .38) * s; return g;
  }
  const LANTERNS = [
    () => { const g = make([['rust', bail(.13, .22, .009)]]); const p = E.env.lantern_old ? E.prop('lantern_old') : null; if (p) { p.traverse(o => { if (o.isMesh) { o.material = rig(o.material, { env: .5 }); o.frustumCulled = false; o.castShadow = o.receiveShadow = false; } }); p.scale.setScalar(.92); p.position.y = -1.0; const f = flame(-.82, .2); f.traverse(q => { if (q.isSprite) q.material.depthTest = false; }); g.add(p, f); g.userData.y = -.7; } else { return hurricane('rust', 'rust'); } return g; },
    () => hurricane('red', 'steel'),
    () => hurricane('brass', 'brass', { s: 1.02 }),
    () => hurricane('green', 'brass', { s: 1.04, tall: 1.06 }),
    () => hurricane('iron', 'iron', { s: 1.06, tint: '#8fd0ff', tall: 1.04 }),
    () => { const g = hurricane('blackM', 'gold', { s: 1.06, tall: 1.05 }); return g; },
  ];
  // ---- cameras: you look at the back (+z), the lens is on the far side
  const strap = m => [m, tube([[-.36, .13, 0], [-.42, .02, .05], [-.4, -.2, .12], [-.3, -.42, .16], [-.1, -.62, .14]], .016, 24)];
  const screws = (list, z) => list.map(([x, y]) => cyl(.009, .008, x, y, z, Math.PI / 2, 0, .009, 10));
  function film(skin, metal, o = {}) { // 35 mm camera body: metal top and bottom, leather middle
    const w = .7, d = .2, z = d / 2; return make([[skin, slab(w, .25, d, .09, 0, -.02, 0), plate(.44, .22, .02, .02, -.02, -.02, z + .002, .008)], [metal, slab(w + .012, .085, d + .012, .095, 0, .145, 0, .012), slab(w + .012, .045, d + .012, .095, 0, -.165, 0, .01), plate(.2, .1, .15, .03, -.02, .215, -.01, .016), knurl(.052, .045, -.26, .205, 0), knurl(.045, .04, .17, .205, 0), knurl(.034, .05, .26, .205, -.02), tube([[.2, .235, 0], [.26, .24, .05], [.31, .235, .085]], .011, 12), ...[-1, 1].map(k => T(new THREE.TorusGeometry(.02, .005, 5, 12), k * .365, .13, 0, 0, Math.PI / 2))],
      ['hole', plate(.085, .055, .02, .012, -.02, .215, z - .028, .004), cyl(.11, .16, -.02, 0, -z - .06, Math.PI / 2)], ['rubber', T(new THREE.TorusGeometry(.036, .011, 6, 20), -.02, .215, z - .02, 0, 0, 0).scale(1, 1, 1), ...(o.extra ? [] : [])], ['chrome', ...screws([[-.3, .145], [.3, .145], [-.3, -.165], [.3, -.165], [.09, .15]], z + .008)], [metal, cyl(.125, .05, -.02, 0, -z - .03, Math.PI / 2), cyl(.12, .04, -.02, 0, -z - .13, Math.PI / 2)], strap(o.strap || 'leather'), ...(o.parts || [])]);
  }
  const lcd = (() => { const c = document.createElement('canvas'); c.width = 192; c.height = 128; const g = c.getContext('2d'); g.fillStyle = '#0b0f10'; g.fillRect(0, 0, 192, 128); const r = g.createLinearGradient(0, 0, 0, 128); r.addColorStop(0, '#10191c'); r.addColorStop(.6, '#2a3a3a'); r.addColorStop(1, '#141a16'); g.fillStyle = r; g.fillRect(4, 4, 184, 120); for (let i = 0; i < 16; i++) { g.fillStyle = `rgba(4,8,8,${.4 + Math.random() * .5})`; const x = Math.random() * 190; g.fillRect(x, 4, 2 + Math.random() * 7, 90 + Math.random() * 20); } g.strokeStyle = 'rgba(220,230,220,.55)'; g.lineWidth = 1.5; for (const [x, y, a, b] of [[70, 45, 1, 1], [122, 45, -1, 1], [70, 83, 1, -1], [122, 83, -1, -1]]) { g.beginPath(); g.moveTo(x + a * 12, y); g.lineTo(x, y); g.lineTo(x, y + b * 10); g.stroke(); } g.fillStyle = 'rgba(230,235,225,.75)'; g.font = '11px monospace'; g.fillText('ISO 3200', 10, 118); g.fillText('1/30', 100, 118); g.fillStyle = '#c0392b'; g.beginPath(); g.arc(178, 14, 4, 0, TAU); g.fill(); const t = new THREE.CanvasTexture(c); t.colorSpace = 'srgb'; return t; })();
  function digital(body, trim, tint, o = {}) { // bridge camera with a screen
    const w = .7, d = .2, z = d / 2, g = make([[body, slab(w, .4, d, .07, 0, 0, 0, .02), slab(.24, .12, .17, .05, -.04, .24, -.01, .025)], ['rubber', plate(.13, .3, .03, .03, .27, -.03, z + .006, .012), plate(.42, .3, .02, .015, -.1, -.02, z + .004, .006), plate(.13, .085, .05, .025, -.04, .24, z - .015, .014), cyl(.15, .2, -.04, 0, -z - .08, Math.PI / 2)], [trim, knurl(.055, .04, .2, .215, -.01), knurl(.04, .035, -.26, .215, 0), cyl(.155, .03, -.04, 0, -z - .17, Math.PI / 2), slab(w + .006, .014, d + .006, .07, 0, .17, 0, .004), ...[-1, 1].map(k => T(new THREE.TorusGeometry(.02, .005, 5, 12), k * .365, .13, 0, 0, Math.PI / 2))], ['hole', plate(.08, .045, .01, .01, -.04, .24, z + .012, .003)], [trim, ...[.08, .02, -.13].map(y => cyl(.014, .02, .165, y, z + .012, Math.PI / 2, 0, .014, 14)), T(new THREE.TorusGeometry(.03, .009, 7, 20), .165, -.055, z + .014)], strap(o.strap || 'blackL'), ...(o.parts || [])]);
    const s = new THREE.Mesh(new THREE.PlaneGeometry(.37, .25), new THREE.MeshBasicMaterial({ map: lcd, color: new C(tint).multiplyScalar(1.5), fog: false })); s.position.set(-.1, -.02, z + .0155); s.frustumCulled = false; g.add(s); return g;
  }
  const CAMERAS = [
    () => { const w = .56, z = .15; return make([['wood', plate(w, .42, .28, .02, 0, 0, 0, .014)], ['leather', plate(w - .09, .33, .02, .015, 0, 0, z - .005, .006), tube([[-.2, .215, 0], [-.12, .27, 0], [.06, .27, 0], [.14, .215, 0]], .018, 16)], ['brass', ...[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b]) => plate(.07, .07, .296, .008, a * (w / 2 - .03), b * .18, 0, .006)), cyl(.03, .03, .0, .05, z + .012, Math.PI / 2), knurl(.035, .05, .2, .235, .04), ...screws([[-.2, .13], [.2, .13], [-.2, -.13], [.2, -.13]], z + .008)], ['hole', cyl(.017, .01, 0, .05, z + .026, Math.PI / 2), cyl(.09, .1, 0, 0, -z - .04, Math.PI / 2)], strap('leather')]); },
    () => film('leather', 'steel'),
    () => film('green', 'blackM', { parts: [['brass', plate(.1, .03, .01, .005, .2, -.165, .11, .003)]] }),
    () => digital('blackM', 'steel', '#8fe0a0'),
    () => digital('blackL', 'chrome', '#ffffff', { parts: [['steel', plate(.09, .09, .13, .015, -.04, .345, -.01, .012)]] }),
    () => film('blackL', 'iron', { strap: 'blackL', parts: [['lens', T(new THREE.SphereGeometry(.05, 20, 12), .1, -.02, .09).scale(1, 1, 1)], ['steel', T(new THREE.TorusGeometry(.052, .012, 8, 26), .1, -.02, .112)]] }),
    () => film('wine', 'gold', { parts: [['gold', plate(.45, .004, .024, .001, -.02, .09, .103, .0008), plate(.45, .004, .024, .001, -.02, -.13, .103, .0008)]] }),
  ];

  // ---- rigging
  const out = new THREE.Group(), root = new THREE.Group(); root.scale.setScalar(.45); out.add(root);
  const left = new THREE.Group(), swing = new THREE.Group(), tip = new THREE.Object3D(); left.add(swing); root.add(left); swing.add(tip); tip.position.set(0, -.6, 0);
  const right = new THREE.Group(), cam = new THREE.Group(); right.add(cam); root.add(right);
  const skin = rig(E.mat('skin', { vc: true, color: '#ffffff', scale: 1.6 }), { rough: 1, env: .3, tint: '#b78c72' }), cloth = rig(E.mat('cloth', { vc: true, color: '#ffffff', scale: 1.3 }), { env: .25, tint: '#e8f0d8' }), gl = new GLTFLoader();
  const hand = async (n, parent, pos, rot) => { try { const s = (await gl.loadAsync(new URL(`../assets/env/${n}.glb`, import.meta.url).href)).scene; s.traverse(o => { if (o.isMesh) { o.material = /cloth/.test(o.material.name) ? cloth : skin; o.frustumCulled = false; } }); const g = new THREE.Group(); s.position.set(...pos); g.add(s); g.rotation.set(...rot); parent.add(g); } catch (e) { console.warn('hands', n, e.message || e); } };
  const lanterns = [], cams = []; let lv = -1, cv = -1, fl = null;
  const pick = (list, f, i, parent) => { list.forEach(o => { if (o) o.visible = false; }); if (!list[i]) parent.add(list[i] = f()); list[i].visible = true; return list[i]; };
  const setLantern = n => { n = clamp(n | 0, 0, LANTERNS.length - 1); if (n === lv) return; lv = n; const o = pick(lanterns, LANTERNS[n], n, swing); tip.position.y = o.userData.y ?? -.6; fl = null; o.traverse(q => { if (q.userData.flame) fl = q; }); U.uLC.value.set(n === 4 ? '#a9d4ff' : '#ffb870'); };
  const setCamera = n => { n = clamp(n | 0, 0, CAMERAS.length - 1); if (n === cv) return; cv = n; pick(cams, CAMERAS[n], n, cam); };
  setCamera(0); setLantern(1);
  let want = 0;
  const ready = Promise.all([hand('hand_l', left, [-.03, .16, .62], [.62, .34, .06]), hand('hand_r', right, [.39, -.1, .5], [.3, -.28, 0]), E.loadEnv(['lantern_old']).then(() => { const w = want; lanterns[0]?.removeFromParent(); lanterns[0] = null; lv = -1; setLantern(w); })]);
  const setL = n => { want = n; if (n === 0 && !E.env.lantern_old) return; setLantern(n); };
  let u = 0, a = 0, kick = 0, ph = 0, sp = 0, sw = 0, swv = 0; const inv = new THREE.Matrix4(), v = new V3();
  const update = (dt, t, { speed = 0, up = 0, aim = 0 } = {}) => {
    const e = r => 1 - Math.exp(-r * dt);
    u += (up - u) * e(4.5); a += (aim - a) * e(8); sp += (Math.min(1, speed / 8) - sp) * e(7); kick = Math.max(0, kick - dt * 3.6); ph += dt * (6 + speed * .45) * sp;
    const bx = Math.sin(ph) * .035 * sp, by = -Math.abs(Math.cos(ph)) * .05 * sp + Math.sin(t * 1.6) * .008, d = 1 - u, as = Math.max(.72, Math.min(1.2, (out.parent?.aspect || 1.6) / 1.6)); // narrow screens: hands closer together
    left.visible = u > .02; left.scale.setScalar(.7); left.position.set(-1.24 * as - d * .25 + bx, .12 - d * 2.1 + by, -1.68); left.rotation.set(d * .5, 0, d * .25 + bx * .5);
    swv += (-26 * sw - 2.6 * swv + Math.sin(ph) * 5 * sp + (up - u) * 5 + Math.sin(t * 1.1) * .5) * dt; sw += swv * dt; sw = clamp(sw, -.6, .6); // the lantern is a small damped pendulum
    swing.rotation.set(-d * .5 + sw * .5, .12 + Math.sin(t * .7) * .05, sw * .6 - left.rotation.z);
    const k = kick * kick, push = Math.sin(Math.min(1, (1 - kick) * 3) * Math.PI) * (kick > 0 ? 1 : 0);
    right.scale.setScalar(.68); right.position.set(1.0 * as - a * .05 + bx * .8, -.66 - d * .3 + a * .13 - by * .5 - push * .03, -1.5 + k * .14); right.rotation.set(.12 + k * .22 - a * .06, .14 - a * .06, -.05 + k * .05);
    const f = 1 + Math.sin(t * 9.3) * Math.sin(t * 5.1) * .08 + Math.sin(t * 17) * .03; U.uK.value = f * (.25 + .75 * u); if (fl) { const h = fl.userData.h; fl.userData.flame.scale.set(h * .5 * (2 - f), h * f, 1); }
    if (out.parent) { out.updateWorldMatrix(true, true); inv.copy(out.parent.matrixWorld).invert(); U.uLP.value.copy(v.setFromMatrixPosition(tip.matrixWorld).applyMatrix4(inv)); }
  };
  return { group: out, tip, ready, setLantern: setL, setCamera, update, snap() { kick = 1; } };
}
