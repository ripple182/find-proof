# Realistic rebuild: who builds what (branch `realistic`)
Read `art/BIBLE.md` first. HARD TIME LIMITS are in your task: write working files early, improve after. No git commands. Only your own files. Keep every command under 60 seconds and run independent ones side by side (at most 2 Blenders at once per agent). Blender: `"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P script.py -- args` (Python with numpy 2.3 and `openvdb`; no scipy). Windows, Git Bash. three.js r180 is in `vendor/`. Screenshots: `import { launch } from './shot.mjs'` in `tools/`, or `node tools/shot.mjs "<page>?w=1280&h=800&wait=2500" shots/x.png`; then Read the png and be honest about how real it looks.

## art/kit.py (creature kit) and art/COOKBOOK.md
Runs inside Blender. A creature is a short Python function (15-40 lines) that says: bones, shape, materials, extras; the kit does the rest and writes the GLB.
- Shape = signed distance fields evaluated with numpy on a grid, meshed with openvdb, then decimated and smoothed: tapered capsules, ellipsoids, bent chains, smooth union and carve, asymmetric noise; surface detail functions by type (muscle, wrinkle, rib, bark ridge, root twist, lump, crack). Every primitive belongs to a bone and a material: skin weights and material slots follow from the nearest primitives (smooth weights).
- Ready anatomies with parameters (proportions, gauntness, hunch, asymmetry, finger length, seed): `biped`, `quadruped`, `bird`, `spider`, `serpent`, `rooted`, `floater`, `thing`; they return bones and shape and can be changed or added to. Human bodies start from the CC0 Blender Studio Human Base Meshes (https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip), stretched, thinned and hunched by bones, so that hands, faces and shoulders are really human. No sexual detail: chest and groin smoothed.
- Heads and parts from CC0 scans, decimated, normalised and attached to a bone: Smithsonian skulls (deer, wolf or coyote, bear, crow or raven, heron or other long bill, crocodile, horse, cow, goat or sheep, boar, owl; API https://3d-api.si.edu/api/v1.0/content/file/search?q=...&file_type=glb, plain (non-draco) low or medium files, only items marked CC0, search in parallel and skip what is not found within 3 minutes: then sculpt it), antlers (sculpt: branching chains), Poly Haven roots, branches, stones, cloth.
- Cards: hair, fur along the surface (direction and length per region), feathers, moss, leaves, straw, rags, needles, twigs.
- Eyes, mouths (dark `black` cavity, teeth), robes and coats as thick folded cloth, not capes made of planes.
- Walk, idle and near animations made automatically per anatomy (feet on the ground), with parameters; extra keyframes possible.
- `python art/build.py <zone> [id ...]` builds in parallel (4 Blenders) and prints triangles, size, height, seconds. Target: under 15 s per creature. `--sheet` makes a contact sheet through the game's own preview page.
COOKBOOK.md: the API on 2 pages with three full examples.

## js/engine.js, creature.html preview (engine)
`export function createEngine(canvas, { tier })` -> `{ renderer, scene, cam, tier, setTier, setLook(look), lantern, flash, loadEnv(names), env, scatter(name, list, opts), loadCreatures(ids, onProgress), creature(id), ground(zoneLook), update(dt, t, camPos), render(), dispose... }`.
- Light: a dim cold moon (directional, one shadow map around the player), a small night environment map for reflections, the warm lantern = point light plus one wide spot light in view direction with a soft shadow map so shadows move as you walk, flicker; exponential fog plus drifting low mist cards that receive light; ACES, slight cold grade, vignette and film grain (cheap, in CSS or one pass). Dark and scary, but everything within the lantern's reach is clearly readable on a tablet and silhouettes show against the fog behind.
- `look`: `{ sky:'#hex' or gradient, fog:['#hex', density], moon:['#hex', intensity, [x,y,z]], ambient:['#sky','#ground', intensity], mist:['#hex', amount], ground:{ textures:[ids], scale } , snow|rain|motes }`.
- Triplanar photo materials for creatures (names in the BIBLE), made from Poly Haven textures via `art/fetch.py`, packed as WebP 512 (colour, normal, roughness) in `assets/mat/`, and the card atlas `assets/mat/cards.webp` (+ normal) with real-looking strands, feathers, leaves; also used by env files through the same material names. Rest-pose coordinates so the texture sticks to skinned meshes; instancing works too.
- `creature(id)` -> `{ group, update(dt, t, { moving, near }), info }`: SkeletonUtils clone, AnimationMixer with cross-fades by moving and near, `head` bone turns toward the camera within 70 degrees (on top of the animation), eyeshine grows when the lantern points at it.
- Terrain: `height(x, z)` gentle bumps (-0.6..1.2) flattened on paths and around y=0 at the arches; ground mesh with blended photo textures (soil, leaves or moss, path) and no visible tiling.
- 3 quality tiers (shadows off, pixel ratio, card density, draw distance) and an automatic drop when frames are slow.
- Copy the three.js r180 addons you need (GLTFLoader, SkeletonUtils, BufferGeometryUtils) into `vendor/` with fixed import paths.
- `creature.html?ids=a,b,c` or `?zone=woods&from=0&n=15` shows creatures on a dark forest ground in game light, with names; `&day=1` in neutral light to judge the sculpt; `&near=1`, `&move=1`.

## assets/env/ and js/zones/scenery (environment)
`art/env.py` (Blender) makes `assets/env/<name>.glb` + `assets/env/index.json` ({name:{r,h,tris,collide}}): from Poly Haven models decimated with their own 512-1024 WebP textures (rocks, stumps, dead trunks, roots, ferns, shrubs, grass, barrels, crates, lantern, fence parts, cart) and own trees with the bark material and photo leaf or needle cards: oak x3, pine x3 (tall bare trunks), snowy pine x2, dead tree x2, mangrove x2, corn stalk clump, reeds, hay bale, plus a very cheap far version of each tree. Real proportions: trees 14-28 units tall.

## js/zones/<id>.js, js/lodge.js, js/arch.js, js/hands.js (scenery; replace the old cartoon files completely, no kit.js)
```js
export default {
  look: { sky, fog, moon, ambient, mist, stars, snow|rain|motes, ground: { textures, paths, flat, ... } },   // see the comment at the top of js/engine.js
  env: ['oak_a', ...],                      // names from art/ENV.md, loaded before build
  build(E) { return { group, circles: [{ x, z, r, low? }], boxes: [{ x, z, w, d }], update(dt, t, camPos) {} } },   // synchronous
}
```
Zone = disc of radius 80; the player enters at (0,68) looking to -z; the way back is an arch at (0,76), built by the game: keep radius 9 around (0,70) free and flat. Dense dark trees from 80 to 105 as the edge. `circles` = what you cannot walk through (add handle.colliders of trees and big rocks); `low: true` = you can see over it (water, small stones). Everything stands on `E.height(x,z)`. No closed pockets, at most 25% blocked. 5-7 big, realistic, eerie landmarks per zone so that a child can find the way, a readable worn path, and dense ground detail near the paths. Budget with the lantern on: 200 draw calls, 330k triangles. Extra geometry only with E.mat(...) materials and natural irregular shapes. Extra lights: at most 2 dim PointLights per zone, no shadows.
Creatures (18 at a time) are placed by the game; the scenery must leave them room and good silhouettes: clearings with fog behind.
Lodge: same shape plus `arches: [{zone,x,z,ry}]`, `bob:{x,z}`, `book:{x,z}`, `spawn:{x,z,yaw}`, `wave()`. Keep the layout and collision numbers of the old js/lodge.js (git show main:js/lodge.js) so that walking, talking and the tests still work.
