/* ENGINE API (realistic version). Units: 1 = 1 game unit, person 3.0, eye 2.6, y up, creatures face +z.
const E = createEngine(canvas, { tier: 0|1|2, onTier: n => {} });       // 0 = weak tablet, 1 = tablet, 2 = desktop. Drops by itself when frames are slow
E.renderer, E.scene, E.cam (PerspectiveCamera: you move it), E.tier, E.setTier(n), E.resize(w, h) (done by itself on window resize)
await E.ready                            shared photo materials are loaded (call before the first frame)
E.setLook(look)                          { sky:'#hex' | ['#top','#horizon'], fog:['#hex', density .012-.05], moon:['#hex', intensity .3-1.5, [x,y,z]], ambient:['#sky','#ground', .2-1],
                                           mist:['#hex', amount 0-1], stars:0-1, exposure:1, snow|rain|motes: 0-1, ground:{...see E.ground} }
                                         indoor:true = a zone under a closed ceiling: no moon (and no moon shadow), sky, stars or mist cards; what would be sky has the fog colour; reflections and the thin light on
                                           edges come from `ambient` alone; the lantern is held closer, so that it is never inside a wall, and it dims when a wall is near (E.lantern.near); the flash of
                                           E.photo falls off slower, so that a wall beside the camera does not burn out. Use fog, ambient, motes, exposure and your own lamps; snow, rain, moon, stars, mist do nothing.
E.ground(g)  -> mesh                     g = { textures:[main, second, path], scale:.26, sat:.6, tint:'#fff', bumps:1, rough:1 (above 1 = drier), radius:95, paths:[[x1,z1,x2,z2,halfWidth],...], flat:[[x,z,r],...], hole:[x,z,halfW,halfD,ry]: no ground is drawn inside (a shaft; walking and E.height do not change) }  (it replaces the old ground)
                                           texture ids = files in assets/ground (python art/mats.py ground <polyhaven id> adds one). Not called by setLook: call it yourself and add nothing to the scene.
E.height(x, z) -> y                      terrain height (-.6..1.2, 0 on paths and in flat circles); 0 without ground
await E.loadEnv(['oak1', ...])           loads assets/env/<name>.glb (+ <name>_far.glb when index.json lists it). E.env[name] = { parts, info:{r,h,tris,collide} }; missing files only warn
E.scatter(name, list, opts) -> handle    list = [{ x, z, y?, s?=1, ry?=0, rx?, rz?, tint?:'#hex' }], y is by default E.height(x,z). Instanced, in cells, culled by distance.
                                           opts = { draw:90 (max distance), far:38 (then the _far version), cast:true, sink:0, parent:E.scene }; handle.colliders = [{x,z,r}], handle.remove()
E.prop(name) -> Object3D                 a single copy of an env model
E.mat(name, { color, scale }?)           shared material by BIBLE name ('bark','wood','cloth','card_leaf',...): use it on any mesh (triplanar, no UVs needed; card_* need atlas UVs, assets/mat/cards.json). 'glow' = dim light of its own, E.mat('glow', { vc, color, power: 1.4 }). Do not dispose it
await E.loadCreatures(ids, (done, all) => {})      ids like 'woods-pale-hare'. Vertex colour c is used as albedo c^1.5. E.has(id) = loaded. A failed file only warns
const c = E.creature(id)                 null when not loaded -> { group, update(dt, t, { moving, near }), info:{ id, name, rarity, kind, move, speed, height, wide, blurb, box }, head, dispose() }
                                           add c.group to the scene yourself; set group.position / rotation.y. near = true or 0..1. The head looks at E.cam by itself, the eyes shine in the lantern beam
E.list(zone) -> Promise<array>           assets/creatures/<zone>.json ([] when missing)
E.lantern                                { on:true, range:16 (reach in units, 10-34), color:'#hex', power:1, offset:Vector3 (camera space), light, spot, near:99 = units to the wall in front (the game sets it, used indoors) }: set the fields any time, smooth
E.flash                                  SpotLight on the camera, intensity 0; E.photo() uses it
E.photo(cam, w, h, { flash:1, clear:.5 }) -> canvas    renders with flash and thinner fog, cut to w x h (reused canvas: copy or toDataURL at once). hide:[objects] are not in the picture
E.update(dt, t, camPos?)                 every frame after you moved E.cam: lights, mist, sky, culling, automatic tier
E.render()                               every frame
E.clearZone()                            removes scatter handles + ground. E.dispose() removes everything
E.overlay                                fixed <div> with vignette and film grain behind the UI (z-index 1, no pointer events)
Shadows: meshes you add need castShadow / receiveShadow = true. Every material in the scene takes the fog by itself. */
import * as THREE from 'three';
import { GLTFLoader } from '../vendor/addons/loaders/GLTFLoader.js';
import { clone as skClone } from '../vendor/addons/utils/SkeletonUtils.js';
import { mergeGeometries } from '../vendor/addons/utils/BufferGeometryUtils.js';
const V3 = THREE.Vector3, C = THREE.Color, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const BASE = new URL('..', import.meta.url).href;
// name: [repeats per unit, normal strength, roughness factor, default tint, double sided]
const MATS = { bark: [.3, 1.5, 1, '#5b4d3f'], moss: [.4, 1.2, 1, '#4a5530'], skin: [.55, .9, 1, '#a39a90'], wetskin: [.6, 1, 1, '#4e5550'], bone: [.6, .8, 1, '#b8ab90'], fur: [.6, 2, 1, '#4a4038'], leather: [.6, 1, .9, '#4a3524'], cloth: [.7, .9, 1, '#4a4a46', 1], sack: [.5, 1.3, 1, '#8a7452', 1], mud: [.35, 1.3, 1, '#3a2f24'], stone: [.3, 1.3, 1, '#6d6a64'], ice: [.3, .7, 1, '#9fc0d0'], snow: [.35, 1, .9, '#dfe6ee'], straw: [.5, 1.3, 1, '#a08a52'], wood: [.35, 1.2, 1, '#6a5846'], metal: [.5, .9, .85, '#6b625a'], scales: [.7, 1.4, .8, '#4a5040'], feather: [.55, 1.1, 1, '#2c2c30'], leaves: [.45, 1.4, 1, '#6a4c2c'], paint: [.4, .9, .9, '#7a7468'], concrete: [.3, 1.2, 1, '#77756f'], rubber: [.6, .9, 1, '#3a3a36'], porcelain: [.5, .8, 1, '#cfc8ba'], paper: [.22, .8, 1, '#6f7a72', 1], carpet: [.3, 1.1, 1, '#4c3630'] };
// photo grade for every tone-mapped material: less saturation, cold shadows
THREE.ShaderChunk.tonemapping_fragment = `#if defined( TONE_MAPPING )
  gl_FragColor.rgb = toneMapping( gl_FragColor.rgb ); { float gl = dot( gl_FragColor.rgb, vec3( .3, .59, .11 ) ); gl_FragColor.rgb = mix( vec3( gl ), gl_FragColor.rgb, .76 ) * mix( vec3( .9, 1., 1.12 ), vec3( 1. ), smoothstep( 0., .22, gl ) ); }
#endif`;
const RIM = { value: new C(0, 0, 0) }, TIME = { value: 0 };
const noise = (() => { const h = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); }; return (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v; }; })();

