// Walk-through archways: one look per zone plus 'lodge'. Front faces +z, opening 5 wide and 5.5 tall.
import * as THREE from 'three';
import { box, ball, rock, cone, cyl, torus, group, at, rng, mat, bake } from './kit.js';

const glow = (c, ei = 1.4) => mat(c, { emissive: c, ei });
// A round beam between two points.
const UP = new THREE.Vector3(0, 1, 0), _a = new THREE.Vector3(), _b = new THREE.Vector3();
export function beam(color, r1, r2, a, b, seg = 7) {
  _a.set(...a); _b.set(...b); const d = _b.clone().sub(_a), m = cyl(color, r2, r1, d.length(), (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, seg);
  m.quaternion.setFromUnitVectors(UP, d.normalize()); return m;
}

// ---- text signs (canvas, redrawn when the font has arrived)
let fontReady;
function font() {
  if (!fontReady) {
    let have = false; document.fonts.forEach(f => { if (/Lilita/.test(f.family)) have = true; });
    if (!have) { const f = new FontFace('Lilita One', `url(${new URL('../fonts/lilita-one.woff2', import.meta.url)})`); document.fonts.add(f); }
    fontReady = document.fonts.load('80px "Lilita One"').catch(() => 0);
  }
  return fontReady;
}
// draw(g, w, h) paints the canvas; it runs again after the font is loaded.
export function canvasTex(w, h, draw) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const g = cv.getContext('2d'), t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const run = () => { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h); draw(g, w, h); t.needsUpdate = true; };
  run(); font().then(run); return t;
}
export function fitText(g, text, x, y, maxW, size, fill, ink = '#24160c', lw = .16) {
  g.font = `${size}px "Lilita One", "Arial Black", sans-serif`; const w = g.measureText(text).width; if (w > maxW) { size *= maxW / w; g.font = `${size}px "Lilita One", "Arial Black", sans-serif`; }
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  if (lw) { g.lineWidth = size * lw * 2; g.strokeStyle = ink; g.strokeText(text, x, y); }
  g.fillStyle = fill; g.fillText(text, x, y);
}
// One mesh with the text on both sides, d = distance of each face from the middle.
function twoSided(tex, w, h, y, d) {
  const x = w / 2, a = y - h / 2, b = y + h / 2, geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute([-x, a, d, x, a, d, x, b, d, -x, b, d, x, a, -d, -x, a, -d, -x, b, -d, x, b, -d], 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 1], 2)); geo.setIndex([0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7]);
  return new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false }));
}

