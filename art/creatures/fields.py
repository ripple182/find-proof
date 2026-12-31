from kit import *
ZONE = 'fields'
STRAW, BURLAP, DRAB = (.62, .52, .34), (.50, .43, .32), (.27, .25, .23)

# ---------- shared pieces ----------
def mid(J, t=.5): return lerp(J['head'], J['top'], t)
def coat(c, J, mat='cloth', tint=DRAB, hem=.4, w=1., flare=1., folds=8, depth=.13, ragged=.10, sleeve=1., d=('wrinkle', .02, 6), tris=1., collar=1., sr=1.):
    """Long old garment that follows the bent spine, with sleeves."""
    u = J['u']; n, h, ch, hp = J['neck'], J['hips'], J['chest'], J['hips']; q = c.part('coat', mat, c.height / 135, tris, k=.05 * u)
    zt = n[2]; rows = [(0, n[1] - .01 * u, zt + .06 * u, .075 * u * collar, .085 * u * collar), (0, n[1] + .02 * u, zt - .07 * u, .17 * u * w, .13 * u * w), (0, ch[1] + .01 * u, ch[2], .20 * u * w, .16 * u * w), (0, hp[1], hp[2], .185 * u * w * (1 + (flare - 1) * .4), .165 * u * w), (0, .01, lerp(hp, (0, 0, hem), .55)[2], .22 * u * w * flare, .20 * u * w * flare), (0, .02, hem, .25 * u * w * flare, .23 * u * w * flare)]
    q.robe(rows, ['neck', 'chest', 'spine', 'hips', 'hips'], folds=folds, depth=depth, ragged=ragged, tint=tint, d=d)
    if sleeve:
        for s in 'LR':
            a, f, h = J['arm.' + s], J['fore.' + s], J['hand.' + s]; e = lerp(f, h, sleeve); q.chain([a, lerp(a, f, .5), f, lerp(f, e, .6), e], np.array([.082, .07, .060, .056, .066]) * u * w ** .5 * sr, ['arm.' + s, 'arm.' + s, 'fore.' + s, 'fore.' + s], tint=tint, d=d)
            q.cap(lerp(f, e, .9), e + (h - f) * .06, .044 * u * sr, .046 * u * sr, 'fore.' + s, carve=True, mat='black', k=.008 * u)
    return q
def trousers(c, q, J, tint, r=1., mat=None, shoe=(.16, .13, .11), shoemat='leather', d=('wrinkle', .022, 6)):
    u = J['u']
    for s in 'LR':
        t, k, f, o = J['thigh.' + s], J['shin.' + s], J['foot.' + s], J['toe.' + s]
        q.chain([t, k, f + V(0, 0, .03 * u)], np.array([.092, .068, .070]) * u * r, ['thigh.' + s, 'shin.' + s], mat=mat, tint=tint, d=d)
        q.cap(f + V(0, .025 * u, -.03 * u), o + V(0, .0, .018 * u), .050 * u, .040 * u, 'foot.' + s, mat=shoemat, tint=shoe, k=.015 * u, d=('crack', .006, 9))
def hood(q, J, tint, size=1., point=0., d=('wrinkle', .015, 7), mat=None, deep=1.):
    u = J['u'] * size; m = mid(J, .5); n = J['neck']; o = dict(bone='head', tint=tint, d=d, mat=mat)
    q.ell(m + V(0, .015, .01) * u, V(.115, .135, .155) * u, k=.05 * u, **o); q.cap(m + V(0, .03, -.08) * u, n + V(0, .02, -.02) * u, .11 * u, .13 * u, 'neck', tint=tint, d=d, mat=mat, k=.06 * u)
    if point: q.chain([m + V(0, .03, .09) * u, m + V(.01, .06, .09 + .13 * point) * u, m + V(.03, .13, .09 + .22 * point) * u], [.09 * u, .05 * u, .015 * u], 'head', tint=tint, d=d, mat=mat, k=.05 * u)
    q.ell(m + V(.004, -.115, -.025) * u, V(.074, .115 * deep, .112) * u, 'head', carve=True, mat='black', k=.018 * u); q.c.part('void', 'black', .02, .05).ell(m + V(.004, -.02, -.025) * u, V(.088, .05, .125) * u, 'head', tint=(.02, .02, .02))
def sackhead(c, q, J, tint, size=1., mat='sack', eyes=None, mouth=True, tilt=0.):
    """Stuffed sack for a head: sagging, tied at the neck, sewn mouth, two worn holes."""
    u = J['u'] * size; m = mid(J, .52); o = dict(tint=tint, mat=mat, d=('wrinkle', .016, 6)); X = lambda x, y, z: m + rotm((0, tilt, 0)) @ (V(x, y, z) * u)
    q.ell(X(0, 0, .02), V(.108, .118, .135) * u, 'head', k=.05 * u, **o); q.ell(X(.03, -.02, -.07), V(.092, .10, .075) * u, 'head', k=.05 * u, **o); q.chain([X(-.01, .01, .13), X(-.035, .035, .165), X(-.10, .06, .165)], [.055 * u, .022 * u, .035 * u], 'head', k=.03 * u, **o)
    q.cap(J['neck'] + V(0, 0, -.01) * u, J['head'] + V(0, 0, .02) * u, .06 * u, .055 * u, 'neck', k=.03 * u, **o)
    for i in range(9): a = i * .7; q.cap(J['head'] + V(math.cos(a) * .058, math.sin(a) * .058, .0) * u, J['head'] + V(math.cos(a + .7) * .058, math.sin(a + .7) * .058, .003 * (i % 3)) * u, .011 * u, bone='neck', tint=(.36, .29, .19), mat=mat, k=.004 * u)
    for x, z, r in ((-.043, .035, .021), (.046, .026, .027)): q.ell(X(x, -.108, z), V(r, .04, r * .8) * u, 'head', carve=True, mat='black', k=.012 * u)
    if eyes: c.eye(X(-.043, -.080, .035), .009 * u, 'head', eyes); c.eye(X(.046, -.078, .026), .009 * u, 'head', eyes)
    if mouth:
        P = [X(x, -.118 + 5 * x * x, -.052 + .3 * abs(x + .01) - .15 * x) for x in np.linspace(-.066, .072, 7)]; q.chain(P, [.007 * u] * 7, 'head', carve=True, mat='black', k=.006 * u)
        for i, p in enumerate(P): s = .018 + .008 * (i % 2); q.cap(p + V(-.004, -.004, s) * u, p + V(.004, -.004, -s) * u, .0042 * u, bone='head', mat='black', tint=(.2, .16, .12), k=.002 * u)
def strawhands(c, q, J, r=1., tint=STRAW, mat='straw'):
    u = J['u']
    for s in 'LR':
        q.cap(lerp(J['fore.' + s], J['hand.' + s], .8), J['palm.' + s], .034 * u * r, .040 * u * r, 'hand.' + s, mat=mat, tint=tint, k=.02 * u, d=('twist', .008, 14))
        for i in range(5): b, t = J[f'f{i}.{s}'], J[f't{i}.{s}']; q.chain([J['palm.' + s], b, lerp(b, t, .55), t], np.array([.018, .015, .012, .005]) * u * r, ['hand.' + s, f'f{i}.{s}', f'f{i}.{s}'], mat=mat, tint=tint, k=.006 * u, d=('twist', .004, 16))
def hat(q, m, u, bone, tint, mat='leather', brim=.26, rot=(8, 6, 0)):
    d = ('wrinkle', .012, 7); R = rotm(rot); q.ell(m, V(brim, brim * 1.05, .034) * u, bone, rot=rot, mat=mat, tint=tint, k=.015 * u, d=('lump', .018 * u, 4 / u)); q.cap(m + R @ V(0, 0, .02) * u, m + R @ V(.015, .02, .13) * u, .118 * u, .088 * u, bone, mat=mat, tint=tint, k=.02 * u, d=d); q.ell(m + R @ V(.01, .01, .235) * u, V(.03, .08, .035) * u, bone, rot=rot, carve=True, k=.03 * u)
def crow(c, q, at, yaw, s, bb, hb, cards=True, head=0., legs=True, tint=(.13, .13, .15), pitch=0., eye=True):
    """A real crow standing on `at`, looking along yaw (degrees from -Y); hb None = same bone."""
    hb = hb or bb; at = np.asarray(at, 'f8'); a = math.radians(yaw); F = V(math.sin(a), -math.cos(a), 0); S = V(math.cos(a), math.sin(a), 0); cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    P = lambda f, l, h: at + s * (F * (f * cp - (h - .3) * sp) + S * l + V(0, 0, .3 + (h - .3) * cp + f * sp)); o = dict(tint=tint, k=.05 * s)
    q.cap(P(-.24, 0, .22), P(.10, 0, .33), .075 * s, .125 * s, bb, **o); a2 = math.radians(head); G = F * math.cos(a2) + S * math.sin(a2); hd = P(.21, 0, .52); q.cap(P(.12, 0, .38), hd, .095 * s, .072 * s, bb, **o)
    q.ell(hd + G * .02 * s, V(.078, .078, .07) * s, hb, **o); q.chain([hd + G * .06 * s, hd + G * .17 * s + V(0, 0, -.004) * s, hd + G * .255 * s + V(0, 0, -.035) * s], np.array([.036, .027, .005]) * s, hb, tint=(.10, .10, .11), k=.012 * s)
    T = np.cross(V(0, 0, 1), G)
    if eye:
        for x in (1, -1): c.eye(hd + G * .055 * s + T * x * .062 * s + V(0, 0, .018) * s, .013 * s, hb, (.55, .5, .42))
    if legs:
        for x in (1, -1): q.cap(P(-.02, x * .05, .22), P(.03, x * .06, .01), .02 * s, .009 * s, bb, k=.01 * s, tint=(.12, .11, .11)); q.cap(P(.03, x * .06, .01), P(.13, x * .07, .005), .009 * s, .004 * s, bb, k=.005 * s, tint=(.12, .11, .11))
    if cards:
        at_, di = [], []
        for x in (1, -1):
            for i in range(4): at_.append(P(.12 - .07 * i, x * (.118 - .008 * i), .37 - .035 * i)); di.append(P(-.5, x * .02, .02) - P(.1, x * .10, .36))
        for x in (-.03, .03): at_.append(P(-.22, x, .24)); di.append(P(-.6, x * 1.5, .06) - P(-.22, x, .24))
        c.cards('card_feather', np.array(at_), np.array([unit(v) for v in di]), (.13 * s, .40 * s), bb, np.array(tint) * 1.5, .1, 1, .08, S if len(at_) < 1 else None)

# ---------- common ----------
def torn_scarecrow():
    c = Creature('fields-torn-scarecrow', 3.4, 7000, seed=21, near='tilt')
    J = biped(c, 3.35, arm=1.18, hunch=16, spread=26, elbow=16, finger=1.7, head=1.05, asym=.09, shoulder=1.05, neck=1.2)
    q = coat(c, J, 'cloth', (.33, .29, .24), hem=1.25, w=.92, flare=1.12, folds=6, depth=.2, ragged=.32, sleeve=.72); trousers(c, q, J, (.29, .29, .30), r=.72, shoe=STRAW, shoemat='straw')
    h = c.part('head', 'sack', .024, .75, k=.03); sackhead(c, h, J, (.60, .51, .38), 1.12, tilt=9); strawhands(c, h, J, .9)
    for s in 'LR': c.cards('card_straw', np.tile(lerp(J['fore.' + s], J['hand.' + s], .66), (12, 1)) + c.rng.normal(0, .03, (12, 3)), unit(J['hand.' + s] - J['fore.' + s]) + V(0, 0, -.2), (.12, .40), 'fore.' + s, STRAW, .4, 2, .5); c.cards('card_straw', np.tile(J['foot.' + s] + V(0, 0, .22), (10, 1)) + c.rng.normal(0, .03, (10, 3)), (0, -.15, -1), (.13, .30), 'shin.' + s, STRAW, .3, 1, .5)
    c.cards('card_straw', np.tile(J['neck'] + V(0, -.12, .02), (16, 1)) + c.rng.normal(0, .07, (16, 3)), (0, -.8, -.5), (.13, .38), 'neck', STRAW, .9, 2, .7); c.fur('card_rag', ['hips', 'spine', 'fore.L', 'fore.R', 'chest'], 34, (.24, .42), tint=(.36, .31, .25), droop=1., lift=.35, flow=(0, 0, -1), part='coat')
    return c.finish()