export function createEngine(canvas, { tier = 1, onTier } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: tier > 0, powerPreference: 'high-performance' });
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(62, 1, .08, 260); scene.fog = new THREE.FogExp2('#0a1014', .025); scene.add(cam);
  const manager = new THREE.LoadingManager(), texL = new THREE.TextureLoader(manager), gltf = new GLTFLoader(); const waits = [];
  const tex = (url, srgb) => { let ok; waits.push(new Promise(r => ok = r)); const t = texL.load(BASE + url, () => ok(), undefined, () => { console.warn('missing', url); ok(); }); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  const E = { renderer, scene, cam, tier, env: {} };

  // ---------- materials
  const texs = {}, cache = new Map(), cardMap = tex('assets/mat/cards.webp', true), cardNor = tex('assets/mat/cards_n.webp'); cardMap.flipY = cardNor.flipY = false;   // glTF uvs
  const triTex = n => texs[n] ||= { d: tex(`assets/mat/${n}_d.webp`, true), n: tex(`assets/mat/${n}_n.webp`) };
  for (const n in MATS) triTex(n);
  const rimGLSL = 'float fr = 1. - clamp(dot(normal, normalize(vViewPosition)), 0., 1.); totalEmissiveRadiance += uRim * fr * fr * fr * diffuseColor.rgb;';
  function triMaterial(name, vc, color, scale) {
    const [sc, ns, rf, tint, dbl] = MATS[name], T = triTex(name);
    const m = new THREE.MeshStandardMaterial({ name, color: color || (vc ? { moss: '#b0b0b0', bark: '#d4d4d4', straw: '#d8d8d8' }[name] || '#ffffff' : tint), vertexColors: vc, roughness: rf, metalness: name === 'metal' ? .35 : 0, side: dbl ? THREE.DoubleSide : THREE.FrontSide });
    const U = { tD: { value: T.d }, tN: { value: T.n }, uS: { value: sc * (scale || 1) }, uNS: { value: ns }, uRim: RIM };
    m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest; varying vec3 vRN; varying mat3 vRM;').replace('#include <begin_vertex>', `#include <begin_vertex>
        vRest = position; vRN = normal; mat3 rr = mat3(1.);
        #ifdef USE_SKINNING
          rr = mat3(skinMatrix);
        #endif
        #ifdef USE_INSTANCING
          rr = mat3(instanceMatrix) * rr; vRest *= length(instanceMatrix[0].xyz);
        #endif
        vRM = normalMatrix * rr;`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest; varying vec3 vRN; varying mat3 vRM; uniform sampler2D tD, tN; uniform float uS, uNS; uniform vec3 uRim;')
        .replace('#include <map_fragment>', `vec3 rN = normalize(vRN), tw = pow(abs(rN), vec3(5.)); tw /= tw.x + tw.y + tw.z; vec3 tp = vRest * uS;
          vec2 ux = tp.zy + .37, uy = tp.xz + .71, uz = tp.xy; vec3 nx = texture2D(tN, ux).xyz, ny = texture2D(tN, uy).xyz, nz = texture2D(tN, uz).xyz;
          diffuseColor.rgb *= 2.05 * (texture2D(tD, ux).rgb * tw.x + texture2D(tD, uy).rgb * tw.y + texture2D(tD, uz).rgb * tw.z);
          float triR = nx.z * tw.x + ny.z * tw.y + nz.z * tw.z; nx = nx * 2. - 1.; ny = ny * 2. - 1.; nz = nz * 2. - 1.;
          vec3 triN = vRM * (rN + uNS * (vec3(0., nx.y, nx.x) * tw.x + vec3(ny.x, 0., ny.y) * tw.y + vec3(nz.xy, 0.) * tw.z));`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(roughness * triR, .06, 1.);')
        .replace('#include <normal_fragment_maps>', `normal = normalize(triN);
          #ifdef DOUBLE_SIDED
            normal *= faceDirection;
          #endif`)
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + rimGLSL); };
    m.customProgramCacheKey = () => 'tri'; return m;
  }
  function cardMaterial(name, vc, color) {
    const m = new THREE.MeshStandardMaterial({ name, map: cardMap, normalMap: cardNor, color: new C(color || (vc ? '#ffffff' : '#7a7264')).multiplyScalar(2), vertexColors: vc, alphaTest: .32, side: THREE.DoubleSide, roughness: .85 }); m.normalScale.y = -1;
    m.onBeforeCompile = s => { s.uniforms.uRim = RIM; s.uniforms.uTime = TIME;
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime;').replace('#include <begin_vertex>', `#include <begin_vertex>
        #ifdef USE_INSTANCING
          transformed.xz += sin(uTime * vec2(1.1, .8) + instanceMatrix[3].xz + position.y * .4) * .012 * min(position.y, 6.);
        #endif`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uRim;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + rimGLSL); };
    m.customProgramCacheKey = () => 'card'; return m;
  }
  function eyeMaterial(color) {
    const m = new THREE.MeshStandardMaterial({ name: 'eye', color: '#0b0806', roughness: .06, envMapIntensity: 3 }); m.userData.shine = { value: .05 }; m.userData.tint = { value: new C(color || '#d9a860') };
    m.onBeforeCompile = s => { s.uniforms.uShine = m.userData.shine; s.uniforms.uTint = m.userData.tint;
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uShine; uniform vec3 uTint;').replace('#include <emissivemap_fragment>', 'float ff = clamp(dot(normal, normalize(vViewPosition)), 0., 1.); totalEmissiveRadiance += uTint * uShine * (pow(ff, 9.) * .9 + .03);'); };
    m.customProgramCacheKey = () => 'eye'; return m;
  }
  // dim light of its own: bulbs, dials, waste. The vertex colour (or color) is the light, power its strength
  function glowMaterial(vc, color, power) {
    const m = new THREE.MeshStandardMaterial({ name: 'glow', color: color || '#ffffff', vertexColors: vc, roughness: .5 }); m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * ${(+power || 1.4).toFixed(2)}; diffuseColor.rgb *= .25;`); };
    m.customProgramCacheKey = () => 'glow' + (power || ''); return m;
  }
  const clean = n => (n || '').replace(/\.\d+$/, '').toLowerCase();
  E.mat = (name, { color, scale, vc = false, own = '', power } = {}) => { name = clean(name); const k = [name, vc, color, scale, own, power].join('|'); if (cache.has(k)) return cache.get(k); let m;
    if (MATS[name]) m = triMaterial(name, vc, color, scale); else if (name.startsWith('card')) m = cardMaterial(name, vc, color); else if (name === 'eye') m = eyeMaterial(color); else if (name === 'glow') m = glowMaterial(vc, color, power);
    else if (name === 'black') m = new THREE.MeshStandardMaterial({ name, color: '#050404', roughness: .8 }); else return null; cache.set(k, m); return m; };
  // photo leaves: both sides are in the file; wind, and light that shines through from behind
  const foliage = m => { m.side = THREE.FrontSide; m.alphaTest = .38; m.color.multiplyScalar(1.25); m.onBeforeCompile = s => { s.uniforms.uRim = RIM; s.uniforms.uTime = TIME;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime;').replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
        transformed.xz += sin(uTime * vec2(1.1, .8) + instanceMatrix[3].xz + position.y * .5) * .014 * min(position.y, 6.);
      #endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uRim;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += uRim * .5 * diffuseColor.rgb;'); }; m.customProgramCacheKey = () => 'foliage'; };
  // env files: grey vertex colour is only shade, so the usual tint of the material goes on top
  const isGrey = g => { const a = g.attributes.color; if (!a) return false; for (let i = 0; i < a.count; i += 7) if (Math.abs(a.getX(i) - a.getY(i)) + Math.abs(a.getY(i) - a.getZ(i)) > .02) return false; return true; };
  const dress = (mesh, env) => { const shade = env && isGrey(mesh.geometry); const one = m => { const nm = clean(m.name), g = E.mat(nm, { own: mesh.isSkinnedMesh ? 'skin' : '', vc: !!mesh.geometry.attributes.color, color: shade && MATS[nm] ? '#' + new C(MATS[nm][3]).multiplyScalar(1.5).getHexString() : undefined }); if (g) return g; if (m.map) { m.map.anisotropy = 4; m.roughness = Math.max(m.roughness, .8); m.envMapIntensity = 1; if (m.transparent || m.alphaTest) { m.transparent = false; m.alphaTest = .38; } if (nm.startsWith('foliage')) foliage(m); else if (m.alphaTest) m.color.multiplyScalar(1.3); return m; } return MATS[clean(m.name)] ? m : E.mat('skin', { vc: !!mesh.geometry.attributes.color }); }; mesh.material = Array.isArray(mesh.material) ? mesh.material.map(one) : one(mesh.material); };

  // ---------- light
  const hemi = new THREE.HemisphereLight('#5a708c', '#14120e', .5), moon = new THREE.DirectionalLight('#9db8e0', .6), moonDir = new V3(-.5, .8, -.35); moon.shadow.mapSize.set(1024, 1024); Object.assign(moon.shadow.camera, { left: -34, right: 34, top: 34, bottom: -34, near: 1, far: 140 }); moon.shadow.bias = -.0008; moon.shadow.normalBias = .06; moon.shadow.autoUpdate = false;
  const lamp = new THREE.PointLight('#ffcb94', 0, 0, 1.5), spot = new THREE.SpotLight('#ffcb94', 0, 0, 1.02, .75, 1.25); spot.shadow.mapSize.set(1024, 1024); spot.shadow.camera.near = .5; spot.shadow.camera.far = 46; spot.shadow.bias = -.002; spot.shadow.normalBias = .04; spot.shadow.radius = 3;
  const flash = new THREE.SpotLight('#eef4ff', 0, 0, .75, .8, 1.3); cam.add(flash, flash.target); flash.position.set(.25, .35, 0); flash.target.position.set(0, 0, -10);
  scene.add(hemi, moon, moon.target, lamp, spot, spot.target);
  const lantern = E.lantern = { on: true, range: 16, color: '#ffcb94', power: 1, offset: new V3(.95, -.55, -.7), light: lamp, spot, k: 1, near: 99, wall: 1 }, LOW = new V3(.42, -.6, -.3); E.flash = flash;

  // ---------- sky, environment, mist, weather
  const skyU = { top: { value: new C('#060a12') }, hor: { value: new C('#0a1014') }, md: { value: moonDir }, mc: { value: new C('#9db8e0') }, st: { value: .5 } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(200, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU, vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `varying vec3 d; uniform vec3 top, hor, md, mc; uniform float st; float h(vec3 p){ return fract(sin(dot(p, vec3(12.98, 78.23, 37.7))) * 43758.5); }
    void main(){ vec3 n = normalize(d); float y = max(n.y, 0.), m = max(dot(n, normalize(md)), 0.); vec3 c = mix(hor, top, smoothstep(.02, .55, y)); vec3 q = floor(n * 150.); float s = step(.9972, h(q)) * smoothstep(.45, 0., length(fract(n * 150.) - .5)) * h(q + 3.);
    c += st * s * smoothstep(.12, .5, y) * vec3(.7, .8, 1.); c += mc * (smoothstep(.9991, .9994, m) * .9 + pow(m, 300.) * .22 + pow(m, 14.) * .05); gl_FragColor = vec4(c, 1.);
    #include <colorspace_fragment>
    }` })); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);
  const pm = new THREE.PMREMGenerator(renderer); let envRT = null;
  function bakeEnv(top, hor, gr) { const s = new THREE.Scene(), b = new THREE.Mesh(new THREE.SphereGeometry(10, 24, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { a: { value: top }, b: { value: hor }, g: { value: gr }, md: skyU.md, mc: skyU.mc }, vertexShader: skyV, fragmentShader: 'varying vec3 d; uniform vec3 a, b, g, md, mc; void main(){ vec3 n = normalize(d); vec3 c = n.y > 0. ? mix(b, a, sqrt(n.y)) : mix(b, g, min(1., -n.y * 4.)); c = c * 3. + mc * pow(max(dot(n, normalize(md)), 0.), 40.) * 5.; gl_FragColor = vec4(c, 1.); }' })); s.add(b); envRT?.dispose(); envRT = pm.fromScene(s, .03, .1, 50); scene.environment = envRT.texture; b.geometry.dispose(); b.material.dispose(); }
  const skyV = 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }';
  const mistU = { col: { value: new C('#8fa3b0') }, amt: { value: .5 }, lam: { value: new C(0, 0, 0) }, cp: { value: new V3() }, time: TIME }, mistG = new THREE.InstancedBufferGeometry().copy(new THREE.PlaneGeometry(1, 1)), MN = 26, mo = new Float32Array(MN * 4); for (let i = 0; i < MN * 4; i++) mo[i] = Math.random(); mistG.setAttribute('o', new THREE.InstancedBufferAttribute(mo, 4));
  const mist = new THREE.Mesh(mistG, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: mistU, vertexShader: `attribute vec4 o; varying vec2 v; varying float a, dl; varying float sd; uniform vec3 cp; uniform float time;
    void main(){ v = uv; sd = o.w * 10.; vec2 p = o.xy * 84. + time * vec2(.35, .22) * (.5 + o.w); p = mod(p - cp.xz + 42., 84.) - 42.; vec3 c = vec3(cp.x + p.x, .9 + o.z * 1.4, cp.z + p.y); vec2 f = normalize(p + .001); float D = length(p); dl = D;
    c += vec3(-f.y, 0., f.x) * position.x * (16. + o.w * 12.) + vec3(0., 1., 0.) * position.y * (3. + o.z * 3.); a = smoothstep(4., 13., D) * smoothstep(42., 28., D); gl_Position = projectionMatrix * viewMatrix * vec4(c, 1.); }`,
    fragmentShader: `varying vec2 v; varying float a, dl, sd; uniform vec3 col, lam; uniform float amt, time; float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5); } float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
    void main(){ vec2 e = v * 2. - 1.; float m = max(0., 1. - e.x * e.x) * max(0., 1. - e.y * e.y); float k = n(v * vec2(5., 2.5) + sd + time * .05) * .6 + n(v * vec2(11., 5.) - sd - time * .07) * .4; float al = m * m * smoothstep(.2, .85, k) * a * amt * .55; if (al < .004) discard; gl_FragColor = vec4(col + lam / (1. + dl * dl * .02), al);
    #include <colorspace_fragment>
    }` })); mist.frustumCulled = false; mist.renderOrder = 5; scene.add(mist);
  const PN = 1400, pg = new THREE.BufferGeometry(), pp = new Float32Array(PN * 3); for (let i = 0; i < PN * 3; i++) pp[i] = Math.random(); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); const pU = { cp: mistU.cp, time: TIME, mode: { value: 0 }, lam: mistU.lam, col: { value: new C('#aab') }, px: { value: 1 } };
  const parts = new THREE.Points(pg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: pU, vertexShader: `uniform vec3 cp; uniform float time, mode, px; varying float a; void main(){ vec3 B = vec3(34., 16., 34.), v = mode < .5 ? vec3(.5, -1.5, .3) : mode < 1.5 ? vec3(.6, -22., .2) : vec3(.12, .05, .1); vec3 p = position * B + v * time * (.7 + position.x * .6); if (mode != 1.) p.xz += sin(time * .7 + position.yx * 40.) * .5; p = mod(p - cp + B * .5, B) - B * .5 + cp; vec4 m = viewMatrix * vec4(p, 1.); float D = -m.z; a = smoothstep(.4, 2., D) * smoothstep(17., 8., D); gl_PointSize = px * (mode < .5 ? 34. : mode < 1.5 ? 26. : 12.) / max(D, .5); gl_Position = projectionMatrix * m; }`,
    fragmentShader: `uniform vec3 col, lam; uniform float mode; varying float a; void main(){ vec2 e = gl_PointCoord * 2. - 1.; if (mode == 1.) e.x *= 9.; float k = smoothstep(1., .1, length(e)) * a; gl_FragColor = vec4(col * .4 + lam * 2.5, k * (mode == 1. ? .25 : .7));
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }` })); parts.frustumCulled = false; parts.visible = false; scene.add(parts);

  let look = null, baseFog = .025, indoor = false;
  E.setLook = L => { look = L; indoor = !!L.indoor; const s = Array.isArray(L.sky) ? L.sky : [L.sky, L.fog[0]]; skyU.top.value.set(s[0]); skyU.hor.value.set(L.fog[0]); scene.fog.color.set(L.fog[0]); scene.fog.density = baseFog = L.fog[1]; const M = L.moon || ['#9db8e0', .6]; moon.color.set(M[0]); moon.intensity = M[1] * 1.6; if (M[2]) moonDir.set(...M[2]).normalize(); skyU.mc.value.set(M[0]).multiplyScalar(Math.min(1, M[1])); skyU.st.value = L.stars ?? .5;
    const A = L.ambient || ['#5a708c', '#14120e', .5]; hemi.color.set(A[0]); hemi.groundColor.set(A[1]); hemi.intensity = A[2] * 1.3; RIM.value.set(M[0]).multiplyScalar(.35 * M[1]); mistU.col.value.set(L.mist?.[0] || L.fog[0]).multiplyScalar(.55); mistU.amt.value = L.mist?.[1] ?? .5; renderer.toneMappingExposure = 1.4 * (L.exposure || 1);
    const md = L.snow ? [0, L.snow] : L.rain ? [1, L.rain] : L.motes ? [2, L.motes * .35] : null; parts.visible = !!md; if (md) { pU.mode.value = md[0]; pg.setDrawRange(0, Math.round(PN * Math.min(1, md[1]))); pU.col.value.set(md[0] === 2 ? '#6b6250' : '#a8b6c8'); }
    moon.visible = sky.visible = mist.visible = !indoor; scene.background = indoor ? new C(L.fog[0]) : null; if (indoor) { skyU.mc.value.set(0, 0, 0); RIM.value.set(A[0]).multiplyScalar(.1 * A[2]); parts.visible = !!L.motes; } flash.decay = indoor ? .7 : 1.3;
    if (indoor) bakeEnv(new C(A[0]).multiplyScalar(.1), new C(A[0]).lerp(new C(A[1]), .5).multiplyScalar(.12), new C(A[1]).multiplyScalar(.5)); else bakeEnv(skyU.top.value, new C(A[0]).lerp(skyU.hor.value, .6), new C(A[1])); scene.environmentIntensity = .55; moon.shadow.needsUpdate = true; };

  // ---------- terrain
  let ground = null, G = null; const seg = (x, z, [a, b, c, d]) => { const dx = c - a, dz = d - b, t = clamp(((x - a) * dx + (z - b) * dz) / (dx * dx + dz * dz || 1)); return Math.hypot(x - a - dx * t, z - b - dz * t); };
  const pathK = (x, z) => { let k = 0; for (const p of G.paths) k = Math.max(k, 1 - clamp((seg(x, z, p) - (p[4] || 1.6) * .6 + (noise(x * .7, z * .7) - .5) * 1.1) / 1.6)); return k; };
  E.height = (x, z) => { if (!G) return 0; let f = 1; for (const p of G.paths) f = Math.min(f, clamp((seg(x, z, p) - (p[4] || 1.6)) / 6)); for (const [a, b, r] of G.flat) f = Math.min(f, clamp((Math.hypot(x - a, z - b) - r) / 7)); f = f * f * (3 - 2 * f); return ((noise(x * .055 + 9, z * .055 + 4) - .33) * 1.45 + (noise(x * .21, z * .21) - .5) * .35) * f * G.bumps; };
  E.ground = g => { if (ground) { scene.remove(ground); ground.geometry.dispose(); ground.material.dispose(); } G = { textures: ['forest_leaves_02', 'forest_ground_04', 'mud_forest'], scale: .26, sat: .6, tint: '#ffffff', bumps: 1, radius: 95, paths: [], flat: [], ...g }; const T = [0, 1, 2].map(i => G.textures[i] || G.textures[0]), n = E.tier ? 130 : 90, geo = new THREE.PlaneGeometry(G.radius * 2, G.radius * 2, n, n).rotateX(-Math.PI / 2), P = geo.attributes.position, w = new Float32Array(P.count * 3);
    for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i); P.setY(i, E.height(x, z)); w[i * 3] = clamp((noise(x * .09 + 31, z * .09) - .42) * 3.2 + (noise(x * .4, z * .4) - .5) * .8); w[i * 3 + 1] = pathK(x, z); w[i * 3 + 2] = .72 + .5 * noise(x * .13 + 5, z * .13 + 8); } geo.setAttribute('w', new THREE.BufferAttribute(w, 3)); geo.computeVertexNormals();
    const m = new THREE.MeshStandardMaterial({ color: G.tint, roughness: 1 }), t = T.map(id => texs['g' + id] ||= { d: tex(`assets/ground/${id}_d.webp`, true), n: tex(`assets/ground/${id}_n.webp`) });
    m.onBeforeCompile = s => { t.forEach((q, i) => { s.uniforms['d' + i] = { value: q.d }; s.uniforms['n' + i] = { value: q.n }; }); s.uniforms.uS = { value: G.scale }; s.uniforms.uSat = { value: G.sat }; s.uniforms.uRo = { value: G.rough || 1 }; if (G.hole) { const [hx, hz, hw, hd, ha = 0] = G.hole; s.uniforms.uH = { value: new THREE.Vector4(hx, hz, hw, hd) }; s.uniforms.uHa = { value: new THREE.Vector2(Math.cos(ha), Math.sin(ha)) }; }
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 w; varying vec3 vW; varying vec2 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = w; vP = position.xz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; varying vec2 vP; uniform sampler2D d0, d1, d2, n0, n1, n2; uniform float uS, uSat, uRo;' + (G.hole ? '\nuniform vec4 uH; uniform vec2 uHa;' : ''))
        
        .replace('#include <map_fragment>', (G.hole ? 'vec2 hq = vP - uH.xy; hq = vec2(hq.x * uHa.x - hq.y * uHa.y, hq.x * uHa.y + hq.y * uHa.x); if (abs(hq.x) < uH.z && abs(hq.y) < uH.w) discard;\n' : '') + `vec2 u = vec2(vP.x, -vP.y) * uS, u2 = mat2(.8, .6, -.6, .8) * u * .63 + .37; vec3 a = mix(texture2D(d0, u).rgb, texture2D(d0, u2).rgb, smoothstep(.35, .65, fract(vW.z * 3.7))), b = texture2D(d1, u2 * 1.3).rgb, p = texture2D(d2, u * 1.1).rgb; float la = dot(a, vec3(.33)), lb = dot(b, vec3(.33));
          float k1 = smoothstep(.3, .7, vW.x + (lb - la) * .8), k2 = smoothstep(.3, .7, vW.y + (.3 - la) * .4); diffuseColor.rgb *= mix(vec3(dot(mix(mix(a, b, k1), p, k2), vec3(.3, .59, .11))), mix(mix(a, b, k1), p, k2), uSat) * vW.z; vec3 gn = mix(mix(texture2D(n0, u).xyz, texture2D(n1, u2 * 1.3).xyz, k1), texture2D(n2, u * 1.1).xyz, k2);`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(gn.z * uRo, .3, 1.);').replace('#include <normal_fragment_maps>', 'normal = normalize(normal + mat3(viewMatrix) * vec3(gn.x * 2. - 1., 0., 1. - gn.y * 2.) * 1.3);'); };
    const key = G.hole ? 'ground-hole' : 'ground'; m.customProgramCacheKey = () => key; ground = new THREE.Mesh(geo, m); ground.receiveShadow = true; scene.add(ground); return ground; };

  // ---------- environment models
  let index = null; const J = u => fetch(BASE + u).then(r => r.ok ? r.json() : null).catch(() => null), files = new Set();
  async function envFile(n) { const g = await gltf.loadAsync(BASE + `assets/env/${n}.glb`); g.scene.updateMatrixWorld(true); const by = new Map(); g.scene.traverse(o => { if (!o.isMesh) return; dress(o, true); const q = o.geometry.clone().applyMatrix4(o.matrixWorld); (by.get(o.material) || by.set(o.material, []).get(o.material)).push(q); });
    const out = []; for (const [material, gs] of by) { const one = gs.length > 1 ? mergeGeometries(gs) : gs[0]; for (const geometry of one ? [one] : gs) { geometry.computeBoundingSphere(); geometry.computeBoundingBox(); out.push({ geometry, material }); } } return out; }
  E.loadEnv = async names => { index ||= await J('assets/env/index.json') || {}; await Promise.all(names.filter(n => !files.has(n)).map(async n => { files.add(n); try { const parts = await envFile(n), box = new THREE.Box3(); parts.forEach(p => box.union(p.geometry.boundingBox)); let far = null; if (index[n + '_far']) far = await envFile(n + '_far').catch(() => null); E.env[n] = { parts, far, info: { r: Math.max(box.max.x, -box.min.x) * .5, h: box.max.y, collide: 0, ...index[n] } }; } catch (e) { files.delete(n); console.warn('env', n, e.message || e); } })); await Promise.all(waits); return E.env; };
  E.prop = n => { const g = new THREE.Group(); E.env[n]?.parts.forEach(p => { const m = new THREE.Mesh(p.geometry, p.material); m.castShadow = m.receiveShadow = true; g.add(m); }); return g; };
  const handles = new Set(), O = new THREE.Object3D(), tc = new C();
  E.scatter = (name, list, { draw = 90, far = 38, cast = true, sink = 0, parent = scene } = {}) => { const M = E.env[name], h = { cells: [], colliders: [], draw, far, remove() { h.cells.forEach(c => { [...c.near, ...c.far].forEach(m => { m.removeFromParent(); m.dispose(); }); }); handles.delete(h); } }; if (!M) { console.warn('scatter: not loaded', name); return h; }
    const by = new Map(); for (const i of list) { const k = Math.floor(i.x / 26) + ',' + Math.floor(i.z / 26); (by.get(k) || by.set(k, []).get(k)).push(i); const r = M.info.collide === true ? M.info.r : +M.info.collide || 0; if (r) h.colliders.push({ x: i.x, z: i.z, r: r * (i.s || 1) }); }
    for (const L of by.values()) { const make = (ps, sh) => ps.map(p => { const m = new THREE.InstancedMesh(p.geometry, p.material, L.length); L.forEach((i, k) => { O.position.set(i.x, (i.y ?? E.height(i.x, i.z)) - sink, i.z); O.rotation.set(i.rx || 0, i.ry || 0, i.rz || 0); O.scale.setScalar(i.s || 1); O.updateMatrix(); m.setMatrixAt(k, O.matrix); if (i.tint) m.setColorAt(k, tc.set(i.tint)); }); m.castShadow = sh; m.receiveShadow = true; m.computeBoundingSphere(); parent.add(m); m.updateMatrix(); m.matrixAutoUpdate = false; return m; });
      const near = make(M.parts, cast), fr = M.far ? make(M.far, false) : []; let cx = 0, cz = 0; L.forEach(i => { cx += i.x / L.length; cz += i.z / L.length; }); h.cells.push({ x: cx, z: cz, r: Math.max(...L.map(i => Math.hypot(i.x - cx, i.z - cz))), near, far: fr }); }
    handles.add(h); return h; };
  E.clearZone = () => { [...handles].forEach(h => h.remove()); if (ground) { scene.remove(ground); ground.geometry.dispose(); ground.material.dispose(); ground = null; } G = null; };

  // ---------- creatures
  const store = new Map(), lists = {}; E.list = z => lists[z] ||= J(`assets/creatures/${z}.json`).then(a => a || []); E.has = id => store.has(id);
  E.loadCreatures = async (ids, prog) => { let n = 0; await Promise.all(ids.map(async id => { if (!store.has(id)) try { const [g, L] = await Promise.all([gltf.loadAsync(BASE + `assets/creatures/${id}.glb`), E.list(id.split('-')[0])]); E.addCreature(id, g.scene, g.animations, L.find(q => q.id === id)); } catch (e) { console.warn('creature', id, e.message || e); } prog?.(++n, ids.length); })); await Promise.all(waits); };
  E.addCreature = (id, root, clips, info) => { root.updateMatrixWorld(true); root.traverse(o => { if (o.isMesh) { const k = o.geometry.attributes.color; if (k && !k.userData_) {   // tints are picked by eye: darker, more shade
      const a = new Uint16Array(k.count * 4); for (let i = 0; i < k.count; i++) { a[i * 4] = Math.pow(k.getX(i), 1.5) * 65535; a[i * 4 + 1] = Math.pow(k.getY(i), 1.5) * 65535; a[i * 4 + 2] = Math.pow(k.getZ(i), 1.5) * 65535; a[i * 4 + 3] = 65535; } const n = new THREE.BufferAttribute(a, 4, true); n.userData_ = 1; o.geometry.setAttribute('color', n); }
    dress(o); o.castShadow = o.receiveShadow = true; } }); const box = new THREE.Box3().setFromObject(root, true); store.set(id, { root, clips, info: { id, name: id, rarity: 'common', kind: 'creature', move: 'still', speed: 1, height: box.max.y, wide: box.max.x - box.min.x, blurb: '', ...info, box } }); };
  // light or smoke around a few creatures: [bone, up, size, opacity] per puff; rise = the puffs climb away from the bone
  const HAZE = { 'factory-the-glow': { color: '#7fae4c', add: 1, ghost: .34, puffs: [['head', .15, 2.1, .6], ['neck', 0, 2.4, .4], ['chest', 0, 3.1, .5], ['spine', -.2, 3.3, .42], ['hips', -.5, 3.4, .36], ['hips', -1.7, 3.2, .26], ['handL', -.1, 1.1, .16], ['handR', -.1, 1.1, .16]] }, 'factory-smokestack-man': { color: '#4b4e50', rise: 3.4, puffs: Array.from({ length: 8 }, () => ['head', 1.75, 1.1, .75]) } };
  const ghosts = {}; let puffT; const puffTex = () => { if (puffT) return puffT; const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), d = x.createImageData(128, 128); for (let i = 0; i < 16384; i++) { const u = (i % 128) / 63.5 - 1, v = (i / 128 | 0) / 63.5 - 1, r = Math.hypot(u, v) + (noise(u * 2.6 + 7, v * 2.6 + 3) - .5) * .5 + (noise(u * 7, v * 7 + 9) - .5) * .16, k = clamp(1 - r); d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = 255; d.data[i * 4 + 3] = 255 * k * k * (3 - 2 * k) * clamp((1 - Math.hypot(u, v)) * 5); } x.putImageData(d, 0, 0); return puffT = new THREE.CanvasTexture(c); };
  const haze = (c, root) => { const H = HAZE[c.info.id]; if (!H) return; if (H.ghost) root.traverse(o => { if (!o.isMesh) return; o.castShadow = false; if (o.material.name === 'glow') { const k = o.material, m = o.material = ghosts[c.info.id] ||= k.clone(); m.onBeforeCompile = k.onBeforeCompile; m.customProgramCacheKey = k.customProgramCacheKey; m.transparent = true; m.opacity = H.ghost; m.depthWrite = false; m.blending = THREE.AdditiveBlending; } }); const B = {}; root.traverse(o => { if (o.isBone) B[clean(o.name)] ||= o; }); const L = H.puffs.flatMap(([b, up, s, o], i) => { const bone = B[b] || B[clean(b)]; if (!bone) return []; const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex(), color: H.color, transparent: true, opacity: 0, depthWrite: false, rotation: i * 2.4, blending: H.add ? THREE.AdditiveBlending : THREE.NormalBlending })); m.scale.setScalar(s); c.group.add(m); return [{ m, bone, up, s, o, i }]; });
    const up0 = c.update, end = c.dispose, w = new V3(); c.update = (dt, t, o) => { up0(dt, t, o); for (const q of L) { q.bone.getWorldPosition(w); c.group.worldToLocal(w); const k = H.rise ? (t * .11 + q.i / L.length) % 1 : 0; q.m.position.set(w.x + (H.rise ? .9 * k * k + .22 * Math.sin(t * .7 + q.i * 2) * k : .08 * Math.sin(t * .6 + q.i)), w.y + q.up + (H.rise || 0) * k, w.z - (H.rise ? .3 * k : 0)); q.m.scale.setScalar(q.s * (H.rise ? .55 + 1.9 * k : 1 + .07 * Math.sin(t * .9 + q.i * 1.7))); q.m.material.rotation = q.i * 2.4 + t * .05 * (q.i % 2 ? 1 : -1); q.m.material.opacity = q.o * (H.rise ? Math.min(1, k * 8) * (1 - k) : .85 + .15 * Math.sin(t * 1.3 + q.i)); } };
    c.dispose = () => { end(); L.forEach(q => q.m.material.dispose()); }; };
  const qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), qc = new THREE.Quaternion(), eu = new THREE.Euler(0, 0, 0, 'YXZ'), va = new V3(), vb = new V3(), fw = new V3();
  E.creature = id => { const S = store.get(id); if (!S) return null; const group = new THREE.Group(), root = skClone(S.root), mixer = new THREE.AnimationMixer(root), eyes = []; group.add(root); let head = null; const R = S.info.box.getSize(va).length() * .75;
    root.traverse(o => { if (o.isBone && !head && clean(o.name) === 'head') head = o; if (!o.isMesh) return; if (o.isSkinnedMesh) o.boundingSphere = new THREE.Sphere(S.info.box.getCenter(new V3()), R); const arr = Array.isArray(o.material), ms = (arr ? o.material : [o.material]).map(m => { if (m.name !== 'eye') return m; const e = eyeMaterial('#' + m.userData.tint.value.getHexString()), k = o.geometry.attributes.color; if (k && k.getX(0) + k.getY(0) + k.getZ(0) < 2.9) e.userData.tint.value.setRGB(k.getX(0), k.getY(0), k.getZ(0)); eyes.push(e); return e; }); o.material = arr ? ms : ms[0]; });
    const act = {}; for (const c of S.clips) { const k = c.name.toLowerCase().match(/idle|move|near/)?.[0]; if (k && !act[k]) { const a = act[k] = mixer.clipAction(c); a.play(); a.time = Math.random() * c.duration; a.setEffectiveWeight(k === 'idle' ? 1 : 0); } }
    const st = { m: 0, n: 0, y: 0, p: 0, w: 0, acc: Math.random() * .05, anim: head?.quaternion.clone() }; const c = { group, info: S.info, head, mixer, rest: false };   // rest = true: keep the last pose this frame (saves the bones and their upload)
    { const world = group.updateMatrixWorld, sk = new Set(); let posed = 0; group.updateMatrixWorld = function (f) { if (c.rest && posed && !f) return; posed = 1; world.call(this, f); }; root.traverse(o => o.isSkinnedMesh && sk.add(o.skeleton)); for (const k of sk) { const up = k.update; let first = 1; k.update = function () { if (c.rest && !first) return; first = 0; up.call(this); }; } }
    c.update = (dt, t, { moving = false, near = 0 } = {}) => { st.m = damp(st.m, act.move && moving ? 1 : 0, 5, dt); st.n = damp(st.n, act.near ? +near : 0, 2.5, dt); group.getWorldPosition(va); const D = va.distanceTo(cam.position); st.acc += dt; if (D > 70 || (D > 32 && st.acc < .06)) return; const d = st.acc; st.acc = 0;
      act.move?.setEffectiveWeight(st.m); act.near?.setEffectiveWeight(st.n * (1 - st.m)); act.idle?.setEffectiveWeight(Math.max(.001, (1 - st.m) * (1 - st.n))); if (head) head.quaternion.copy(st.anim); mixer.update(d);
      if (head) { st.anim.copy(head.quaternion); head.parent.updateWorldMatrix(true, false); head.getWorldPosition(vb); group.getWorldQuaternion(qa); fw.copy(cam.position).sub(vb).applyQuaternion(qb.copy(qa).invert()); let y = Math.atan2(fw.x, fw.z), p = -Math.atan2(fw.y, Math.hypot(fw.x, fw.z)); const see = Math.abs(y) < 2.1 && D < 30; st.w = damp(st.w, see ? .55 + .45 * st.n : 0, 1.8, d); st.y = damp(st.y, clamp(y, -1.2, 1.2), 3, d); st.p = damp(st.p, clamp(p, -.6, .6), 3, d);
        qc.setFromEuler(eu.set(st.p * st.w, st.y * st.w, 0)); qc.premultiply(qa).multiply(qb.copy(qa).invert()); head.parent.getWorldQuaternion(qa); head.quaternion.premultiply(qa).premultiply(qc).premultiply(qa.invert()); }
      if (eyes.length) { fw.set(0, 0, -1).applyQuaternion(cam.quaternion); vb.copy(va).setY(va.y + S.info.height * .8).sub(cam.position).normalize(); const s = .06 + 1.5 * lantern.k * Math.pow(clamp(fw.dot(vb)), 7) * clamp(1.5 - D / (lantern.range * 2.2)) + flash.intensity * .02; eyes.forEach(e => e.userData.shine.value = damp(e.userData.shine.value, s, 6, d)); } };
    c.dispose = () => { group.removeFromParent(); mixer.stopAllAction(); eyes.forEach(e => e.dispose()); root.traverse(o => o.isSkinnedMesh && o.skeleton.dispose()); }; haze(c, root); return c; };

  // ---------- frame
  const last = new V3(1e9, 0, 0), lp = new V3(); let fr = 0, slow = 0, cnt = 0, wait = 3, sharp = 1, seen = performance.now();
  E.resize = (w = innerWidth, h = innerHeight) => { renderer.setPixelRatio([.8 * sharp, Math.min(devicePixelRatio, 1.3), Math.min(devicePixelRatio, 1.8)][E.tier]); renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); pU.px.value = renderer.getPixelRatio() * h / 800; };
  E.setTier = n => { E.tier = n = clamp(n, 0, 2); renderer.shadowMap.enabled = n > 0; moon.castShadow = n > 1; spot.castShadow = n > 0; mistG.instanceCount = [8, 15, 26][n]; E.resize(); moon.shadow.needsUpdate = true; wait = 3; };
  E.update = (dt, t, camPos = cam.position) => { TIME.value = t; fr++; mistU.cp.value.copy(camPos); sky.position.copy(camPos); cam.updateMatrixWorld();
    lantern.k = damp(lantern.k, lantern.on ? 1 : 0, 5, dt); const fl = 1 + .05 * Math.sin(t * 9.3) * Math.sin(t * 5.1) + .05 * (noise(t * 6, 3) - .5), K = lantern.k * lantern.power * fl, r = lantern.range / 16; lp.copy(indoor ? LOW : lantern.offset); lantern.wall = damp(lantern.wall, indoor ? clamp((lantern.near / 5.4) ** 1.6, .09) : 1, 4, dt); lp.y += Math.sin(t * 1.7) * .03; lp.applyMatrix4(cam.matrixWorld); lamp.position.copy(lp); spot.position.copy(lp); lamp.color.set(lantern.color); spot.color.set(lantern.color); lamp.intensity = 9 * K * r * lantern.wall; spot.intensity = 34 * K * Math.pow(r, 1.35) * lantern.wall;
    fw.set(0, -.06, -1).applyQuaternion(cam.quaternion); spot.target.position.copy(lp).addScaledVector(fw, 10); mistU.lam.value.set(lantern.color).multiplyScalar(.16 * K * r); spot.shadow.autoUpdate = E.tier > 1 || fr % 2 === 0; scene.fog.density = baseFog / (1 + .25 * Math.max(0, r - 1) * lantern.k);
    if (indoor) ; else if (E.tier > 1 && (last.distanceToSquared(camPos) > 9 || fr % 20 === 0)) { last.copy(camPos); moon.target.position.copy(camPos).setY(0); moon.shadow.needsUpdate = true; } else if (E.tier < 2) moon.target.position.copy(camPos).setY(0); moon.position.copy(moon.target.position).addScaledVector(moonDir, 70);
    const dk = [.62, .85, 1][E.tier]; for (const h of handles) for (const c of h.cells) { const d = Math.max(0, Math.hypot(c.x - camPos.x, c.z - camPos.z) - c.r), on = d < h.draw * dk, f = c.far.length && d > h.far * dk; for (const m of c.near) m.visible = on && !f; for (const m of c.far) m.visible = on && !!f; }
    const now = performance.now(), real = Math.max(0, now - seen) / 1000; seen = now;   // real time: the game shortens dt on slow frames. A gap over 1.5 s is loading or another tab
    if (real > 1.5) slow = cnt = 0; else if (wait > 0) wait -= real; else { slow += real; if (++cnt >= 90 || slow > 3) { if (slow / cnt > .036 && !E.lockTier) { if (E.tier > 0) { E.setTier(E.tier - 1); onTier?.(E.tier); } else if (sharp > .6) { sharp -= .2; E.resize(); wait = 2; } } slow = cnt = 0; } } };
  E.render = () => renderer.render(scene, cam);
  const pcv = document.createElement('canvas');
  E.photo = (c, w, h, { flash: f = 1, clear = .5, hide = [] } = {}) => { const v = hide.map(o => o.visible), a = c.aspect, d = scene.fog.density; hide.forEach(o => o.visible = false); if (!c.parent) c.updateMatrixWorld(); const size = renderer.getSize(new THREE.Vector2()); c.aspect = size.x / size.y; c.updateProjectionMatrix(); const own = flash.parent; c.add(flash, flash.target); c.updateMatrixWorld(true); flash.intensity = (indoor ? 12 : 42) * f; scene.fog.density = d * clear; if (c !== cam && !c.parent) scene.add(c); renderer.render(scene, c); if (c !== cam && c.parent === scene) scene.remove(c); flash.intensity = 0; own.add(flash, flash.target); scene.fog.density = d; hide.forEach((o, i) => o.visible = v[i]); c.aspect = a; c.updateProjectionMatrix(); pcv.width = w; pcv.height = h; const W = canvas.width, H = canvas.height, k = Math.min(W / w, H / h); pcv.getContext('2d').drawImage(canvas, (W - w * k) / 2, (H - h * k) / 2, w * k, h * k, 0, 0, w, h); return pcv; };
  const ov = E.overlay = document.createElement('div'), nc = document.createElement('canvas'); nc.width = nc.height = 160; { const x = nc.getContext('2d'), d = x.createImageData(160, 160); for (let i = 0; i < d.data.length; i += 4) { const q = Math.random() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = q; d.data[i + 3] = 17; } x.putImageData(d, 0, 0); }
  ov.style.cssText = `position:fixed;inset:0;z-index:1;pointer-events:none;background:radial-gradient(ellipse at 50% 52%,transparent 52%,rgba(0,3,8,.62) 100%),url(${nc.toDataURL()})`; canvas.after(ov);
  const onR = () => E.resize(); addEventListener('resize', onR); E.setTier(tier); E.setLook({ sky: ['#04070d', '#0c1419'], fog: ['#0c1419', .025], moon: ['#9db8e0', .6], ambient: ['#5a708c', '#14120e', .5], mist: ['#8fa3b0', .5] });
  Object.defineProperty(E, 'ready', { get: () => Promise.all(waits) });
  E.dispose = () => { E.clearZone(); removeEventListener('resize', onR); ov.remove(); envRT?.dispose(); pm.dispose(); cache.forEach(m => m.dispose()); Object.values(texs).forEach(t => { t.d.dispose(); t.n.dispose(); }); renderer.dispose(); };
  return E;
}
