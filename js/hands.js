// First-person arms: lantern on the left, camera on the right.
// Unlit with baked shading, so the lantern light (which sits right next to them) never burns them out,
// and built small (scale .45, close to the eye), so they do not poke through walls.
import * as THREE from 'three';
import { box, ball, rock, cone, cyl, torus, group, mat } from './kit.js';
import { beam } from './arch.js';

const lit = c => mat(c, { emissive: c });            // drawn at full brightness
const gold = c => mat(c, { metal: .8, rough: .3 });  // stronger highlights
const unlit = new THREE.MeshBasicMaterial({ vertexColors: true, fog: false, toneMapped: false });
const glassy = new THREE.MeshBasicMaterial({ vertexColors: true, fog: false, toneMapped: false, transparent: true, opacity: .4, depthWrite: false });
const L = new THREE.Vector3(-.45, .75, .5).normalize();
function flat(root) {
  root.updateMatrixWorld(true); const out = new THREE.Group(), sets = [[], []];
  root.traverse(o => { if (o.isMesh) sets[o.material.transparent ? 1 : 0].push(o); });
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3(), e = new THREE.Vector3(), k = new THREE.Color();
  sets.forEach((list, si) => {
    if (!list.length) return; const pos = [], col = [];
    for (const o of list) {
      const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry, p = g.attributes.position, m = o.material, glow = m.emissive.getHex() !== 0, shiny = m.metalness > .3;
      for (let i = 0; i < p.count; i += 3) {
        a.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); b.fromBufferAttribute(p, i + 1).applyMatrix4(o.matrixWorld); c.fromBufferAttribute(p, i + 2).applyMatrix4(o.matrixWorld);
        n.copy(b).sub(a).cross(e.copy(c).sub(a)).normalize(); const d = Math.max(0, n.dot(L));
        const s = glow ? 1 : shiny ? .5 + .5 * d + 1.1 * d ** 6 : .66 + .42 * d + .06 * n.y; k.copy(m.color).multiplyScalar(s);
        pos.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z); for (let j = 0; j < 3; j++) col.push(Math.min(1, k.r), Math.min(1, k.g), Math.min(1, k.b));
      }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    const m = new THREE.Mesh(g, si ? glassy : unlit); m.frustumCulled = false; m.renderOrder = si ? 4 : 3; out.add(m);
  });
  return out;
}
const TAU = Math.PI * 2;
const ringOf = (n, f) => Array.from({ length: n }, (_, i) => f(i / n * TAU, i));
const starShape = (c, r, x = 0, y = 0, z = 0, d = .5) => { // chunky 5-point star facing z
  const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = i / 10 * TAU + Math.PI / 2, q = i % 2 ? r * .5 : r; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q); }
  const m = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: r * d, bevelEnabled: false }).translate(0, 0, -r * d / 2), lit(c)); m.position.set(x, y, z); return m;
};

