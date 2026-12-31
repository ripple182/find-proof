# Creature cookbook (art/kit.py)
One function per creature in `art/creatures/<zone>.py`: `from kit import *`, build, `return c.finish()`; put the functions in `LIST = [...]` (function name `skull_fox` = id `woods-skull-fox`; the id is typed in `Creature(...)`).
`python art/build.py woods [skull_fox ...]` builds (3-6 s each, 4 at once) and prints triangles, KB, height, materials, warnings. Look: `node tools/shot.mjs "creature.html?ids=woods-skull-fox&w=1000&h=800&wait=5000" shots/a.png` (`&day=1` neutral light, `&near=1`, `&move=1`, `&ry=40` turned, `&dist=.6` closer). Examples: `art/creatures/woods.py`.
Axes: Z up, faces **-Y**, its left is **+X**, feet on z = 0. A grown person = 3.0. Colours `tint` are (r,g,b) 0..1 as on a screen, multiplied with the photo: go dark and muted (.25-.65). At most 32 bones, 5 materials (all cards count as one, eye counts as one).

## Frame
`c = Creature(id, height, tris=7000, seed=1, near='tilt')`; near for bipeds: `tilt | lean | rise | reach`. `c.dirt=.35`, `c.ao=1`.
`c.bone(name, head, tail, parent)`, `c.limb('b', pts, parent)` -> bones b0, b1...
`q = c.part(name, mat, cell=None, tris=1., k=.05)`: one closed surface. cell = grid size (default height/150; smaller for a face, about size/60), tris = its share, k = how softly shapes melt together (units). Then on q:
- `q.cap(a, b, ra, rb, bone, mat=, tint=, k=, d=, carve=False, flat=1.)` tapered limb; `q.chain(pts, (r0, r1) or list, bone or [bone per segment], ...)`; `q.ell(center, r or (x,y,z), bone, rot=(deg), ...)`; `q.box(center, half, r, bone, rot, ...)`; `carve=True` cuts away (with `mat='black'` the hole is black).
- `q.robe(rows, bones, folds=9, depth=.12, ragged=.12)` thick folded cloth, rows top to bottom `(x, y, z, rx, ry)`. Coats, dresses, cloaks, hoods.
- `d=(kind, amount, frequency)` surface detail: `lump bark twist rib wrinkle crack fold`. amount in units (.01-.05), frequency about 3-12.
Extras: `c.eye(at, r, bone, tint)`; `c.fur(card, [bones] or None, n, (width, length), where=lambda p: mask, tint=, droop=, lift=, flow=(x,y,z), seg=2, part=)` cards combed over the finished surface; `c.cards(card, points, dir, (w, l), bone, tint, droop, seg, jitter)` placed by hand; `scatter(c, r, n, z)` random ground points; `roots(c, q, n, r, length, thick, z=, center=)`. Each card = 2 x seg triangles and they come out of `tris`.
Cards: `card_` + hair fur feather moss leaf straw rag needle twig (pine, fern, grass, oakleaves, corn, reed are other names for the nearest of these). Tint them darker than the surface below; many small ones look like fur, few big ones look like paper.

## Anatomies (make bones and animations, return joints J)
- `J = biped(c, H, arm=1, leg=1, hunch=0, neck=1, shoulder=1, head=1, finger=1, spread=8, elbow=12, knee=4, lean=0, asym=.04)`: bones hips spine chest neck head, clav/arm/fore/hand/thigh/shin/foot + `.L .R`, fingers f0..f4. J has the start of every bone, plus palm, toe, top, `u` (body scale: radii are about .03-.15 x u). H without antlers and hats. 30 bones: 2 are free.
  - `human(c, sex, thin=.8, mat, tint, tris=4500, keep=None, face='gaunt', mouth=0, jaw=0, eyes=True, eyetint=, headscale=1)` real human body on it. thin .55 starved, 1.4 heavy; keep=('head','neck','hand','fore') under clothes; face normal | gaunt | blank | hollow. After it: J['eyes'], J['mouth'], J['fwd'].
  - Not human (twigs, bark, straw): skip human() and lay chains along J: `q.chain([J['arm.L'], J['fore.L'], J['hand.L']], ...)`.
