from kit import *
import kit
ZONE = 'swamp'
MUD = (.34, .28, .22); ALG = (.44, .50, .28); WET = (.20, .19, .16)

# ---------- helpers ----------
def pose(c, J, P):
    """Move joints of biped(): bones and fingers follow."""
    o = {k: J[k].copy() for k in J if isinstance(J[k], np.ndarray)}
    for k, v in P.items(): J[k] = V(*v)
    for s in 'LR':
        if f'hand.{s}' in P or f'palm.{s}' in P:
            R = np.array(Vector(unit(o['palm.' + s] - o['hand.' + s])).rotation_difference(Vector(unit(J['palm.' + s] - J['hand.' + s]))).to_matrix())
            for i in range(5):
                for a in 'ft': k = f'{a}{i}.{s}'; J[k] = J['palm.' + s] + R @ (o[k] - o['palm.' + s])
    for b in c.order:
        k, _, sd = b.partition('.')
        if k in kit.NEXT: c.bones[b]['h'] = J[b]; c.bones[b]['t'] = J[kit.NEXT[k] + ('.' + sd if sd else '')]
def bundle(q, c, pts, r, bones, n=4, spread=.8, thin=.42, **o):
    """A limb of n loose strands."""
    g = c.rng; t0 = o.pop('tint', (1, 1, 1))
    for i in range(n):
        a = 6.283 * i / n + g.random(); P = []
        for j, p in enumerate(pts): a += g.normal(.5, .35); rr = r[min(j, len(r) - 1)]; P.append(np.asarray(p) + V(math.cos(a), math.sin(a), g.normal(0, .3)) * rr * spread)
        q.chain(P, [x * thin * g.uniform(.75, 1.25) for x in (list(r) + [r[-1]] * len(pts))[:len(pts)]], bones, tint=np.array(t0) * g.uniform(.72, 1.18), **o)
def pool(c, q, rx, ry, tint=MUD, mat='mud', z=-.04, h=.13, amp=.07, y=0): q.ell((0, y, z), (rx, ry, h), mat=mat, tint=tint, d=('lump', amp, 4 / max(rx, .6)), k=.08)
def limbs(J, s, k='arm'): return ([J['arm.' + s], J['fore.' + s], J['hand.' + s]], ['arm.' + s, 'fore.' + s]) if k == 'arm' else ([J['thigh.' + s], J['shin.' + s], J['foot.' + s], J['toe.' + s]], ['thigh.' + s, 'shin.' + s, 'foot.' + s])
def strand(c, q, a, b, r0, r1, bone, n=5, sag=.0, wob=.03, **o):
    g = c.rng; P = [lerp(a, b, i / n) + g.normal(0, wob, 3) * (0 < i < n) + V(0, 0, -sag * math.sin(i / n * 3.14)) for i in range(n + 1)]; q.chain(P, [r0, r1], bone, **o); return P

# ---------- common ----------
def mud_crawler():
    c = Creature('swamp-mud-crawler', 1.2, seed=21); J = biped(c, 3., arm=1.1, finger=1.2)
    pose(c, J, {'hips': (0, .55, .26), 'spine': (0, .36, .30), 'chest': (0, .04, .42), 'neck': (.02, -.30, .66), 'head': (.03, -.45, .78), 'top': (.10, -.55, 1.08), 'clav.L': (.05, -.28, .62), 'arm.L': (.33, -.30, .60), 'fore.L': (.66, -.48, .56), 'hand.L': (.62, -.95, .16), 'palm.L': (.60, -1.10, .07), 'clav.R': (-.05, -.28, .62), 'arm.R': (-.30, -.36, .55), 'fore.R': (-.40, -.84, .46), 'hand.R': (-.26, -1.32, .14), 'palm.R': (-.22, -1.50, .06),
        'thigh.L': (.17, .58, .22), 'shin.L': (.34, 1.24, .14), 'foot.L': (.25, 1.92, .10), 'toe.L': (.28, 2.12, .05), 'thigh.R': (-.17, .58, .22), 'shin.R': (-.46, 1.10, .16), 'foot.R': (-.60, 1.76, .10), 'toe.R': (-.66, 1.95, .05)})
    human(c, thin=.75, mat='mud', tint=(.40, .34, .27), tris=3000, face='gaunt', mouth=.7, eyetint=(.7, .7, .55), headscale=1.05); q = c.part('mud', 'mud', .016, 1, k=.09); o = dict(tint=MUD, d=('lump', .05, 6))
    q.chain([J['hips'] + V(0, .1, -.08), J['chest'] + V(0, 0, -.1), J['neck'] + V(0, .06, -.10)], [.19, .19, .15], ['hips', 'chest'], **o)
    for s in 'LR': P, B = limbs(J, s, 'leg'); q.chain([p - V(0, 0, .05) for p in P], [.13, .10, .08, .05], B, **o); P, B = limbs(J, s); q.chain([P[0], lerp(P[0], P[1], .6)], [.085, .06], B, **o); q.ell(P[2] * V(1, 1, 0), (.22, .24, .07), **o)
    q.ell((0, 1., -.06), (.75, 1.4, .13), **o); q.ell((0, -.7, -.07), (.8, .9, .11), **o)
    c.fur('card_moss', ['chest', 'spine', 'hips', 'neck', 'arm.L', 'arm.R'], 130, (.13, .32), tint=ALG, droop=1.8, lift=.15, flow=(0, 0, -1)); c.fur('card_hair', ['head'], 60, (.10, .42), where=lambda p: p[:, 2] > .90, tint=(.13, .11, .09), droop=2.2, lift=.1)
    drag = lambda p: {'chest': (3 * S_(p), 0, 5 * S_(p)), 'hips': (0, 0, -5 * S_(p)), 'head': (-6 + 3 * S_(p, 2), 8 * S_(p), 0), 'arm.L': (14 * S_(p), 0, 12 * S_(p)), 'arm.R': (14 * S_(p, 1, .5), 0, 12 * S_(p)), 'thigh.L': (0, 0, 5 * S_(p, 1, .2)), 'thigh.R': (0, 0, 5 * S_(p, 1, .3)), 'root': ((0, 0, 0), (0, -.05 * S_(p, 2), 0))}
    c.anim('move', 2.4, drag, False); c.anim('idle', 5.5, lambda p: {'chest': (-2 * rise(p), 0, 0), 'head': (3 * S_(p), 9 * twitch(p, .6, .05), 6 * S_(p)), 'f1.L': (-9 * rise(p), 0, 0), 'f2.L': (-9 * rise(p), 0, 0), 'f2.R': (-12 * twitch(p, .3, .05), 0, 0)}, False)
    c.anim('near', 4.5, lambda p: {'chest': (-9 * hold(p), 0, 0), 'neck': (-6 * hold(p), 0, 0), 'head': (-6 * hold(p), 22 * hold(p), 6 * hold(p)), 'arm.R': (-14 * hold(p), 0, 0), 'fore.R': (-12 * hold(p), 0, 0)}, False); return c.finish()

def drowned_reeds():
    c = Creature('swamp-drowned-reeds', 2.6, seed=22); J = thing(c, 2.6, n=3); q = c.part('reeds', 'straw', .012, 1, k=.012); g = c.rng; tops = []
    for i in range(26):
        a = g.random() * 6.283; r = .34 * g.random() ** .5; h = g.uniform(1.3, 2.55) if i > 5 else g.uniform(2.1, 2.6); b = V(math.cos(a) * r, math.sin(a) * r, -.03); t = V(math.cos(a) * r * 2.1 + g.normal(.10, .12), math.sin(a) * r * 1.8, h); P = [b, lerp(b, t, .35) + V(-.03, 0, 0), lerp(b, t, .7), t]
        if i % 6 == 5: P[3] = P[2] + V(.30, -.1, -.35)
        q.chain(P, [.022, .010], ['s0', 's1', 's2'], tint=np.array((.46, .43, .28)) * g.uniform(.6, 1.1))
        if i % 3 == 0: d = unit(P[3] - P[2]); q.cap(P[3] - d * .32, P[3] - d * .06, .038, .034, 's2', mat='fur', tint=(.25, .17, .11), d=('lump', .010, 14), k=.004)
        tops.append(lerp(b, t, g.uniform(.62, .8)))
    pool(c, q, .75, .7); tops = np.array(tops); c.cards('card_hair', np.repeat(tops[:13], 3, 0) + g.normal(0, .05, (39, 3)), (0, -.35, -.5), (.10, 1.1), 's1', (.34, .28, .22), 1.3, 4, .3)
    c.cards('card_reed', scatter(c, .45, 34, .0), (0, 0, 1), (.20, 1.5), ['s0', 's1'], (.50, .50, .30), .3, 3, .22); c.cards('card_moss', scatter(c, .6, 26, .1), (0, -.4, .1), (.25, .3), 'root', ALG, .8, 1, .6)
    c.anim('idle', 6, lambda p: {f's{i}': (3 * S_(p, 1, .15 * i), 4.5 * S_(p, 1, -.2 * i), 2 * S_(p, 2)) for i in range(3)}, False); c.anim('near', 4.5, lambda p: {f's{i}': (9 * hold(p), 2.5 * S_(p, 3, .2 * i) * hold(p), 7 * hold(p)) for i in range(3)}, False); return c.finish()

def leech_thing():
    c = Creature('swamp-leech-thing', .9, seed=23); J = serpent(c, .86, coils=.9, r=.17, rise=.62, n=14, mat='wetskin', tint=(.25, .21, .15), d=('rib', .007, 13), length=3.0); q = J['body']; h = J['head']; d = unit(V(0, -1, .10))
    q.cap(h - d * .06, h + d * .07, .115, .15, 'head', tint=(.27, .20, .15), d=('rib', .006, 13)); q.ell(h + d * .20, (.115, .10, .115), 'head', carve=True, mat='wetskin', k=.02); q.ell(h + d * .15, (.062, .15, .062), 'head', carve=True, mat='black', k=.02); m = c.part('teeth', 'bone', .006, .16, k=.006)
    for r0, n, z in ((.105, 15, .185), (.078, 11, .135)):
        for i in range(n): a = 6.283 * i / n; e = V(math.cos(a), 0, math.sin(a)); m.cap(h + d * z + e * r0, h + d * (z + .012) + e * (r0 - .036), .010, .003, 'head', tint=(.62, .54, .42))
    pool(c, q, .75, 1.0, h=.09); 
    for i in range(3): p = J['pts'][4 + 2 * i]; q.cap(p + V(-.06, .06, .10), p + V(.06, -.06, .11), .022, .016, f'b{4 + 2 * i}', tint=(.40, .34, .2), k=.04)
    c.fur('card_moss', None, 40, (.10, .16), where=lambda p: p[:, 2] < .22, tint=ALG, droop=1.5, lift=.2); c.cards('card_grass', scatter(c, .7, 24, 0), (0, 0, 1), (.12, .30), 'root', (.42, .45, .26), .6, 2, .4); return c.finish()

def eyeless_heron():
    c = Creature('swamp-eyeless-heron', 3.2, seed=24); t = (.43, .45, .46); J = bird(c, 3.15, lean=58, legs=.50, neck=.38, fat=.46, tint=t, headr=.040); q = J['body']; h = J['head']
    q.ell(h + V(0, -.06, .0), (.085, .16, .085), 'head', mat='skin', tint=(.36, .34, .31), d=('wrinkle', .012, 20), k=.04); q.ell(h + V(.062, -.10, .02), (.02, .032, .024), 'head', carve=True, k=.02); q.ell(h + V(-.062, -.10, .02), (.02, .032, .024), 'head', carve=True, k=.02)
    b = c.part('bill', 'bone', .009, .25, k=.02); o = dict(tint=(.42, .36, .25), d=('crack', .006, 9)); b.chain([h + V(.02, -.14, .0), h + V(.24, -.42, -.07), h + V(.48, -.68, -.20)], [.052, .032, .006], 'head', **o); b.chain([h + V(.02, -.13, -.045), h + V(.22, -.40, -.145), h + V(.39, -.60, -.27)], [.036, .022, .006], 'head', **o); b.cap(h + V(.24, -.36, -.02), h + V(.18, -.46, -.10), .008, .004, 'head', carve=True, k=.004)
    q.chain([J['neck'] + V(0, -.02, .02), lerp(J['neck'], h, .35) + V(.02, -.13, 0), lerp(J['neck'], h, .7) + V(0, .02, 0), h], [.085, .058, .045, .05], ['neck'], k=.03, tint=t)
    feathers(c, J, t, size=.15, ruff=170); c.fur('card_feather', ['neck'], 90, (.035, .13), tint=(.40, .41, .41), droop=.9, lift=.2, flow=(0, -.2, -1)); c.cards('card_hair', np.repeat([h + V(0, .05, .06)], 7, 0), (0, 1, .1), (.05, .5), 'head', (.13, .13, .14), 1.1, 3, .15); c.fur('card_moss', ['leg0.L', 'leg1.R', 'chest'], 26, (.12, .35), tint=ALG, droop=2, lift=.1); return c.finish()