// Lanterns hang from (0,0,0). Each returns [still parts, turning parts, height of the flame].
const LANTERNS = [
  () => { const R = '#8a4a2a', D = '#5e3220'; const g = group(torus(D, .13, .018, 0, -.06, 0, Math.PI), cone(R, .15, .14, 0, -.16, 0, 6), cyl(D, .17, .17, .04, 0, -.24, 0, 6), cyl(lit('#ff9d3b'), .1, .1, .24, 0, -.38, 0, 6), cone(lit('#ffe08a'), .045, .16, 0, -.39, .08, 5), cyl(R, .16, .18, .09, 0, -.54, 0, 6), ...ringOf(4, a => box(D, .022, .28, .022, Math.cos(a + .78) * .14, -.38, Math.sin(a + .78) * .14)), box('#b9683a', .07, .05, .02, .06, -.54, .165)); g.rotation.z = .07; return [g, null, -.4]; },
  () => [group(torus('#454b52', .17, .016, 0, -.08, 0, Math.PI), cyl('#d8402f', .07, .2, .12, 0, -.17, 0, 10), cyl('#d8402f', .22, .22, .04, 0, -.25, 0, 10), ball(lit('#ffc861'), .34, .34, .34, 0, -.42, 0, 10), cone(lit('#fff3b8'), .06, .2, 0, -.42, .13, 6), cyl('#d8402f', .2, .23, .13, 0, -.64, 0, 10), cyl('#f4ead2', .235, .235, .03, 0, -.62, 0, 10), torus('#454b52', .185, .012, 0, -.42, 0), torus('#454b52', .185, .012, 0, -.42, 0).rotateY(1.57)), null, -.42],
  () => { const B = gold('#e0a53a'), D = gold('#a86d1f'); return [group(torus(D, .11, .02, 0, -.05, 0), cone(B, .09, .12, 0, -.17, 0, 6), cyl(B, .1, .25, .12, 0, -.26, 0, 6), cyl(D, .27, .27, .035, 0, -.33, 0, 6), cyl(lit('#ffcf5e'), .17, .15, .32, 0, -.51, 0, 6), cone(lit('#fff6c9'), .07, .24, 0, -.5, .12, 6), ...ringOf(6, a => { const m = box(B, .03, .34, .03, Math.cos(a) * .215, -.51, Math.sin(a) * .215); m.rotation.y = -a; return m; }), cyl(D, .26, .26, .04, 0, -.69, 0, 6), cyl(B, .22, .13, .1, 0, -.76, 0, 6), ball(B, .1, .1, .1, 0, -.83, 0, 6)), null, -.5]; },
  () => { const F = '#eaff6a'; return [group(torus('#8a7350', .2, .014, 0, -.12, 0, Math.PI), cyl('#b98a52', .16, .17, .1, 0, -.18, 0, 10), torus('#d9c08a', .165, .02, 0, -.24, 0).rotateX(1.57), ball(mat('#b9ffd9', { opacity: .4 }), .5, .56, .5, 0, -.5, 0, 12), cyl('#5f8f4a', .19, .15, .06, 0, -.73, 0, 9), cone('#7fbb54', .04, .2, .06, -.63, 0, 4), cone('#7fbb54', .04, .26, -.05, -.61, .03, 4), ball(lit('#f6ffb0'), .13, .13, .13, 0, -.47, 0, 8)), group(...ringOf(7, (a, i) => ball(lit(i % 2 ? F : '#9dff7a'), .065, .065, .065, Math.cos(a) * .16, -.36 - (i % 4) * .075, Math.sin(a) * .16, 6))), -.47]; },
  () => { const I = '#54407e', S = '#7c62b8'; return [group(torus(I, .1, .022, 0, -.05, 0), cone(I, .2, .22, 0, -.2, 0, 4), cone(S, .28, .1, 0, -.29, 0, 4), ...ringOf(4, a => beam(I, .02, .02, [Math.cos(a) * .22, -.32, Math.sin(a) * .22], [Math.cos(a) * .17, -.78, Math.sin(a) * .17], 4)), cyl(S, .22, .15, .07, 0, -.8, 0, 4), cone(I, .12, .18, 0, -.92, 0, 4).rotateX(Math.PI),
      ball(lit('#b8fbff'), .25, .27, .25, 0, -.49, 0, 10), cone(lit('#b8fbff'), .125, .26, 0, -.62, 0, 8).rotateX(Math.PI), ball(lit('#1d3550'), .045, .07, .03, -.05, -.48, .12, 6), ball(lit('#1d3550'), .045, .07, .03, .05, -.48, .12, 6), ball(lit('#1d3550'), .035, .045, .03, 0, -.555, .115, 6), ball(mat('#5ff0ff', { opacity: .4 }), .4, .44, .4, 0, -.53, 0, 10)),
    group(...ringOf(3, (a, i) => ball(lit('#7df3ff'), .07, .07, .07, Math.cos(a) * .32, -.4 - i * .14, Math.sin(a) * .32, 6)), ...ringOf(3, (a, i) => ball(lit('#7df3ff'), .04, .04, .04, Math.cos(a - .3) * .32, -.4 - i * .14, Math.sin(a - .3) * .32, 5))), -.5]; },
  () => { const G = gold('#ffd04a'); return [group(torus(G, .1, .024, 0, -.05, 0), box(G, .03, .12, .03, 0, -.18, 0), starShape('#ffd23c', .27, 0, -.5, 0, .45), starShape('#fff9d0', .16, 0, -.5, 0, 1), ball(mat('#ffe98a', { opacity: .4 }), .62, .62, .06, 0, -.5, -.1, 12), torus(G, .33, .025, 0, -.5, 0), torus('#5b6cff', .37, .018, 0, -.5, 0), ...ringOf(8, a => ball(G, .06, .06, .06, Math.cos(a) * .35, -.5 + Math.sin(a) * .35, 0, 6))), group(...ringOf(5, (a, i) => starShape(['#8fe8ff', '#ffb3f0', '#fff3a0', '#b7ff9d', '#ffc48a'][i], .06, Math.cos(a) * .42, -.5 + Math.sin(a * 2) * .14, Math.sin(a) * .42))), -.5]; },
];