- `J = quadruped(c, H, length=1.15, legs=.62, neck=.42, neckup=40, headlen=.34, tail=.5, tailup=-50, girth=1, thin=1, crouch=0, foot='paw'|'hoof'|'hand', mat, tint, ribs=.5, paws=1, part=None)`: H = back height; it makes the body; the head comes from skull() or beasthead(). Bones hips spine chest neck neck2 head tail0-2 fleg0-2 hleg0-2 ffoot hfoot.
- `J = bird(c, H, lean, legs, neck, fat, wings='folded'|'spread', mat, tint, headr)` + `feathers(c, J, tint, size)`; `c.J['flap']=25` beats the wings. J['body'] is the part. Its own head ball must be smaller than the head you add, or it fills the eye sockets: owl H 2.4: `bird(..., headr=.07)`, then `beasthead(c, 'owl', J['head']+V(0,.30,.08), J['head']+V(0,-.42,0), J['body'], ears=0)`; crow or heron: `skull(c, 'bird', ...)`.
- `J = spider(c, H, legs=8, span, body, thick, mat, tint, knee, abdomen, d, legmat, wob)`; `J = serpent(c, H, coils, r, rise, n, mat, tint, d, length)` (J['head'], J['dir'], J['pts'], J['body']); `hand_shape(c, q, at, size, fingers, open_, r, tint, d, strands)` giant hand; `rooted(c, H, bend, n)` stumps, mounds (bones s0.. + head); `floater`, `thing` the same but hovering or swaying: only bones, you add the shape.
- `T = skull(c, kind, at, nose, gape=0, tint, eyes=None, tris=.35, long=1)` bare skull, own part: deer fox wolf bear horse cow goat boar croc ape human cat bird owl. T(x, y, z) = point on it (y 0 back .. 1 nose, in skull lengths), for horns: `antlers(c, part, (T(.08,.24,.10), T(-.08,.24,.10)), size, tines=5, spread=1)`. `beasthead(c, kind, at, nose, part, tint=, ears=1, eyes=, gape=0)` living head with skin.
- Extra motion: `c.anim('idle'|'move'|'near', seconds, lambda p: {bone: (rx, ry, rz) degrees or ((rot), (dx, dy, dz))}, add=True)`, p 0..1; helpers `S_(p, waves, offset)`, `hold(p)`, `rise(p)`, `twitch(p, at, width)`. +rx tips forward (head down), limbs that hang swing forward with -rx.

## Three examples
```python
def pale_man():                     # human
    c = Creature('pines-pale-man', 3.2, seed=5, near='reach')
    biped(c, 3.2, arm=1.3, hunch=20, finger=1.6); human(c, thin=.6, tint=(.55,.54,.5), tris=6000, mouth=.6)
    c.fur('card_hair', ['head'], 60, (.12,.6), where=lambda p: p[:,1] > c.J['head'][1] - .02, tint=(.2,.18,.16), droop=2, lift=.1, flow=(0,.2,-1)); return c.finish()
def grey_wolf():                    # animal
    c = Creature('pines-grey-wolf', 2.3, seed=2); t = (.42,.40,.38)
    J = quadruped(c, 1.65, thin=.7, tint=t, ribs=.8, headlen=.38); beasthead(c, 'wolf', J['head'], J['nose'], c.parts[0], tint=t)
    c.fur('card_fur', ['hips','spine','chest','neck','neck2','tail0','tail1','tail2'], 650, (.08,.13), tint=t, flow=(0,1,-.5), lift=.12); return c.finish()
def stump():                        # rooted
    c = Creature('woods-stump', 1.5, seed=3); J = rooted(c, 1.5); q = c.part('body', 'bark', k=.06); d = ('bark', .03, 7)
    q.chain(J['pts'], (.5,.38), ['s0','s1','s2','s3','s4'], tint=(.5,.42,.35), d=d); q.ell((0,-.42,.9), (.25,.3,.3), 's3', carve=True, mat='black', k=.03)
    roots(c, q, 9, .8, .7, .09); return c.finish()
```