def bog_hand():
    c = Creature('swamp-bog-hand', 1.4, seed=25); J = biped(c, 5.0, finger=1.35, hunch=0); z = .30
    pose(c, J, {'arm.L': (.12, .35, -.9), 'fore.L': (.06, .16, -.12), 'hand.L': (0, 0, .62), 'palm.L': (.0, -.06, .86), 'arm.R': (-3, 0, 1), 'fore.R': (-3, 0, .5), 'hand.R': (-3, 0, .2), 'palm.R': (-3, 0, .1)}); human(c, thin=.72, mat='skin', tint=(.44, .44, .40), tris=4200, keep=('hand', 'fore'), eyes=False)
    m = c.meshes[-1]; f = m['f'][m['v'][m['f']][:, :, 0].mean(1) > -1]; f = f[m['v'][f][:, :, 2].mean(1) > -.25]; u, inv = np.unique(f, return_inverse=True); m['f'] = inv.reshape(-1, 3)
    for k in ('v', 'n', 'w', 'col', 'own'): m[k] = m[k][u]
    q = c.part('mud', 'mud', .016, 1, k=.10); o = dict(tint=MUD, d=('lump', .05, 6)); q.ell((0, .05, -.03), (.78, .70, .15), **o); q.cap((.04, .14, 0), (.02, .06, .26), .24, .10, **o); q.ell((.38, -.25, .02), (.16, .13, .10), **o); q.ell((-.42, .1, .02), (.2, .16, .13), **o)
    r = c.part('drip', 'mud', .009, .35, k=.03)
    for x, y, h in ((.055, -.02, .55), (-.06, .02, .46), (.0, -.09, .42), (.03, .09, .60)): r.chain([V(x, y, h), V(x * 1.2, y + .02, h - .2), V(x * 1.8, y * 1.6 + .03, .15)], [.022, .034, .06], 'root', **{**o, 'd': ('lump', .015, 12)})
    roots(c, q, 6, .4, .6, .03, z=.10, tint=(.42, .34, .26)); c.fur('card_moss', None, 60, (.12, .26), where=lambda p: (p[:, 2] < .95), tint=ALG, droop=2, lift=.1, flow=(0, 0, -1)); c.cards('card_grass', scatter(c, .7, 30, .02), (0, 0, 1), (.14, .38), 'root', (.42, .44, .26), .6, 2, .4)
    c.kind = 'thing'; fing = lambda p, a, o0=0: {f'f{i}.L': (a * (1 if i else .4), 0, 0) for i in range(5)}
    c.anim('idle', 6, lambda p: {'hand.L': (4 * S_(p), 5 * S_(p, 1, .3), 24 * S_(p)), 'fore.L': (0, 2.5 * S_(p), 4 * S_(p)), **{f'f{i}.L': (12 * S_(p, 1, -.09 * i) + 14 * twitch(p, .5 + .05 * i, .03), 0, 0) for i in range(5)}}, False)
    c.anim('near', 4.5, lambda p: {'hand.L': (12 * hold(p), 0, 30 * hold(p)), 'fore.L': (8 * hold(p), 0, 0), **{f'f{i}.L': (42 * hold(p, .3 + .06 * i, .75), 0, 0) for i in range(5)}}, False); return c.finish()

def toad_skin(c, q, pts, n, r, tint, seed=0):
    g = c.rng
    for i in range(n): p, nr, b = pts[g.integers(len(pts))]; a = unit(g.normal(0, 1, 3) * V(1, 1, 1) + V(0, 0, .8)); s = r * g.uniform(.5, 1.4); q.ell(p + a * nr, s, b, tint=np.array(tint) * g.uniform(.7, 1.2), k=s * .7)
def rot_toad():
    c = Creature('swamp-rot-toad', 1.4, seed=26); c.kind = 'quad'; t = (.33, .32, .21); q = c.part('body', 'wetskin', .014, 1, k=.13); o = dict(tint=t, d=('lump', .035, 8)); 
    c.bone('hips', (0, .75, .45), (0, .2, .6)); c.bone('chest', (0, .2, .6), (0, -.35, .75), 'hips'); c.bone('head', (0, -.35, .80), (0, -1., .85), 'chest'); c.bone('throat', (0, -.5, .5), (0, -.8, .45), 'chest'); c.bone('jaw', (0, -.35, .68), (0, -.95, .62), 'head')
    q.ell((0, .50, .48), (.62, .62, .42), 'hips', rot=(18, 0, 0), **o); q.ell((0, -.05, .66), (.60, .58, .44), 'chest', rot=(22, 0, 0), **o); q.ell((0, -.62, .90), (.54, .50, .24), 'head', rot=(6, 0, 0), **o); q.ell((0, -.60, .68), (.52, .47, .15), 'jaw', **o); q.ell((0, -.52, .54), (.40, .36, .22), 'throat', tint=(.46, .44, .31), d=('wrinkle', .02, 9))
    for i in range(12): a0 = -2.75 + i * 2.36 / 11; a1 = -2.75 + (i + 1) * 2.36 / 11; f = lambda a: V(math.cos(a) * .56, -.60 + math.sin(a) * .52, .775 - .05 * abs(math.cos(a)) ** 3 + .012 * math.sin(a * 9)); q.cap(f(a0), f(a1), .021, bone='jaw', carve=True, mat='black', k=.015)
    for x in (1, -1):
        s = 'L' if x > 0 else 'R'; q.ell((x * .33, -.66, 1.08), (.135, .15, .12), 'head', **{**o, 'k': .06}); q.ell((x * .40, -.76, 1.095), (.07, .08, .055), 'head', carve=True, k=.02); c.eye((x * .375, -.725, 1.09), .068, 'head', (.75, .62, .30)); q.ell((x * .10, -1.09, .93), .018, 'head', carve=True, mat='black', k=.01); q.ell((x * .45, -.25, 1.0), (.10, .20, .09), 'chest', tint=(.38, .34, .22), k=.05, d=('lump', .02, 14))
        P = [V(x * .45, -.18, .55), V(x * .80, -.22, .36), V(x * .66, -.52, .07)]; c.bone('arm.' + s, P[0], P[1], 'chest'); c.bone('fore.' + s, P[1], P[2], 'arm.' + s); q.chain(P, [.17, .12, .075], ['arm.' + s, 'fore.' + s], **{**o, 'k': .07})
        for i in range(4): a = (-.75 + .5 * i); q.chain([P[2], P[2] + V(math.sin(a) * .16 , -math.cos(a) * .15, -.03), P[2] + V(math.sin(a) * .30, -math.cos(a) * .27, -.055)], [.045, .03, .024], 'fore.' + s, tint=t, k=.03)
        H = [V(x * .42, .72, .42), V(x * .92, .18, .50), V(x * .72, .86, .16), V(x * .95, .30, .05)]; c.bone('thigh.' + s, H[0], H[1], 'hips'); c.bone('shin.' + s, H[1], H[2], 'thigh.' + s); c.bone('foot.' + s, H[2], H[3], 'shin.' + s); q.cap(H[0], H[1], .24, .15, 'thigh.' + s, **{**o, 'k': .08}); q.cap(H[1], H[2], .15, .09, 'shin.' + s, **{**o, 'k': .04}); q.cap(H[2], H[3], .08, .06, 'foot.' + s, **{**o, 'k': .03})
        for i in range(4): a = -.1 + .35 * i; q.chain([H[3], H[3] + V(x * math.sin(a) * .2, -math.cos(a) * .2, 0), H[3] + V(x * math.sin(a) * .38, -math.cos(a) * .36, -.03)], [.045, .028, .02], 'foot.' + s, tint=t, k=.04)
    toad_skin(c, q, [(V(0, .5, .5), .52, 'hips'), (V(.2, .1, .72), .42, 'chest'), (V(-.2, .1, .72), .42, 'chest'), (V(0, .3, .6), .5, 'hips')], 60, .042, (.36, .33, .22)); c.fur('card_moss', ['hips', 'chest'], 46, (.14, .24), where=lambda p: p[:, 2] > .7, tint=ALG, droop=1.6, lift=.2)
    br = lambda p: {'throat': ((0, 0, 0), (0, -.045 * rise(p * 4 % 1), -.03 * rise(p * 4 % 1))), 'chest': ((-1.2 * S_(p, 2), 0, 0), (0, 0, .012 * S_(p, 2))), 'head': (0, 0, 3 * S_(p))}
    c.anim('idle', 5, br, False); c.anim('near', 4.5, lambda p: {**br(p), 'head': (-8 * hold(p), 7 * hold(p), 6 * hold(p)), 'jaw': (13 * hold(p), 0, 0)}, False)
    c.anim('move', 1.7, lambda p: {**br(p), 'hips': ((-9 * rise(p), 0, 3 * S_(p)), (0, 0, .05 * rise(p))), 'arm.L': (16 * S_(p), 0, 0), 'arm.R': (16 * S_(p, 1, .5), 0, 0), 'thigh.L': (12 * S_(p, 1, .5), 0, 0), 'thigh.R': (12 * S_(p), 0, 0)}, False); return c.finish()

def root_crab():
    c = Creature('swamp-root-crab', 1.2, seed=27); t = (.46, .37, .29); J = spider(c, .82, legs=8, span=1.75, body=.42, thick=.085, mat='bark', tint=t, knee=1.35, abdomen=.5, d=('bark', .018, 9), wob=.05); q = J['body']; ce = J['chest']; r = J['r']; g = c.rng
    q.ell(ce + V(0, .06, .10), (.62, .50, .26), 'chest', mat='stone', tint=(.40, .38, .30), d=('lump', .06, 6), k=.05); q.ell(ce + V(0, -.10, -.02), (.46, .40, .20), 'chest', tint=t, d=('bark', .02, 9))
    for i in range(11): a = -2.9 + i * .27 + (3.4 if i > 9 else 0); p = ce + V(math.cos(a) * .58, .06 + math.sin(a) * .46, .12); q.cap(p, p + V(math.cos(a) * .10, math.sin(a) * .10, .03), .045, .008, 'chest', mat='stone', tint=(.42, .39, .31), k=.02)
    for x, sc in ((1, 1.25), (-1, .85)):
        s = 'L' if x > 0 else 'R'; P = [ce + V(x * .38, -.30, 0), ce + V(x * .82, -.55, .12), ce + V(x * .66, -.98, -.12)]; c.bone('claw0.' + s, P[0], P[1], 'chest'); c.bone('claw1.' + s, P[1], P[2], 'claw0.' + s); c.bone('claw2.' + s, P[2], P[2] + V(0, -.4, 0), 'claw1.' + s); bundle(q, c, P, [.09 * sc, .10 * sc, .11 * sc], ['claw0.' + s, 'claw1.' + s], 4, .6, .62, tint=t, d=('bark', .015, 11), k=.03)
        e = P[2]; q.chain([e, e + V(x * .10, -.22, .06) * sc, e + V(-x * .02, -.46, .0) * sc], [.12 * sc, .085 * sc, .015], 'claw1.' + s, tint=t, d=('bark', .016, 10), k=.03); q.chain([e + V(-x * .05, -.02, 0), e + V(-x * .17, -.20, .02) * sc, e + V(-x * .09, -.42, -.02) * sc], [.07 * sc, .05 * sc, .012], 'claw2.' + s, tint=t, d=('bark', .014, 10), k=.02)
        E = ce + V(x * .14, -.50, .20); q.cap(ce + V(x * .12, -.40, .06), E, .028, .024, 'head', k=.02, tint=t); c.eye(E + V(0, -.012, .012), .026, 'head', (.7, .6, .4))
    for i in range(14): a = g.random() * 6.283; p = ce + V(math.cos(a) * .35, math.sin(a) * .3, 0); strand(c, q, p, p + V(math.cos(a) * .15, math.sin(a) * .15, -.45), .022, .005, 'chest', 4, 0, .04, tint=t, k=.02)
    c.fur('card_moss', ['chest'], 90, (.15, .34), tint=ALG, droop=1.9, lift=.2); c.fur('card_twig', ['chest', 'leg1a.L', 'leg2a.R'], 14, (.14, .24), tint=(.5, .42, .33), droop=.3, lift=1, seg=1)
    c.anim('near', 4., lambda p: {'claw0.L': (-28 * hold(p), 0, 10 * hold(p)), 'claw0.R': (-22 * hold(p), 0, -10 * hold(p)), 'claw2.L': (0, 0, -22 * abs(S_(p, 2)) * hold(p)), 'claw2.R': (0, 0, 22 * abs(S_(p, 2)) * hold(p))}); return c.finish()

def flame(c, at, s, bone, tint=(.36, .62, .30)):
    v, f = sphere(10, 9); k = (v[:, 2] + 1) / 2; w = np.sin(np.pi * np.clip(k, 0, 1) ** .62) ; ph = np.arctan2(v[:, 1], v[:, 0]); r = w * (1 + .18 * np.sin(3 * ph + 5 * k)); P = np.stack([np.cos(ph) * r * .42 + .16 * k * np.sin(k * 5), np.sin(ph) * r * .42, k * 2.1 - .5], 1) * s; c.mesh(P + np.asarray(at), f, bone, 'eye', tint)
def swamp_lantern():
    c = Creature('swamp-swamp-lantern', 1.6, seed=28); J = floater(c, 1.6, n=3); q = c.part('cage', 'bone', .010, 1, k=.012); t = (.60, .54, .42); d = ('lump', .008, 16); g = c.rng; ce = V(0, 0, .82)
    for i in range(9):
        a = 6.283 * i / 9 + g.normal(0, .1); e = V(math.cos(a), math.sin(a), 0); w = g.uniform(.26, .31); P = [ce + V(0, 0, .40) + e * .05, ce + V(0, 0, .30) + e * w * .8, ce + e * w * 1.05, ce - V(0, 0, .22) + e * w * .8, ce - V(0, 0, .36 if i % 3 else .12) + e * (.06 if i % 3 else w * .7)]; q.chain(P, np.array([.018, .015, .019, .014, .012 if i % 3 else .004]) * g.uniform(.8, 1.3), 's1', tint=np.array(t) * g.uniform(.75, 1.1), d=d); q.ell(P[1], .024, 's1', tint=t); q.ell(P[3], .021, 's1', tint=t)
    for z, w in ((.20, .29), (-.16, .27)):
        for i in range(12): a = i * .5236; q.cap(ce + V(math.cos(a) * w, math.sin(a) * w, z), ce + V(math.cos(a + .52) * w, math.sin(a + .52) * w, z + .015 * math.sin(i * 2)), .010, bone='s1', mat='bark', tint=(.34, .27, .2))
    T = skull(c, 'bird', ce + V(.02, .10, .50), ce + V(-.04, -.34, .44), bone='s2', tint=(.58, .52, .42), tris=.4, long=1.2); strand(c, q, ce + V(0, .02, .40), ce + V(.05, .05, .78), .022, .012, 's2', 5, 0, .03, mat='bark', tint=(.36, .29, .22))
    for i in range(7): a = g.random() * 6.283; p = ce + V(math.cos(a) * .10, math.sin(a) * .10, -.34); strand(c, q, p, p + V(g.normal(0, .06), g.normal(0, .06), -g.uniform(.2, .42)), .014, .004, 's0', 4, 0, .025, mat='bark', tint=(.34, .27, .2))
    flame(c, ce - V(0, 0, .12), .085, 's1', (.40, .70, .34)); flame(c, ce + V(.05, .03, -.15), .05, 's1', (.40, .70, .34)); flame(c, ce + V(-.05, .02, -.16), .04, 's1', (.40, .70, .34)); c.fur('card_moss', None, 42, (.12, .42), where=lambda p: p[:, 2] < .6, tint=ALG, droop=2, lift=.1, flow=(0, 0, -1)); c.fur('card_moss', ['s2'], 12, (.10, .3), tint=ALG, droop=2, lift=.1); return c.finish()