// Cameras: you look at the back (+z side). Lens on the far side.
const screen = (c, w, h, x, y, z) => group(box('#14181c', w + .05, h + .05, .03, x, y, z), box(lit(c), w, h, .03, x, y, z + .006));
const CAMERAS = [
  () => group(box('#9a6a3e', .5, .4, .34), box('#7c5230', .52, .05, .36, 0, .13, 0), box('#7c5230', .52, .05, .36, 0, -.15, 0), box('#d9c49a', .16, .3, .012, -.12, -.01, .175), box('#3a2a1c', .14, .11, .02, .09, .02, .175), box(lit('#c9b27c'), .1, .07, .02, .09, .02, .18), cyl('#3a2a1c', .04, .04, .05, .15, .22, 0), box('#7c5230', .16, .08, .16, -.13, .24, 0), cyl('#3a2a1c', .11, .13, .16, 0, 0, -.24)),
  () => group(box('#3f8fe0', .5, .32, .16), cyl('#3f8fe0', .16, .16, .16, -.25, 0, 0, 12).rotateX(1.57), cyl('#3f8fe0', .16, .16, .16, .25, 0, 0, 12).rotateX(1.57), box('#ffffff', .72, .05, .165, 0, -.09, 0), screen('#a9e4ff', .26, .15, -.08, .03, .085), ball('#ffd23c', .07, .07, .04, .2, .04, .085, 8), cyl('#ff6a4a', .05, .05, .05, .2, .18, 0), cyl('#d9e4ee', .1, .12, .12, -.04, 0, -.13, 10)),
  () => group(box('#5e7a42', .64, .4, .24), box('#4a3423', .66, .16, .25, 0, -.06, 0), box('#f1e4c3', .66, .035, .255, 0, .045, 0), box('#4b6334', .26, .13, .22, 0, .25, 0), screen('#cfe8a0', .15, .06, 0, .26, .11), screen('#e6f3c0', .24, .15, -.08, -.05, .125), starShape('#ffc531', .065, .2, -.06, .135), cyl('#e8c25a', .05, .06, .06, .22, .22, 0), cyl('#e8c25a', .06, .06, .04, -.23, .22, 0), cyl('#2c2a26', .13, .15, .24, 0, 0, -.22, 10)),
  () => group(box('#23283a', .66, .42, .26), box('#343c56', .68, .06, .27, 0, .19, 0), screen('#59ff8c', .36, .24, -.08, -.02, .135), box(lit('#1d8f4a'), .36, .012, .01, -.08, -.02, .16), box(lit('#1d8f4a'), .012, .24, .01, -.08, -.02, .16), ...[-.1, 0, .1].map(y => ball(lit('#ff4d5c'), .05, .05, .04, .24, y - .02, .135, 6)), cyl('#343c56', .1, .1, .3, -.17, .3, -.02, 10).rotateX(1.57), cyl(lit('#59ff8c'), .07, .07, .31, -.17, .3, -.02, 10).rotateX(1.57), cyl('#343c56', .1, .1, .3, .08, .3, -.02, 10).rotateX(1.57), cyl(lit('#59ff8c'), .07, .07, .31, .08, .3, -.02, 10).rotateX(1.57), cyl('#1a1e2c', .15, .17, .24, 0, 0, -.24, 10)),
  () => group(box('#2a2a2e', .7, .44, .26), box('#3b3b42', .16, .5, .32, .3, -.02, 0), box('#2a2a2e', .28, .16, .26, -.05, .29, 0), box('#111114', .16, .08, .04, -.05, .29, .14), screen('#ffb45e', .38, .26, -.11, -.03, .135), box('#ff5a36', .7, .035, .265, 0, .2, 0), cyl('#d9dde2', .07, .07, .06, .22, .25, 0, 10), cyl('#d9dde2', .06, .06, .06, -.27, .25, 0, 10), box('#e9eef2', .3, .15, .12, -.05, .46, -.03), box(lit('#ffffff'), .26, .11, .02, -.05, .46, .035), torus('#ff5a36', .05, .014, .3, .02, .165), cyl('#1b1b1e', .2, .2, .4, -.05, 0, -.32, 12)),
  () => group(ball('#efe6ff', .78, .54, .32, 0, 0, 0, 12), torus('#8a5cd6', .22, .035, -.04, 0, .12), ball(lit('#66f5ff'), .38, .32, .12, -.04, 0, .13, 12), ball(lit('#ffffff'), .2, .2, .08, -.04, 0, .17, 10), ball(lit('#3a1a78'), .1, .17, .06, -.04, 0, .2, 8), ...[-.22, -.08, .08, .22].map((x, i) => { const c = cone(lit(i % 2 ? '#c98bff' : '#8ff0ff'), .055, .2 + (i % 3 ? .1 : 0), x, .32, 0, 5); c.rotation.z = -x * 1.4; return c; }), ball('#8a5cd6', .1, .1, .06, .27, .06, .11, 8), ball('#8a5cd6', .07, .07, .06, .27, -.07, .1, 8), cyl('#8a5cd6', .15, .18, .2, 0, 0, -.22, 10)),
  () => { const G = gold('#ffc531'), D = gold('#c98a1c'); return group(box(G, .7, .44, .26), box(D, .73, .06, .28, 0, .2, 0), box(D, .73, .06, .28, 0, -.2, 0), screen('#fff9d8', .32, .22, -.1, 0, .135), starShape('#ff5470', .1, -.1, 0, .165), ...[['#ff5470', .1], ['#5cc3ff', 0], ['#7dff8a', -.1]].map(([c, y]) => rock(lit(c), .08, .08, .08, .23, y, .14)), ...[-.2, -.1, 0, .1, .2].map((x, i) => cone(G, .055, i % 2 ? .14 : .2, x, .32, 0, 4)), ...[-.2, 0, .2].map(x => ball(lit('#ffffff'), .05, .05, .05, x, .43, 0, 6)), cyl(D, .17, .2, .28, 0, 0, -.26, 12)); },
];