// ---- the swirling curtain
const curtainGeo = new THREE.PlaneGeometry(5.3, 5.7).translate(0, 2.8, 0);
function curtain(color) {
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, uniforms: { t: { value: 0 }, c: { value: new THREE.Color(color).convertLinearToSRGB() } },
    vertexShader: 'varying vec2 v; void main(){ v = uv*2.-1.; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 v; uniform float t; uniform vec3 c;
      void main(){ float r = length(v*vec2(.9,1.)), a = atan(v.y, v.x);
        float s = sin(a*3. + r*7. - t*1.6) * .5 + .5, q = sin(a*5. - r*11. + t*2.3 + sin(t*.7)*2.) * .5 + .5, w = sin(v.y*9. + sin(v.x*5. + t)*1.6 - t*2.) * .5 + .5;
        float k = s*s*.55 + q*q*q*.4 + w*.2, rim = smoothstep(.55, 1., max(abs(v.x), abs(v.y)));
        vec2 p = v*7. + vec2(sin(t*.5)*.4, -t*.9), id = floor(p); float h = fract(sin(dot(id, vec2(12.9, 78.2)))*43758.5);
        float dots = smoothstep(.16, .02, length(fract(p) - .3 - .4*vec2(h, fract(h*7.)))) * step(.72, h);
        gl_FragColor = vec4(mix(c*c*.7, mix(c, vec3(1.), .4), clamp(k*.85 + dots, 0., 1.)), clamp(.5 + k*.35 + rim*.25 + dots*.5, 0., .95)); }`,
  });
  const o = new THREE.Mesh(curtainGeo, m); o.renderOrder = 2; return o;
}

// ---- decorations: each gets the group g and a random r; everything is baked afterwards
const both = f => { f(-1); f(1); };            // left and right post
const faces = f => { f(1); f(-1); };           // front and back
const STYLES = {
  woods(g, r) {
    both(s => {
      g.add(beam('#6b4a2d', 1.0, .62, [s * 3.35, -.1, 0], [s * 3.15, 6.4, 0], 8));
      for (let i = 0; i < 5; i++) { const a = i / 5 * 6.28; g.add(beam('#5d3f26', .34, .1, [s * 3.35, .7, 0], [s * 3.4 + Math.cos(a) * 1.35 * (Math.cos(a) * s < 0 ? .55 : 1), 0, Math.sin(a) * 1.4])); }
      for (let i = 0; i < 7; i++) { const m = rock(i % 2 ? '#7fb84a' : '#5f9a3b', .9, .5, .8, s * 3.3 + (r() - .5) * .8 + s * .25, .8 + i * .75, (i % 2 ? 1 : -1) * .5); g.add(m); }
      for (let i = 0; i < 7; i++) g.add(rock(['#4f8f3a', '#69ad45', '#8cc753'][i % 3], 2.2 + r(), 1.6 + r() * .6, 2 + r(), s * (4.1 + r() * 1.5), 7.7 + r() * 1.2, (r() - .5) * 1.2));
      g.add(beam('#6b4a2d', .3, .16, [s * 3.2, 4.4, 0], [s * 2.1, 5.7, 0]));
      faces(f => { g.add(cyl('#f2e3c6', .1, .13, .5, s * 4.1, .25, f * .9)); g.add(ball('#e2523d', .75, .5, .75, s * 4.1, .58, f * .9, 8)); g.add(cyl('#f2e3c6', .07, .1, .3, s * 4.6, .15, f * .6), ball('#e2523d', .5, .35, .5, s * 4.6, .36, f * .6, 8)); });
    });
    for (let i = 0; i < 6; i++) g.add(rock(i % 2 ? '#5f9a3b' : '#8cc753', 1.4, .7, 2.1, -2.6 + i * 1.05, 7.75 + r() * .2, 0));
    faces(f => both(s => { g.add(ball(glow('#ffe27a'), .28, .28, .28, s * 2.45, 4.9, f * .75, 6)); }));
  },
  swamp(g, r) {
    both(s => {
      for (let i = 0; i < 4; i++) { const a = i * 1.57 + .5, c = ['#4a5138', '#5a5f3f', '#3f4a36', '#66633f'][i], p = []; for (let k = 0; k <= 5; k++) { const h = k / 5, w = (1.15 - h * .85); p.push([s * 3.35 + Math.cos(a + h * 5) * w * .55 + s * (1 - h) * .3, h * 6.6 - .1, Math.sin(a + h * 5) * w * .8]); } for (let k = 0; k < 5; k++) g.add(beam(c, .36 - k * .03, .33 - k * .03, p[k], p[k + 1], 6)); }
      faces(f => { for (let i = 0; i < 3; i++) { const x = s * (2.5 + i * .55), l = 1.2 + r() * 1.6; g.add(beam('#6f9a4e', .07, .04, [x + s * .3, 5.7, f * .5], [x + s * .35, 5.7 - l, f * .6], 4), ball('#86b85c', .28, .4, .2, x + s * .35, 5.7 - l, f * .6, 6)); } });
      const L = cyl('#5fa85a', .8, .8, .08, s * 4.4, .06, 1.2, 9), L2 = cyl('#4c9150', .6, .6, .08, s * 4.7, .06, -.9, 9); g.add(L, L2, ball('#ff9fc6', .4, .35, .4, s * 4.4, .25, 1.2, 6));
      faces(f => { for (let i = 0; i < 3; i++) g.add(cyl('#d7e6c8', .06, .08, .5 + i * .2, s * (3.9 + i * .3), .25 + i * .1, f * (.9 - i * .2)), cone(glow('#58f0c0', 1), .28, .34, s * (3.9 + i * .3), .6 + i * .2, f * (.9 - i * .2), 8)); });
      g.add(beam('#5a5f3f', .3, .1, [s * 3, 6.6, 0], [s * 4.7, 8.3, .3]), beam('#4a5138', .22, .07, [s * 3.8, 7.4, .1], [s * 3.4, 8.7, -.3]), beam('#4a5138', .16, .06, [s * 4.2, 7.8, .1], [s * 5.2, 7.9, -.2]));
    });
    // a sleepy frog on top of the sign
    g.add(ball('#7cc65a', 1.3, .8, 1, 0, 7.85, 0), ball('#7cc65a', .45, .45, .45, -.35, 8.3, .1, 8), ball('#7cc65a', .45, .45, .45, .35, 8.3, .1, 8));
    faces(f => both(s => { g.add(ball('#fffbe0', .3, .3, .14, s * .35, 8.33, f * .25 + .05, 8), ball('#1b2416', .15, .2, .1, s * .35, 8.33, f * .33 + .05, 6)); }));
  },
  pines(g, r) {
    both(s => {
      const tree = (x, z, h, w) => { g.add(cyl('#5b3d28', .22 * w, .36 * w, h * .4, x, h * .2, z)); for (let i = 0; i < 5; i++) { const c = cone(['#1f5560', '#27666b', '#2d7470', '#378476', '#469680'][i], w * (1.35 - i * .22), h * .3, x, h * (.3 + i * .16), z, 8); c.rotation.y = i; g.add(c); } };
      g.add(beam('#6a4630', .5, .42, [s * 3.1, -.1, 0], [s * 3.1, 6.6, 0], 8)); tree(s * 4.7, 0, 10.5, 1.15); tree(s * 5.6, 1, 6.2, .8); tree(s * 5.3, -1.2, 7.2, .85);
      faces(f => { g.add(ball(glow('#79c4ff'), .4, .55, .4, s * 2.95, 4.5, f * .75, 8), box('#2b3440', .5, .12, .5, s * 2.95, 4.85, f * .75), box('#2b3440', .5, .12, .5, s * 2.95, 4.15, f * .75)); for (let i = 0; i < 3; i++) g.add(ball('#8a5a38', .3, .45, .3, s * (3.7 + i * .5), .2, f * (1.2 + (i % 2) * .4), 6)); });
      g.add(beam('#6a4630', .2, .2, [s * 3.1, 4.6, 0], [s * 2, 5.8, 0]));
    });
    g.add(beam('#7a5236', .42, .42, [-4, 7.75, 0], [4, 7.75, 0], 8));
    // an owl
    g.add(ball('#8d6a4c', 1, 1.25, .9, 0, 8.65, 0), cone('#8d6a4c', .16, .4, -.3, 9.3, 0, 4), cone('#8d6a4c', .16, .4, .3, 9.3, 0, 4));
    faces(f => { both(s => g.add(ball('#fff3cf', .46, .46, .2, s * .22, 8.9, f * .38, 8), ball('#20160f', .2, .22, .1, s * .22, 8.9, f * .48, 6))); g.add(cone('#ffb13d', .1, .22, 0, 8.7, f * .5, 4)); });
  },
  frost(g, r) {
    both(s => {
      let y = 0; for (let i = 0; i < 6; i++) { const h = 1.12, w = 1.25 - i * .03, b = box(['#9fdcf5', '#b9ebff', '#86cdee'][i % 3], w, h - .05, 1.3, s * 3.2, y + h / 2, 0); b.rotation.y = (r() - .5) * .16; g.add(b); y += h; }
      for (let i = 0; i < 6; i++) { const a = r() * 6.28, h = 1.2 + r() * 1.8, c = cone(i % 2 ? '#d6f6ff' : '#7cc9f0', .32, h, s * (4.2 + r() * .7), h / 2 - .1, (r() - .5) * 2.2, 5); c.rotation.z = -s * r() * .35; g.add(c); }
      g.add(ball('#ffffff', 2.6, .9, 2.8, s * 4, .1, 0, 8), ball('#ffffff', 1.9, .8, 1.9, s * 3.3, 6.95, 0, 8));
      faces(f => { for (let i = 0; i < 3; i++) { const h = .5 + r() * .7, c = cone('#d9f7ff', .13, h, s * (2.35 - i * .4), 5.65 - h / 2, f * .55, 5); c.rotation.x = Math.PI; g.add(c); } g.add(rock(glow('#8fe6ff', .9), .5, .8, .5, s * 3.2, 3.4, f * .7)); });
    });
    for (let i = 0; i < 7; i++) g.add(ball(i % 2 ? '#f4fbff' : '#ffffff', 1.7, .8 + (i % 3) * .2, 2.4, -3.3 + i * 1.1, 7.6, 0, 8));
    for (let i = 0; i < 5; i++) { const h = [1, 1.6, 2.2, 1.5, 1.1][i], c = cone(i % 2 ? '#bff0ff' : '#8ad6f5', .36, h, -1.5 + i * .75, 7.9 + h / 2, 0, 5); c.rotation.z = (2 - i) * .18; g.add(c); }
  },
  fields(g, r) {
    const pumpkin = (x, y, z, s, f) => { for (let i = 0; i < 6; i++) { const a = i / 6 * 6.28; g.add(ball(i % 2 ? '#f08a2c' : '#e2761f', .62 * s, .85 * s, .62 * s, x + Math.cos(a) * .24 * s, y + .4 * s, z + Math.sin(a) * .24 * s, 7)); } g.add(cyl('#5d7a34', .05 * s, .09 * s, .3 * s, x, y + .92 * s, z, 5)); if (f) { const e = glow('#ffd84a'); both(k => { const c = cone(e, .12 * s, .2 * s, x + k * .17 * s, y + .52 * s, z + f * .52 * s, 3); c.rotation.y = f > 0 ? 0 : Math.PI; g.add(c); }); g.add(box(e, .42 * s, .1 * s, .08, x, y + .26 * s, z + f * .53 * s)); } };
    both(s => {
      g.add(box('#8a5c34', .8, 7, .8, s * 3.05, 3.4, 0), box('#74491f', .95, .4, .95, s * 3.05, .2, 0));
      for (let i = 0; i < 7; i++) { const x = s * (3.8 + r() * 1.1), z = (r() - .5) * 2, h = 3.6 + r() * 2; g.add(beam('#8fae3f', .09, .05, [x, 0, z], [x + s * .2, h, z], 5)); for (let k = 0; k < 4; k++) { const l = cone(k % 2 ? '#a6c24a' : '#7f9c36', .13, 1.5, x + (k % 2 ? .4 : -.4), h * (.3 + k * .18), z, 4); l.rotation.z = (k % 2 ? -1 : 1) * .95; g.add(l); } g.add(ball('#ffd24a', .26, .7, .26, x + s * .2, h * .72, z + .15, 6), cone('#e8c25a', .12, .7, x + s * .2, h + .2, z, 5)); }
      faces(f => { pumpkin(s * 4.1, 0, f * 1.5, 1.15, f); pumpkin(s * 5.1, 0, f * 1.2, .7, 0); g.add(beam('#8a5c34', .16, .16, [s * 3.05, 4.4, f * .2], [s * 1.95, 5.6, f * .2], 5)); });
      pumpkin(s * 3.05, 7.6, 0, 1.1, 1);
      g.add(torus('#c9a45a', .6, .1, s * 3.05, 3, .1));
    });
    for (let i = 0; i < 12; i++) { const w = cone(i % 2 ? '#e8c25a' : '#d4a53f', .14, 1.1, -2 + i * .36, 7.95, 0, 5); w.rotation.z = (5.5 - i) * .09; g.add(w); }
    // a crow
    g.add(ball('#2c2f45', .6, .55, .9, 0, 8.55, 0, 8), ball('#2c2f45', .45, .45, .45, 0, 8.95, .3, 8), cone('#ffb13d', .08, .35, 0, 8.93, .62, 4).rotateX(1.57), ball('#ffffff', .12, .14, .12, -.17, 9.02, .45, 6), ball('#ffffff', .12, .14, .12, .17, 9.02, .45, 6));
  },
  lodge(g) {
    both(s => {
      g.add(beam('#a06a3c', .5, .5, [s * 3.05, -.1, 0], [s * 3.05, 7.4, 0], 9), cyl('#d9ab72', .44, .44, .1, s * 3.05, 7.42, 0, 9)); for (let i = 0; i < 3; i++) g.add(torus('#7d4f2b', .5, .07, s * 3.05, 1.2 + i * 2, 0).rotateX(1.57));
      faces(f => { g.add(box('#33291f', .1, .1, .9, s * 3.05, 4.9, f * .75), box('#33291f', .55, .12, .55, s * 3.05, 4.5, f * 1.05), ball(glow('#ffc04d', 1.8), .42, .6, .42, s * 3.05, 4.15, f * 1.05, 8), box('#33291f', .55, .12, .55, s * 3.05, 3.8, f * 1.05)); for (let i = 0; i < 3; i++) g.add(rock('#9a9a94', .8, .55, .8, s * (3.7 + (i % 2) * .5), .2, f * (i * .5))); });
      const p = box('#7a3b2a', 4.9, .28, 2.2, s * 2.15, 8.35, 0); p.rotation.z = -s * .42; g.add(p); g.add(beam('#a06a3c', .22, .22, [s * 3.05, 4.4, 0], [s * 2, 5.6, 0], 6));
    });
    g.add(beam('#a06a3c', .3, .3, [0, 7.4, 0], [0, 9.1, 0], 7));
  },
};
const PLANK = { woods: ['#8a5f36', '#6d4826'], swamp: ['#6c6a44', '#4d5034'], pines: ['#7a5236', '#5c3c27'], frost: ['#5b9cc4', '#3f7ba6'], fields: ['#a8743f', '#85562a'], lodge: ['#b07a45', '#8a5a2e'] };

export function buildArch({ label = '', color = '#ffffff', style = 'lodge' } = {}) {
  const out = new THREE.Group(), g = new THREE.Group(), P = PLANK[style] || PLANK.lodge;
  (STYLES[style] || STYLES.lodge)(g, rng(style.length * 31 + style.charCodeAt(0)));
  // sign board: two thick planks with a darker rim
  g.add(box(P[1], 8.3, 2.0, 1.8, 0, 6.55, 0), box(P[0], 8, .86, 1.98, 0, 6.99, 0), box(P[0], 8, .86, 1.98, 0, 6.1, 0));
  for (const x of [-3.75, 3.75]) for (const y of [6.1, 7]) g.add(ball('#2e2219', .16, .16, 2.1, x, y, 0, 6));
  out.add(bake(g));
  const tex = canvasTex(1024, 232, (c, w, h) => fitText(c, label, w / 2, h / 2 + 4, w - 70, 190, '#fff6dd', '#24160c', .1));
  const cur = curtain(color); out.add(twoSided(tex, 7.7, 1.75, 6.55, 1.03), cur);
  const u = cur.material.uniforms.t; u.value = label.length * 3;
  return { group: out, update(dt) { u.value += dt; } };
}