def snapper():
    c = Creature('swamp-snapper', 1.2, seed=29); t = (.34, .32, .24); J = quadruped(c, .78, length=1.5, legs=.52, neck=.42, neckup=12, headlen=.62, tail=1.5, tailup=-22, girth=1.35, crouch=.5, mat='scales', tint=t, ribs=0, paws=1.6, k=.08); q = c.parts[0]; h, n = J['head'], J['nose']; o = dict(tint=t, d=('wrinkle', .012, 13))
    q.ell(lerp(h, n, .25), (.20, .26, .16), 'head', **o); q.cap(lerp(h, n, .4) + V(0, 0, .02), lerp(h, n, .85) + V(0, 0, .02), .145, .085, 'head', **o); q.chain([lerp(h, n, .75) + V(0, 0, .03), n + V(0, .01, .01), n + V(0, .0, -.12)], [.07, .05, .010], 'head', mat='bone', tint=(.34, .29, .2), k=.03); q.cap(lerp(h, n, .1) - V(0, 0, .10), lerp(h, n, .85) - V(0, 0, .13), .11, .05, 'head', k=.02, tint=(.42, .39, .29))
    for x in (1, -1): q.cap(lerp(h, n, .20) + V(x * .17, 0, -.06), n + V(x * .03, .01, -.055), .016, bone='head', mat='black', carve=True, k=.008); E = lerp(h, n, .58) + V(x * .115, 0, .085); q.ell(E, .042, 'head', k=.015, carve=True); c.eye(E - V(x * .016, 0, .004), .032, 'head', (.75, .62, .35)); q.chain([J['neck'] + V(x * .10, 0, 0), J['head'] + V(x * .09, 0, 0)], [.15, .12], 'neck', **o)
    s = c.part('shell', 'stone', .013, .8, k=.05); S = dict(tint=(.40, .37, .27)); s.ell((0, .10, .70), (.66, .88, .42), 'spine', d=('lump', .05, 6), **S); s.ell((0, .10, .46), (.9, 1.1, .20), 'spine', carve=True, k=.05)
    for x in (-.36, 0, .36):
        for i in range(5): y = -.50 + i * .30; z = .70 + .42 * math.sqrt(max(.05, 1 - (x / .66) ** 2 - ((y - .1) / .88) ** 2)); s.cap((x, y - .05, z - .07), (x * 1.18, y + .10, z + .13 - .02 * abs(x)), .13, .018, 'spine', k=.05, d=('lump', .015, 14), **S)
    for i in range(18): a = 6.283 * i / 18; p = V(math.cos(a) * .64, .10 + math.sin(a) * .85, .60); s.cap(p, p + V(math.cos(a) * .11, math.sin(a) * .11, -.03), .055, .012, 'spine', k=.03, **S)
    for i in range(9): p = J['hips'] + V(0, .25 + .10 * i, -.02 - .035 * i); q.cap(p, p + V(0, .05, .075), .035, .006, f'tail{min(2, i // 3)}', k=.02, tint=t)
    c.fur('card_moss', ['spine'], 240, (.13, .24), tint=(.40, .48, .24), droop=1.6, lift=.25, part='shell'); c.fur('card_grass', ['spine'], 34, (.09, .3), tint=(.38, .45, .25), droop=1.5, lift=.6, part='shell'); return c.finish()

def mosquito_mother():
    c = Creature('swamp-mosquito-mother', 1.6, seed=30); t = (.27, .24, .21); J = spider(c, 1.25, legs=6, span=1.45, body=.15, thick=.022, mat='skin', tint=t, knee=1.42, abdomen=.6, wob=.02); q = J['body']; ce = J['chest']; q.ell(ce + V(0, .02, .08), (.17, .22, .20), 'chest', tint=t, d=('lump', .02, 14)); h = ce + V(0, -.28, -.04); q.ell(h, (.10, .10, .11), 'head', tint=t, k=.04)
    P = [ce + V(0, .12, .0), ce + V(0, .42, .02), ce + V(0, .78, -.10), ce + V(.02, 1.10, -.28)]; q.chain(P, [.09, .15, .17, .05], 'hips', tint=(.36, .27, .22), d=('rib', .014, 9), k=.05); q.chain([h + V(0, -.06, -.06), h + V(0, -.24, -.34), h + V(.01, -.36, -.66)], [.024, .013, .004], 'head', tint=(.2, .17, .15), k=.01)
    for x in (1, -1):
        s = 'L' if x > 0 else 'R'; c.eye(h + V(x * .062, -.045, .02), .058, 'head', (.30, .22, .16)); q.chain([h + V(x * .03, -.08, .05), h + V(x * .12, -.28, .14), h + V(x * .20, -.46, .06)], [.010, .008, .003], 'head', tint=t, k=.005); q.chain([h + V(x * .03, -.08, -.05), h + V(x * .07, -.22, -.12)], [.012, .008], 'head', tint=t, k=.005); r = ce + V(x * .10, .04, .22); c.bone('wing.' + s, r, r + V(x * .5, .6, .2), 'chest')
        for a, w, l in ((.35, .34, 1.25), (.55, .26, 1.05)): c.cards('card_web', [r], (x * a, 1, .16 if a < .5 else .02), (w, l), 'wing.' + s, (.50, .48, .42), .12, 4, .02, V(x * .3, 0, 1)); d = unit(V(x * a, 1, .16)); q.chain([r, r + d * l * .5, r + d * l * .95], [.012, .007, .003], 'wing.' + s, tint=(.2, .17, .15), k=.004)
        c.cards('card_hair', np.repeat([h + V(x * .1, -.2, .1), h + V(x * .16, -.36, .11)], 5, 0), (x * .4, -.7, .2), (.05, .15), 'head', (.2, .17, .14), .3, 1, .5)
    c.fur('card_fur', ['chest', 'hips'], 170, (.035, .11), tint=(.36, .30, .25), droop=.3, lift=.8, flow=(0, 1, -.3), seg=1); c.fur('card_hair', [f'leg{i}{b}.{s}' for i in range(3) for b in 'ab' for s in 'LR'], 150, (.02, .07), tint=(.25, .21, .18), droop=.2, lift=1, seg=1)
    c.anim('idle', 4.5, lambda p: {'wing.L': (0, 5 * S_(p, 9) * rise(p * 2 % 1), 0), 'wing.R': (0, -5 * S_(p, 9) * rise(p * 2 % 1), 0), 'hips': (4 * S_(p, 2), 0, 0)}); c.anim('near', 4., lambda p: {'wing.L': (0, -16 * hold(p) + 6 * S_(p, 12) * hold(p), 24 * hold(p)), 'wing.R': (0, 16 * hold(p) - 6 * S_(p, 12) * hold(p), -24 * hold(p)), 'head': (-14 * hold(p), 0, 0)}); return c.finish()

def slime_face():
    c = Creature('swamp-slime-face', 1.0, seed=31); J = biped(c, 5.2); h = V(0, .10, .22); s0 = {k: J[k] - V(0, 0, 9) for k in J if isinstance(J[k], np.ndarray) and k not in ('head', 'neck', 'top')}
    pose(c, J, {'neck': (0, .12, -.05), 'head': tuple(h), 'top': (.05, .42, .70), 'chest': (0, .2, -.5), 'spine': (0, .2, -.8), 'hips': (0, .2, -1.1)}); human(c, thin=.9, mat='moss', tint=(.50, .46, .35), tris=3000, keep=('head', 'neck'), face='gaunt', mouth=.9, eyes=False, headscale=1.0)
    q = c.part('mat', 'moss', .016, 1, k=.16); o = dict(tint=(.40, .37, .27), d=('bark', .05, 7)); q.ell((0, .05, -.05), (1.2, 1.0, .10), **o); q.ell((0, .36, .28), (.42, .36, .34), 'head', **o); q.ell((0, .10, .05), (.62, .55, .20), 'neck', **o); g = c.rng
    for i in range(24): a = i * .262 + g.normal(0, .1); r = g.uniform(.27, .34); p = V(math.cos(a) * r, .16 + math.sin(a) * r * .8, .34 + .22 * math.sin(a)); e = V(math.cos(a) * g.uniform(.75, 1.05), .10 + math.sin(a) * .85, .03); q.chain([p, lerp(p, e, .45) - V(0, 0, .06), e], [.035, .022, .012], ['head', 'neck'], **{**o, 'k': .07, 'd': ('lump', .03, 9)})
    for i in range(9): p = scatter(c, 1.0, 1, .05)[0]; q.ell(p, g.uniform(.04, .09), mat='wetskin', tint=(.20, .19, .15), k=.03)
    c.fur('card_moss', None, 620, (.06, .22), where=lambda p: (p[:, 1] > .12) | (p[:, 2] < .2) | (np.abs(p[:, 0]) > .3), tint=(.41, .42, .25), droop=1.7, lift=.2, seg=1); c.cards('card_grass', scatter(c, 1.1, 40, .0), (0, 0, 1), (.06, .30), 'root', (.33, .33, .21), .7, 2, .4); c.cards('card_leaf', scatter(c, 1.1, 60, .07), (0, -.4, .5), (.06, .09), 'root', (.30, .27, .20), .3, 1, .9); c.fur('card_hair', ['head'], 90, (.05, .5), where=lambda p: (p[:, 1] > .14) & (p[:, 2] > .4), tint=(.24, .21, .15), droop=2.3, lift=.1); c.kind = 'thing'
    c.anim('idle', 6, lambda p: {'head': ((3 * S_(p), 4 * S_(p, 1, .3), 0), (0, 0, .05 * S_(p))), 'neck': ((0, 0, 0), (0, 0, .03 * S_(p, 1, -.1)))}, False); c.anim('near', 4.5, lambda p: {'head': ((16 * hold(p), 6 * hold(p), 8 * hold(p)), (0, -.05 * hold(p), .16 * hold(p))), 'neck': ((0, 0, 0), (0, 0, .07 * hold(p)))}, False); return c.finish()

def sunken_doll():
    c = Creature('swamp-sunken-doll', 1.4, seed=32); J = thing(c, 1.4, n=3); w = c.part('post', 'wood', .012, .6, k=.03); w.cap((.02, .06, -.1), (0, .04, .52), .15, .135, tint=(.42, .36, .28), d=('bark', .022, 10)); w.ell((0, 0, .60), (.3, .3, .055), carve=True, k=.02); pool(c, w, .42, .40, h=.09, mat='wood', tint=(.24, .20, .16))
    c.dirt = .5; t = (.46, .41, .32); q = c.part('doll', 'sack', .0085, 1, k=.035); o = dict(tint=t, d=('wrinkle', .014, 14)); q.ell((0, .02, .66), (.135, .11, .15), 's1', **o); q.cap((0, .02, .72), (.01, .0, .88), .115, .075, 's1', **o); h = V(.045, -.10, 1.07); c.bones['head']['h'] = V(.01, 0, .92); c.bones['head']['t'] = h; c.bones['s2']['h'] = V(0, 0, .75); H = dict(tint=(.56, .50, .40), d=('wrinkle', .018, 13))
    q.ell(h, (.112, .118, .150), 'head', rot=(20, 13, 0), **H); q.ell(h + V(-.02, -.055, -.085), (.074, .070, .075), 'head', **H); q.ell(h + V(-.02, -.125, -.085), (.035, .02, .014), 'head', carve=True, k=.02); q.cap(V(.01, .0, .85), h - V(0, -.02, .10), .042, .045, 'head', **o)
    for x in (1, -1):
        s = 'L' if x > 0 else 'R'; e = h + V(x * .046 - .02, -.112, .012 + .008 * x); q.ell(e, (.030, .026, .024), 'head', carve=True, mat='black', k=.022)
        A = [V(x * .10, .0, .85), V(x * .22, -.05, .68), V(x * (.21 if x > 0 else .30), -.17 if x > 0 else .02, .57 if x > 0 else .44)]; c.bone('arm.' + s, A[0], A[2], 's1'); q.chain(A, [.036, .028, .034], 'arm.' + s, **o); L = [V(x * .08, -.05, .60), V(x * .12, -.24, .57), V(x * .14 + .02, -.31, .36), V(x * .13, -.32, .20)]; c.bone('leg.' + s, L[1], L[3], 's0'); q.chain(L, [.045, .034, .028, .027], ['s0', 'leg.' + s], **o); q.ell(L[3] + V(0, -.04, -.02), (.045, .075, .04), 'leg.' + s, tint=(.25, .2, .17), k=.01)
    f = c.part('dress', 'cloth', .010, .6, k=.03); f.robe([(0, .01, .90, .085, .08), (0, .01, .76, .15, .13), (0, -.03, .60, .22, .20), (0, -.05, .46, .27, .26)], ['s1', 's1', 's0'], folds=8, depth=.16, ragged=.22, tint=(.38, .36, .32), d=('lump', .01, 14))
    c.fur('card_hair', ['head'], 170, (.035, .40), where=lambda p: ((p[:, 2] > h[2] + .09) & (np.abs(p[:, 0] - h[0]) > .03)) | (p[:, 1] > h[1] + .03), tint=(.24, .20, .15), droop=2.4, lift=.12, flow=(0, -.1, -1), seg=3); c.fur('card_moss', None, 190, (.05, .15), where=lambda p: (p[:, 1] > -.12) | (p[:, 2] < .75), tint=(.42, .44, .27), droop=1.7, lift=.2)
    c.anim('idle', 6, lambda p: {'head': (2 * S_(p), 5 * twitch(p, .55, .04), 6 * S_(p)), 'leg.L': (4 * S_(p, 2), 0, 0), 'leg.R': (4 * S_(p, 2, .3), 0, 0), 's1': (0, 1 * S_(p), 0)}, False); c.anim('near', 4.5, lambda p: {'head': (-6 * hold(p), 24 * hold(p), 12 * hold(p)), 'arm.L': (-26 * hold(p), 0, 0), 'leg.L': (3 * S_(p, 2), 0, 0)}, False); return c.finish()