const SLEEVE = '#d9632f', CUFF = '#f4e4bf', SKIN = '#f0b88e', STRIPE = '#8f3a1c';
// Forearm from the elbow e to the wrist at (0,0,0).
function arm(e) {
  const p = k => [e[0] * k, e[1] * k, e[2] * k];
  return [beam(SLEEVE, .24, .15, e, p(.2), 9), beam(CUFF, .175, .175, p(.24), p(.13), 9), beam(STRIPE, .2, .195, p(.5), p(.44), 9), beam(STRIPE, .222, .216, p(.74), p(.68), 9), beam(SKIN, .1, .095, p(.15), p(0), 8)];
}

export function buildHands() {
  const out = new THREE.Group(), root = new THREE.Group(); root.scale.setScalar(.45); out.add(root);
  // left arm, fist closed around the lantern ring
  const left = new THREE.Group(), swing = new THREE.Group(), tip = new THREE.Object3D(); left.add(swing); root.add(left);
  left.add(flat(group(...arm([-.75, -1.45, .45]), ball(SKIN, .27, .25, .27, .03, .06, -.02, 9), ...[0, 1, 2, 3].map(i => ball(SKIN, .13, .1, .1, .1, .1 - i * .055, .1 - i * .015, 7)), ball(SKIN, .2, .1, .11, .03, .13, .1, 7))));
  swing.position.set(.09, .02, .02); swing.add(tip); tip.position.set(0, -.45, 0);
  // right arm and camera
  const right = new THREE.Group(), cam = new THREE.Group(); right.add(cam); root.add(right);
  right.add(flat(group(...(() => { const a = group(...arm([.62, -1.15, .55])); a.position.set(.36, -.16, .06); return [a]; })(), ball(SKIN, .24, .34, .26, .37, -.08, 0, 9), ball(SKIN, .2, .1, .1, .27, -.05, .19, 7), ball(SKIN, .1, .11, .22, .29, .2, -.02, 7))));
  const lanterns = [], cams = []; let lv = -1, cv = -1, spin = null;
  const pick = (list, make, i, parent) => { list.forEach(o => { if (o) o.visible = false; }); if (!list[i]) parent.add(list[i] = make()); list[i].visible = true; return list[i]; };
  const setLantern = n => {
    n = Math.max(0, Math.min(LANTERNS.length - 1, n | 0)); if (n === lv) return; lv = n;
    const o = pick(lanterns, () => { const [a, b, y] = LANTERNS[n](), g = new THREE.Group(); g.add(flat(group(a))); g.userData.y = y; if (b) { const s = flat(group(b)); g.add(s); g.userData.spin = s; } g.scale.setScalar(n === 5 ? .9 : 1.05); return g; }, n, swing);
    spin = o.userData.spin || null; tip.position.y = o.userData.y;
  };
  const setCamera = n => { n = Math.max(0, Math.min(CAMERAS.length - 1, n | 0)); if (n === cv) return; cv = n; pick(cams, () => flat(CAMERAS[n]()), n, cam); };
  setLantern(0); setCamera(0);
  let u = 0, a = 0, kick = 0, ph = 0, sp = 0, sw = 0, swv = 0;
  const update = (dt, t, { speed = 0, up = 0, aim = 0 } = {}) => {
    const e = r => 1 - Math.exp(-r * dt);
    u += (up - u) * e(4.5); a += (aim - a) * e(8); sp += (Math.min(1, speed / 8) - sp) * e(7); kick = Math.max(0, kick - dt * 3.6);
    ph += dt * (6 + speed * .45) * sp;
    const bx = Math.sin(ph) * .035 * sp, by = -Math.abs(Math.cos(ph)) * .05 * sp + Math.sin(t * 1.6) * .008, d = 1 - u, as = Math.max(.72, Math.min(1.2, (out.parent?.aspect || 1.6) / 1.6)); // narrow screens: hands closer together
    left.visible = u > .02; left.position.set(-1.3 * as - d * .25 + bx, .34 - d * 2.1 + by, -1.68); left.rotation.set(d * .5, 0, d * .25 + bx * .5);
    // the lantern is a small damped pendulum pushed by the steps
    swv += (-26 * sw - 2.6 * swv + Math.sin(ph) * 5 * sp + (up - u) * 5 + Math.sin(t * 1.1) * .5) * dt; sw += swv * dt; sw = Math.max(-.6, Math.min(.6, sw));
    swing.rotation.set(-d * .5 + sw * .5, .35 + Math.sin(t * .7) * .12, sw - left.rotation.z);
    if (spin) { spin.rotation.y = t * 1.3; spin.position.y = Math.sin(t * 2.1) * .02; }
    const k = kick * kick, push = Math.sin(Math.min(1, (1 - kick) * 3) * Math.PI) * (kick > 0 ? 1 : 0);
    right.position.set(1.06 * as - a * .05 + bx * .8, -.52 - d * .3 + a * .13 - by * .5 - push * .03, -1.5 + k * .14); right.rotation.set(.12 + k * .22 - a * .06, .3 - a * .1, -.05 + k * .05);
  };
  return { group: out, tip, setLantern, setCamera, update, snap() { kick = 1; } };
}