def corn_lurker():
    c = Creature('fields-corn-lurker', 3.2, 7000, seed=22, near='lean'); J = biped(c, 3.05, arm=1.28, leg=1.08, hunch=26, finger=1.9, spread=12, elbow=26, knee=10, head=1.05, shoulder=.85, asym=.1); u = J['u']
    q = c.part('stalk', 'straw', .021, k=.025); T = (.50, .46, .27); d = ('twist', .012, 9)
    for j in range(3):
        a = j * 2.1; o = V(math.cos(a) * .045, math.sin(a) * .04, 0) * u; q.chain([J['hips'] + o, J['spine'] + o * 1.4, J['chest'] + o * 2., J['neck'] + o, J['head']], np.array([.045, .04, .045, .035, .03]) * u, ['hips', 'spine', 'chest', 'neck'], tint=T, d=d)
    for s in 'LR':
        q.chain([J['neck'], J['arm.' + s], J['fore.' + s], J['hand.' + s], J['palm.' + s]], np.array([.035, .034, .028, .022, .024]) * u, ['clav.' + s, 'arm.' + s, 'fore.' + s, 'hand.' + s], tint=T, d=d); q.chain([J['hips'], J['thigh.' + s], J['shin.' + s], J['foot.' + s], J['toe.' + s]], np.array([.05, .046, .036, .032, .02]) * u, ['hips', 'thigh.' + s, 'shin.' + s, 'foot.' + s], tint=T, d=d)
        for k in ('fore.', 'shin.', 'hand.'): q.ell(J[k + s], V(.044, .044, .03) * u, k + s, tint=(.42, .36, .22), k=.02)
        for i in range(5): b, t = J[f'f{i}.{s}'], J[f't{i}.{s}']; q.chain([J['palm.' + s], b, t], np.array([.014, .011, .003]) * u, ['hand.' + s, f'f{i}.{s}'], tint=T, k=.01)
        for i in range(5): f = c.rng.uniform(-.05, .3, 1)[0]; a = J['foot.' + s]; q.cap(a, a + V(c.rng.normal(0, .15), c.rng.normal(-.05, .16), -.12), .025, .006, 'foot.' + s, tint=(.4, .34, .24), k=.02)
    m = mid(J, .45); q.ell(m, V(.075, .085, .15) * u, 'head', tint=(.42, .37, .22), d=('twist', .02, 9), k=.03); q.ell(m + V(0, -.085, .0) * u, V(.036, .05, .085) * u, 'head', carve=True, mat='black', k=.02)
    for x in (1, -1): c.eye(m + V(x * .018, -.048, .03) * u, .0085 * u, 'head', (.7, .62, .4))
    c.fur('card_corn', ['chest', 'spine', 'hips', 'clav.L', 'clav.R', 'neck'], 120, (.13, .62), tint=(.60, .54, .32), droop=1.2, lift=.5, flow=(0, 0, -1), seg=3); c.fur('card_corn', ['arm.L', 'arm.R', 'fore.L', 'fore.R', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R'], 110, (.11, .48), tint=(.55, .50, .30), droop=1.1, lift=.6, flow=(0, 0, -1), seg=2)
    c.cards('card_corn', np.tile(m + V(0, .02, .10) * u, (22, 1)) + c.rng.normal(0, .045, (22, 3)), (0, .15, 1), (.12, .55), 'head', (.60, .52, .30), .9, 3, .75); return c.finish()

def crow_heap():
    c = Creature('fields-crow-heap', 1.4, 7000, seed=23); J = thing(c, 1.1); q = c.part('crows', 'feather', .017, 1., k=.03); b = c.part('bale', 'straw', .03, .2, k=.08)
    b.box((0, .05, .28), (.62, .42, .27), .08, 's0', rot=(0, 3, 12), tint=(.50, .42, .28), d=('lump', .06, 5)); b.ell((.1, .1, .5), (.42, .36, .22), 's0', mat='sack', tint=(.33, .28, .21), d=('wrinkle', .03, 5))
    A = [(0, .0, .70, 5, 0), (.42, -.05, .53, 60, -50), (-.44, .02, .52, -70, 60), (.12, -.34, .50, -15, 18), (-.24, -.30, .52, 30, -35), (.38, .34, .52, 150, -120), (-.20, .36, .62, 200, 150), (.80, -.42, 0, 40, -45), (-.86, -.30, 0, -30, 35), (.20, -.74, 0, -55, 55), (-.42, -.72, 0, 15, -12), (.95, .25, 0, 100, -90)]
    B = []
    for i, (x, y, z, yaw, h) in enumerate(A): n = f'k{i}'; c.bone(n, (x, y, z + .4), (x, y, z + .5), 's0' if z else 'root'); B.append(n); crow(c, q, (x, y, z), yaw, .80 + .12 * (i % 3), 's0' if z else 'root', n, head=h * .3)
    c.anim('near', 4.5, lambda p: {n: (0, 0, -A[i][4] * .6 * hold(p, .12 + .03 * (i % 4), .85)) for i, n in enumerate(B)}); c.anim('idle', 5., lambda p: {n: (8 * twitch(p, .1 + .07 * i, .02), 0, 26 * twitch(p, (.3 + .13 * i) % .9 + .05, .035) - 18 * twitch(p, (.7 + .17 * i) % .9 + .05, .03)) for i, n in enumerate(B)})
    c.cards('card_straw', scatter(c, 1., 24, .03), (0, -.3, .3), (.16, .3), 'root', STRAW, .5, 1, .9); return c.finish()

def sack_rat():
    c = Creature('fields-sack-rat', 1.0, 8500, seed=24); t = (.298, .254, .219); s = (.525, .403, .350); J = quadruped(c, .54, length=1.95, legs=.36, neck=.20, neckup=4, headlen=.62, tail=2.6, tailup=-14, girth=1.5, thin=1.0, crouch=.15, foot='hand', mat='fur', tint=t, ribs=.35, k=.07); q = c.parts[0]; H = J['hips']; C = J['chest']
    q.ell(lerp(H, C, .30) + V(0, 0, .05), (.15, .30, .17), 'hips', tint=t, k=.12, d=('lump', .03, 7)); q.ell(lerp(H, C, .55) + V(0, 0, -.06), (.15, .28, .13), 'spine', tint=t, k=.1, d=('lump', .03, 8))
    T = beasthead(c, 'fox', J['head'], J['nose'], q, tint=(.333, .280, .245), ears=1.15, earlen=.6, eyes=(.35, .32, .28), eyesize=.9, gape=9); L = c.J['skL']; tl = [c.bones[f'tail{i}'] for i in range(3)]; q.chain([tl[0]['h'], tl[1]['h'], tl[2]['h'], tl[2]['t']], [.045, .032, .022, .008], ['tail0', 'tail1', 'tail2'], mat='skin', tint=s, d=('rib', .005, 22), k=.02)
    for x in (1, -1): q.chain([T(x * .012, .96, -.05), T(x * .012, .985, -.10), T(x * .012, .96, -.15)], [.012 * L, .011 * L, .005 * L], 'head', mat='skin', tint=(.735, .560, .298), k=.003)
    c.fur('card_hair', ['head'], 16, (.02, .24), where=lambda p: p[:, 1] < lerp(J['head'], J['nose'], .75)[1], tint=(0.66, 0.61, 0.53), lift=.9, flow=(0, .3, 0), seg=1)
    c.fur('card_fur', ['spine', 'chest', 'hips', 'neck', 'neck2', 'fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R'], 1500, (.032, .062), where=lambda p: noise(p, 5, 3) > -.42, tint=(0.53, 0.46, 0.39), lift=.28, droop=.5, flow=(0, 1, -.55), seg=1); c.fur('card_fur', ['head'], 240, (.018, .028), where=lambda p: p[:, 1] > lerp(J['head'], J['nose'], .62)[1], tint=(0.51, 0.43, 0.38), lift=.2, flow=(0, 1, -.3), seg=1); return c.finish()

def black_goat():
    c = Creature('fields-black-goat', 2.0, 7000, seed=25); t = (.17, .155, .15); J = quadruped(c, 1.28, length=1.05, legs=.62, neck=.42, neckup=58, headlen=.36, tail=.16, tailup=20, thin=.86, foot='hoof', tint=t, ribs=.6); q = c.parts[0]; T = beasthead(c, 'goat', J['head'], J['nose'], q, tint=(.19, .17, .16), ears=1., eyes=(.75, .62, .32))
    h = c.part('horns', 'bone', .012, .35, k=.01)
    for x in (1, -1):
        P = [T(x * .06, .22, .10)]; d = unit(V(x * .22, .05, 1)); n = 9 if x > 0 else 8
        for i in range(n): P.append(P[-1] + d * .115); d = unit(d + V(x * .11, .20, -.10))
        h.chain(P, np.linspace(.046, .010, len(P)), 'head', tint=(.34, .29, .24), d=('rib', .008, 26))
    c.fur('card_fur', ['spine', 'hips', 'chest', 'neck', 'neck2'], 520, (.09, .22), tint=(.20, .18, .175), flow=(0, .5, -1), lift=.16, droop=.8); c.fur('card_fur', ['fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R'], 130, (.08, .16), tint=(.18, .165, .16), flow=(0, .2, -1), lift=.16)
    c.cards('card_hair', np.tile(T(0, .72, -.12), (12, 1)) + c.rng.normal(0, .012, (12, 3)), (0, -.1, -1), (.07, .34), 'head', (.24, .21, .19), .3, 2, .25); return c.finish()

def rotten_pumpkin():
    c = Creature('fields-rotten-pumpkin', 1.1, 8000, seed=26); J = thing(c, 1.0, 2); q = c.part('rind', 'skin', .0125, k=.03); W = np.array((.50, .36, .17)); g = c.rng
    for i in range(14):
        a = 6.283 * i / 14 + .1; R = V(math.cos(a), math.sin(a), 0); sag = .84 + .16 * math.sin(a + 2.4) + g.uniform(-.05, .05); rot = g.random(); q.ell(R * .33 + V(.03, 0, .38 * sag), (.20, .20, .385 * sag), 's0', tint=W * (.55 + .6 * rot) + V(0, .015, .015) * (1 - rot), d=('wrinkle', .016, 6 + 3 * rot), k=.010)
    q.ell((.12, .04, .84), (.22, .20, .12), 's0', carve=True, k=.09); q.ell((0, 0, .38), (.38, .38, .27), 's0', carve=True, mat='black', k=.02)
    for x, z, r, w, h in ((-.20, .50, 30, .085, .06), (.20, .43, -16, .12, .05)): q.ell((x, -.50, z), (w, .26, h), 's0', rot=(0, r, 0), carve=True, mat='black', k=.035); q.ell((x * 1.25, -.50, z - .06), (w * .5, .24, h * .7), 's0', carve=True, mat='black', k=.04)
    
    for x, z, w, h, r in ((-.24, .24, .09, .055, 24), (-.10, .20, .11, .065, -6), (.06, .17, .11, .075, 10), (.22, .20, .10, .055, -22), (.32, .26, .06, .035, -30)): q.ell((x, -.50, z), (w, .28, h), 's0', rot=(0, r, 0), carve=True, mat='black', k=.03)
    for x, z, h in ((-.12, .27, -.06), (.17, .22, -.07)): q.cap((x, -.50, z), (x + .015, -.51, z + h), .026, .010, 's0', tint=(.290, .174, .102), k=.012)
    for i in range(16): a = g.uniform(3.3, 6.1); z = g.uniform(.08, .66); r = .50 - .5 * abs(z - .36); q.ell((math.cos(a) * r, math.sin(a) * r, z), g.uniform(.03, .075), 's0', tint=(.435, .450, .377) if i % 3 else (.145, .116, .087), k=.05, d=('lump', .02, 16))
    c.eye((.0, .0, .28), .045, 's0', (.8, .26, .06)); v = c.part('vine', 'wood', .016, .3, k=.02); v.chain([(-.10, .10, .56), (-.09, .06, .72), (-.14, .02, .83), (-.22, .0, .87)], [.08, .05, .040, .05], 's0', tint=(.34, .31, .22), d=('twist', .012, 12)); c.part('void', 'black', .03, .06).ell((0, .20, .36), (.34, .14, .24), 's0', tint=(.02, .02, .02)); roots(c, v, 7, .7, 1.0, .024, z=.08, mat='wood', tint=(.392, .348, .232), d=('twist', .006, 14)); q.ell((0, 0, -.05), (.60, .56, .09), 'root', mat='wood', tint=(.24, .20, .15), d=('lump', .06, 6))
    c.cards('card_leaf', scatter(c, .85, 44, .04), (0, -.2, .3), (.15, .19), 'root', (.392, .334, .217), .8, 2, .9); c.fur('card_moss', ['s0'], 150, (.045, .06), where=lambda p: noise(p, 4, 5) > .12, tint=(.435, .450, .362), droop=1., lift=.2, seg=1); return c.finish()

def straw_hand():
    c = Creature('fields-straw-hand', 1.8, 7000, seed=27); q = c.part('hand', 'straw', .0125, k=.03); tp = hand_shape(c, q, (0, .05, .40), 1.18, fingers=4, open_=.5, r=.066, strands=4, tint=(.60, .50, .32), d=('twist', .010, 15), wob=.06)
    for i in range(7): a = i * .9; q.chain([V(math.cos(a) * .33, math.sin(a) * .31, -.03), V(math.cos(a + .3) * .17, math.sin(a + .3) * .15 + .02, .26), V(math.cos(a + .6) * .15, math.sin(a + .6) * .11 + .05, .58)], [.10, .09, .07], ['root', 'palm'], tint=(.54, .45, .29), d=('twist', .012, 13))
    def ring(a, b, t, r, bone, th=.013, turns=3):
        ax = unit(np.asarray(b) - a); X = unit(np.cross(ax, V(0, 1, .1))); Y = np.cross(ax, X); ce = lerp(a, b, t); P = [ce + (X * math.cos(k * .8) + Y * math.sin(k * .8)) * r + ax * (k / 8 - turns / 2) * th * 2.4 for k in range(8 * turns)]; q.chain(P, [th] * len(P), bone, mat='sack', tint=(.27, .20, .13), k=.004)
    ring(V(0, .05, .3), V(0, .05, .5), .3, .205, 'palm', .02, 3)
    for i, t in enumerate(tp): ring(t[0], t[1], .55, .082, f'g{i}0', .012, 2); ring(t[1], t[2], .6, .062, f'g{i}1', .010, 2)
    c.fur('card_straw', None, 330, (.10, .26), tint=(.70, .59, .38), droop=.35, lift=.55, flow=(0, .1, .8), seg=1); c.cards('card_straw', scatter(c, .55, 60, .10), (0, 0, .5), (.16, .36), 'root', (.62, .52, .34), .7, 1, 1.); return c.finish()

def gravel_hen():
    c = Creature('fields-gravel-hen', 1.2, 8500, seed=28); t = (.432, .344, .288); J = bird(c, 1.2, lean=60, legs=.38, neck=.28, fat=.88, mat='skin', tint=t, headr=.050); q = J['body']; H = 1.2; h = J['head']; X = lambda x, y, z: h + V(x, y, z) * H
    q.ell(X(0, -.015, .015), V(.034, .055, .040) * H, 'head', tint=(.400, .296, .248), k=.02, d=('wrinkle', .005, 30)); q.chain([X(0, -.055, .012), X(0, -.10, .004), X(0, -.13, -.022)], np.array([.021, .014, .003]) * H, 'head', mat='scales', tint=(.432, .376, .272), k=.01); q.cap(X(0, -.05, -.012), X(0, -.105, -.030), .011 * H, .004 * H, 'head', mat='scales', tint=(.352, .304, .224), k=.004)
    for y, z in ((-.045, .050), (-.02, .058), (.008, .052)): q.cap(X(0, y, .035), X(.026, y + .012, z), .008 * H, .005 * H, 'head', flat=.5, tint=(.336, .176, .144), k=.008)
    for x in (1, -1): q.chain([X(x * .010, -.05, -.02), X(x * .013, -.05, -.055)], np.array([.007, .009]) * H, 'head', tint=(.320, .176, .144), k=.008); q.ell(X(x * .036, -.028, .022), V(.011, .015, .013) * H, 'head', carve=True, k=.008); c.eye(X(x * .029, -.029, .022), .0105 * H, 'head', (.75, .55, .3))
    N, K = J['neck'], h
    for i in range(6): p = lerp(N, K, i / 6 + .05); q.ell(p + V(0, .0, 0), V(.040, .042, .010) * H, 'neck', tint=np.array(t) * (.8 + .1 * (i % 3)), k=.02)
    D = (.320, .272, .232); feathers(c, J, D, .15, rows=2, n=6, ruff=430); c.fur('card_feather', ['neck'], 90, (.03, .075), where=lambda p: p[:, 2] < lerp(N, K, .45)[2], tint=(.384, .320, .264), droop=.4, lift=.4, flow=(0, .4, -1), seg=1); c.fur('card_fur', ['neck', 'head'], 90, (.012, .05), where=lambda p: p[:, 1] > h[1] - .02 * H, tint=(.304, .256, .224), lift=.8, flow=(0, .5, -.3), seg=1)
    tl = J['tail']; n = 13; c.cards('card_feather', np.tile(lerp(J['hips'], tl, .75), (n, 1)) + c.rng.normal(0, .02, (n, 3)), np.array([unit(V((i - 6) * .08, 1, .55 + .12 * (i % 3))) for i in range(n)]), (.07, .36), 'tail0', D, .5, 2, .12, V(1, 0, .2)); return c.finish()

def fence_thing():
    c = Creature('fields-fence-thing', 2.6, 7000, seed=29, near='tilt'); J = biped(c, 2.5, arm=1.55, hunch=52, spread=26, elbow=74, finger=2., neck=1.5, head=1.05, asym=.08, knee=14); u = J['u']; human(c, thin=.60, tint=(.50, .48, .44), tris=4600, face='gaunt', eyetint=(.7, .68, .6), jaw=.5)
    zr = min(J['fore.L'][2], J['fore.R'][2]) - .09; y = lerp(J['fore.L'], J['hand.L'], .30)[1]; f = c.part('fence', 'wood', .020, 1., k=.012); w = dict(tint=(.44, .41, .37), d=('bark', .010, 9))
    f.box((-.98, y + .10, (zr + .25) / 2), (.075, .07, (zr + .30) / 2), .02, rot=(3, -4, 8), **w); f.box((.95, y + .10, zr / 2 + .02), (.07, .075, zr / 2 + .06), .02, rot=(-5, 7, -6), **w)
    f.box((.02, y, zr), (1.32, .035, .075), .012, rot=(4, 1.5, 0), **w); f.box((-.25, y, zr * .56), (1.05, .032, .07), .012, rot=(0, -6, 1), **w); f.box((.72, y - .12, .20), (.55, .03, .065), .012, rot=(20, 27, 6), **w)
    c.cards('card_grass', np.concatenate([scatter(c, .35, 14, 0) + V(-.98, y, 0), scatter(c, .35, 14, 0) + V(.95, y, 0)]), (0, 0, 1), (.26, .48), 'root', (.50, .46, .30), .4, 2, .4)
    c.fur('card_hair', ['head'], 46, (.07, .62), where=lambda p: (p[:, 2] > mid(J, .45)[2]) & (p[:, 1] > J['eyes'][0][1] + .06), tint=(.24, .22, .20), droop=1.6, lift=.2, flow=(0, .2, -1), seg=3); return c.finish()

def pitchfork_post():
    c = Creature('fields-pitchfork-post', 3.0, 7000, seed=30); J = thing(c, 2.75, 3); p = J['pts']; W = dict(tint=(.40, .36, .32), d=('bark', .014, 8)); q = c.part('coat', 'cloth', .022, 1., k=.06); f = c.part('post', 'wood', .018, .6, k=.02); T = (.25, .24, .22)
    f.chain([(0.03, .02, -.05), (-.02, 0, 1.2), (.0, 0, 2.55)], [.085, .075, .06], ['s0', 's1'], **W); f.cap((-.98, .03, 1.98), (.92, 0, 2.16), .045, .038, 's2', **W)
    q.robe([(0, 0, 2.30, .13, .12), (0, .0, 2.14, .36, .17), (0, .0, 1.75, .33, .21), (.02, .02, 1.2, .34, .24), (.03, .03, .62, .42, .30)], ['s2', 's2', 's1', 's1'], folds=6, depth=.18, ragged=.22, tint=T, d=('wrinkle', .025, 5)); q.box((0, -.26, 1.45), (.012, .12, .75), .01, 's1', carve=True, mat='black', k=.04)
    for x, e in ((-1, (-.80, -.02, 1.30)), (1, (.74, -.05, 1.52))): z = 2.0 if x < 0 else 2.13; q.chain([(x * .28, 0, z + .02), (x * .66, 0, z - .03), lerp((x * .66, 0, z), e, .55), e], [.13, .115, .10, .115], 's2', tint=T, d=('wrinkle', .03, 5)); q.cap(lerp((x * .66, 0, z), e, .9), V(*e) - V(0, 0, .14), .075, .08, 's2', carve=True, mat='black', k=.01)
    m = V(.0, -.02, 2.62); q.ell(m + V(0, .02, -.03), (.16, .17, .19), 'head', tint=(.50, .44, .36), d=('wrinkle', .02, 6)); q.ell(m + V(0, -.17, -.06), (.12, .13, .14), 'head', carve=True, mat='black', k=.02); hat(q, m + V(0, 0, .10), 1.75, 'head', (.20, .17, .14), rot=(12, -7, 0), brim=.23)
    f.chain([(-.86, -.20, -.02), (-.80, -.10, 1.3), (-.76, -.02, 2.35)], [.026, .024, .026], 's0', tint=(.46, .40, .32), d=('twist', .004, 12)); f.cap((-.98, -.02, 2.36), (-.54, -.02, 2.36), .016, bone='s0', mat='metal', tint=(.42, .28, .20))
    for x in (-.98, -.835, -.69, -.545): f.chain([(x, -.02, 2.36), (x * 1.0 - .003, -.06, 2.60), (x + .01, -.03, 2.93 - .12 * (x == -.69))], [.015, .013, .004], 's0', mat='metal', tint=(.40, .27, .19), k=.005)
    c.cards('card_grass', scatter(c, .5, 34, 0), (0, 0, 1), (.28, .5), 'root', (.50, .46, .30), .4, 2, .4); c.fur('card_rag', ['s1', 's2'], 26, (.20, .36), tint=T, droop=1., lift=.2, flow=(0, 0, -1), part='coat'); c.anim('near', 4.5, lambda t: {'head': (0, 0, 34 * hold(t))}); return c.finish()

def barn_cat():
    c = Creature('fields-barn-cat', 1.1, 8500, seed=31); t = (.270, .243, .225); J = quadruped(c, .74, length=1.12, legs=.56, neck=.27, neckup=14, headlen=.235, tail=1.0, tailup=-40, thin=.72, crouch=.12, mat='fur', tint=t, ribs=.6, paws=.9); q = c.parts[0]; T = beasthead(c, 'cat', J['head'], J['nose'], q, tint=(.306, .270, .252), ears=1.1, earlen=1.0, eyes=(.95, .9, .62), eyesize=1.1); H, C = J['hips'], J['chest']
    q.chain([H + V(0, .02, .09), lerp(H, C, .35) + V(0, 0, .17), lerp(H, C, .7) + V(0, 0, .15), C + V(0, -.03, .10)], [.05, .045, .045, .05], ['hips', 'spine', 'chest'], tint=t, d=('lump', .018, 16), k=.09)
    c.fur('card_fur', ['spine', 'hips', 'chest', 'neck', 'neck2', 'tail0', 'tail1', 'tail2'], 1150, (.038, .085), where=lambda p: noise(p, 5, 9) > -.38, tint=(0.50, 0.44, 0.40), lift=.36, droop=.4, flow=(0, 1, -.5), seg=1); c.fur('card_fur', ['fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R', 'fleg1.L', 'fleg1.R', 'hleg1.L', 'hleg1.R'], 420, (.028, .055), tint=(0.44, 0.39, 0.37), lift=.2, flow=(0, .3, -1), seg=1); c.fur('card_fur', ['head'], 240, (.020, .036), where=lambda p: p[:, 1] > T(0, .52, 0)[1], tint=(0.47, 0.42, 0.39), lift=.22, flow=(0, 1, .1), seg=1); c.fur('card_fur', ['spine', 'hips'], 120, (.03, .15), where=lambda p: (np.abs(p[:, 0]) < .04) & (p[:, 2] > H[2]), tint=(0.34, 0.30, 0.29), lift=1.1, droop=.2, flow=(0, .6, .5), seg=1)
    c.fur('card_hair', ['head'], 12, (.012, .17), where=lambda p: p[:, 1] < T(0, .8, 0)[1], tint=(0.70, 0.70, 0.70), lift=.9, flow=(0, .3, 0), seg=1); return c.finish()

def locust():
    c = Creature('fields-locust', 1.2, 7000, seed=32); t = (.44, .38, .24); H = .80; J = spider(c, H, legs=4, span=.95, body=.26, thick=.042, mat='scales', tint=t, knee=1.0, abdomen=.9, d=('rib', .008, 18)); q = J['body']; ce = J['chest']; hd = J['head']; ab = J['abdomen']; dk = (.30, .25, .17)
    q.cap(ce + V(0, -.14, .05), ce + V(0, .16, .08), .165, .15, 'chest', tint=t, d=('crack', .006, 12)); h = ce + V(0, -.36, .06); q.ell(h, (.125, .10, .175), 'head', tint=(.40, .34, .21), rot=(14, 0, 0), k=.02)
    for i in range(8): y = .22 + .13 * i; r = .165 - .013 * i; q.ell(ce + V(0, y, .02 - .012 * i), (r * .9, .095, r), 'hips', tint=np.array(t) * (1. if i % 2 else .8), k=.012)
    for x in (1, -1):
        q.ell(h + V(x * .105, -.025, .075), (.045, .055, .075), 'head', mat='wetskin', tint=(.16, .12, .08), k=.006); c.eye(h + V(x * .118, -.05, .085), .034, 'head', (.6, .5, .3)); q.chain([h + V(x * .045, -.08, .13), h + V(x * .12, -.30, .32), h + V(x * .20, -.55, .36)], [.013, .009, .004], 'head', tint=dk, k=.006)
        for k in range(2): q.chain([h + V(x * (.05 + .02 * k), -.07, -.13), h + V(x * (.07 - .02 * k), -.13, -.22), h + V(x * .02, -.14, -.28)], [.02, .015, .008], 'head', tint=dk, k=.008)
        a = ce + V(x * .14, .20, -.02); kn = ce + V(x * .34, .62, .55); ft = V(x * .42, ce[1] + .98, .02); c.bone(f'jump.{"L" if x > 0 else "R"}', a, kn, 'chest'); b = f'jump.{"L" if x > 0 else "R"}'; q.chain([a, lerp(a, kn, .35), lerp(a, kn, .8), kn], [.075, .088, .045, .036], b, tint=t, d=('rib', .008, 20), k=.02); q.chain([kn, lerp(kn, ft, .5), ft, ft + V(x * .02, -.17, 0)], [.03, .022, .02, .008], b, tint=dk, k=.015)
        for i in range(6): p = lerp(kn, ft, .3 + .11 * i); q.cap(p, p + V(0, .055, .012), .010, .003, b, tint=dk, k=.004)
        q.chain([ce + V(x * .07, -.02, .17), ce + V(x * .10, .5, .17), ce + V(x * .07, 1.28, .05)], [.035, .075, .02], 'hips', mat='leaves', tint=(.46, .39, .26), k=.01, d=('rib', .006, 24), flat=.35)
    return c.finish()

# ---------- rare ----------
def the_harvester():
    c = Creature('fields-the-harvester', 3.9, 7000, seed=33, near='lean'); J = biped(c, 3.45, arm=1.34, hunch=22, spread=11, elbow=14, shoulder=1.05, neck=1.1, asym=.06); u = J['u']; q = coat(c, J, 'sack', (.36, .31, .25), hem=.22, w=1.0, flare=1.15, folds=7, depth=.17, ragged=.11, sleeve=.95); hood(q, J, (.42, .36, .28), 1.12, point=.35); trousers(c, q, J, (.2, .18, .16), .6)
    m = c.part('hooks', 'metal', .015, .32, k=.01); R = (.28, .26, .24)
    for s, x in (('L', 1), ('R', -1)):
        w = J['hand.' + s]; q.cap(lerp(J['fore.' + s], w, .85), w + V(0, 0, -.10), .055, .05, 'hand.' + s, mat='leather', tint=(.20, .16, .13)); 
        for j, (yo, sz) in enumerate(((-.05, 1.), (.05, .8), (.0, 1.25))):
            P = [w + V(x * .02 * j, yo, -.05)]; P += [P[0] + V(x * (.05 * j - .04), 0, -.30 * sz)]; ce = P[1] + V(0, -.16 * sz, 0); P += [ce + V(x * .02, math.cos(a) * .16 * sz, -math.sin(a) * .20 * sz) for a in np.linspace(.4, 3.5, 7)]; m.chain(P, np.r_[[.024, .024], np.linspace(.024, .005, 7)], 'hand.' + s, tint=R, d=('lump', .008, 14))
    q.chain([V(math.cos(a) * .19 * u, math.sin(a) * .175 * u + J['hips'][1] - .01, J['hips'][2] + .05 + .02 * math.sin(a * 2)) for a in np.linspace(0, 6.3, 16)], [.025] * 16, 'hips', tint=(.26, .20, .13), d=('twist', .008, 14), k=.01); c.fur('card_rag', ['hips', 'chest', 'fore.L', 'fore.R', 'arm.L', 'arm.R'], 56, (.24, .5), tint=(.36, .31, .24), droop=1., lift=.2, flow=(0, 0, -1), part='coat'); c.fur('card_straw', ['neck', 'chest'], 36, (.12, .34), tint=STRAW, droop=1., lift=.5, flow=(0, 0, -1), part='coat'); return c.finish()

def blind_horse():
    c = Creature('fields-blind-horse', 3.4, 7000, seed=34); t = (.36, .32, .29); J = quadruped(c, 2.35, length=1.08, legs=.62, neck=.50, neckup=34, headlen=.42, tail=.42, tailup=-70, thin=.66, foot='hoof', tint=t, ribs=1.); q = c.parts[0]; T = beasthead(c, 'horse', J['head'], J['nose'], q, tint=(.34, .30, .27), eyes=None, ears=1.); L = c.J['skL']; l = c.part('tack', 'leather', .02, .4, k=.012); S = dict(bone='head', tint=(.17, .13, .10), d=('crack', .006, 9))
    for x in (1, -1):
        l.ell(T(x * .135, .37, .035), V(.022, .115, .10) * L, rot=np.degrees(np.array(Matrix(frame(J['head'], J['nose'])).to_euler())), **S); l.chain([T(x * .11, .12, .10), T(x * .145, .33, -.0), T(x * .10, .68, .0)], [.016 * L] * 3, **{**{k: v for k, v in S.items() if k != 'bone'}, 'bones': 'head'}); l.chain([T(x * .12, .30, .10), T(0, .28, .165)], [.015 * L] * 2, 'head', tint=S['tint'])
    l.chain([T(math.cos(a) * .105, .68, -.02 + math.sin(a) * .13) for a in np.linspace(0, 6.3, 12)], [.015 * L] * 12, 'head', tint=S['tint'])
    n0, n1 = J['neck'], J['chest']; ce = lerp(J['neck'], J['chest'], .15); l.chain([ce + V(math.cos(a) * .36, .12 - .12 * math.sin(a), math.sin(a) * .56 - .05) for a in np.linspace(0, 6.3, 18)], [.065] * 18, 'chest', tint=(.22, .17, .13), d=('crack', .012, 7))
    c.fur('card_hair', ['neck', 'neck2', 'head'], 70, (.12, .55), where=lambda p: np.abs(p[:, 0]) < .09, tint=(.22, .20, .18), droop=1.6, lift=.6, flow=(.5, .2, -.6), seg=3, part=q.name); c.fur('card_hair', ['tail0', 'tail1', 'tail2'], 60, (.12, .75), tint=(.20, .18, .165), droop=1., lift=.15, flow=(0, .1, -1)); c.fur('card_fur', ['fleg2.L', 'fleg2.R', 'hleg2.L', 'hleg2.R'], 110, (.10, .20), tint=(.30, .27, .24), lift=.3, flow=(0, .1, -1), seg=1); c.fur('card_fur', ['spine', 'hips', 'chest'], 200, (.08, .14), tint=t, lift=.1, flow=(0, 1, -.5), seg=1); return c.finish()


def pig_mask():
    c = Creature('fields-pig-mask', 3.2, 9000, seed=35, near='tilt'); J = biped(c, 3.1, arm=1.10, hunch=24, spread=9, elbow=5, shoulder=1.22, neck=.6, head=1.0, asym=.07); u = J['u']; human(c, thin=1.3, tint=(.446, .355, .297), tris=1500, keep=('hand', 'fore'), eyes=False); g = c.rng
    q = coat(c, J, 'cloth', (.34, .30, .25), hem=1.5, w=1.24, flare=.92, folds=9, depth=.10, ragged=.08, sleeve=.66, sr=1.0, d=('wrinkle', .022, 7)); B = (.256, .256, .247); trousers(c, q, J, B, 1.28, mat='cloth', shoe=(.12, .10, .08), d=('wrinkle', .026, 7)); o = c.part('bib', 'cloth', .02, .5, k=.03)
    o.ell(lerp(J['hips'], J['spine'], .5) + V(0, -.04, -.04), V(.235, .215, .20) * u, 'spine', tint=B, d=('wrinkle', .035, 6), k=.05); o.box(J['chest'] + V(0, -.200, -.02) * u, V(.115, .028, .14) * u, .02, 'chest', rot=(16, 0, 3), tint=B, d=('wrinkle', .025, 7), k=.05); o.box(J['chest'] + V(.01, -.232, .0) * u, V(.055, .012, .05) * u, .01, 'chest', rot=(16, 0, 6), tint=(.330, .297, .256), k=.008)
    for x in (1, -1): o.chain([J['chest'] + V(x * .10, -.215, .10) * u, J['neck'] + V(x * .115, -.12, -.03) * u, J['neck'] + V(x * .10, .07, -.02) * u, J['chest'] + V(x * .06, .18, 0) * u], [.019 * u] * 4, 'chest', tint=(.214, .206, .190), k=.012)
    m = mid(J, .45); l = c.part('mask', 'leather', .0125, 1.2, k=.03); K = np.array((.404, .289, .214)); M = dict(tint=K, d=('wrinkle', .016, 9)); A = lambda x, y, z: m + V(x, y, z) * u; dk = dict(bone='head', carve=True, mat='black')
    l.ell(A(0, .02, .015), V(.104, .118, .135) * u, 'head', tint=K * .8, d=('crack', .014, 8)); l.cap(J['neck'] + V(0, -.02, -.03) * u, m, .125 * u, .095 * u, 'neck', tint=K * .7, d=('fold', .015, 6)); l.ell(A(0, -.05, .0), V(.096, .075, .130) * u, 'head', **M); l.chain([A(0, -.09, -.025), A(.004, -.145, -.042), A(.010, -.185, -.050)], np.array([.070, .052, .047]) * u, 'head', k=.035, **M); l.ell(A(.012, -.222, -.050), V(.047, .013, .038) * u, 'head', rot=(8, 6, 0), tint=K * .65, k=.012, d=('crack', .008, 12))
    for z in (.0, .022, .043): l.chain([A(-.05, -.135, z - .01), A(0, -.152 + z * .6, z), A(.05, -.135, z - .008)], [.008 * u] * 3, 'head', tint=K * .75, k=.012)
    for x in (1, -1):
        l.ell(A(x * .019 + .012, -.236, -.048), V(.0095, .026, .015) * u, k=.005, **dk); l.ell(A(x * .046, -.125, .040), V(.022, .055, .016) * u, rot=(0, x * 20, 0), k=.014, **dk); c.eye(A(x * .046, -.088, .040), .0065 * u, 'head', (.5, .46, .38))
        e = [A(x * .070, -.01, .095), A(x * .108, -.045, .110), A(x * .132, -.092, .075 if x > 0 else .060), A(x * .128, -.118, .025 if x > 0 else .0)]; l.chain(e, np.array([.034, .044, .034, .010]) * u, 'head', k=.03, flat=.5, tint=K * .85, d=('crack', .010, 9))
    l.chain([A(-.062, -.15, -.100), A(0, -.175, -.108), A(.066, -.145, -.088)], [.009 * u] * 3, 'head', carve=True, mat='black', k=.006)
    seam = [A(0, -.112, .125), A(.004, -.128, .09), A(.0, -.14, .065)]; side = [A(.088, -.075, .10), A(.092, -.09, .03), A(.082, -.10, -.05), A(.06, -.11, -.11)]; S2 = [A(-.055, -.15, -.098), A(-.02, -.172, -.106), A(.02, -.172, -.106), A(.058, -.148, -.09)]
    for P, w, n in ((seam, (1, 0, .2), 5), (side, (.6, -.8, .15), 9), (S2, (.1, 0, 1), 7)):
        W = unit(w); l.chain(P, [.004 * u] * len(P), 'head', carve=True, mat='black', k=.006)
        for i in range(n): f = i / (n - 1) * (len(P) - 1); j = min(int(f), len(P) - 2); p = lerp(P[j], P[j + 1], f - j) + V(0, -.006, 0) * u; l.cap(p - W * .017 * u, p + W * .017 * u + V(0, 0, g.normal(0, .004)) * u, .0042 * u, bone='head', tint=(.165, .132, .099), k=.002)
    c.fur('card_rag', ['hips', 'spine', 'fore.L', 'fore.R', 'shin.L', 'shin.R'], 40, (.09, .15), tint=(.314, .281, .247), droop=1., lift=.2, flow=(0, 0, -1), seg=1, part='coat'); return c.finish()

def corn_mother():
    c = Creature('fields-corn-mother', 3.6, 7000, seed=36, near='reach'); J = biped(c, 3.55, arm=1.2, hunch=12, spread=16, elbow=24, shoulder=.85, neck=1.35, finger=1.5, asym=.05); u = J['u']; human(c, 'female', thin=.62, tint=(.60, .54, .42), tris=2300, keep=('head', 'neck', 'hand', 'fore'), face='blank', eyes=False)
    q = coat(c, J, 'straw', (.52, .46, .30), hem=.06, w=.80, flare=1.85, folds=13, depth=.13, ragged=.03, sleeve=.55, d=('fold', .02, 7)); H = J['hips']
    for z, r, n, l in ((.30, .50, 26, .75), (.62, .44, 26, .80), (.98, .37, 24, .80), (1.36, .30, 22, .80), (1.72, .25, 18, .75)): r *= 1.22; a = np.arange(n) / n * 6.283 + z; at = np.stack([np.cos(a) * r, np.sin(a) * r * .92 + .03, np.full(n, z + .42)], 1); di = np.stack([np.cos(a) * .35, np.sin(a) * .35, np.full(n, -1.)], 1); c.cards('card_corn', at, di, (.26, l), 'hips' if z < 1.6 else 'spine', np.array((.62, .55, .36)) * (.8 + .12 * z), .15, 2, .16, None)
    c.fur('card_corn', ['chest', 'clav.L', 'clav.R', 'arm.L', 'arm.R', 'fore.L', 'fore.R'], 60, (.16, .5), tint=(.62, .55, .36), droop=.9, lift=.35, flow=(0, 0, -1), part='coat'); c.fur('card_hair', ['head'], 130, (.09, 1.25), where=lambda p: (p[:, 2] > mid(J, .62)[2]) & (p[:, 1] > J['head'][1] - .10), tint=(.72, .60, .38), droop=2.2, lift=.08, flow=(0, .1, -1), seg=4); return c.finish()

def bull_skull():
    c = Creature('fields-bull-skull', 3.8, 7000, seed=37, near='lean'); J = biped(c, 3.95, arm=1.16, hunch=28, spread=15, elbow=20, shoulder=1.32, neck=.9, asym=.05, finger=1.15); u = J['u']; human(c, thin=1.12, tint=(.36, .29, .25), tris=2600, keep=('fore', 'hand', 'shin', 'foot', 'thigh', 'arm', 'chest', 'spine', 'hips', 'clav'), eyes=False); n, h = J['neck'], J['head']
    q = coat(c, J, 'fur', (.36, .27, .21), hem=.95, w=1.18, flare=.95, folds=5, depth=.12, ragged=.22, sleeve=.0, d=('lump', .035, 4)); 
    for s in 'LR': q.ell(J['arm.' + s] + V(0, .01, .0), V(.095, .11, .07) * u, 'clav.' + s, tint=(.36, .27, .21), d=('lump', .04, 5))
    q.cap(n + V(0, .03, 0), h + V(0, .03, .03), .12 * u, .09 * u, 'neck', tint=(.32, .24, .19)); T = skull(c, 'cow', h + V(0, .10, .12), h + V(-.03, -.84, -.54), gape=3, tint=(.80, .73, .60), eyes=(.65, .5, .3), tris=.6); a = c.part('horns', 'bone', .016, .3, k=.02)
    for x in (1, -1): P = [T(x * .08, .16, .10), T(x * .24, .15, .11), T(x * .44, .20, .14), T(x * .60, .30, .26), T(x * .64, .36, .44 if x > 0 else .36)]; a.chain(P, [.062, .060, .050, .034, .008 if x > 0 else .022], 'head', tint=(.40, .34, .27), d=('rib', .005, 22))
    c.fur('card_fur', ['clav.L', 'clav.R', 'chest', 'neck', 'spine', 'hips'], 400, (.17, .36), tint=(.42, .32, .25), droop=.9, lift=.22, flow=(0, 0, -1), part='coat'); return c.finish()

def crow_man():
    c = Creature('fields-crow-man', 3.4, 7000, seed=38, near='tilt'); J = biped(c, 3.2, arm=1.2, hunch=30, spread=10, elbow=34, neck=1.35, finger=2.1, shoulder=.92, asym=.06); u = J['u']; human(c, thin=.55, tint=(.22, .20, .20), tris=1500, keep=('hand', 'fore'), eyes=False); T = (.30, .30, .33)
    q = coat(c, J, 'cloth', T, hem=.40, w=.95, flare=1.05, folds=7, depth=.16, ragged=.14, sleeve=.86); trousers(c, q, J, (.22, .22, .23), .62, shoemat='cloth'); b = c.part('head', 'feather', .013, .7, k=.05); D = dict(tint=(.15, .15, .17)); m = mid(J, .5) + V(0, -.03, 0); b.cap(J['neck'] + V(0, .01, -.03), J['head'], .115 * u, .085 * u, 'neck', **D); b.cap(J['head'], m, .085 * u, .10 * u, 'head', **D); b.ell(m + V(0, -.03, .02) * u, V(.092, .115, .092) * u, 'head', **D)
    P = [m + V(0, y, z) * u for y, z in ((-.10, .012), (-.19, .008), (-.28, -.012), (-.36, -.050), (-.40, -.085))]; b.chain(P, np.array([.050, .042, .033, .020, .004]) * u, 'head', tint=(.17, .16, .16), k=.015); b.chain([m + V(0, -.10, -.045) * u, m + V(0, -.22, -.055) * u, m + V(0, -.33, -.085) * u], np.array([.034, .023, .005]) * u, 'head', tint=(.14, .13, .13), k=.006)
    for x in (1, -1): b.ell(m + V(x * .085, -.085, .032) * u, V(.018, .024, .018) * u, 'head', carve=True, k=.01); c.eye(m + V(x * .073, -.085, .032) * u, .017 * u, 'head', (.6, .5, .36))
    for s in 'LR':
        for i in range(5): t = J[f't{i}.{s}']; dr = unit(t - J[f'f{i}.{s}']); b.chain([t - dr * .05, t + dr * .06, t + dr * .15 + V(0, -.04, -.02)], [.017, .013, .002], f'f{i}.{s}', tint=(.12, .11, .10), k=.005)
    c.fur('card_feather', ['neck', 'clav.L', 'clav.R', 'chest'], 130, (.12, .30), tint=(.22, .22, .25), droop=.4, lift=.35, flow=(0, .3, -1), part='coat'); c.fur('card_feather', ['neck', 'head'], 90, (.07, .16), where=lambda p: p[:, 1] > m[1] - .10, tint=(.20, .20, .22), droop=.2, lift=.28, flow=(0, 1, -.7), seg=1, part='head'); c.fur('card_feather', ['arm.L', 'arm.R', 'fore.L', 'fore.R', 'hips'], 90, (.13, .42), tint=(.20, .20, .23), droop=.5, lift=.2, flow=(0, .3, -1), part='coat'); return c.finish()

def armhang(c, q, name, pts, r, parent, tint, hs=1., side=1, d=('wrinkle', .01, 8)):
    """A bare thin arm through pts with a hand and long fingers hanging from the last point."""
    b = c.limb(name, pts, parent); w = V(*pts[-1]); q.chain(pts, [r * 1.2, r * .85, r * 1.0, r * .62][:len(pts)] if len(pts) <= 4 else (r * 1.2, r * .62), b, tint=tint, d=d, k=r * .6); q.ell(w + V(0, -.03, -.09) * hs, V(.072, .034, .105) * hs, b[-1], tint=tint, k=.03 * hs)
    for i in range(5): f = (i - 2) * .031 * hs; o = w + V(f, -.035 * hs, -.16 * hs + abs(i - 2) * .012); ln = [.20, .30, .34, .31, .24][i if side > 0 else 4 - i] * hs; k = o + V(f * .5, -.045 * hs, -ln * .42); e = k + V(0, .0, -ln * .34); q.chain([o + V(0, 0, .05), o, k, e, e + V(0, .035 * hs, -ln * .26)], np.array([.018, .019, .0175, .015, .006]) * hs, b[-1], tint=np.array(tint) * .92, k=.008 * hs)
    return b

def well_thing():
    c = Creature('fields-well-thing', 2.4, 7000, seed=39); J = rooted(c, 2.3, .10, 4); q = c.part('stones', 'stone', .024, .75, k=.012); g = c.rng
    for r in range(4):
        n = 12
        for i in range(n):
            if r == 3 and i in (2,): continue
            a = 6.283 * (i + .5 * (r % 2)) / n + g.normal(0, .03); z = .13 + .27 * r + g.normal(0, .012); q.box((math.cos(a) * .92, math.sin(a) * .92, z), (.16 + g.uniform(-.02, .03), .225 + g.uniform(-.03, .02), .125), .05, rot=(g.normal(0, 4), g.normal(0, 4), math.degrees(a)), tint=np.array((.42, .41, .38)) * g.uniform(.7, 1.15), d=('lump', .03, 6))
    q.ell((0, 0, 1.0), (.70, .70, .10), mat='black', tint=(.1, .1, .1)); b = c.part('body', 'wetskin', .017, .8, k=.05); S = (.40, .41, .38); hd = V(0, -.58, 1.92)
    b.chain([V(0, .15, .95), V(0, -.02, 1.45), V(0, -.28, 1.72), hd], [.24, .27, .16, .10], ['s1', 's2', 's3'], tint=S, d=('rib', .012, 12)); b.ell(hd + V(0, -.05, .02), (.155, .185, .20), 'head', tint=S)
    armhang(c, b, 'al', [V(.26, -.12, 1.62), V(.66, -.62, 1.62), V(.52, -1.10, 1.22)], .066, 's2', S, 1.15); armhang(c, b, 'ar', [V(-.26, -.10, 1.60), V(-.74, -.38, 1.80), V(-.78, -.86, 1.22)], .066, 's2', S, 1.25, -1)
    c.fur('card_hair', ['head', 's3'], 130, (.13, 1.35), where=lambda p: p[:, 2] > 1.80, tint=(.13, .13, .13), droop=2., lift=.2, flow=(0, -.35, -1), seg=4, part='body'); c.fur('card_hair', ['head'], 50, (.13, .8), where=lambda p: p[:, 2] > 1.9, tint=(.13, .13, .13), droop=1.6, lift=.12, flow=(.2, .8, -.4), seg=3, part='body'); c.fur('card_moss', ['root'], 60, (.16, .26), tint=(.44, .48, .32), droop=1.2, lift=.15, flow=(0, 0, -1), seg=1, part='stones'); c.cards('card_grass', scatter(c, 1.2, 60, 0)[lambda a: np.hypot(a[:, 0], a[:, 1]) > .95] if 0 else np.array([V(math.cos(a) * 1.12, math.sin(a) * 1.12, 0) for a in g.random(34) * 6.28]), (0, 0, 1), (.24, .40), 'root', (.46, .44, .30), .4, 1, .4); return c.finish()

def hound_of_straw():
    c = Creature('fields-hound-of-straw', 2.0, 7000, seed=40); t = (.54, .45, .29); d = ('twist', .02, 10); J = quadruped(c, 1.45, length=1.12, legs=.60, neck=.42, neckup=26, headlen=.44, tail=.55, tailup=-20, thin=.82, mat='straw', tint=t, ribs=.5); q = c.parts[0]; T = beasthead(c, 'wolf', J['head'], J['nose'], q, tint=(.50, .41, .27), eyes=None, ears=1.2, gape=16); L = c.J['skL']; w = c.part('wire', 'metal', .012, .45, k=.004)
    for x in (1, -1): q.ell(T(x * .11, .40, .055), .042 * L, 'head', carve=True, mat='black', k=.01)
    def loop(ce, ax, r, bone, n=2):
        X = unit(np.cross(ax, V(.1, .2, 1))); Y = np.cross(ax, X); w.chain([ce + (X * math.cos(k * .6) + Y * math.sin(k * .6)) * r * (1 + .06 * math.sin(k * 2.1)) + ax * (k / 10.5 - n / 2) * .05 for k in range(int(10.5 * n) + 1)], [.011] * (int(10.5 * n) + 1), bone, tint=(.40, .27, .19))
    loop(lerp(J['neck'], J['head'], .35), unit(J['head'] - J['neck']), .20, 'neck', 3); a = V(0, 1, 0); loop(lerp(J['hips'], J['chest'], .25), a, .30, 'spine', 2); loop(lerp(J['hips'], J['chest'], .7), a, .35, 'spine', 2); loop(T(0, .68, -.03), unit(J['nose'] - J['head']), .125, 'head', 2)
    c.fur('card_straw', ['spine', 'hips', 'chest', 'neck', 'neck2', 'tail0', 'tail1', 'tail2'], 420, (.12, .30), tint=(.68, .57, .37), droop=.5, lift=.4, flow=(0, 1, -.35), seg=1); c.fur('card_straw', ['fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R', 'fleg1.L', 'fleg1.R', 'hleg1.L', 'hleg1.R', 'head'], 190, (.08, .19), tint=(.62, .52, .34), droop=.4, lift=.35, flow=(0, .4, -1), seg=1); return c.finish()

# ---------- epic ----------
def sickle(q, at, d, side, size, bone, tint=(.44, .33, .26)):
    d = unit(d); s = np.asarray(side, 'f8'); P = [at + (s * math.sin(a) + d * (1 - math.cos(a))) * size * .5 for a in np.linspace(0, 3.6, 11)]; q.chain([at - s * .01 - d * .16 * size, at], [.026 * size, .022 * size], bone, mat='straw', tint=(.40, .33, .26), k=.004); q.chain(P, size * np.array([.03, .042, .05, .054, .054, .05, .044, .036, .026, .016, .004]), bone, mat='metal', tint=tint, k=.006, flat=.45)
def the_scarecrow_king():
    c = Creature('fields-the-scarecrow-king', 4.8, 10000, seed=41, near='lean'); J = biped(c, 4.05, arm=1.3, hunch=20, spread=20, elbow=20, finger=1.9, shoulder=1.15, neck=1.2, asym=.08); u = J['u']; q = coat(c, J, 'sack', (.36, .29, .23), hem=.14, w=1.05, flare=1.45, folds=10, depth=.18, ragged=.10, sleeve=.80, sr=1.15); h = c.part('head', 'sack', .024, .9, k=.03); sackhead(c, h, J, (.50, .42, .31), 1.15, tilt=-7); strawhands(c, h, J, 1.); m = mid(J, .75) + V(0, .01, 0)
    for i in range(8): a = i * .785 + .2; R = V(math.cos(a), math.sin(a), 0); sickle(h, m + R * .115 * u + V(0, 0, .10), V(0, 0, 1) + R * .35, unit(V(-R[1], R[0], .1)) * (1 if i % 2 else -1), .46 + .16 * (i % 3), 'head')
    h.chain([m + V(math.cos(a) * .122, math.sin(a) * .125, .02 + .015 * math.sin(a * 5)) * u for a in np.linspace(0, 12.6, 30)], [.024] * 30, 'head', mat='straw', tint=(.34, .28, .22), k=.006); c.cards('card_twig', np.array([m + V(math.cos(a) * .12, math.sin(a) * .12, .03) * u for a in np.arange(26) * .4]), np.array([V(math.cos(a) * .5, math.sin(a) * .5, 1) for a in np.arange(26) * .4]), (.26, .62), 'head', (.40, .33, .27), .1, 2, .3)
    c.fur('card_rag', ['hips', 'spine', 'chest', 'arm.L', 'arm.R', 'fore.L', 'fore.R'], 130, (.32, .70), tint=(.38, .31, .25), droop=1., lift=.22, flow=(0, 0, -1), part='coat'); c.fur('card_straw', ['neck', 'clav.L', 'clav.R', 'chest'], 90, (.16, .50), tint=(.55, .46, .30), droop=1.1, lift=.5, flow=(0, 0, -1), part='coat')
    for s in 'LR': c.cards('card_straw', np.tile(lerp(J['fore.' + s], J['hand.' + s], .74), (16, 1)) + c.rng.normal(0, .04, (16, 3)), unit(J['hand.' + s] - J['fore.' + s]), (.15, .5), 'fore.' + s, STRAW, .4, 2, .5)
    return c.finish()

def mare_of_night():
    c = Creature('fields-mare-of-night', 3.6, 10000, seed=42); t = (.15, .145, .155); J = quadruped(c, 2.45, length=1.12, legs=.64, neck=.54, neckup=54, headlen=.40, tail=.50, tailup=-48, thin=.88, foot='hoof', tint=t, ribs=.75); q = c.parts[0]; T = beasthead(c, 'horse', J['head'], J['nose'], q, tint=t, eyes=(1., .40, .12), ears=1.1, eyesize=.9); K = dict(tint=(.20, .20, .215), seg=4)
    c.fur('card_hair', ['neck', 'neck2', 'head'], 150, (.15, .85), where=lambda p: np.abs(p[:, 0]) < .10, droop=1.3, lift=.35, flow=(.35, .9, -.35), part=q.name, **K); c.fur('card_hair', ['tail0', 'tail1', 'tail2'], 110, (.17, 1.0), droop=1.1, lift=.2, flow=(0, .5, -.8), **K); c.fur('card_hair', ['fleg2.L', 'fleg2.R', 'hleg2.L', 'hleg2.R'], 120, (.11, .30), tint=(.18, .18, .19), droop=.7, lift=.2, flow=(0, .5, -.9), seg=2); c.fur('card_fur', ['spine', 'hips', 'chest'], 220, (.09, .13), tint=t, lift=.08, flow=(0, 1, -.5), seg=1); return c.finish()

def the_farmers_wife():
    c = Creature('fields-the-farmers-wife', 3.2, 10000, seed=43, near='tilt'); J = biped(c, 3.1, arm=1.08, hunch=9, spread=12, elbow=42, shoulder=.86, neck=1.1, finger=1.35, asym=.03); u = J['u']; human(c, 'female', thin=.62, tint=(.50, .46, .41), tris=1700, keep=('hand', 'fore'), eyes=False); D = (.50, .47, .50)
    q = coat(c, J, 'cloth', D, hem=.03, w=.80, flare=1.95, folds=14, depth=.12, ragged=.015, sleeve=.93, sr=1.0, d=('wrinkle', .012, 7)); a = c.part('apron', 'cloth', .021, .8, k=.02); A = dict(tint=(.58, .53, .45), d=('fold', .018, 7)); H = J['hips']
    for z0, z1, r0, r1, w in ((H[2] + .10, 1.0, .19, .33, .24), (1.0, .42, .33, .43, .38)): a.cap((0, -r0 * u + w * .5, z0), (.02, -r1 * u + w * .55, z1), w * .7, w * .95, 'hips', flat=.99, **A)
    for x in (1, -1): a.ell(J['arm.' + ('L' if x > 0 else 'R')] + V(-x * .01, 0, -.01) * u, V(.085, .09, .085) * u, 'clav.' + ('L' if x > 0 else 'R'), tint=D, d=('wrinkle', .02, 8))
    m = mid(J, .5); B = dict(tint=(.62, .57, .49), d=('fold', .008, 16)); a.ell(m + V(0, .035, .02) * u, V(.125, .125, .15) * u, 'head', **B); a.cap(m + V(0, -.02, .02) * u, m + V(0, -.155, .015) * u, .128 * u, .165 * u, 'head', k=.03, **B); a.cap(m + V(0, .0, -.0) * u, m + V(0, -.36, -.01) * u, .088 * u, .150 * u, 'head', carve=True, mat='black', k=.012); c.part('void', 'black', .02, .05).ell(m + V(0, -.05, .0) * u, V(.125, .05, .135) * u, 'head', tint=(.02, .02, .02)); a.cap(J['neck'] + V(0, .01, 0), m + V(0, .04, -.08) * u, .085 * u, .10 * u, 'neck', **B); a.chain([m + V(-.10, -.10, -.12) * u, m + V(0, -.12, -.19) * u, m + V(.10, -.10, -.12) * u], [.015 * u] * 3, 'head', k=.008, **B); a.cap(m + V(.0, -.125, -.19) * u, m + V(.03, -.15, -.33) * u, .012 * u, .016 * u, 'neck', **B); c.fur('card_rag', ['hips'], 34, (.22, .36), where=lambda p: p[:, 2] < .7, tint=(.46, .43, .46), droop=1., lift=.12, flow=(0, 0, -1), part='coat'); return c.finish()

def many_crows():
    c = Creature('fields-many-crows', 3.6, 10000, seed=44, near='reach'); J = biped(c, 3.5, arm=1.15, hunch=14, spread=24, elbow=18, shoulder=1.05, asym=.06); c.kind = 'biped'; u = J['u']; q = c.part('crows', 'feather', .019, k=.03); K = (.12, .12, .14)
    for s in 'LR': q.chain([J['neck'], J['arm.' + s], J['fore.' + s], J['hand.' + s]], [.09, .10, .07, .04], ['clav.' + s, 'arm.' + s, 'fore.' + s], tint=K, d=('lump', .05, 5)); q.chain([J['hips'], J['thigh.' + s], J['shin.' + s], J['foot.' + s]], [.13, .13, .09, .05], ['hips', 'thigh.' + s, 'shin.' + s], tint=K, d=('lump', .05, 5))
    q.chain([J['hips'], J['spine'], J['chest'], J['neck']], [.16, .16, .20, .10], ['hips', 'spine', 'chest'], tint=K, d=('lump', .06, 4)); g = c.rng
    W = [('head', J['head'] + V(0, .02, -.12), 8, .95, 0, 14), ('chest', J['chest'] + V(.12, -.16, -.15), -28, .85, 40, 0), ('chest', J['chest'] + V(-.17, -.12, .0), 35, .85, 40, -20), ('spine', J['spine'] + V(.0, -.17, -.28), 14, .8, 45, 25), ('chest', J['chest'] + V(.03, .20, .0), 170, .85, 40, 0), ('hips', J['hips'] + V(.10, .1, -.25), 140, .8, 35, 0), ('hips', J['hips'] + V(-.14, -.08, -.32), -35, .8, 50, 30)]
    for s, x in (('L', 1), ('R', -1)): W += [('clav.' + s, J['arm.' + s] + V(0, .02, -.02), x * 48, .85, 5, -x * 30), ('arm.' + s, J['fore.' + s] + V(x * .02, -.04, -.12), x * 65, .75, 48, 0), ('fore.' + s, J['hand.' + s] + V(0, 0, -.22), x * 18, .72, -52, 0), ('thigh.' + s, J['shin.' + s] + V(x * .03, -.07, .05), x * 25, .75, 52, 0), ('shin.' + s, lerp(J['shin.' + s], J['foot.' + s], .75) + V(0, .02, -.12), x * 40 - 10, .7, 50, 0), ('root', J['foot.' + s] * V(1, 1, 0) + V(x * .10, -.12, 0), x * 35, .75, 0, 20)]
    for b, at, yaw, s, pi, hh in W: crow(c, q, at, yaw, s * 1.05, b, None, head=hh, pitch=pi, legs=b == 'root' or 'clav' in b)
    c.fur('card_feather', None, 420, (.12, .28), tint=(.20, .20, .23), droop=.3, lift=.45, flow=(0, .3, -1), seg=1); fl = scatter(c, .95, 16, 0) + V(0, 0, 1) * g.uniform(.3, 3.3, 16)[:, None]; c.cards('card_feather', fl, (.3, .2, .3), (.10, .28), 'hips', (.2, .2, .23), .2, 1, 1.); return c.finish()

def silo_worm():
    c = Creature('fields-silo-worm', 3.6, 11000, seed=45); t = np.array((.56, .53, .45)); J = serpent(c, 3.1, coils=.9, r=.135, rise=.66, n=14, mat='skin', tint=(.174, .131, .102), length=2.1); q = J['body']; P = J['pts']; rr = J['rr']; g = c.rng; q.k = .02
    for i in range(14):
        for k in (.0, .5): p = lerp(P[i], P[i + 1], k); d = unit(P[i + 1] - P[i]); L = np.linalg.norm(P[i + 1] - P[i]); r = np.interp(i + k, range(15), rr) * (1.16 + g.uniform(-.05, .10)); q.cap(p - d * L * .07 + g.normal(0, .012, 3), p + d * L * .07, r, r * g.uniform(.94, 1.04), f'b{i}', tint=t * g.uniform(.7, 1.05), k=.008, d=('wrinkle', .018, 8))
        if 0 < i < 13:
            for x in (1, -1): r = rr[i]; q.ell(P[i] + V(x * r * 1.12, 0, -.03), (.055, .07, .06), f'b{i}', tint=t * .45, k=.05); q.ell(P[i] + V(x * r * 1.22, 0, -.02), (.035, .03, .03), f'b{i}', carve=True, mat='black', k=.02)
    h, d = J['head'], unit(V(0, -1, -.30)); r = rr[-1]; q.cap(h, h + d * .30, r * 1.40, r * 1.35, 'head', tint=(.319, .232, .174), d=('wrinkle', .035, 8), k=.08); X = V(1, 0, 0); Y = np.cross(d, X)
    for i in range(11): a = 6.283 * i / 11; q.ell(h + d * (.32 + r * .8) + (X * math.cos(a) + Y * math.sin(a)) * r * 1.12, .10 * g.uniform(.8, 1.2), 'head', tint=(.290, .189, .152), k=.03, d=('wrinkle', .015, 12))
    q.cap(h + d * .28, h + d * .95, r * .60, r * 1.12, 'head', carve=True, mat='black', k=.04); b = c.part('teeth', 'bone', .012, .35, k=.004); e = h + d * (.30 + r * .80)
    for n, rad, ln, off in ((19, 1.0, .20, -.02), (15, 0.78, .15, -.13)):
        for i in range(n): a = 6.283 * i / n + g.normal(0, .07); R = X * math.cos(a) + Y * math.sin(a); o = e + d * off + R * r * rad; s = ln * g.uniform(.7, 1.2); b.chain([o, o - R * s * .5 + d * .05, o - R * s + d * .02], [.022, .015, .003], 'head', tint=(.493, .377, .246))
    c.fur('card_hair', None, 420, (.018, .13), tint=(.290, .217, .160), lift=1., droop=.4, seg=1, part='body'); c.fur('card_straw', None, 90, (.05, .16), where=lambda p: p[:, 2] < 1.0, tint=(.522, .435, .290), lift=.25, seg=1, part='body'); c.cards('card_straw', scatter(c, 1.5, 120, .03), (0, -.3, .3), (.12, .28), 'root', (.551, .464, .304), .5, 1, .9); return c.finish()

# ---------- legendary ----------
def the_reaper_of_rows():
    c = Creature('fields-the-reaper-of-rows', 5.6, 14000, seed=46, near='lean'); J = biped(c, 5.05, arm=1.32, leg=1.14, hunch=24, spread=15, elbow=36, neck=1.4, head=.9, finger=1.8, shoulder=.95, asym=.05); u = J['u']; human(c, thin=.50, tint=(.42, .38, .33), tris=2600, keep=('hand', 'fore', 'foot'), eyes=False); q = coat(c, J, 'cloth', (.36, .33, .30), hem=.12, w=.86, flare=1.25, folds=11, depth=.22, ragged=.09, sleeve=.72, sr=1.25, d=('fold', .03, 5)); hood(q, J, (.38, .35, .32), 1.28, point=1.1, deep=1.1, d=('fold', .02, 6))
    q.robe([(0, J['neck'][1], J['neck'][2] + .22, .11 * u, .11 * u), (0, J['neck'][1] + .03, J['neck'][2] - .10, .25 * u, .19 * u), (0, J['chest'][1] + .02, J['chest'][2] - .1, .27 * u, .215 * u)], ['neck', 'chest'], folds=9, depth=.14, ragged=.35, tint=(.33, .30, .27), d=('wrinkle', .02, 6))
    p = J['palm.R']; f = c.part('staff', 'wood', .024, .5, k=.02); o = p + V(-.02, -.03, 0); top = V(o[0] - .16, o[1] - .10, 5.25); f.chain([V(o[0] + .06, o[1] + .05, .0), lerp((o[0] + .06, o[1] + .05, 0), o, .5) + V(.05, 0, 0), o, lerp(o, top, .5) + V(.07, 0, 0), top], [.05, .055, .052, .05, .042], 'hand.R', tint=(.44, .37, .30), d=('bark', .014, 7))
    B = [top + V(.04, 0, -.05)] + [top + V(-x, -.02, z) for x, z in ((.25, .06), (.60, .07), (.98, -.02), (1.32, -.20), (1.58, -.46), (1.70, -.70))]; f.chain(B, [.05, .085, .095, .085, .065, .040, .006], 'hand.R', mat='metal', tint=(.40, .30, .24), k=.012, d=('lump', .015, 8)); f.chain([top + V(math.cos(a) * .06, math.sin(a) * .06, -.10 + a * .008) for a in np.linspace(0, 18, 26)], [.018] * 26, 'hand.R', mat='cloth', tint=(.50, .42, .3), k=.004)
    c.fur('card_rag', ['hips', 'spine', 'chest', 'fore.L', 'fore.R', 'arm.L', 'arm.R'], 130, (.36, .85), where=lambda p: p[:, 2] > 1.05, tint=(.40, .37, .33), droop=1., lift=.18, flow=(0, 0, -1), part='coat'); c.fur('card_straw', ['hips'], 60, (.16, .45), where=lambda p: p[:, 2] < .9, tint=STRAW, droop=.9, lift=.4, flow=(0, 0, -1), seg=1, part='coat'); return c.finish()

def the_hollow_bull():
    c = Creature('fields-the-hollow-bull', 4.2, 15000, seed=47); t = (.27, .27, .245); D = ('wrinkle', .045, 4.5); J = quadruped(c, 2.85, length=1.42, legs=.46, neck=.24, neckup=-14, headlen=.40, tail=.6, tailup=-80, girth=1.42, thin=1.12, foot='hoof', mat='leather', tint=t, ribs=.7); q = c.parts[0]; T = beasthead(c, 'cow', J['head'], J['nose'], q, tint=(.24, .24, .22), eyes=None, ears=1.); L = c.J['skL']; H, C, N = J['hips'], J['chest'], J['neck']; g = c.rng
    q.ell(lerp(H, N, .74) + V(0, .05, .34), (.52, .72, .60), 'chest', tint=t, d=D, k=.3); q.ell(C + V(0, -.12, -.22), (.52, .55, .56), 'chest', tint=t, d=D, k=.2); q.cap(lerp(H, N, .82), J['head'] + V(0, .20, .04), .58, .36, 'neck', tint=t, d=D, k=.2); q.ell(H + V(0, .05, .04), (.50, .52, .46), 'hips', tint=t, d=D, k=.2); q.ell(lerp(N, J['head'], .5) + V(0, .1, -.42), (.09, .38, .28), 'neck', tint=t, d=('fold', .03, 5), k=.12); ce = lerp(H, C, .5); q.ell(T(0, .84, -.045), .125 * L, 'head', tint=(.22, .21, .19), k=.08, d=('wrinkle', .015, 9)); q.cap(T(0, .25, -.10), T(0, .75, -.10), .15 * L, .095 * L, 'head', tint=(.24, .24, .22), k=.08, d=('wrinkle', .02, 8))
    for s in 'LR':
        for l, w in (('fleg', .25), ('hleg', .27)): a, b, e = c.bones[f'{l}0.{s}']['h'], c.bones[f'{l}1.{s}']['h'], c.bones[f'{l}1.{s}']['t']; q.cap(a, b, w, .165, f'{l}0.{s}', tint=t, d=D, k=.12); q.ell(b, .165, f'{l}1.{s}', tint=t, d=D, k=.06); q.cap(b, e, .15, .115, f'{l}1.{s}', tint=np.array(t) * .85, d=('crack', .02, 6), k=.06)
    for x in (1, -1): q.ell(T(x * .125, .37, .05), .055 * L, 'head', carve=True, mat='black', k=.012); c.eye(T(x * .085, .36, .045), .013 * L, 'head', (.8, .34, .1))
    q.ell(ce + V(0, 0, -.05), (.44, .85, .50), 'spine', carve=True, mat='black', k=.02)
    for x in (1, -1):
        for i in range(5): y = ce[1] - .62 + .31 * i + g.normal(0, .04); q.chain([V(x * w, y + g.normal(0, .06), ce[2] + z) for w in (.42, .60, .78) for z in (.38, .15, -.10, -.36)], [.015, .035 + .03 * (i % 2), .045, .015] * 3, 'spine', carve=True, mat='black', k=.02)
    for y, z in ((-.35, -.05), (.05, .1), (.42, -.1)): c.eye(ce + V(.0, y, z), .06, 'spine', (.8, .32, .09))
    a = c.part('horns', 'bone', .022, .2, k=.03)
    for x in (1, -1): a.chain([T(x * .10, .12, .11), T(x * .28, .12, .12), T(x * .46, .24, .15), T(x * .55, .44, .26), T(x * .50, .58, .42 if x > 0 else .33)], np.array([.072, .068, .052, .032, .006 if x > 0 else .020]) * L, 'head', tint=(.438, .367, .289), d=('rib', .008, 16))
    B = (.40, .36, .30); c.fur('card_hair', ['tail2'], 40, (.08, .45), tint=B, droop=1., flow=(0, .1, -1)); c.fur('card_fur', ['head', 'neck2'], 170, (.07, .13), where=lambda p: p[:, 1] > T(0, .34, 0)[1], tint=B, droop=.9, lift=.3, flow=(0, -.2, -1), part=q.name, seg=1); c.fur('card_fur', ['chest', 'neck', 'hips', 'spine'], 1500, (.12, .24), where=lambda p: (noise(p, 1.8, 4) > -.22) | (p[:, 2] > C[2] + .55), tint=B, droop=.6, lift=.42, flow=(0, .5, -1), part=q.name, seg=1); return c.finish()

def husk_queen():
    c = Creature('fields-husk-queen', 4.6, 11500, seed=48, near='rise'); J = biped(c, 4.2, arm=1.25, leg=1.1, hunch=8, spread=18, elbow=30, shoulder=.82, neck=1.5, finger=1.7, head=.95, asym=.05); u = J['u']; human(c, 'female', thin=.55, tint=(.50, .44, .34), tris=4600, keep=('head', 'neck', 'hand', 'fore', 'arm', 'clav', 'chest'), face='gaunt', eyes=False, jaw=.25); q = coat(c, J, 'straw', (.46, .40, .26), hem=.06, w=.72, flare=1.9, folds=14, depth=.14, ragged=.03, sleeve=0, d=('fold', .02, 7), tris=.8)
    for e in J['eyes']: c.eye(e - J['fwd'] * .002, .011 * J['es'], 'head', (.75, .62, .36))
    f = c.part('struts', 'straw', .02, .35, k=.02); C = J['chest'] + V(0, .16 * u, .10 * u)
    for s, x in (('L', 1), ('R', -1)):
        tip = C + V(x * 1.75, .45, 1.05 if x > 0 else .80); el = C + V(x * .85, .40, .95); c.bone('wing.' + s, C + V(x * .1, 0, 0), tip, 'chest'); b = 'wing.' + s; f.chain([C + V(x * .06, 0, 0), lerp(C, el, .5) + V(0, .05, .12), el, tip], [.055, .045, .035, .012], b, tint=(.42, .36, .22), d=('twist', .01, 10)); at, di, sz = [], [], []
        for i in range(30): k = i / 29; o = lerp(C, el, k * 2) if k < .5 else lerp(el, tip, k * 2 - 1); at.append(o); di.append(V(x * (.10 + 1.15 * k ** 1.6), .12, -1 + 1.0 * k ** 2.2))
        for w, l, y, tn in ((.36, 2.35, 0, .54), (.32, 1.65, -.05, .62), (.27, 1.0, -.10, .70)): c.cards('card_corn', np.array(at) + V(0, y, 0), np.array([unit(v) for v in di]), (w, l), b, (tn, tn * .87, tn * .55), .12, 3, .10, V(0, -1, .15))
    for z, r, n, l in ((.35, .60, 26, .85), (.80, .50, 24, .95), (1.30, .41, 22, .95), (1.80, .31, 20, .95), (2.25, .22, 16, .85)): a = np.arange(n) / n * 6.283 + z; c.cards('card_corn', np.stack([np.cos(a) * r, np.sin(a) * r * .92 + .03, np.full(n, z + .45)], 1), np.stack([np.cos(a) * .35, np.sin(a) * .35, np.full(n, -1.)], 1), (.28, l), 'hips' if z < 2 else 'spine', (.58, .51, .32), .15, 2, .16)
    m = mid(J, .8); c.cards('card_corn', np.array([m + V(math.cos(a) * .09, .04 + abs(math.sin(a)) * .06, .02) * u for a in np.linspace(-.3, 3.44, 22)]), np.array([V(math.cos(a) * 1.0, .25, .35 + abs(math.sin(a))) for a in np.linspace(-.3, 3.44, 22)]), (.16, .85), 'head', (.62, .53, .32), .1, 3, .12, V(0, -1, .2)); c.fur('card_hair', ['head'], 90, (.09, 1.3), where=lambda p: (p[:, 2] > mid(J, .6)[2]) & (p[:, 1] > J['eyes'][0][1] + .10), tint=(.46, .36, .22), droop=1.8, lift=.2, flow=(0, .4, -1), seg=4, part='human')
    fl = lambda p, k: {'wing.L': (0, -k, k * .6), 'wing.R': (0, k, -k * .6)}; c.anim('idle', 5.4, lambda p: fl(p, 4 * S_(p, 2))); c.anim('move', 1.6, lambda p: fl(p, 5 * S_(p))); c.anim('near', 4.5, lambda p: fl(p, 16 * hold(p) + 3 * S_(p, 6) * hold(p))); return c.finish()

# ---------- secret ----------
def the_thing_in_the_corn():
    c = Creature('fields-the-thing-in-the-corn', 6.4, 11800, seed=49, near='lean'); J = biped(c, 6.2, arm=1.62, leg=1.25, hunch=34, spread=17, elbow=46, neck=2.2, head=1.0, finger=2.1, shoulder=.95, asym=.07); human(c, thin=.50, tint=(.60, .57, .50), tris=6500, face='gaunt', mouth=.35, jaw=1.5, eyetint=(.75, .72, .62)); g = c.rng; n = 46; a = scatter(c, 1.25, n, 0) * V(1.25, 1, 1); a[:, 1] -= .15; f = c.part('stalks', 'straw', .03, .5, k=.01)
    for i, p in enumerate(a[:26]): h = g.uniform(1.9, 2.9); t = p + V(g.normal(0, .14), g.normal(0, .14), h); f.chain([p, lerp(p, t, .5) + g.normal(0, .03, 3), t], [.034, .028, .014], 'root', tint=(.50, .45, .27)); k = 9; z = np.linspace(.12, .95, k); c.cards('card_corn', np.array([lerp(p, t, q) for q in z]), np.array([V(math.cos(j * 2.6 + i), math.sin(j * 2.6 + i), 1.1) for j in range(k)]), (.17, .95), 'root', np.array((.54, .50, .30)) * g.uniform(.75, 1.15), 1.3, 3, .25)
    c.cards('card_corn', np.array([p + V(0, 0, g.uniform(.0, .3)) for p in a]), (0, 0, 1), (.24, 1.5), 'root', (.48, .43, .27), .7, 3, .45); c.fur('card_hair', ['head'], 60, (.12, 1.1), where=lambda p: (p[:, 2] > mid(J, .55)[2]) & (p[:, 1] > J['eyes'][0][1] + .16), tint=(.20, .18, .16), droop=1.8, lift=.15, flow=(0, .4, -1), seg=4, part='human'); return c.finish()

def the_old_owner():
    c = Creature('fields-the-old-owner', 3.3, 14000, seed=50, near='tilt'); J = biped(c, 3.2, arm=1.08, hunch=8, spread=7, elbow=10, shoulder=.92, finger=1.3, neck=1.2, asym=.03); u = J['u']; human(c, thin=.68, tint=(.60, .52, .46), tris=6000, keep=('head', 'neck', 'hand', 'fore'), face='gaunt', eyetint=(.9, .88, .8), jaw=.15); S = (.44, .42, .42); q = coat(c, J, 'cloth', S, hem=1.32, w=.88, flare=1.02, folds=5, depth=.05, ragged=.015, sleeve=.96, d=('wrinkle', .012, 7), sr=.95); trousers(c, q, J, (.36, .34, .34), .84, shoe=(.17, .15, .14), shoemat='cloth'); n, ch = J['neck'], J['chest']
    y0 = ch[1] - .165 * u; q.chain([n + V(0, -.085, -.03) * u, V(0, y0 - .005, ch[2] + .05), V(0, y0 - .02, ch[2] - .14)], np.array([.050, .040, .006]) * u, 'chest', tint=(1., .97, .88), k=.006, flat=.99); q.chain([n + V(0, -.125, -.035) * u, V(.0, y0 - .06, ch[2] + .05), V(.004, y0 - .055, ch[2] - .13)], np.array([.014, .018, .02]) * u, 'chest', tint=(.12, .11, .12), k=.004); q.chain([n + V(math.cos(a) * .068, math.sin(a) * .075 + .005, .035 + .012 * math.sin(a)) * u for a in np.linspace(0, 6.3, 14)], [.021 * u] * 14, 'neck', tint=(1., .97, .88), k=.008)
    for i in range(3): q.ell(V(.012, J['spine'][1] - .185 * u, J['spine'][2] + .16 - .17 * i), (.022, .014, .022), 'spine', tint=(.10, .09, .09), k=.004)
    es, fw, mo = J['es'], J['fwd'], J['mouth']; X = lambda x, z, o: mo + V(x, 0, z) * es - fw * (abs(x) ** 2 * 11 - o) * es; sm = c.part('smile', 'cloth', .0055, .22, k=.002); xs = np.linspace(-.043, .043, 11); sm.chain([X(x, .008 + 9.5 * x * x, .001) for x in xs], np.array([.0018, .003, .004, .005, .0055, .006, .0055, .005, .004, .003, .0018]) * es, 'head', tint=(.10, .07, .06))
    for i in range(12): x = -.033 + .006 * i; sm.cap(X(x, .0125 + 9.5 * x * x, .0045), X(x, .0045 + 9.5 * x * x, .0045), .0027 * es, .0024 * es, 'head', mat='skin', tint=(.80, .72, .55))
    hat(q, mid(J, .74) + V(0, .02, .0), u * .92, 'head', (.24, .22, .21), mat='cloth', brim=.195, rot=(4, 3, 0)); c.fur('card_hair', ['head'], 60, (.035, .11), where=lambda p: (p[:, 1] > J['head'][1] + .0) & (p[:, 2] < mid(J, .75)[2]) & (p[:, 2] > mid(J, .3)[2]), tint=(.62, .60, .56), droop=.6, lift=.1, flow=(0, .4, -1), part='human'); return c.finish()

LIST = [torn_scarecrow, corn_lurker, crow_heap, sack_rat, black_goat, rotten_pumpkin, straw_hand, gravel_hen, fence_thing, pitchfork_post, barn_cat, locust,
    the_harvester, blind_horse, pig_mask, corn_mother, bull_skull, crow_man, well_thing, hound_of_straw,
    the_scarecrow_king, mare_of_night, the_farmers_wife, many_crows, silo_worm, the_reaper_of_rows, the_hollow_bull, husk_queen, the_thing_in_the_corn, the_old_owner]