# ---------- rare ----------
def reed_man():
    c = Creature('swamp-reed-man', 3.4, seed=33); J = biped(c, 3.55, arm=1.22, hunch=16, shoulder=.9, finger=1.7, neck=1.3, spread=11); n = J['neck']; hd = n + V(.12, -.10, .16); pose(c, J, {'head': tuple(hd), 'top': tuple(hd + V(.40, -.07, .16))}); q = c.part('body', 'straw', .015, 1, k=.02); t = (.50, .45, .29); d = ('bark', .008, 16); u = J['u']
    for s in 'LR':
        P, B = limbs(J, s); bundle(q, c, [P[0], lerp(P[0], P[1], .5), P[1], lerp(P[1], P[2], .5), P[2], J['palm.' + s]], [.065, .06, .05, .055, .035, .04], [B[0], B[0], B[1], B[1], 'hand.' + s], 6, .85, .36, tint=t, d=d); P, B = limbs(J, s, 'leg'); bundle(q, c, [P[0], lerp(P[0], P[1], .5), P[1], lerp(P[1], P[2], .5), P[2], P[3]], [.10, .085, .065, .07, .05, .06], [B[0], B[0], B[1], B[1], B[2]], 6, .85, .38, tint=t, d=d)
        for i in range(5): q.chain([J['palm.' + s], J[f'f{i}.{s}'], J[f't{i}.{s}'] + V(0, 0, -.03)], [.022, .016, .005], ['hand.' + s, f'f{i}.{s}'], tint=t)
        for a, b in ((P[0], P[1]), (P[1], P[2])): m = lerp(a, b, .5); [q.cap(m + V(math.cos(k * .785) * .08, math.sin(k * .785) * .08, .02 * math.sin(k)), m + V(math.cos(k * .785 + .785) * .08, math.sin(k * .785 + .785) * .08, .02 * math.sin(k + 1)), .013, bone=B[0] if a is P[0] else B[1], mat='bark', tint=(.3, .24, .17)) for k in range(8)]
    S = [J['hips'] - V(0, 0, .06), J['spine'], J['chest'], lerp(J['chest'], n, .6), n]; bundle(q, c, S, [.13, .115, .15, .19, .08], ['hips', 'spine', 'chest', 'chest'], 15, .85, .24, tint=t, d=d); q.chain([J['arm.R'], n - V(0, 0, .05), J['arm.L']], [.06, .07, .06], ['clav.R', 'clav.L'], tint=np.array(t) * .8, d=d); bundle(q, c, [n - V(0, 0, .1), lerp(n, hd, .5), hd], [.06, .05, .05], ['neck'], 6, .8, .4, tint=t, d=d)
    a = J['top'] - hd; bundle(q, c, [hd, hd + a * .35, hd + a * .75, hd + a * 1.1], [.06, .15, .15, .05], ['head'], 16, .85, .27, tint=t, d=d); q.ell(hd + a * .5, .13, 'head', tint=np.array(t) * .5); f = hd + a * .55 + V(0, -.15, 0)
    for x in (.055, -.055): q.ell(f + unit(np.cross(a, V(0, 1, 0))) * x + a * .12, (.030, .06, .030), 'head', carve=True, mat='black', k=.012)
    q.ell(f - a * .22, (.024, .07, .055), 'head', carve=True, mat='black', k=.012); c.fur('card_reed', ['chest', 'spine', 'clav.L', 'clav.R', 'hips'], 90, (.12, .62), tint=(.48, .46, .29), droop=.9, lift=.4, flow=(0, 0, -1)); c.fur('card_reed', ['head'], 34, (.09, .5), where=lambda p: p[:, 0] > hd[0] + .2, tint=(.44, .42, .27), droop=.8, lift=.5, flow=(1, .3, .4)); c.fur('card_reed', ['arm.L', 'arm.R', 'fore.L', 'fore.R', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R'], 100, (.07, .36), tint=(.46, .43, .27), droop=.7, lift=.35, flow=(0, 0, -1), seg=1); c.fur('card_moss', ['hips', 'spine', 'clav.R'], 24, (.15, .45), tint=ALG, droop=2, lift=.1); return c.finish()

def bog_mummy():
    c = Creature('swamp-bog-mummy', 2.9, 7000, seed=34, near='lean'); J = biped(c, 2.95, arm=1.05, hunch=26, shoulder=.92, spread=5, elbow=28, asym=.10); n = J['neck']; pose(c, J, {'top': tuple(J['top'] + V(.10, -.03, -.01))}); t = (.47, .52, .43); human(c, thin=.60, mat='bark', tint=t, tris=4300, face='gaunt', mouth=.35, eyes=False); q = c.part('roots', 'bark', .012, .8, k=.02); g = c.rng; o = dict(tint=(.36, .28, .21), d=('bark', .008, 14))
    for k in range(5):
        a = g.random() * 6.28; P = []; m = 13; dr = 1 if k % 2 else -1
        for i in range(m): f = i / (m - 1); ce = lerp(J['hips'] - V(0, 0, .12), J['neck'] - V(0, 0, .08), f); a += dr * .62; P.append(ce + V(math.cos(a) * (.20 + .05 * math.sin(f * 3)), math.sin(a) * .155, g.normal(0, .02)))
        q.chain(P, [.030, .014], ['hips'] * 4 + ['spine'] * 2 + ['chest'] * 7, **o)
    for s in 'LR':
        P, B = limbs(J, s, 'leg'); a = 0; Q = []
        for i in range(12): f = i / 11 * 2; j = min(1, int(f)); a += .9; Q.append(lerp(P[j], P[j + 1], f - j) + V(math.cos(a), math.sin(a), 0) * (.10 - .02 * f))
        q.chain(Q, [.018, .024], [B[0]] * 6 + [B[1]] * 5, **o); f = P[2]; [strand(c, q, f + V(0, 0, .1), f * V(1, 1, 0) + V(math.cos(a), math.sin(a), 0) * .35, .026, .005, 'foot.' + s, 5, 0, .03, **o) for a in (0, 1.4, 2.6, 4)]
    r = c.part('wrap', 'cloth', .013, .5, k=.03); r.robe([(0, J['spine'][1] + .01, J['spine'][2], .185, .16), (0, .0, J['hips'][2] - .08, .20, .18), (0, .02, J['hips'][2] - .78, .27, .24)], ['spine', 'hips'], folds=9, depth=.14, ragged=.3, tint=(.36, .33, .26), d=('lump', .015, 10)); c.fur('card_hair', ['head'], 66, (.10, .42), where=lambda p: (p[:, 1] > J['head'][1] - .04) & (p[:, 2] > J['head'][2] + .1), tint=(.24, .20, .15), droop=1.8, lift=.15); c.fur('card_moss', None, 50, (.10, .30), tint=ALG, droop=2, lift=.1, part='roots'); return c.finish()

def gator_ghost():
    c = Creature('swamp-gator-ghost', 1.6, seed=35); t = (.66, .64, .57); J = quadruped(c, 1.22, length=1.95, legs=.42, neck=.30, neckup=2, headlen=1.0, tail=2.0, tailup=-9, girth=1.25, crouch=.55, mat='scales', tint=t, ribs=.4, paws=1.5, k=.10); q = c.parts[0]; h, n = J['head'], J['nose']; g = c.rng; beasthead(c, 'croc', h, n, q, tint=t, ears=0, eyes=(.85, .88, .85), gape=6, eyesize=.8); L = np.linalg.norm(n - h); T = c.J['skull']
    for x in (1, -1):
        q.ell(T(x * .10, .22, .085), V(.05, .075, .045) * L, 'head', tint=t, k=.04)
        for i in range(11): y = .36 + i * .055; w = .115 - .055 * (i / 10); q.cap(T(x * w, y, -.035), T(x * (w + .012), y + .005, -.085 - .02 * (i % 3 == 0)), .013 * L, .003 * L, 'head', mat='bone', tint=(.62, .56, .42), k=.004)
        for i in range(15): f = i / 14; p = lerp(J['neck'], J['hips'] + V(0, .2, 0), f) + V(x * .10, 0, .17 + .04 * math.sin(f * 3)); q.cap(p, p + V(x * .015, .05, .075), .05, .012, ['chest', 'spine', 'hips'][min(2, i // 5)], tint=t, k=.03); q.ell(p + V(x * .12, .03, -.03), (.035, .05, .035), ['chest', 'spine', 'hips'][min(2, i // 5)], tint=t, k=.02)
    a = J['hips'] + V(0, .16, .04); b = J['tail']
    for i in range(14): f = i / 14; p = lerp(a, b, f) + V(0, 0, .09 * (1 - f)); q.cap(p, p + V(0, .07, .13 - .05 * f), .045, .008, f'tail{min(2, int(f * 3))}', tint=t, k=.03, flat=.5)
    q.chain([lerp(a, b, i / 6) - V(0, 0, .02) for i in range(7)], [.21, .17, .13, .10, .07, .045, .02], ['tail0', 'tail0', 'tail1', 'tail1', 'tail2'], tint=t, flat=.75, d=('rib', .012, 7)); q.cap(J['chest'] - V(0, .2, .08), J['hips'] - V(0, 0, .08), .30, .26, 'spine', tint=(.70, .67, .58), d=('rib', .010, 7))
    c.fur('card_moss', ['spine', 'hips', 'chest', 'tail0'], 60, (.15, .34), where=lambda p: p[:, 2] > .8, tint=ALG, droop=2, lift=.1); return c.finish()

def the_drowned_bride():
    c = Creature('swamp-the-drowned-bride', 3.1, seed=36, near='reach'); J = biped(c, 3.05, arm=1.12, hunch=14, shoulder=.82, finger=1.45, spread=6, elbow=26); n, h, u = J['neck'], J['head'], J['u']; pose(c, J, {'top': tuple(J['top'] + V(-.11, -.10, -.03))}); human(c, 'female', thin=.62, tint=(.46, .50, .46), tris=1700, keep=('fore', 'hand', 'head', 'neck'), face='blank', eyes=False)
    q = c.part('dress', 'cloth', .019, 1, k=.07); t = (.56, .58, .50); d = ('lump', .025, 6); H = J['hips']; q.robe([(0, n[1] + .01, n[2] + .02, .13, .12), (0, n[1] + .02, n[2] - .12, .27, .18), (0, J['chest'][1], J['chest'][2], .24, .18), (0, 0, J['spine'][2], .19, .16), (0, 0, H[2] - .15, .30, .27), (0, .06, .65, .46, .46), (0, .14, .04, .72, .80)], ['chest', 'chest', 'spine', 'hips', 'hips', 'root'], folds=13, depth=.17, ragged=.07, tint=t, d=d)
    for s in 'LR': P, B = limbs(J, s); q.chain([P[0], P[1], lerp(P[1], P[2], .5)], [.095, .085, .12], B, tint=t, d=('fold', .015, 8))
    v = c.part('veil', 'cloth', .014, .8, k=.03); T = J['top']; v.ell(lerp(h, T, .62) + V(0, .0, .02), V(.105, .125, .13) * u, 'head', tint=(.50, .53, .46), d=('fold', .012, 9)); v.robe([(T[0], T[1] + .03, T[2] + .0, .11, .13), (T[0] * .8, h[1] - .01, h[2] + .16, .205, .235), (0, h[1] + .01, h[2] - .04, .225, .25), (0, n[1] - .02, n[2] - .16, .33, .29), (0, n[1] + .02, J['chest'][2] - .02, .36, .33)], ['head', 'head', 'neck', 'chest'], folds=11, depth=.13, ragged=.20, tint=(.50, .53, .46), d=('lump', .012, 9))
    c.fur('card_web', None, 70, (.24, .60), tint=(.55, .58, .50), droop=1.6, lift=.12, flow=(0, 0, -1), part='dress'); c.fur('card_moss', None, 150, (.12, .42), tint=(.40, .47, .27), droop=2, lift=.12, flow=(0, 0, -1), where=lambda p: noise(p, 1.6, 3) > .05); c.fur('card_hair', ['neck', 'chest'], 40, (.08, .7), where=lambda p: np.abs(p[:, 0]) < .3, tint=(.12, .12, .10), droop=2, lift=.12, part='veil', flow=(0, 0, -1)); return c.finish()

def eel_knot():
    c = Creature('swamp-eel-knot', 1.3, 7000, seed=37); q = c.part('eels', 'wetskin', .016, 1, k=.018); g = c.rng; c.bone('core', (0, 0, .5), (0, 0, .9)); eels = []
    q.ell((0, .05, .12), (.62, .58, .30), 'core', tint=(.24, .22, .18), k=.05)
    def path(n, tl, w, sc):
        a = g.random() * 6.283; h = g.uniform(-.4, .5); P = []
        for i in range(n): a += g.normal(tl, .22); h = np.clip(h + g.normal(0, .30), -.2, 1.1); P.append(V(math.cos(a) * math.cos(h) * .72 * sc, math.sin(a) * math.cos(h) * .66 * sc + .05, .10 + .50 * sc * max(0, math.sin(h)) + w * .5))
        return P
    T = [(.42, .40, .31), (.50, .45, .34), (.34, .34, .30), (.56, .51, .40)]
    for e in range(13):
        r = g.uniform(.055, .095); P = path(13, .55 * (-1) ** e, r, g.uniform(.86, 1.12)); q.chain(P, [r * .5] + [r] * 9 + [r * .7, r * .45, r * .15], 'core', tint=T[e % 4], d=('wrinkle', .010, 13), flat=.85)
    for e in range(7):
        a = [-1.75, -.7, -2.5, .3, -1.2, 2.9, 1.5][e]; r = [.095, .075, .08, .07, .065, .075, .07][e]; hh = [1.12, .62, .40, .30, .20, .24, .5][e]; o = V(math.cos(a), math.sin(a), 0); sw = V(-o[1], o[0], 0) * g.choice([-1, 1]); t = np.array(T[e % 4]); out = .55 if e < 3 else .95
        A = [o * .35 + V(0, 0, .42), o * .62 + sw * .10 + V(0, 0, .30 + hh * .3), o * (.62 + out * .2) + sw * .22 + V(0, 0, hh * .72 + .06), o * (.62 + out * .48) + sw * .12 + V(0, 0, hh), o * (.62 + out * .85) - sw * .06 + V(0, 0, max(.09, hh * .90))]
        bs = [c.bone(f'e{e}0', A[0], A[2], 'core'), c.bone(f'e{e}1', A[2], A[3], f'e{e}0'), c.bone(f'e{e}2', A[3], A[4], f'e{e}1')]; q.chain(A, [r * 1.1, r * 1.1, r, r * .95, r * .85], [bs[0], bs[0], bs[1], bs[2]], tint=t, d=('wrinkle', .010, 13)); hd = A[4]; dr = unit(A[4] - A[3] + V(0, 0, -.06)); sd = unit(np.cross(dr, V(0, 0, 1)))
        q.cap(hd, hd + dr * r * 3.2, r * .88, r * .30, bs[2], tint=t, k=.03, flat=.9); q.cap(hd - V(0, 0, r * .5), hd + dr * r * 2.9 - V(0, 0, r * .62), r * .55, r * .22, bs[2], tint=t * 1.25, k=.01); q.cap(hd + dr * r * 1.1 - V(0, 0, r * .30), hd + dr * r * 3.4 - V(0, 0, r * .36), r * .05, r * .13, bs[2], carve=True, mat='black', k=.005)
        for x in (1, -1): c.eye(hd + dr * r * 2.0 + sd * x * r * .46 + V(0, 0, r * .28), r * .11, bs[2], (.6, .6, .45))
    pool(c, q, 1.0, 1.0, h=.08); c.fur('card_moss', ['core'], 150, (.06, .24), tint=(.42, .44, .27), droop=1.8, lift=.15)
    def an(p, k=1., h=0): o = {'core': (3 * S_(p), 3 * S_(p, 1, .25), 4 * S_(p, 1, .5))}; [o.update({f'e{e}{j}': ((7 * S_(p, 1 + e % 2, e * .17 - .12 * j) * k - 7 * h), 6 * S_(p, 1, e * .23 - .1 * j) * k, 8 * S_(p, 1, e * .31) * k)}) for e in range(7) for j in range(3)]; return o
    c.anim('idle', 6, an, False); c.anim('move', 3, lambda p: an(p, 1.5), False); c.anim('near', 4.5, lambda p: an(p, .5, hold(p)), False); return c.finish()

def marsh_hag():
    c = Creature('swamp-marsh-hag', 2.6, seed=38, near='lean'); J = biped(c, 2.74, arm=1.32, hunch=58, shoulder=.9, finger=1.7, spread=10, elbow=38, leg=.86, head=1.12); u, n, h = J['u'], J['neck'], J['head']; pose(c, J, {'top': tuple(J['top'] + V(.12, -.04, .02))}); human(c, 'female', thin=.58, tint=(.42, .40, .30), tris=3000, keep=('fore', 'hand', 'foot', 'shin', 'head', 'neck'), mouth=.25, jaw=.5, eyetint=(.95, .72, .30), headscale=1.12); E = J['eyes'].mean(0); fw = J['fwd']; ns = c.part('nose', 'skin', .006, .16, k=.02); T = dict(bone='head', tint=(.40, .37, .28), d=('lump', .008, 22))
    ns.chain([E + fw * .02 + V(0, 0, .01), E + fw * .115 - V(0, 0, .055), E + fw * .150 - V(0, 0, .13), E + fw * .125 - V(-.01, 0, .185)], [.020, .034, .030, .014], 'head', tint=T['tint'], d=T['d']); ns.ell(E + fw * .085 + V(.032, 0, -.10), .019, **T); ns.ell(E + fw * .085 + V(-.032, 0, -.10), .019, **T); ns.ell(E + fw * .13 + V(.03, 0, -.06), .013, **T)
    q = c.part('rags', 'cloth', .017, 1, k=.08); t = (.31, .29, .23); C = J['chest']; q.robe([(0, n[1] + .04, n[2] + .06, .10, .11), (0, lerp(n, C, .4)[1] + .04, lerp(n, C, .4)[2] + .03, .25, .24), (0, C[1] + .05, C[2], .27, .29), (0, .06, J['hips'][2] - .05, .25, .25), (0, .06, .62, .33, .33), (0, .06, .22, .40, .42)], ['chest', 'chest', 'spine', 'hips', 'hips'], folds=10, depth=.18, ragged=.18, tint=t, d=('lump', .03, 7)); q.ell(lerp(n, C, .35) + V(-.03, .14, .10), (.23, .20, .20), 'chest', tint=(.28, .29, .2), d=('lump', .04, 7))
    for s in 'LR': P, B = limbs(J, s); q.chain([P[0], P[1], lerp(P[1], P[2], .45)], [.10, .085, .10], B, tint=t, d=('lump', .02, 9)); q.chain([J['thigh.' + s], J['shin.' + s]], [.12, .08], 'thigh.' + s, tint=t)
    g = c.rng; r = c.part('hair', 'bark', .010, .5, k=.012)
    for i in range(17): a = -.2 + 3.5 * i / 16; p = lerp(h, J['top'], .75) + V(math.cos(a) * .12, .03 + math.sin(a) * .10, .02 * g.random()); r.chain([p, p + V(math.cos(a) * .10, math.sin(a) * .10, -.05), p + V(math.cos(a) * .15 + g.normal(0, .04), math.sin(a) * .14, -.30), p + V(math.cos(a) * .15 + g.normal(0, .07), math.sin(a) * .10 - .03, -g.uniform(.5, .85))], [.024, .020, .015, .004], ['head', 'head', 'neck'], tint=np.array((.40, .33, .25)) * g.uniform(.7, 1.1), d=('bark', .006, 15))
    hd = J['palm.R']; r.chain([hd * V(1, 1, 0) + V(-.05, -.12, 0), hd + V(0, -.04, -.03), hd + V(.03, .0, .55), hd + V(-.02, -.05, 1.05), hd + V(.10, -.12, 1.20)], [.022, .026, .030, .034, .012], 'hand.R', tint=(.42, .35, .27), d=('bark', .010, 12)); c.fur('card_hair', ['head'], 70, (.10, .5), where=lambda p: p[:, 1] > h[1] - .10, tint=(.27, .25, .20), droop=2, lift=.2); c.fur('card_moss', ['chest', 'spine', 'hips'], 130, (.16, .45), tint=ALG, droop=1.8, lift=.18, part='rags'); c.fur('card_rag', ['hips', 'fore.L', 'fore.R', 'spine'], 60, (.16, .42), tint=(.34, .32, .25), droop=1.4, lift=.2, flow=(0, 0, -1), part='rags'); return c.finish()

def moss_ape():
    c = Creature('swamp-moss-ape', 3.4, seed=39); J = biped(c, 3.35, arm=1.52, leg=.80, hunch=44, shoulder=1.45, finger=1.15, spread=16, elbow=16, knee=16, head=1.1, neck=.7); u, n, h = J['u'], J['neck'], J['head']; t = (.32, .30, .22); q = c.part('body', 'fur', .021, 1, k=.13); o = dict(tint=t, d=('lump', .05, 5)); q.chain([J['hips'], J['spine'], J['chest'], n + V(0, .06, 0)], np.array([.165, .17, .22, .16]) * u, ['hips', 'spine', 'chest'], **o); q.ell(lerp(J['chest'], n, .6) + V(0, .10, .06), V(.25, .20, .18) * u, 'chest', **o)
    for s in 'LR':
        P, B = limbs(J, s); q.chain([P[0], lerp(P[0], P[1], .5), P[1], lerp(P[1], P[2], .4), P[2]], np.array([.115, .10, .075, .085, .05]) * u, [B[0], B[0], B[1], B[1]], **{**o, 'k': .07}); q.chain([n, P[0]], [.12 * u, .12 * u], 'clav.' + s, **o); P, B = limbs(J, s, 'leg'); q.chain([P[0], lerp(P[0], P[1], .5), P[1], P[2], P[3]], np.array([.13, .125, .09, .06, .06]) * u, [B[0], B[0], B[1], B[2]], **{**o, 'k': .06}); m = J['palm.' + s]; q.cap(P[3], P[3] + V(0, -.12, -.01), .07, .05, 'foot.' + s, mat='skin', tint=(.2, .18, .15)); q.cap(J['hand.' + s], m, .05 * u, .055 * u, 'hand.' + s, mat='skin', tint=(.22, .19, .16), flat=.7)
        for i in range(5): q.chain([lerp(J['hand.' + s], m, .7), J[f'f{i}.{s}'], lerp(J[f'f{i}.{s}'], J[f't{i}.{s}'], .5), J[f't{i}.{s}']], [.045, .038, .034, .022], ['hand.' + s, f'f{i}.{s}'], mat='skin', tint=(.22, .19, .16), k=.015)
    f = c.part('head', 'skin', .010, .35, k=.05); K = J['headsize']; e = h + V(0, -.05, .07); beasthead(c, 'ape', e + V(0, .10, .06), e + V(.05, -.36, -.10), f, tint=(.27, .24, .20), ears=0, eyes=(.75, .55, .3), eyesize=.7, gape=5); q.ell(e + V(0, .10, .14), (.24, .24, .24), 'head', **o); q.chain([n + V(0, .04, .0), e + V(0, .10, .02)], [.24, .21], 'neck', **o)
    c.fur('card_fur', None, 620, (.17, .36), tint=(.38, .35, .25), droop=1.0, lift=.22, flow=(0, .1, -1), part='body', seg=1, where=lambda p: (p[:, 2] > .25)); c.fur('card_moss', ['arm.L', 'arm.R', 'fore.L', 'fore.R', 'chest', 'clav.L', 'clav.R', 'head'], 200, (.22, .75), tint=(.45, .52, .30), droop=2, lift=.18, flow=(0, 0, -1), part='body', where=lambda p: (p[:, 1] > h[1] - .02) | (np.abs(p[:, 0]) > .35)); return c.finish()

def heron_priest():
    c = Creature('swamp-heron-priest', 3.7, seed=40, near='lean'); J = biped(c, 3.85, arm=1.18, hunch=20, shoulder=.72, finger=1.7, neck=2.3, spread=3, elbow=62, head=.8); u, n, h = J['u'], J['neck'], J['head']; human(c, thin=.55, tint=(.38, .37, .33), tris=1500, keep=('hand', 'fore'), eyes=False); q = c.part('robe', 'cloth', .021, 1, k=.07); t = (.27, .26, .24); C = J['chest']; H = J['hips']; q.robe([(0, n[1] + .02, n[2] + .10, .10, .10), (0, n[1] + .03, n[2] - .10, .27, .20), (0, C[1] + .02, C[2], .25, .22), (0, .0, H[2], .23, .22), (0, .02, .8, .30, .29), (0, .06, .03, .42, .46)], ['chest', 'chest', 'spine', 'hips', 'root'], folds=12, depth=.17, ragged=.05, tint=t, d=('lump', .015, 8))
    for s in 'LR': P, B = limbs(J, s); q.chain([P[0], P[1], lerp(P[1], P[2], .82)], [.095, .10, .15], B, tint=t, d=('fold', .018, 8)); q.cap(lerp(P[1], P[2], .5) - V(0, 0, .05), lerp(P[1], P[2], .78) - V(0, 0, .30), .10, .05, 'fore.' + s, tint=t, d=('fold', .015, 9))
    m = c.part('neck', 'skin', .012, .3, k=.04); m.chain([n + V(0, .02, .0), lerp(n, h, .4) + V(.01, .06, .02), lerp(n, h, .8) + V(0, .07, .02), h + V(0, .03, .07)], [.095, .070, .055, .055], ['neck', 'neck', 'head'], tint=(.42, .43, .42)); skull(c, 'bird', h + V(0, .10, .10), h + V(.05, -.84, -.24), long=1.8, tint=(.72, .66, .53), tris=.45, eyes=(.55, .6, .5), gape=5)
    c.fur('card_feather', ['chest', 'clav.L', 'clav.R', 'arm.L', 'arm.R'], 190, (.11, .34), tint=(.40, .41, .41), droop=.7, lift=.22, flow=(0, 0, -1), part='robe', where=lambda p: p[:, 2] > C[2] - .05); c.fur('card_feather', None, 90, (.05, .20), tint=(.44, .45, .44), droop=.8, lift=.2, flow=(0, 0, -1), part='neck'); c.cards('card_hair', np.repeat([h + V(0, .10, .16)], 8, 0), (0, 1, .0), (.06, .62), 'head', (.14, .14, .14), 1.2, 3, .16); c.fur('card_moss', ['hips', 'root'], 90, (.14, .36), where=lambda p: p[:, 2] < 1.0, tint=ALG, droop=2, lift=.12, part='robe'); return c.finish()

# ---------- epic ----------
def the_undertow():
    c = Creature('swamp-the-undertow', 3.2, 10000, seed=41, near='lean'); t = (.15, .17, .17); J = biped(c, 3.35, arm=1.45, hunch=46, finger=1.8, spread=20, elbow=20, lean=8, neck=1.3); u, n, h = J['u'], J['neck'], J['head']; human(c, thin=.68, mat='wetskin', tint=t, tris=3200, keep=('head', 'neck', 'hand', 'fore', 'arm', 'clav', 'chest'), face='hollow', eyes=False); q = c.part('water', 'wetskin', .019, 1, k=.16); d = ('lump', .04, 3.5); C = J['chest']; S = J['spine']
    q.robe([(0, C[1] + .03, C[2] + .16, .22, .19), (0, S[1] + .10, S[2], .30, .30), (0, .22, 1.05, .46, .48), (0, .24, .5, .80, .78), (0, .1, .02, 1.45, 1.25)], ['chest', 'spine', 'hips', 'root'], folds=9, depth=.15, ragged=.0, open_=False, tint=t, d=d); W = [V(0, .95, .15), V(.0, .85, 1.1), V(.05, .55, 1.95), V(.05, .16, 2.55), V(.03, n[1] + .22, n[2] + .16)]; q.chain(W, [.50, .40, .32, .24, .12], ['root', 'hips', 'spine', 'chest'], tint=t, d=('fold', .05, 2.2))
    g = c.rng
    for i in range(12): x = -.62 + i * .113 + g.normal(0, .03); q.chain([V(x * 1.2, .8, .5), V(x * 1.0, .55, 1.6 + g.uniform(-.2, .2)), V(x * .85, .12, 2.35 + g.uniform(-.35, .25)), V(x * .8, -.22 + g.normal(0, .08), 2.2 + g.uniform(-.5, .25)), V(x * .8, -.32, 1.75 + g.uniform(-.5, .2))], [.13, .10, .07, .045, .010], ['hips', 'spine', 'chest', 'chest'], tint=t, k=.07, d=('lump', .02, 7))
    for s in 'LR':
        P, B = limbs(J, s); [q.chain([lerp(P[j], P[j + 1], f), lerp(P[j], P[j + 1], f) + V(g.normal(0, .02), .02, -g.uniform(.2, .55))], [.045, .006], B[j], tint=t, k=.05) for j in (0, 1) for f in (.2, .5, .8)]
    q.ell((0, .1, -.05), (1.9, 1.7, .12), tint=t, d=('lump', .06, 3)); c.fur('card_moss', None, 110, (.12, .36), where=lambda p: noise(p, 1.5, 2) > .15, tint=(.36, .42, .26), droop=2, lift=.1, flow=(0, 0, -1), part='water'); c.fur('card_hair', ['head'], 60, (.08, .7), where=lambda p: p[:, 1] > h[1] - .06, tint=(.10, .10, .09), droop=2.2, lift=.1)
    c.anim('idle', 6, lambda p: {'spine': (4 * S_(p), 3 * S_(p, 1, .25), 0), 'chest': (3 * S_(p, 1, -.12), 0, 4 * S_(p)), 'hips': (2 * S_(p, 1, .1), 2 * S_(p), 0)}); return c.finish()

def catfish_elder():
    c = Creature('swamp-catfish-elder', 2.2, 10000, seed=42); c.kind = 'quad'; t = (.38, .35, .28); q = c.part('body', 'skin', .024, 1, k=.16); d = ('bark', .045, 6); o = dict(tint=t, d=d); Y = [-1.7, -.7, .3, 1.3, 2.2, 3.0]; Z = [.95, 1.05, 1.0, .90, .75, .62]; P = [V(0, y, z) for y, z in zip(Y, Z)]; c.bone('head', P[1], P[0]); par = 'root'; c.bones['head']['p'] = 'root'
    for i in range(1, 5): par = c.bone(f'b{i}', P[i], P[i + 1], par)
    q.ell((0, -1.45, .92), (.96, 1.0, .38), 'head', **o); q.ell((0, -.65, 1.05), (.84, 1.05, .56), 'b1', **o); q.chain(P[1:], [.76, .68, .50, .30, .16], ['b1', 'b2', 'b3', 'b4'], flat=.78, **o); q.ell((0, -.2, .66), (.72, 1.2, .46), 'b1', tint=(.54, .49, .39), d=d)
    for i in range(14):
        f = lambda a: V(math.cos(a) * .97, -1.42 + math.sin(a) * .95, .80 + .10 * abs(math.cos(a)) ** 2 * -1 + .015 * math.sin(a * 7)); a0, a1 = -2.95 + i * 2.76 / 14, -2.95 + (i + 1) * 2.76 / 14; q.cap(f(a0), f(a1), .045, bone='head', carve=True, mat='black', k=.02); q.cap(f(a0) + V(0, .02, .085), f(a1) + V(0, .02, .085), .055, bone='head', tint=(.44, .40, .31), k=.05); q.cap(f(a0) + V(0, .02, -.085), f(a1) + V(0, .02, -.085), .055, bone='head', tint=(.50, .45, .36), k=.05)
    g = c.rng; [q.chain([V(0, -.40 + .13 * i, 1.42), V(.01, -.15 + .17 * i, 1.84 - .06 * i), V(.03, .02 + .19 * i, 1.88 - .10 * i)], [.10, .055, .012], 'b1', tint=t, flat=.5, k=.09) for i in range(5)]; q.chain([V(0, -.3, 1.45), V(0, .05, 1.62), V(0, .35, 1.42)], [.06, .05, .03], 'b1', tint=t, flat=.6, k=.1)
    for i in range(9): a = -1.05 + i * .26; e = P[5] + V(0, .55 * math.cos(a) + .12, .62 * math.sin(a)); q.chain([P[5] - V(0, .2, 0), lerp(P[5], e, .6), e + V(g.normal(0, .04), 0, 0)], [.09, .06, .022], 'b4', tint=t, k=.07)
    for x in (1, -1):
        s = 'L' if x > 0 else 'R'; c.eye(V(x * .70, -1.92, 1.135), .052, 'head', (.75, .72, .5)); q.ell((x * .69, -1.88, 1.13), (.10, .11, .075), 'head', tint=t, k=.05); q.ell((x * .30, -2.28, 1.10), .035, 'head', carve=True, mat='black', k=.02)
        W = [V(x * .72, -2.05, .92), V(x * .92, -2.42, .72), V(x * 1.02, -2.62, .32), V(x * 1.20, -2.70, .06), V(x * 1.55, -2.45, .03)]; bs = c.limb('w' + s, [W[0], W[1], W[2], W[4]], 'head'); q.chain(W, [.055, .034, .024, .015, .005], [bs[0], bs[1], bs[2], bs[2]], tint=(.34, .30, .24), k=.03)
        for j in range(2): p = V(x * (.22 + .24 * j), -2.22 + .1 * j, .60); q.chain([p, p + V(x * .04, -.14, -.22), p + V(x * .10, -.08, -.50)], [.035, .024, .006], 'head', tint=(.34, .30, .24), k=.03)
        for nme, y, z, ln, par in (('ffin.', -.65, .72, 1., 'b1'), ('hfin.', 1.05, .66, .72, 'b3')):
            A = V(x * .55, y, z); K = A + V(x * .55, .05, .02) * ln; F = K + V(x * .22, -.12, 0) * ln; F[2] = .05; c.bone(nme + s, A, K, par); c.bone(nme + '1' + s, K, F, nme + s); q.chain([A, K, F], [.30 * ln, .21 * ln, .15 * ln], [nme + s, nme + '1' + s], **{**o, 'k': .09})
            for i in range(6): a = -1.0 + .42 * i; q.chain([lerp(K, F, .7), F + V(x * math.cos(a) * .24, math.sin(a) * .30 - .06, .02) * ln, F + V(x * math.cos(a) * .48, math.sin(a) * .58 - .1, -.03) * ln], [.07 * ln, .05 * ln, .018 * ln], nme + '1' + s, tint=t, k=.06)
    toad_skin(c, q, [(V(0, -.6, 1.05), .78, 'b1'), (V(0, .4, 1.0), .62, 'b2')], 60, .035, (.42, .38, .30)); c.fur('card_moss', ['b1', 'b2', 'b3', 'head'], 520, (.07, .36), where=lambda p: p[:, 2] > 1.0 + .2 * np.sin(p[:, 0] * 6 + p[:, 1] * 4), tint=(.40, .41, .26), droop=2, lift=.12)
    def an(p, k): r = {f'b{i}': (0, 0, k * S_(p, 1, -.14 * i)) for i in range(1, 5)}; r['head'] = (1.5 * S_(p, 2), 0, -k * .5 * S_(p)); [r.update({f'w{s}{j}': (5 * S_(p, 1, .2 * j), 4 * S_(p, 1, .2 * j + .1), 9 * S_(p, 1, -.13 * j + (s == 'L') * .3))}) for s in 'LR' for j in range(3)]; return r
    c.anim('idle', 6, lambda p: an(p, 2.5), False); c.anim('near', 4.5, lambda p: {**an(p, 1.5), 'head': (-7 * hold(p), 5 * hold(p), 9 * hold(p))}, False)
    c.anim('move', 2.4, lambda p: {**an(p, 7), **{f'{b}{s}': (8 * S_(p, 1, q), 0, 18 * S_(p, 1, q)) for b, k in (('ffin.', 0), ('hfin.', .5)) for s, q in (('L', k), ('R', k))}}, False); return c.finish()

def mangrove_walker():
    c = Creature('swamp-mangrove-walker', 4.6, 10000, seed=43); t = (.44, .37, .30); d = ('bark', .02, 7); J = spider(c, 3.75, legs=8, span=.80, body=.085, thick=.042, mat='bark', tint=t, knee=1.12, abdomen=.5, d=d, wob=.035); q = J['body']; q.cell = .022; ce = J['chest']; g = c.rng
    for i in range(4):
        for s in 'LR':
            p = J[f'leg{i}.{s}']
            for k in range(3): w = g.normal(0, .10, 3); q.chain([ce + g.normal(0, .08, 3), lerp(p[0], p[1], .5) + w + V(0, 0, .1), p[1] + w * .6, p[2] + w, p[3] + V(g.normal(0, .3), g.normal(0, .3), 0)], np.array([.075, .06, .06, .045, .014]) * g.uniform(.7, 1.2), [f'leg{i}a.{s}', f'leg{i}a.{s}', f'leg{i}b.{s}', f'leg{i}b.{s}'], tint=np.array(t) * g.uniform(.75, 1.1), d=d, k=.03)
            m = lerp(p[1], p[2], .5); [strand(c, q, m, m + V(g.normal(0, .25), g.normal(0, .25), -g.uniform(.7, 1.3)), .030, .008, f'leg{i}b.{s}', 4, 0, .05, tint=t, k=.02) for _ in range(2)]
    b = ce + V(0, -.05, .15); o = dict(tint=(.40, .36, .30), d=('bark', .012, 12)); N = b + V(.02, -.16, .92); K = N + V(.08, -.14, .20); q.chain([b - V(0, 0, .15), b + V(0, .02, .25), b + V(0, -.02, .58), N], [.19, .13, .19, .08], 'chest', **o); c.bones['head']['h'] = N; c.bones['head']['t'] = K; q.cap(N, K, .055, .06, 'head', k=.03, **o); f = c.part('head', 'bark', .009, .22, k=.03); F = dict(bone='head', tint=(.42, .38, .31), d=('bark', .006, 20)); f.ell(K + V(.02, -.02, .10), (.125, .15, .18), rot=(12, 14, 0), **F); f.cap(K + V(0, -.12, .02), K + V(-.01, -.13, -.06), .06, .045, **F)
    for x in (1, -1): f.ell(K + V(.02 + x * .055, -.165, .10), (.030, .05, .026), carve=True, bone='head', mat='black', k=.015)
    f.ell(K + V(-.005, -.18, -.03), (.022, .05, .042), carve=True, bone='head', mat='black', k=.012)
    for x, s in ((1, 'L'), (-1, 'R')):
        A = [N + V(x * .06, .03, -.08), N + V(x * .24, .02, -.13), N + V(x * .36, -.05, -.60), N + V(x * .30, -.26, -1.08 - (x > 0) * .15)]; c.bone('arm.' + s, A[1], A[3], 'chest'); q.chain(A, [.07, .068, .05, .036], ['chest', 'arm.' + s], k=.03, **o); [q.chain([A[3], A[3] + V(.035 * (i - 1.5), -.03, -.13), A[3] + V(.05 * (i - 1.5), -.01, -.30 - .04 * i)], [.024, .018, .005], 'arm.' + s, k=.01, **o) for i in range(4)]
    c.fur('card_hair', ['head'], 60, (.10, .75), where=lambda p: p[:, 1] > K[1] - .06, tint=(.20, .18, .14), droop=2, lift=.15); c.fur('card_moss', None, 190, (.20, .75), where=lambda p: p[:, 2] > 1.5, tint=ALG, droop=2, lift=.12); c.fur('card_leaf', ['leg1a.L', 'leg2a.R', 'leg3a.L', 'leg0a.R', 'chest'], 60, (.17, .22), tint=(.42, .47, .30), droop=.5, lift=.9, seg=1); return c.finish()

def skull_barge():
    c = Creature('swamp-skull-barge', 2.6, 10000, seed=44); J = thing(c, 2.6, n=3); g = c.rng; q = c.part('hull', 'wood', .021, 1, k=.02); t = np.array((.46, .40, .32)); hw = lambda y: .78 * max(.03, 1 - abs((y - .15) / 2.35) ** 2.4); up = lambda y: .16 * abs(y / 2) ** 2.2
    for r in range(5):
        for x in (1, -1):
            Y = np.linspace(-2.15, 1.9 + (r == 4) * .1, 9); br = g.integers(2, 7) if (r, x) in ((4, 1), (3, -1), (2, 1)) else -1
            for i in range(8):
                if i == br: continue
                p = lambda y: V(x * hw(y) * (.50 + .13 * r), y, .10 + .155 * r + up(y) * (1 + .5 * r)); a, b = p(Y[i]), p(Y[i + 1]); q.chain([a + V(0, 0, .035), b + V(0, 0, .035)], [.045, .045], 'root', tint=t * (.75 + .1 * ((r * 7 + x) % 4)), d=('bark', .014, 9), k=.012); q.chain([a - V(0, 0, .035), b - V(0, 0, .035)], [.045, .045], 'root', tint=t * (.75 + .1 * ((r * 7 + x) % 4)), d=('bark', .014, 9), k=.012)
    for i in range(4): q.box((-.27 + .18 * i, .1, .09), (.085, 1.9 - .25 * abs(i - 1.5), .025), .01, tint=t * (.7 + .1 * i), d=('bark', .012, 9))
    for y in (-1.3, -.5, .4, 1.2): q.chain([V(hw(y) * 1.0, y, .82 + up(y)), V(hw(y) * .8, y, .3), V(0, y, .14), V(-hw(y) * .8, y, .3), V(-hw(y) * 1.0, y, .78 + up(y))], [.045, .05, .05, .05, .04], 'root', tint=t * .7)
    q.chain([V(0, -1.95, .1), V(0, -2.32, .55), V(.02, -2.42, 1.25), V(.03, -2.30, 1.55)], [.09, .10, .08, .06], 'root', tint=t * .8, d=('bark', .02, 8)); q.chain([V(0, 1.85, .1), V(0, 2.05, .6), V(0, 2.1, 1.05)], [.08, .09, .06], 'root', tint=t * .8, d=('bark', .02, 8)); [q.box((0, y, .62), (hw(y) * .92, .13, .03), .01, rot=(0, r, 3), tint=t, d=('bark', .015, 8)) for y, r in ((-.75, 4), (.95, -5))]
    q.chain([V(.05, 1.35, .1), V(.0, 1.30, 1.4), V(.05, 1.2, 2.45), V(.03, .85, 2.56), V(.0, .55, 2.50)], [.055, .05, .042, .034, .022], ['s0', 's1', 's2'], tint=t * .8, d=('bark', .015, 9)); L = V(0, .55, 2.12); [q.cap(L + V(math.cos(a) * .10, math.sin(a) * .10, -.16), L + V(math.cos(a) * .085, math.sin(a) * .085, .15), .011, bone='head', tint=(.2, .17, .14)) for a in (0, 1.57, 3.14, 4.71)]; q.cap(L + V(0, 0, .16), L + V(0, 0, .24), .10, .03, 'head', tint=(.2, .17, .14)); q.cap(L - V(0, 0, .17), L - V(0, 0, .21), .11, .10, 'head', tint=(.2, .17, .14)); q.cap(L + V(0, 0, .22), L + V(0, 0, .38), .012, bone='head', tint=(.2, .17, .14)); flame(c, L - V(0, 0, .05), .075, 'head', (.80, .58, .28)); c.bones['head']['h'] = L + V(0, 0, .38)
    for k, a, b, tr in (('cow', (.03, -2.14, 1.55), (.0, -2.72, 1.02), .30), ('horse', (-.22, -.72, .80), (-.42, -1.35, .72), .24), ('deer', (.30, -.70, .82), (.40, -1.22, .74), .2), ('boar', (.02, -.42, 1.0), (.08, -.98, .88), .2), ('croc', (.0, .95, .75), (.2, .05, .72), .2)): T = skull(c, k, a, b, bone='root', tint=(.60, .55, .44), tris=tr); k == 'cow' and [c.parts[-1].chain([T(x * .16, .10, .10), T(x * .55, .05, .15), T(x * .80, .15, .45)], [.045, .036, .008], 'root', tint=(.36, .31, .25)) for x in (1, -1)]
    c.fur('card_moss', None, 210, (.17, .45), tint=ALG, droop=2, lift=.15, part='hull'); c.fur('card_rag', ['s1', 's2'], 12, (.25, .65), tint=(.36, .34, .28), droop=1.6, lift=.4, part='hull')
    rock = lambda p, k=1: {'root': ((1.4 * k * S_(p), 2.2 * k * S_(p, 1, .25), 0), (0, 0, .03 * S_(p, 2))), 'head': (9 * k * S_(p, 1, .1), 8 * k * S_(p, 1, .4), 0)}
    c.anim('idle', 6, rock, False); c.anim('move', 4, lambda p: rock(p, 1.4), False); c.anim('near', 4.5, lambda p: {**rock(p), 'head': (24 * hold(p) * S_(p, 4), 10 * S_(p, 3) * hold(p), 0)}, False); return c.finish()

def boiling_eyes():
    c = Creature('swamp-boiling-eyes', 2.4, 10000, seed=45); c.kind = 'thing'; q = c.part('mound', 'mud', .021, 1, k=.16); t = (.47, .41, .33); d = ('bark', .05, 5); c.bone('low', (0, 0, .4), (0, 0, .9)); c.bone('mid', (0, 0, .9), (0, 0, 1.6), 'low'); c.bone('up', (0, 0, 1.6), (0, -.1, 2.2), 'mid'); g = c.rng; [c.bone(f'e{i}', (0, 0, 1), (0, -.1, 1), 'mid') for i in range(5)]
    B = [(V(0, .1, .35), V(1.2, 1.05, .5), 'low'), (V(.1, .1, .95), V(.88, .80, .6), 'mid'), (V(-.12, .06, 1.5), V(.62, .58, .55), 'mid'), (V(.05, .0, 1.98), V(.38, .36, .38), 'up'), (V(.62, -.2, .75), V(.42, .4, .4), 'low'), (V(-.68, -.15, .62), V(.44, .42, .42), 'low')]; [q.ell(a, r, b, tint=t, d=d) for a, r, b in B]; pool(c, q, 1.6, 1.5)
    seen = []
    for i in range(400):
        if len(seen) >= 19: break
        a, r, bn = B[g.integers(6)]; n = unit(V(g.normal(0, .8), -1, g.normal(.1, .5))); p = a + unit(n) * r; w = g.uniform(.055, .09); sd = unit(np.cross(n, V(0, 0, 1)))
        if p[2] < .3 or any((((p - a2) / r2) ** 2).sum() < .95 for a2, r2, _ in B) or n[1] > -.45 or any(np.linalg.norm(p - m) < .30 for m in seen): continue
        seen.append(p); z = g.uniform(.7, 1.35)
        for x in (1, -1): e = p + sd * x * w * z; q.ell(e + n * .02, .055 * z, bn, carve=True, mat='black', k=.04); q.cap(e + sd * x * .05 + n * .04 + V(0, 0, .05), e - sd * x * .04 + n * .05 + V(0, 0, .03), .024, .02, bn, tint=t, k=.03); c.eye(e - n * -.02, (.034 * z), f'e{i % 5}', (.80, .74, .52))
    for i in range(16): a = g.random() * 6.283; z = g.uniform(1.1, 2.0); r = .9 - .3 * z; p = V(math.cos(a) * r, math.sin(a) * r + .05, z); q.chain([p, p + V(math.cos(a) * .12, math.sin(a) * .12, -.35), p + V(math.cos(a) * .3, math.sin(a) * .3, -.8)], [.07, .06, .09], 'mid', tint=t, k=.08)
    roots(c, q, 8, .9, 1.0, .05, z=.25, tint=(.40, .33, .26)); c.fur('card_moss', None, 420, (.08, .30), where=lambda p: (p[:, 1] > -.1) | (p[:, 2] < .35) | (np.sin(p[:, 0] * 7 + p[:, 2] * 4) > .72), tint=(.42, .43, .27), droop=2, lift=.15); c.cards('card_reed', scatter(c, 1.3, 26, .1) + V(0, .5, 0), (0, 0, 1), (.13, .9), 'root', (.44, .44, .27), .4, 2, .3)
    c.anim('idle', 6, lambda p: {'low': ((0, 0, 0), (0, 0, .02 * S_(p))), 'mid': ((1 * S_(p), 1.2 * S_(p, 1, .2), 0), (0, 0, .03 * S_(p, 2))), 'up': ((2 * S_(p), 2 * S_(p, 1, .3), 0), (0, 0, .04 * S_(p, 2, -.1))), **{f'e{i}': ((0, 0, 0), (0, .035 * twitch(p, .15 + .17 * i, .02), 0)) for i in range(5)}}, False); c.anim('near', 4.5, lambda p: {'mid': ((5 * hold(p), 0, 0), (0, 0, .06 * hold(p))), 'up': ((8 * hold(p), 5 * hold(p), 0), (0, 0, .05 * hold(p))), **{f'e{i}': ((0, 0, 0), (0, -.012 * hold(p, .2 + .06 * i, .8), 0)) for i in range(5)}}, False); return c.finish()

# ---------- legendary, secret ----------
def the_bog_king():
    c = Creature('swamp-the-bog-king', 5.2, 9000, seed=46, near='lean'); c.dirt = .6; t = (.42, .38, .28); J = biped(c, 4.7, arm=1.42, leg=.80, hunch=46, shoulder=1.55, finger=1.25, spread=20, elbow=22, knee=14, neck=.5, head=1.25); u, n, h = J['u'], J['neck'], J['head']; q = c.part('body', 'moss', .030, 1, k=.22); o = dict(tint=t, d=('bark', .08, 4)); lt = dict(tint=(.48, .43, .32), d=('wrinkle', .06, 5)); H = J['hips']; C = J['chest']
    q.ell(lerp(H, C, .35) + V(0, -.22, -.02), (.92, .86, .86), 'spine', **lt); q.ell(C + V(0, .08, .15), (.92, .66, .62), 'chest', **o); q.ell(H + V(0, .15, .05), (.78, .62, .5), 'hips', **o); e = h + V(.05, -.12, .02); q.ell(h + V(0, .16, -.10), (.50, .52, .46), 'head', **o); q.ell(lerp(n, h, .4) + V(0, .1, -.1), (.66, .55, .5), 'neck', **o)
    skull(c, 'horse', e + V(0, -.12, .26), e + V(.14, -1.15, -.72), gape=12, tint=(.62, .56, .43), eyes=(.55, .52, .36), tris=.3)
    for x in (1, -1):
        s = 'L' if x > 0 else 'R'
        P, B = limbs(J, s); q.chain([P[0], lerp(P[0], P[1], .5), P[1], lerp(P[1], P[2], .4), P[2]], [.36, .30, .22, .24, .15], [B[0], B[0], B[1], B[1]], **{**o, 'k': .12}); m = J['palm.' + s]; q.cap(P[2], m, .15, .17, 'hand.' + s, tint=t, k=.08); [q.chain([lerp(P[2], m, .7), J[f'f{i}.{s}'], J[f't{i}.{s}']], [.09, .07, .055], ['hand.' + s, f'f{i}.{s}'], tint=t, k=.04) or q.ell(J[f't{i}.{s}'], .07, f'f{i}.{s}', tint=t, k=.02) for i in range(5)]
        P, B = limbs(J, s, 'leg'); q.chain([P[0] + V(x * .16, 0, 0), lerp(P[0], P[1], .5) + V(x * .22, -.05, 0), P[1] + V(x * .2, -.05, 0), P[2] + V(x * .14, 0, 0)], [.42, .38, .26, .16], [B[0], B[0], B[1]], **{**o, 'k': .12}); [q.chain([P[2] + V(x * .14, 0, 0), P[2] + V(x * .14 + math.sin(a) * .28, -math.cos(a) * .30, -.10), P[2] + V(x * .14 + math.sin(a) * .56, -math.cos(a) * .58, -.17)], [.15, .09, .06], 'foot.' + s, tint=t, k=.08) for a in (-.7, -.1, .5, 1.1)]
    toad_skin(c, q, [(C + V(0, .1, .15), .78, 'chest'), (C + V(.55, .1, .2), .46, 'chest'), (C + V(-.55, .1, .2), .46, 'chest'), (e + V(0, .1, .0), .45, 'head'), (H + V(0, .3, .1), .55, 'hips')], 60, .045, (.46, .42, .32)); r = c.part('crown', 'straw', .016, .42, k=.015); g = c.rng; K = e + V(0, .22, .34)
    for k in range(1): r.chain([K + V(math.cos(a) * .44, math.sin(a) * .36, .03 * k + .07 * math.sin(a * 3 + k * 2)) for a in np.linspace(0, 6.283, 15)], [.022, .022], 'head', tint=(.42, .36, .22), d=('twist', .01, 9))
    for i in range(30): a = 6.283 * i / 30 + g.normal(0, .2); p = K + V(math.cos(a) * .44, math.sin(a) * .36, .02); L = g.uniform(.15, 1.0); d = unit(V(math.cos(a) * 1.0 + g.normal(0, .4), math.sin(a) * .7 + g.normal(0, .35), g.uniform(.25, 1.1))); r.chain([p, p + d * L * .6, p + d * L + V(math.cos(a) * .2, -.08, -.30)], [.030, .026, .020], 'head', tint=np.array((.46, .42, .26)) * g.uniform(.6, 1.1))
    c.fur('card_moss', ['chest', 'clav.L', 'clav.R', 'arm.L', 'arm.R', 'fore.L', 'fore.R', 'hips', 'spine', 'thigh.L', 'thigh.R'], 1000, (.13, .60), tint=(.52, .50, .33), droop=2, lift=.14, flow=(0, 0, -1), part='body', where=lambda p: (p[:, 1] > C[1] - .3) | (np.abs(p[:, 0]) > .55) | (p[:, 2] < H[2] + .25)); c.fur('card_reed', ['chest', 'clav.L', 'clav.R'], 170, (.09, .85), tint=(.46, .42, .28), droop=1.3, lift=.4, flow=(0, .3, -1), part='body', where=lambda p: p[:, 1] > C[1] - .1); c.fur('card_web', ['hips', 'spine'], 40, (.3, .7), where=lambda p: p[:, 2] < H[2] + .1, tint=(.36, .36, .26), droop=2, lift=.1, flow=(0, 0, -1), part='body')
    c.fur('card_hair', ['head', 'neck'], 260, (.07, .80), where=lambda p: (p[:, 2] > e[2]) & (p[:, 1] > e[1] - .35), tint=(.40, .35, .26), droop=2.2, lift=.2, flow=(0, -.15, -1), part='body')
    c.anim('idle', 5.5, lambda p: {'spine': ((-2 * rise(p * 2 % 1), 0, 0), (0, -.03 * rise(p * 2 % 1), 0))}); return c.finish()

def lady_of_the_mire():
    c = Creature('swamp-lady-of-the-mire', 4.4, 10900, seed=47, near='reach'); J = biped(c, 4.35, arm=1.25, hunch=12, shoulder=.84, finger=1.7, spread=17, elbow=30, neck=1.35); u, n, h = J['u'], J['neck'], J['head']; pose(c, J, {'top': tuple(J['top'] + V(.19, -.06, -.04))}); human(c, 'female', thin=.66, mat='wetskin', tint=(.40, .40, .34), tris=4600, keep=('head', 'neck', 'hand', 'fore', 'arm', 'clav'), mouth=.15, eyetint=(.62, .68, .5)); q = c.part('skirt', 'mud', .027, 1, k=.12); t = (.36, .30, .24); H = J['hips']; C = J['chest']; S = J['spine']; g = c.rng
    q.robe([(0, n[1] + .02, n[2] - .06, .20, .15), (0, C[1] + .0, C[2] + .12, .29, .23), (0, S[1], S[2], .22, .20), (0, .02, H[2] - .25, .40, .38), (0, .08, 1.15, .72, .72), (0, .1, .45, 1.10, 1.1), (0, .12, .0, 1.75, 1.7)], ['chest', 'chest', 'spine', 'hips', 'root', 'root'], folds=11, depth=.16, ragged=.0, open_=False, tint=t, d=('lump', .05, 4)); r = c.part('roots', 'bark', .020, .9, k=.03)
    for i in range(26): a = 6.283 * i / 26 + g.normal(0, .1); w = g.normal(0, .12, 5); R = [(.20, C[2] + g.uniform(-.1, .3)), (.23, S[2]), (.46, H[2] - .4), (.80, 1.05), (1.25, .38), (g.uniform(1.7, 2.3), .0)]; r.chain([V(math.cos(a + .35 * j + (w[j] if j < 5 else 0)) * x, .06 + math.sin(a + .35 * j + (w[j] if j < 5 else 0)) * x * .92, z) for j, (x, z) in enumerate(R)], np.array([.018, .03, .045, .06, .055, .018]) * g.uniform(.7, 1.4), ['chest', 'spine', 'hips', 'root', 'root'], tint=np.array((.44, .36, .28)) * g.uniform(.7, 1.15), d=('bark', .014, 9))
    for s in 'LR': P, B = limbs(J, s); [r.chain([lerp(P[0], P[2], f) if False else (lerp(P[0], P[1], f * 2) if f < .5 else lerp(P[1], P[2], f * 2 - 1)) + V(math.cos(f * 14 + k * 3) * .075, math.sin(f * 14 + k * 3) * .075, 0) for f in np.linspace(0, .95, 12)], [.026, .010], [B[0]] * 6 + [B[1]] * 5, tint=(.40, .33, .26)) for k in range(2)]
    for i in range(9): a = -.1 + 3.4 * i / 8; p = lerp(h, J['top'], .85) + V(math.cos(a) * .13, .02 + math.sin(a) * .12, 0); r.chain([p, p + V(math.cos(a) * .14, math.sin(a) * .1, .20 + .1 * g.random()), p + V(math.cos(a) * .34, math.sin(a) * .12, .30 + .25 * g.random())], [.026, .018, .005], 'head', tint=(.38, .31, .24))
    c.fur('card_hair', ['head'], 110, (.13, 1.5), where=lambda p: (p[:, 1] > h[1] - .15) & (p[:, 2] > h[2] + .22) | (p[:, 1] > h[1]) & (p[:, 2] > h[2] + .1), tint=(.17, .15, .11), droop=2.4, lift=.12, seg=4, part='human'); c.fur('card_moss', None, 260, (.22, .62), tint=ALG, droop=2, lift=.12, part='skirt'); c.fur('card_moss', ['arm.L', 'arm.R', 'fore.L', 'fore.R'], 40, (.13, .55), tint=ALG, droop=2.2, lift=.05, flow=(0, 0, -1), part='roots'); c.cards('card_reed', scatter(c, 1.9, 44, .0), (0, 0, 1), (.15, 1.0), 'root', (.44, .43, .27), .5, 2, .3); return c.finish()

def old_long_jaw():
    c = Creature('swamp-old-long-jaw', 4.0, 12600, seed=48); t = (.31, .31, .24); J = serpent(c, 3.85, coils=1.35, r=.085, rise=.88, n=22, mat='scales', tint=t, d=('rib', .012, 5), length=2.7); q = J['body']; P = J['pts']; h = J['head']; rr = J['rr']; m = len(P)
    for i in range(m - 1):
        for f in (.0, .5): p = lerp(P[i], P[i + 1], f); r = rr[i] * (1 - f) + rr[i + 1] * f; d = unit(P[i + 1] - P[i]); up = V(0, 0, 1) - d * d[2]; up = unit(up if np.linalg.norm(up) > .3 else V(0, 1, 0)); up = V(0, 1, .2) if i > m * .62 else up; [q.cap(p + up * r * .8 + x * V(1, 0, 0) * r * .35, p + up * r * 1.45 - d * r * .35 + x * V(1, 0, 0) * r * .4, r * .30, r * .06, f'b{i}', tint=np.array(t) * .85, k=.03) for x in (-1, 1)]
    q.chain([p + (V(0, -1, -.1) if i > m * .62 else V(0, 0, -1)) * rr[i] * .28 for i, p in enumerate(P)], rr * .86, [f'b{i}' for i in range(m - 1)], tint=(.44, .41, .31), d=('rib', .016, 5)); T = skull(c, 'croc', h + V(0, .16, .16), h + V(.10, -1.42, -.16), gape=17, tint=(.66, .60, .47), eyes=(.70, .66, .42), tris=.5); q.cap(h + V(0, .02, 0), h + V(0, .10, .12), rr[-1], .15, 'head', tint=t, d=('lump', .02, 9)); s = c.parts[-1]
    for x in (1, -1):
        for i in range(12): y = .34 + i * .052; s.cap(T(x * (.10 - .045 * i / 12), y, -.05), T(x * (.115 - .045 * i / 12), y, -.115 - .035 * (i % 4 == 1)), .022, .004, 'head', tint=(.58, .50, .36), k=.006)
    c.fur('card_moss', [f'b{i}' for i in range(8, 22)] + ['head'], 230, (.18, .75), tint=ALG, droop=2.2, lift=.12, part='body'); c.fur('card_moss', ['head'], 18, (.12, .7), tint=ALG, droop=2.4, lift=.1, part='skull'); c.fur('card_grass', [f'b{i}' for i in range(2, 14)], 60, (.14, .32), tint=(.40, .45, .27), droop=1.4, lift=.5, part='body'); c.anim('near', 4.8, lambda p: {'head': (6 * hold(p), 0, 9 * hold(p))}); return c.finish()

def the_deep_thing():
    c = Creature('swamp-the-deep-thing', 6.0, 12600, seed=49); c.kind = 'thing'; t = (.17, .18, .18); q = c.part('body', 'wetskin', .042, 1, k=.45); o = dict(tint=t, d=('lump', .09, 1.6)); c.bone('low', (0, 1.2, .5), (0, .8, 2.5)); c.bone('mid', (0, .8, 2.5), (0, .1, 4.6), 'low'); c.bone('head', (0, -.1, 4.7), (0, -1.1, 4.5), 'mid')
    q.ell((0, 1.3, .8), (2.3, 2.1, 1.9), 'low', **o); q.ell((.1, .95, 2.6), (1.85, 1.6, 1.9), 'low', **o); q.ell((-.05, .55, 4.3), (1.65, 1.25, 1.55), 'mid', **o); q.ell((.12, -.55, 4.35), (.80, .95, .72), 'head', rot=(22, 0, 0), **{**o, 'd': ('lump', .05, 3)}); q.ell((.14, -.95, 3.95), (.60, .55, .46), 'head', **{**o, 'k': .25})
    for i in range(11): p = V(.02 * math.sin(i), [1.1, 1.5, 1.85, 2.15, 2.4, 2.6, 2.8, 3.0, 3.2, 3.3, 3.4][i] - .15, [5.75, 5.45, 5.0, 4.5, 4.0, 3.5, 3.0, 2.5, 2.0, 1.5, 1.0][i]); q.ell(p, (.16, .22, .28), 'mid' if i < 4 else 'low', tint=t, k=.2)
    q.chain([V(.14 + math.cos(a) * .62, -1.0 + math.sin(a) * .52, 3.93 - .10 * abs(math.cos(a)) ** 2) for a in np.linspace(-2.9, -.25, 12)], [.028, .028], 'head', carve=True, mat='black', k=.03); g = c.rng
    for i, (x, z, s) in enumerate([(.36, .24, .062), (-.30, .28, .066), (.56, .10, .042), (-.52, .08, .046), (.16, .44, .036), (-.12, .47, .040), (.70, .34, .030), (-.62, .40, .034), (.44, .50, .026)]): d = V(x, -math.sqrt(max(.05, 1 - (x / .85) ** 2 - (z / .8) ** 2)) * .93, z); p = V(.12, -.55, 4.35) + d; q.ell(p, s * 1.7, 'head', tint=t, k=.06); q.ell(p + unit(d) * s * 1.2, s * 1.05, 'head', carve=True, k=.02); c.eye(p + unit(d) * s * .85, s * 1.0, 'head', (.90, .92, .90))
    for x, s, A in ((1, 'L', [V(1.25, .2, 4.55), V(2.35, -.35, 3.3), V(1.95, -1.55, 1.55), V(1.65, -2.05, .25)]), (-1, 'R', [V(-1.25, .2, 4.65), V(-2.55, .05, 3.6), V(-2.6, -1.0, 1.7), V(-2.25, -1.75, .22)])):
        c.bone('arm.' + s, A[0], A[1], 'mid'); c.bone('fore.' + s, A[1], A[3], 'arm.' + s); q.chain(A, [.52, .30, .24, .17], ['arm.' + s, 'fore.' + s], **{**o, 'k': .3, 'd': ('lump', .05, 3)}); c.bone('hand.' + s, A[3], A[3] + V(0, -.6, -.1), 'fore.' + s); q.ell(A[3] + V(0, -.12, -.03), (.30, .34, .17), 'hand.' + s, tint=t, k=.12)
        for i in range(5): a = -.75 + .37 * i; L = [.75, 1.05, 1.2, 1.1, .8][i]; q.chain([A[3] + V(math.sin(a) * .2, -.2, 0), A[3] + V(math.sin(a) * .5 * L, -.2 - math.cos(a) * .45 * L, .16), A[3] + V(math.sin(a) * .85 * L, -.2 - math.cos(a) * .85 * L, .0), A[3] + V(math.sin(a) * 1.05 * L, -.2 - math.cos(a) * 1.1 * L, -.20)], [.12, .085, .065, .015], 'hand.' + s, tint=t, k=.06)
    q.ell((0, .7, -.10), (3.3, 3.2, .22), mat='mud', tint=MUD, d=('lump', .12, 2), k=.25); c.fur('card_moss', ['low', 'mid', 'arm.L', 'arm.R'], 420, (.32, 1.1), tint=(.38, .44, .28), droop=2.2, lift=.08, flow=(0, 0, -1), where=lambda p: (noise(p, .9, 4) > .08) & (p[:, 2] > .8)); c.cards('card_reed', scatter(c, 2.8, 60, .0) + V(0, .6, 0), (0, 0, 1), (.2, 1.3), 'root', (.42, .42, .27), .4, 2, .25)
    br = lambda p: {'low': ((0, 0, 0), (0, 0, .05 * S_(p))), 'mid': ((1.2 * S_(p), .8 * S_(p, 1, .3), 0), (0, 0, .06 * S_(p, 1, -.1))), 'head': (2 * S_(p, 1, .2), 3 * S_(p, 1, .4), 4 * S_(p)), 'hand.L': (-5 * rise(p), 0, 0), 'fore.R': (1.5 * S_(p), 0, 0)}
    c.anim('idle', 6, br, False); c.anim('near', 5, lambda p: {**br(p), 'mid': (7 * hold(p), 0, 3 * hold(p)), 'head': (9 * hold(p), 15 * hold(p), 6 * hold(p)), 'arm.L': (-9 * hold(p), 0, 0), 'arm.R': (-5 * hold(p), 0, 0)}, False); return c.finish()

def your_reflection():
    c = Creature('swamp-your-reflection', 3.0, 14000, seed=50); J = biped(c, 3.0, arm=1.06, finger=1.35, spread=9, elbow=14, asym=.03); F = lambda p: np.asarray(p) * V(-1, 1, -1) + V(0, 0, 3.02); 
    for k in list(J):
        if isinstance(J[k], np.ndarray) and J[k].shape == (3,): J[k] = J[k]
    human(c, thin=.82, mat='wetskin', tint=(.23, .23, .21), tris=9000, face='gaunt', mouth=.12, eyetint=(.80, .82, .75)); h = J['head']; T = J['top']
    for m in c.meshes: m['v'] = F(m['v']); m['n'] = m['n'] * V(-1, 1, -1)
    for b in c.bones.values(): b['h'] = F(b['h']); b['t'] = F(b['t'])
    c.bones['root'] = dict(h=V(0, 0, 0), t=V(0, 0, .1), p=None); T = F(T); h = F(h); c.kind = 'thing'; c.J = {}
    q = c.part('pool', 'wetskin', .018, .5, k=.05); q.ell((0, 0, -.045), (1.15, .95, .10), tint=(.15, .16, .15), d=('lump', .035, 3)); q.ell((0, 0, -.03), (.40, .38, .10), tint=(.15, .16, .15), k=.1); r = c.rng
    for i in range(9): a = r.random() * 6.283; p = V(math.cos(a) * r.uniform(.5, 1.1), math.sin(a) * r.uniform(.4, .9), .03); q.ell(p, (.10, .08, .03), mat='mud', tint=MUD, k=.04)
    c.fur('card_hair', ['head'], 130, (.09, .40), where=lambda p: (p[:, 1] > h[1] - .075) & (p[:, 2] < h[2] - .12) | (p[:, 2] < T[2] + .06), tint=(.12, .11, .10), droop=.9, lift=.4, flow=(0, .4, -1), part='human'); c.fur('card_moss', ['shin.L', 'foot.L', 'foot.R', 'fore.R', 'hand.L', 'hips', 'chest', 'arm.L'], 70, (.09, .50), tint=ALG, droop=2.4, lift=.06, flow=(0, 0, -1), part='human'); c.cards('card_grass', scatter(c, 1.1, 40, .0), (0, 0, 1), (.13, .32), 'root', (.40, .43, .26), .6, 2, .4)
    c.anim('idle', 6, lambda p: {'hips': ((1.2 * S_(p), 1.5 * S_(p, 1, .25), 5 * S_(p)), (0, 0, .02 * S_(p, 2))), 'chest': (1.2 * S_(p, 2), 0, 0), 'head': (0, 0, 8 * twitch(p, .6, .04)), 'arm.L': (2 * S_(p, 1, .1), 0, 0), 'arm.R': (2 * S_(p, 1, .4), 0, 0), **{f'f{i}.{s}': (10 * twitch(p, .3 + .06 * i, .03), 0, 0) for i in range(5) for s in 'LR'}}, False); c.anim('near', 4.5, lambda p: {'hips': (0, 0, 16 * hold(p)), 'chest': (-5 * hold(p), 0, 6 * hold(p)), 'neck': (-9 * hold(p), 0, 0), 'head': (-8 * hold(p), 0, 14 * hold(p)), 'arm.L': (30 * hold(p), 0, 0), 'fore.L': (22 * hold(p), 0, 0)}, False); return c.finish()

LIST = [mud_crawler, drowned_reeds, leech_thing, eyeless_heron, bog_hand, rot_toad, root_crab, swamp_lantern, snapper, mosquito_mother, slime_face, sunken_doll,
    reed_man, bog_mummy, gator_ghost, the_drowned_bride, eel_knot, marsh_hag, moss_ape, heron_priest, the_undertow, catfish_elder, mangrove_walker, skull_barge, boiling_eyes, the_bog_king, lady_of_the_mire, old_long_jaw, the_deep_thing, your_reflection]
