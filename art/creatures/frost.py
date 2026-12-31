from kit import *
ZONE = 'frost'
_chain = Part.chain
Part.chain = lambda s, pts, r, bones, **o: _chain(s, pts, (r, r) if np.isscalar(r) else r, bones, **o)   # one radius for all points
ICE = (.60, .72, .78); DICE = (.34, .46, .54); SNOW = (.86, .89, .92); DSNOW = (.55, .55, .54); WHITE = (.9, .9, .87)

_add, _fur, _cards = Part._add, Creature.fur, Creature.cards
def _madd(s, lo, hi, f, bone, mat, tint, k, d, carve): m = getattr(s.c, 'remap', {}); return _add(s, lo, hi, f, bone, m.get(mat or s.mat, mat), tint, k, d, carve)
def _mfur(c, kind='card_fur', on=None, n=250, size=(.12, .25), **o):   # finer locks: narrow, more of them, combed flatter
    if kind == 'card_fur': n, size = int(n * 1.45), (size[0] * .58, size[1] * 1.05); o['seg'] = 1; o['lift'] = o.get('lift', .35) * .6
    return _fur(c, kind, on, n, size, **o)
def _mcards(c, kind, at, dirs, size, *a, **o):
    if kind == 'card_fur': at = np.repeat(np.atleast_2d(at), 2, 0); dirs = np.repeat(np.atleast_2d(dirs), 2, 0) if np.ndim(dirs) == 2 else dirs; at = at + c.rng.normal(0, size[0] * .12, at.shape); size = (size[0] * .5, size[1])
    return _cards(c, kind, at, dirs, size, *a, **o)
Part._add, Creature.fur, Creature.cards = _madd, _mfur, _mcards

def icicles(c, q, pts, L, bone, r=.03, tint=ICE, up=1, mat='ice'):
    for p in pts: l = L * c.rng.uniform(.4, 1.25); p = np.asarray(p, 'f8'); q.cap(p, p + V(c.rng.normal(0, .06) * l, c.rng.normal(0, .06) * l, -l * up), r * c.rng.uniform(.7, 1.3), .004, bone, mat=mat, tint=tint, k=r * .6, d=('lump', r * .25, 9))
def snowbase(c, q, r, h=.16, bone='root', y=0., tint=SNOW, x=0.):
    q.ell((x, y, -.04), (r, r * .85, h), bone, mat='snow', tint=tint, d=('lump', h * .55, 3.2), k=.10)
    for i in range(6): a = i * 1.05 + c.rng.uniform(0, .6); q.ell((x + math.cos(a) * r * .7, y + math.sin(a) * r * .62, 0), (r * .3, r * .26, h * c.rng.uniform(.6, 1.3)), bone, mat='snow', tint=tint, d=('lump', h * .3, 5), k=.10)
def trousers(c, J, b, tint, r=1., boots=(.20, .16, .13), mat='cloth', bmat='leather'):
    u = J['u']
    for s in 'LR':
        t, sh, f = J['thigh.' + s], J['shin.' + s], J['foot.' + s]
        b.chain([t, sh, lerp(sh, f, .72)], [.092 * u * r, .072 * u * r, .064 * u * r], ['thigh.' + s, 'shin.' + s], mat=mat, tint=tint, d=('fold', .012 * u, 5), k=.03 * u)
        b.chain([lerp(sh, f, .6), f + V(0, 0, .01 * u)], [.062 * u * r, .056 * u], 'shin.' + s, mat=bmat, tint=boots, d=('wrinkle', .008 * u, 9), k=.02 * u); b.cap(f + V(0, .02 * u, -.01 * u), J['toe.' + s] + V(0, 0, .012 * u), .050 * u, .042 * u, 'foot.' + s, mat=bmat, tint=boots, k=.02 * u)
def coat(c, J, b, tint, hem=.9, w=1., folds=8, depth=.12, ragged=.12, sleeve=.95, mat='cloth', d=('lump', .02, 5), flare=1.):
    u = J['u']; n, ch, hp = J['neck'], J['chest'], J['hips']; o = dict(mat=mat, tint=tint, d=d)
    b.robe([(n[0], n[1] + .02 * u, n[2] + .05 * u, .075 * u, .085 * u), (n[0], n[1] + .02 * u, n[2] - .05 * u, .185 * u * w, .125 * u * w), (ch[0], ch[1] + .01 * u, ch[2], .20 * u * w, .15 * u * w), (hp[0], hp[1], hp[2] + .08 * u, .165 * u * w, .14 * u * w), (hp[0], hp[1], lerp(hp[2], hem, .5), .20 * u * w * flare, .17 * u * w * flare), (hp[0], hp[1] + .02 * u, hem, .24 * u * w * flare, .21 * u * w * flare)], ['neck', 'chest', 'spine', 'hips', 'hips'], folds=folds, depth=depth, ragged=ragged, **o)
    for s in 'LR':
        a, f, h = J['arm.' + s], J['fore.' + s], J['hand.' + s]; b.chain([a, lerp(a, f, .5), f, lerp(f, h, sleeve)], [.085 * u * w, .072 * u * w, .066 * u * w, .062 * u * w], ['arm.' + s, 'arm.' + s, 'fore.' + s], **{**o, 'd': ('fold', .010 * u, 5)}, k=.04 * u)
def hood(c, J, b, tint, trim=None, mat='cloth', deep=.10, bone='head'):
    u = J['u']; h = lerp(J['head'], J['top'], .48); n = J['neck']; o = dict(mat=mat, tint=tint, d=('wrinkle', .010 * u, 6))
    b.ell(h + V(0, .025 * u, .01 * u), V(.108, .13, .135) * u, bone, k=.04 * u, **o); b.cap(n + V(0, .02 * u, .0), h + V(0, .03 * u, -.04 * u), .10 * u, .10 * u, 'neck', k=.05 * u, **o); b.ell(h + V(0, -.11 * u, -.005 * u), V(.068, deep, .090) * u, bone, carve=True, mat='black', k=.012 * u)
    if trim:
        a = np.linspace(0, 6.283, 46, endpoint=False); p = h + np.stack([np.cos(a) * .080 * u, np.full(46, -.088 * u), np.sin(a) * .105 * u - .004 * u], 1); dr = np.stack([np.cos(a), np.full(46, -.55), np.sin(a)], 1); c.cards('card_fur', p, dr, (.07 * u, .085 * u), bone, trim, .3, 1, .4)
    return h
def fangs(c, T, tint=(.72, .66, .52), L=.3, r=.022, down=1, x=.05, y=.86, z=-.06, bone='head', S=1.):
    f = c.part('fang', 'bone', .012 * S, .08, k=.004)
    for s in (1, -1): a = T(s * x, y, z); f.chain([a, a + V(0, -.02 * S, -L * .5 * down), a + V(0, .03 * S, -L * down)], [r, r * .75, .003], bone, tint=tint)
def face(c, f, fc, s, bone, tint, mouth=.4, tilt=0., eyes=True, mat='skin', bone_eye=None):
    R = rotm((0, tilt, 0)); P = lambda x, y, z: np.asarray(fc, 'f8') + R @ (V(x, y, z) * s); F = dict(tint=tint, bone=bone, mat=mat); E = dict(bone=bone, carve=True, rot=(0, tilt, 0))
    f.ell(P(0, .1, .06), V(.40, .48, .56) * s, rot=(0, tilt, 0), k=.1 * s, **F); f.ell(P(0, -.12, -.30), V(.25, .28, .30) * s, k=.12 * s, **F)
    f.cap(P(0, -.34, .14), P(0, -.46, -.10), .055 * s, .075 * s, k=.05 * s, **F); f.cap(P(-.22, -.30, .20), P(.22, -.30, .20), .07 * s, k=.06 * s, **F)
    for x in (1, -1): f.ell(P(x * .17, -.40, .08), V(.095, .12, .075) * s, k=.05 * s, **E); f.ell(P(x * .27, -.26, -.16), V(.09, .14, .14) * s, k=.08 * s, **E); f.cap(P(x * .16, -.32, -.03), P(x * .29, -.20, .0), .05 * s, k=.05 * s, **F)
    f.ell(P(0, -.42, -.32), V(.10, .16, .05 + .17 * mouth) * s, mat='black', k=.02 * s, **E)
    if eyes:
        for i, x in enumerate((1, -1)): c.eye(P(x * .165, -.275, .075), .052 * s, bone_eye or bone, tint=(.75, .8, .85))

def frozen_walker():
    c = Creature('frost-frozen-walker', 3.0, 7000, seed=3, near='reach'); J = biped(c, 3.0, arm=1.1, hunch=14, shoulder=1.05, finger=1.3, spread=17, elbow=26, knee=7, asym=.09); u = J['u']
    human(c, thin=.66, mat='ice', tint=(.52, .62, .68), tris=3300, face='gaunt', mouth=.5, eyetint=(.7, .8, .85))
    q = c.part('frost', 'snow', c.height / 150, .8, k=.05); L = ('lump', .035, 7)
    for s in 'LR': q.ell(J['arm.' + s] + V(0, .02, .075 * u), V(.055, .06, .022) * u, 'clav.' + s, tint=SNOW, d=('lump', .02, 9)); q.chain([J['thigh.' + s], J['shin.' + s], J['foot.' + s]], [.088 * u, .066 * u, .062 * u], ['thigh.' + s, 'shin.' + s], mat='cloth', tint=(.28, .30, .33), d=('wrinkle', .018, 7)); q.ell(J['shin.' + s] + V(0, -.05 * u, -.04), V(.055, .04, .10) * u, 'shin.' + s, tint=SNOW, d=L); q.ell(J['foot.' + s] + V(0, -.05, 0), V(.09, .14, .06) * u, 'foot.' + s, tint=SNOW, d=L)
    q.ell(J['top'] + V(0, .04, -.03), V(.075, .09, .045) * u, 'head', tint=SNOW, d=L); b = c.part('rags', 'cloth', c.height / 120, .5, k=.03); h, sp = J['hips'], J['chest']
    for s in 'LR': b.chain([J['arm.' + s], J['fore.' + s], lerp(J['fore.' + s], J['hand.' + s], .3)], [.066 * u, .056 * u, .06 * u], ['arm.' + s, 'fore.' + s], tint=(.30, .33, .36), d=('wrinkle', .02, 7))
    b.robe([(0, J['neck'][1] + .02, J['neck'][2] - .05 * u, .185 * u, .11 * u), (0, sp[1], sp[2] - .0, .168 * u, .125 * u), (0, h[1], h[2] + .1, .165 * u, .135 * u), (0, h[1], h[2] - .22, .18 * u, .15 * u), (0, h[1], h[2] - .55, .19 * u, .17 * u)], ['chest', 'spine', 'hips', 'hips'], folds=9, depth=.13, ragged=.2, tint=(.30, .33, .36), d=('lump', .02, 8))
    ic = c.part('ici', 'ice', .02, .7, k=.02)
    for s in 'LR': a, b_ = J['fore.' + s], J['hand.' + s]; icicles(c, ic, [lerp(a, b_, t) for t in (.05, .2, .38, .55, .75, .9)], .30, 'fore.' + s, .022); icicles(c, ic, [lerp(J['arm.' + s], a, t) for t in (.4, .65, .85)], .22, 'arm.' + s, .022)
    m = J['mouth']; icicles(c, ic, [m + V(x * .03 * u, .015 * u, -.03 * u) for x in (-1.3, -.7, 0, .6, 1.2)], .24, 'head', .018); c.fur('card_needle', None, 130, (.05, .09), tint=(.85, .9, .93), lift=.7, seg=1); c.fur('card_hair', ['head'], 40, (.10, .34), where=lambda p: p[:, 1] > J['head'][1] - .02, tint=(.55, .58, .6), droop=1.4); return c.finish()

def snow_hare_beast():
    c = Creature('frost-snow-hare-beast', 1.5, 7000, seed=8); t = (.62, .61, .59); W = (.66, .65, .63); B = (.50, .47, .43)
    J = quadruped(c, .92, length=.74, legs=.46, neck=.30, neckup=58, headlen=.36, tail=.10, tailup=30, thin=.80, crouch=.5, ribs=.5, tint=t, paws=1.35); q = c.parts[0]; hp = J['hips']; sp = J['chest'] if 'chest' in J else hp + V(0, -.45, 0)
    q.ell(hp + V(0, -.10, .06), (.17, .32, .22), 'hips', tint=t, k=.1)          # arched back, big haunches
    for x in (1, -1): q.ell(hp + V(x * .15, -.02, -.16), (.11, .25, .25), 'hleg0.' + ('L' if x > 0 else 'R'), rot=(28, 0, 0), tint=t, k=.07)
    h = J['head']; no = h + (J['nose'] - h) * .86; T = beasthead(c, 'cat', h, no, q, tint=t, ears=0, eyes=(.75, .50, .32), eyesize=1.0); L = J['skL']
    q.cap(T(0, .55, -.02), T(0, .97, -.07), .20 * L, .13 * L, 'head', tint=t, k=.05 * L)      # long blunt muzzle
    e = c.part('ears', 'fur', .012, .35, k=.02)
    for x in (1, -1):
        a = T(x * .13, .06, .18); m = a + V(x * .10, .10, .25); z = m + (V(.05, .10, .26) if x > 0 else V(-.17, .13, .12)); e.chain([a, lerp(a, m, .5), m, lerp(m, z, .7)], [.034, .068, .075, .045], 'head', tint=t, flat=.4, d=('wrinkle', .006, 12)); e.cap(lerp(m, z, .7), z, .032, .008, 'head', tint=(.10, .09, .08), flat=.35, k=.02)
    f = c.part('fang', 'bone', .008, .08, k=.004)
    for x in (1, -1): f.chain([T(x * .035, .93, -.14), T(x * .036, .93, -.23), T(x * .03, .90, -.31 - .03 * x)], [.012, .010, .003], 'head', tint=(.62, .58, .50))
    bd = ['spine', 'hips', 'chest', 'neck', 'neck2', 'hleg0.L', 'hleg0.R', 'fleg0.L', 'fleg0.R']
    c.fur('card_fur', bd, 540, (.055, .075), tint=W, flow=(0, 1, -.7), lift=.14, droop=.3); c.fur('card_fur', bd, 230, (.05, .07), tint=B, flow=(0, 1, -.7), lift=.16, droop=.3); c.fur('card_fur', ['hleg1.L', 'hleg1.R', 'fleg1.L', 'fleg1.R', 'tail0', 'tail1'], 130, (.05, .07), tint=W, flow=(0, .4, -1), lift=.2); return c.finish()
def skull_t(J):
    at, L = J['head'], np.linalg.norm(J['nose'] - J['head']); R = frame(J['head'], J['nose']); return lambda x, y, z: at + R @ (V(x, y, z) * L)

def rotten_snowman():
    c = Creature('frost-rotten-snowman', 2.8, 7000, seed=5); J = rooted(c, 2.75, bend=.03); q = c.part('body', 'snow', .021, k=.10); D = ('lump', .085, 3.4); g = (.60, .59, .57)
    q.ell((.03, .05, .52), (.86, .80, .66), 's0', tint=(.52, .50, .47), d=D); q.ell((-.07, .02, 1.36), (.60, .57, .52), 's2', tint=g, d=D); q.ell((.09, -.08, 2.12), (.40, .40, .43), 'head', rot=(0, 9, 0), tint=(.66, .66, .65), d=('lump', .05, 5)); q.cap((.0, 0, 1.7), (.05, -.02, 1.95), .27, .26, 's4', tint=g)
    q.ell((.10, -.50, 1.99), (.17, .33, .19), 'head', rot=(0, 14, 0), carve=True, mat='black', k=.05); q.ell((.0, -.46, 1.80), (.10, .16, .16), 'head', carve=True, k=.06); q.ell((.42, -.62, 1.18), (.16, .2, .24), 's2', carve=True, k=.1)
    for x, z in ((-.07, 2.29), (.25, 2.33)): q.ell((x, -.42, z), (.085, .10, .08), 'head', carve=True, k=.04); q.ell((x, -.375, z), (.052, .05, .047), 'head', mat='stone', tint=(.16, .16, .17), k=.006, d=('lump', .012, 14))
    for z, x in ((1.62, -.05), (1.36, -.03), (1.08, -.1)): q.ell((x, -.56, z), (.05, .05, .05), 's2', mat='stone', tint=(.2, .2, .2), k=.01)
    w = c.part('arms', 'bark', .013, .55, k=.012); B = ('bark', .008, 12); c.bone('armL', (.5, 0, 1.55), (1.3, -.2, 1.2), 's2'); c.bone('armR', (-.55, 0, 1.6), (-1.2, -.1, 2.1), 's2')
    for bn, P in (('armL', [(.35, 0, 1.52), (.85, -.10, 1.32), (1.12, -.32, .98), (1.20, -.52, .62)]), ('armR', [(-.45, 0, 1.55), (-.92, -.05, 1.78), (-1.16, -.16, 2.18)])):
        P = [V(*p) for p in P]; w.chain(P, [.045, .022], bn, tint=(.36, .29, .24), d=B); e, dr = P[-1], unit(P[-1] - P[-2])
        for i in range(5): v = unit(dr + V((i - 2) * .30, -.25 + .1 * i, .1 * (i % 2))); w.chain([e - dr * .05 * i, e + v * .16, e + v * .30 + V(0, -.05, -.04)], [.016, .011, .004], bn, tint=(.33, .27, .22), d=B)
    w.chain([V(.10, -.42, 2.17), V(.13, -.62, 2.12), V(.10, -.78, 2.04)], [.035, .024, .006], 'head', tint=(.38, .30, .23), d=B); q.ell((0, 0, -.05), (1.2, 1.1, .20), tint=(.62, .62, .62), d=('lump', .1, 3))
    icicles(c, q, [(.10 + .13 * math.cos(a), -.40, 1.99 + .15 * math.sin(a)) for a in (.5, 1., 1.5, 2.1, 2.6)], .13, 'head', .018); c.fur('card_twig', ['s0', 's2'], 34, (.14, .28), tint=(.4, .33, .28), lift=1, seg=1); c.fur('card_needle', ['s0', 's2', 'head'], 40, (.12, .2), tint=(.4, .36, .28), lift=.5, seg=1); c.fur('card_twig', ['head'], 16, (.16, .40), where=lambda p: p[:, 2] > 2.36, tint=(.35, .28, .23), lift=1.4, flow=(0, .2, 1), seg=1); return c.finish()

def ice_spider():
    c = Creature('frost-ice-spider', 1.3, 7000, seed=7); J = spider(c, .82, legs=8, span=1.75, body=.30, thick=.040, mat='ice', tint=(.46, .60, .68), knee=1.65, abdomen=1.5, d=('crack', .016, 5), wob=.06); q = c.parts[0]
    a = V(0, .55, .75); g = c.rng
    for i in range(26): v = unit(V(g.normal(), abs(g.normal()) * .9, abs(g.normal()) + .2)); p = a + v * V(.22, .28, .20); q.cap(p, p + v * g.uniform(.08, .30), .034, .004, 'hips', tint=ICE, k=.015)
    c.fur('card_needle', None, 260, (.05, .10), tint=(.75, .82, .86), lift=.8, seg=1); return c.finish()

def frost_hand():
    c = Creature('frost-frost-hand', 1.9, 7000, seed=6); q = c.part('hand', 'ice', c.height / 160, k=.04)
    hand_shape(c, q, (0, .05, .42), 1.25, fingers=4, open_=.30, r=.085, tint=(.50, .62, .69), d=('crack', .022, 5), wob=.03); q.cap((0, .06, -.1), (0, .05, .55), .24, .19, 'root', tint=(.42, .54, .62), d=('crack', .03, 4)); snowbase(c, q, .85, .2)
    t = [b for b in c.order if b.startswith('g')]
    q.ell((.02, .14, .98), (.24, .12, .18), 'palm', mat='snow', tint=SNOW, d=('lump', .05, 6)); q.ell((0, .1, .5), (.27, .22, .14), 'root', mat='snow', tint=SNOW, d=('lump', .05, 6))
    icicles(c, q, [(.26 * math.cos(a), .06 + .22 * math.sin(a), .62) for a in np.linspace(0, 6, 11)], .32, 'palm', .030); c.fur('card_needle', t + ['palm'], 260, (.05, .10), tint=(.8, .85, .88), lift=.8, seg=1); return c.finish()

def hungry_fox():
    c = Creature('frost-hungry-fox', 1.3, 6600, seed=14); t = (.61, .60, .57); W = (.66, .65, .62); G = (.48, .46, .43)
    J = quadruped(c, 1.05, length=1.42, legs=.66, neck=.46, neckup=4, headlen=.38, tail=.80, tailup=-58, thin=.60, crouch=.15, ribs=.6, tint=t, step=.9); beasthead(c, 'fox', J['head'], J['nose'], c.parts[0], tint=(.60, .58, .55), ears=1.05, eyes=(.55, .55, .45), eyesize=1.0)
    N = ['neck', 'neck2', 'chest']; B = ['spine', 'hips', 'hleg0.L', 'hleg0.R', 'fleg0.L', 'fleg0.R']; Tl = ['tail0', 'tail1', 'tail2']
    for tint, f in ((W, 1.), (G, .5)):
        c.fur('card_fur', N, int(250 * f), (.05, .085), tint=tint, flow=(0, .9, -.6), lift=.14, droop=.3); c.fur('card_fur', B, int(300 * f), (.048, .065), tint=tint, flow=(0, 1, -.5), lift=.10, droop=.25); c.fur('card_fur', Tl, int(170 * f), (.06, .12), tint=tint, flow=(0, .7, -1), lift=.30)
    return c.finish()

def snow_crawler():
    c = Creature('frost-snow-crawler', 1.2, 7000, seed=21); t = (.60, .60, .60)
    J = quadruped(c, .92, length=1.25, legs=.86, neck=.36, neckup=-4, headlen=.30, tail=.0, thin=.52, crouch=.35, ribs=1.3, foot='hand', mat='skin', tint=t, paws=1.7); q = c.parts[0]; f = c.part('face', 'skin', .009, .5, k=.03); h = lerp(J['head'], J['nose'], .5); face(c, f, h + V(0, .03, .02), .28, 'head', (.62, .61, .60), mouth=.75, tilt=16)
    for i in range(9): p = lerp(J['chest'], J['hips'], i / 8); q.ell(p + V(0, 0, .13), (.022, .035, .03), 'spine' if i > 2 else 'chest', tint=t, k=.025)
    c.fur('card_hair', ['head'], 190, (.07, .50), where=lambda p: p[:, 1] > h[1] + .03, tint=(.66, .66, .65), droop=1.6, lift=.2); c.fur('card_fur', ['spine', 'chest', 'hips'], 120, (.08, .14), where=lambda p: p[:, 2] > .75, tint=SNOW, flow=(0, 1, -.3), lift=.2); return c.finish()

def frozen_crow():
    c = Creature('frost-frozen-crow', 1.6, 7000, seed=4); c.remap = {'scales': 'bone', 'wetskin': 'bone', 'snow': 'ice'}; J = bird(c, 1.55, lean=28, legs=.26, neck=.10, fat=.95, tint=(.13, .13, .15), headr=.125); feathers(c, J, (.15, .15, .17), .17)
    J.setdefault('nose', J['head'] + V(.05, -.42, -.09)); beasthead(c, 'bird', J['head'], J['nose'], c.parts[0], mat='feather', tint=(.14, .14, .16), ears=0, eyes=(.85, .75, .5)); q = c.part('ice', 'ice', .018, .9, k=.05); B = J['body'] if hasattr(J['body'], 'cap') else c.parts[0]; ch, hp, hd = J['chest'], J['hips'], J['head']; D = ('lump', .03, 6)
    q.ell(lerp(ch, hp, .3) + V(.17, .06, .05), (.12, .20, .27), 'chest', rot=(-25, 0, 0), tint=ICE, d=D); q.ell(hd + V(-.05, .03, .06), (.11, .13, .10), 'head', tint=ICE, d=D); q.ell(hp + V(-.12, .12, .02), (.13, .20, .16), 'hips', tint=ICE, d=D)
    icicles(c, q, [lerp(ch, hp, t) + V(x, -.10 + .25 * t, -.12) for t, x in ((0, .2), (.2, .22), (.5, .2), (.8, .15), (.1, -.2), (.4, -.2), (.8, -.15), (1.1, .05), (1.2, -.08))], .30, 'hips', .024); icicles(c, q, [lerp(hd, J['nose'], t) + V(0, 0, -.02) for t in (.45, .6, .8, .95)], .16, 'head', .013); snowbase(c, q, .5, .12)
    c.fur('card_needle', None, 120, (.05, .10), tint=(.75, .8, .84), lift=.7, seg=1); return c.finish()

def buried_coat():
    c = Creature('frost-buried-coat', 1.6, 7000, seed=9); J = thing(c, 1.6); q = c.part('coat', 'cloth', .0125, k=.05); t = (.36, .31, .24); D = ('wrinkle', .018, 6)
    q.robe([(0, .02, 1.24, .13, .14), (0, .03, 1.10, .34, .21), (.01, .03, .82, .37, .25), (.03, .02, .48, .40, .29), (.05, .02, .05, .48, .36)], ['s2', 's1', 's0', 's0'], folds=8, depth=.13, ragged=.02, tint=t, d=D)
    h = V(.05, -.05, 1.38); q.ell(h, (.185, .21, .22), 'head', tint=t, d=D); q.ell(h + V(.0, -.20, -.02), (.118, .20, .148), 'head', carve=True, mat='black', k=.012)
    q.chain([V(.30, .02, 1.06), V(.52, -.12, .78), V(.50, -.45, .66)], [.115, .10, .092], 's1', tint=t, d=D); q.chain([V(-.30, .02, 1.06), V(-.47, .0, .70), V(-.50, -.06, .30)], [.115, .10, .095], 's1', tint=t, d=D); q.ell((.50, -.55, .655), (.066, .10, .066), 's1', carve=True, mat='black', k=.01)
    q.cap((.0, -.24, 1.12), (.03, -.31, .30), .016, bone='s0', tint=(.22, .19, .15), k=.012); q.cap((-.40, 0, .56), (.44, 0, .56), .0, bone='s0')
    for z in (1.0, .8, .62): q.ell((.05, -.265 - (1 - z) * .06, z), (.024, .016, .024), 's0', mat='bone', tint=(.35, .3, .22), k=.003)
    L = ('lump', .045, 6); q.ell((.33, .03, 1.12), (.14, .13, .06), 's2', mat='snow', tint=SNOW, d=L); q.ell((-.30, .04, 1.13), (.15, .13, .055), 's2', mat='snow', tint=SNOW, d=L); q.ell(h + V(0, .06, .18), (.14, .14, .06), 'head', mat='snow', tint=SNOW, d=L); snowbase(c, q, .85, .26, y=.05); icicles(c, q, [(.5 + x, -.3 + y, .60) for x, y in ((0, 0), (.03, .1), (-.03, -.1), (.04, -.14))], .22, 's1', .018)
    a = np.linspace(0, 6.283, 44, endpoint=False); c.cards('card_fur', h + np.stack([np.cos(a) * .135, np.full(44, -.15), np.sin(a) * .165 - .02], 1), np.stack([np.cos(a), np.full(44, -.5), np.sin(a)], 1), (.11, .13), 'head', (.52, .47, .40), .3, 1, .4); return c.finish()

def icicle_jaw():
    c = Creature('frost-icicle-jaw', 1.7, 7000, seed=12); J = thing(c, 1.5); g = c.rng; q = c.part('bank', 'snow', .018, k=.10); D = ('lump', .07, 3.4); R = (.30, .30, .31); c.bone('jaw', (0, .7, .9), (0, -.6, 1.1), 'root')
    # a rock ledge with old snow on it; under it a low den, and something looks out
    q.ell((0, .50, .45), (1.45, .75, .66), 'root', mat='stone', tint=R, d=('crack', .06, 3))
    for x, y, z, a, b, h, r in ((-.55, .02, 1.02, .62, .55, .17, -9), (.35, -.10, 1.12, .72, .58, .19, 6), (.95, .15, .86, .48, .50, .17, 22), (-1.05, .2, .72, .42, .48, .20, -26)): q.box((x, y, z), (a, b, h), .13, 'jaw', rot=(g.uniform(-6, 9), r, g.uniform(-14, 14)), mat='stone', tint=np.array(R) * g.uniform(.8, 1.3), d=('lump', .09, 3.5), k=.11)
    for x, y, z, a, b, h in ((-.55, .04, 1.24, .64, .56, .15), (.38, .06, 1.36, .66, .56, .17), (1.0, .2, 1.06, .48, .5, .15), (-1.05, .22, .95, .44, .5, .15), (.1, .5, 1.42, .7, .45, .16)): q.ell((x, y, z), (a, b, h), 'jaw', tint=(.66, .68, .70), d=D)
    q.ell((-.95, -.25, .12), (.55, .5, .26), 'root', tint=(.60, .61, .62), d=D); q.ell((1.05, -.2, .10), (.5, .5, .30), 'root', tint=(.60, .61, .62), d=D)
    q.ell((.05, -.30, .50), (.82, .85, .36), 'root', carve=True, mat='black', k=.06); q.ell((-.35, -.2, .60), (.50, .7, .30), 'root', carve=True, mat='black', rot=(0, 14, 0), k=.06)
    [c.eye((x, -.02, z), .034, 'root', (.45, .43, .36)) for x, z in ((.10, .47), (.31, .50))]
    i = c.part('teeth', 'ice', .014, .9, k=.02)
    for x in np.sort(g.uniform(-.98, 1.05, 44)):
        z = 1.0 - .30 * abs(x) ** 2.2; l = g.choice([.10, .16, .24, .40, .58], p=[.3, .28, .22, .13, .07]) * g.uniform(.8, 1.2); p = V(x, -.50 + .28 * x * x + g.uniform(-.06, .10), z); m = p - V(g.normal(0, .012), 0, l * .4); i.chain([p + V(0, 0, .05), m, p - V(g.normal(0, .02), 0, l)], [.034 + l * .05, .018 + l * .03, .003], 'jaw', tint=np.array((.42, .50, .54)) * g.uniform(.8, 1.15), d=('lump', .008, 12))
    snowbase(c, q, 1.35, .10, tint=(.58, .59, .60)); c.fur('card_grass', ['root'], 60, (.05, .28), where=lambda p: p[:, 2] < .35, tint=(.34, .29, .20), lift=1, seg=1); c.fur('card_twig', ['jaw'], 16, (.08, .3), tint=(.25, .21, .18), lift=1, seg=1)
    c.anim('idle', 5, lambda p: {'jaw': (-1 * rise(p), 0, 0)}, False); c.anim('near', 4.5, lambda p: {'jaw': (-9 * hold(p) + .6 * S_(p, 7) * hold(p), 0, 0)}, False); return c.finish()

def sled_bones():
    c = Creature('frost-sled-bones', 1.8, 7000, seed=15); c.remap = {'leather': 'cloth'}; c.kind = 'thing'; c.J = {'n': 0}; c.bone('dog', (0, -1.3, 1.0), (0, -.6, 1.0)); c.bone('neck', (0, -1.55, 1.05), (0, -1.8, 1.3), 'dog'); c.bone('head', (0, -1.8, 1.32), (0, -2.2, 1.3), 'neck')
    w = c.part('sled', 'wood', .020, 1., k=.012); W = dict(tint=(.40, .34, .28), d=('bark', .006, 8))
    for x in (.36, -.36):
        w.chain([V(x, 1.75, .06), V(x, .2, .05), V(x, -.25, .12), V(x, -.48, .38), V(x, -.42, .62)], .034, 'root', **W); w.chain([V(x, 1.55, .42), V(x, -.42, .44)], .028, 'root', **W); w.chain([V(x, 1.45, .06), V(x * .95, 1.75, .9), V(x * .85, 1.95, 1.42)], [.034, .026], 'root', **W)
        for y in (1.45, .75, .1): w.cap((x, y, .06), (x, y, .43), .024, bone='root', **W)
    w.chain([V(.31, 1.95, 1.42), V(-.31, 1.95, 1.40)], .028, 'root', **W); w.cap((-.36, -.43, .60), (.36, -.43, .62), .03, bone='root', **W)
    for i in range(6): w.box((-.02 + .02 * (i % 3), -.15 + i * .31, .47), (.40, .10, .014), .008, 'root', rot=(0, (-1) ** i * 2, i * 3 - 6), **W)
    s = c.part('load', 'cloth', .022, .5, k=.05); s.ell((.03, .95, .72), (.30, .52, .24), tint=(.30, .28, .25), d=('fold', .03, 5)); s.ell((-.05, .30, .62), (.27, .25, .17), tint=(.36, .30, .24), d=('wrinkle', .03, 6)); s.ell((.02, .85, .92), (.28, .55, .09), mat='snow', tint=SNOW, d=('lump', .05, 5)); s.ell((0, .7, 0), (1.0, 1.4, .10), mat='snow', tint=SNOW, d=('lump', .06, 4)); s.ell((0, -1.2, -.02), (.6, .8, .09), mat='snow', tint=SNOW, d=('lump', .06, 4))
    for x in (.12, -.12): s.chain([V(x, -.45, .5), V(x * 1.4, -.8, .70), V(x * 1.3, -1.5, .92)], .012, 'root', mat='leather', tint=(.24, .18, .13), k=.004)
    q = c.part('dog', 'bone', .0125, 1.2, k=.014); B = dict(tint=(.70, .65, .55), d=('lump', .006, 14)); sp = [V(0, -.62, .93), V(0, -.85, 1.02), V(0, -1.15, 1.03), V(0, -1.45, 1.0), V(0, -1.62, 1.10), V(0, -1.82, 1.30)]
    q.chain(sp, .024, ['dog'] * 3 + ['neck'] * 2, **B)
    for i in range(26): p = lerp(sp[int(i / 26 * 5)], sp[int(i / 26 * 5) + 1], i / 26 * 5 % 1); q.cap(p, p + V(0, .02, .055), .022, .010, 'dog' if i < 16 else 'neck', **B)
    for i in range(9):
        y = -.92 - .065 * i; r = .15 - .008 * abs(i - 4); 
        for x in (1, -1): q.chain([V(0, y, 1.02), V(x * r, y - .01, .93), V(x * r * .95, y - .05, .78), V(x * .03, y - .09, .69)], [.013, .010], 'dog', **B)
    q.cap((0, -1.05, .69), (0, -1.55, .74), .016, bone='dog', **B); q.ell((0, -.64, .92), (.10, .12, .05), 'dog', **B)
    for x in (.11, -.11):
        z = .04 if x > 0 else -.05
        q.chain([V(x, -.62, .90), V(x * 1.1, -.76 + z, .56), V(x * 1.1, -.52 + z, .32), V(x * 1.1, -.62 + z, .05), V(x * 1.1, -.72 + z, .03)], [.028, .022, .016, .014, .012], 'dog', **B); q.chain([V(x, -1.40, 1.0), V(x * 1.1, -1.55, .74), V(x * 1.1, -1.38 - z, .46), V(x * 1.1, -1.46 - z, .05), V(x * 1.1, -1.56 - z, .03)], [.030, .024, .016, .014, .012], 'dog', **B)
    q.chain([V(0, -.62, .93), V(0, -.42, .84), V(0, -.32, .62)], [.016, .006], 'dog', **B); skull(c, 'wolf', V(0, -1.80, 1.34), V(.05, -2.22, 1.25), gape=16, eyes=(.6, .7, .75), tris=.6)
    c.anim('idle', 5, lambda p: {'neck': (2 * S_(p), 0, 3 * S_(p, 1, .2)), 'head': (3 * S_(p, 1, .3), 6 * twitch(p, .6), 14 * twitch(p, .6, .06))}, False); c.anim('near', 4.5, lambda p: {'neck': (-10 * hold(p), 0, 8 * hold(p)), 'head': (-6 * hold(p), 16 * hold(p), 14 * hold(p))}, False); return c.finish()

def blind_seal():
    c = Creature('frost-blind-seal', 1.2, 7000, seed=16); c.kind = 'thing'; t = (.36, .37, .38); P = [V(.25, 1.75, .12), V(.12, 1.2, .24), V(0, .6, .33), V(0, .05, .38), V(0, -.32, .62), V(0, -.48, .92)]; b = c.limb('s', P); c.J = {'n': len(b), 'pts': P}; c.bone('head', P[-1], P[-1] + V(0, -.4, .02), b[-1])
    q = c.part('body', 'wetskin', .014, k=.09); D = ('wrinkle', .012, 7); q.chain(P, [.09, .24, .35, .36, .25, .17], b, tint=t, d=D); hd = P[-1] + V(0, -.03, .06); n = hd + V(.02, -.36, -.05); H = dict(bone='head', tint=(.38, .39, .40))
    q.ell(hd, (.165, .20, .165), d=D, **H); q.ell(hd + V(.01, -.17, -.04), (.115, .14, .10), k=.05, **H); q.ell(hd + V(.05, -.27, -.05), (.062, .06, .052), k=.02, **H); q.ell(hd + V(-.05, -.27, -.05), (.062, .06, .052), k=.02, **H); q.ell(hd + V(0, -.31, -.01), (.032, .025, .022), mat='wetskin', bone='head', tint=(.10, .10, .11), k=.006); q.cap(hd + V(-.075, -.27, -.105), hd + V(.075, -.27, -.105), .014, bone='head', carve=True, mat='wetskin', tint=(.05, .05, .05), k=.01)
    for x in (1, -1): q.ell(hd + V(x * .085, -.175, .055), (.042, .04, .036), carve=True, bone='head', k=.02); c.eye(hd + V(x * .078, -.150, .05), .036, tint=(1, 1, 1)); q.chain([V(x * .27, -.10, .28), V(x * .50, -.24, .10), V(x * .66, -.16, .03)], [.10, .085, .035], 's3', flat=.5, tint=(.28, .29, .30)); q.chain([P[0], P[0] + V(x * .15, .28, -.04), P[0] + V(x * .26, .42, -.06)], [.07, .06, .02], 's0', flat=.5, tint=(.28, .29, .30))
    i = c.part('ice', 'ice', .03, .6, k=.03); 
    for a in range(9): v = 6.283 * a / 9; r = c.rng.uniform(.85, 1.1); i.box((math.cos(v) * r, .55 + math.sin(v) * r * 1.35, .02), (.38, .34, .07), .02, rot=(c.rng.uniform(-14, 14), c.rng.uniform(-14, 14), c.rng.uniform(0, 90)), tint=(.55, .66, .72), d=('crack', .03, 3))
    i.ell((0, .6, -.06), (.95, 1.35, .08), mat='ice', tint=(.05, .07, .09)); snowbase(c, i, 1.35, .09, y=.6); w = np.array([hd + V(x * .05, -.30, -.06 - .012 * j) for x in (1, -1) for j in range(5)]); 
    for x in (1, -1): c.cards('card_needle', w[:5] if x > 0 else w[5:], (x, -.4, -.25), (.03, .22), 'head', (.8, .8, .75), .5, 1, .3)
    return c.finish()

def furbody(c, J, tint, w=1., mat='fur', d=('lump', .03, 4), part=None):
    u = J['u']; b = part or c.part('fur', mat, c.height / 130, 1., k=.07 * u); n, ch, sp, hp = J['neck'], J['chest'], J['spine'], J['hips']; o = dict(tint=tint, d=d)
    b.cap(hp, sp, .165 * u * w, .16 * u * w, 'hips', **o); b.cap(sp, ch, .165 * u * w, .185 * u * w, 'spine', **o); b.cap(ch, n + V(0, .03 * u, -.04 * u), .19 * u * w, .13 * u * w, 'chest', **o); b.cap(n, lerp(J['head'], J['top'], .35) + V(0, .05 * u, 0), .10 * u * w, .085 * u, 'neck', **o)
    for s in 'LR':
        a, f, h = J['arm.' + s], J['fore.' + s], J['hand.' + s]; b.ell(a, V(.105, .105, .10) * u * w, 'clav.' + s, **o); b.chain([a, lerp(a, f, .5), f, lerp(f, h, .92)], [.085 * u * w, .080 * u * w, .062 * u * w, .042 * u * w], ['arm.' + s, 'arm.' + s, 'fore.' + s], **o)
        t, k, g = J['thigh.' + s], J['shin.' + s], J['foot.' + s]; b.chain([t, lerp(t, k, .5), k, lerp(k, g, .4), g], [.115 * u * w, .11 * u * w, .080 * u * w, .080 * u * w, .058 * u * w], ['thigh.' + s, 'thigh.' + s, 'shin.' + s, 'shin.' + s], **o)
    return b

def yeti():
    c = Creature('frost-yeti', 4.4, 6900, seed=17, near='rise'); J = biped(c, 4.4, arm=1.28, leg=.86, hunch=30, neck=.6, shoulder=1.25, head=1.05, finger=1.1, spread=15, elbow=20, knee=14, asym=.07); u = J['u']; t = (.88, .86, .82)
    human(c, thin=1.35, mat='skin', tint=(.20, .18, .17), tris=2300, keep=('head', 'hand', 'foot'), face='gaunt', jaw=.5, eyetint=(.9, .65, .4), headscale=1.1); fb = furbody(c, J, t, 1.22); hc = lerp(J['head'], J['top'], .5); fb.ell(hc + V(0, .055, .035) * u, V(.092, .085, .10) * u, 'head', tint=t, d=('lump', .03, 5))
    al = ['clav.L', 'clav.R', 'chest', 'neck', 'arm.L', 'arm.R']; c.fur('card_fur', al, 420, (.26, .62), tint=t, droop=1., lift=.25, flow=(0, .1, -1), part='fur'); c.fur('card_fur', ['spine', 'hips', 'fore.L', 'fore.R', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R'], 400, (.31, .60), tint=(.80, .78, .73), droop=1., lift=.22, flow=(0, .1, -1), part='fur')
    c.fur('card_fur', ['head'], 150, (.14, .36), where=lambda p: (p[:, 1] > hc[1] - .02) | (p[:, 2] > hc[2] + .17) | (p[:, 2] < hc[2] - .24), tint=t, droop=.9, lift=.3); return c.finish()

def ice_widow():
    c = Creature('frost-ice-widow', 3.3, 7000, seed=18, near='reach'); J = biped(c, 3.2, arm=1.18, hunch=10, neck=1.35, shoulder=.8, head=.92, finger=1.9, spread=9, elbow=26, asym=.05); u = J['u']
    human(c, 'female', thin=.6, mat='skin', tint=(.13, .15, .20), tris=2500, keep=('head', 'neck', 'fore', 'hand'), face='hollow', eyetint=(.7, .8, .9)); n, h, t, hp = J['neck'], J['head'], J['top'], J['hips']; b = c.part('gown', 'cloth', c.height / 150, 1., k=.06); w = (.58, .62, .66)
    b.robe([(0, n[1], n[2], .10 * u, .10 * u), (0, n[1] + .02, n[2] - .14, .175 * u, .115 * u), (0, J['chest'][1], J['chest'][2], .16 * u, .125 * u), (0, hp[1], hp[2] + .12, .13 * u, .115 * u), (0, .05, .9, .22 * u, .22 * u), (0, .18, .0, .38 * u, .44 * u)], ['chest', 'chest', 'spine', 'hips', 'hips'], folds=13, depth=.13, ragged=.05, tint=w, d=('lump', .012, 8))
    b.robe([(0, t[1] + .03, t[2] + .05, .03 * u, .04 * u), (0, t[1] + .03, t[2] - .06, .095 * u, .11 * u), (0, h[1] + .06, h[2], .13 * u, .115 * u), (0, n[1] + .13, n[2] - .3, .21 * u, .12 * u), (0, .26, 1.0, .25 * u, .11 * u), (0, .5, .02, .34 * u, .2 * u)], ['head', 'head', 'neck', 'chest', 'hips'], folds=11, depth=.12, ragged=.2, tint=(.66, .70, .74), d=('lump', .012, 8)); hc = lerp(h, t, .45); b.ell(hc + V(0, -.16 * u, -.03 * u), V(.066, .14, .10) * u, 'head', carve=True, k=.02)
    for s in 'LR': a, f, g = J['arm.' + s], J['fore.' + s], J['hand.' + s]; b.chain([a, f, lerp(f, g, .55)], [.058 * u, .05 * u, .075 * u], ['arm.' + s, 'fore.' + s], tint=w, d=('fold', .012, 6)); c.cards('card_web', [lerp(f, g, x) for x in (.1, .25, .4, .5)], (0, .1, -1), (.22, .55), 'fore.' + s, (.7, .74, .78), 1., 2, .3)
    a = np.linspace(-2.6, -.54, 16); c.cards('card_web', hc + np.stack([np.cos(a) * .085 * u, np.sin(a) * .105 * u, np.full(16, .085 * u)], 1), (0, -.15, -1), (.13, .62), 'head', (.72, .77, .82), .3, 3, .2)
    c.fur('card_needle', None, 110, (.07, .12), where=lambda p: p[:, 2] < 2.9, tint=(.75, .8, .84), lift=.6, seg=1, part='gown'); return c.finish()

def frost_wolf():
    c = Creature('frost-frost-wolf', 2.4, 7000, seed=19); t = (.42, .43, .45)
    J = quadruped(c, 1.72, length=1.12, legs=.64, neck=.42, neckup=10, headlen=.44, tail=.50, tailup=-62, thin=.74, crouch=.12, ribs=.8, tint=t, step=1.2, paws=1.2); beasthead(c, 'wolf', J['head'], J['nose'], c.parts[0], tint=(.40, .41, .43), eyes=(.8, .85, .8), gape=10, ears=.9)
    c.fur('card_fur', ['neck', 'neck2', 'chest'], 480, (.17, .36), tint=t, flow=(0, .8, -.6), lift=.45); c.fur('card_fur', ['spine', 'hips', 'fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R'], 420, (.15, .25), tint=t, flow=(0, 1, -.5), lift=.22); c.fur('card_fur', ['tail0', 'tail1', 'tail2'], 150, (.16, .34), tint=t, flow=(0, 1, -.7), lift=.35)
    q = c.part('ice', 'ice', .018, .45, k=.03); P = [lerp(J['chest'], J['hips'], x) for x in np.linspace(-.1, 1, 9)]; icicles(c, q, [p + V((-1) ** i * .16, 0, -.30) for i, p in enumerate(P)], .30, 'spine', .026); icicles(c, q, [lerp(J['neck'], J['head'], x) + V(y, -.05, -.2) for x, y in ((.1, .1), (.3, -.1), (.5, .08), (.7, -.05), (.9, .04))], .34, 'neck', .024); icicles(c, q, [lerp(J['head'], J['nose'], x) + V(y, 0, -.13) for x, y in ((.4, .06), (.6, -.06), (.8, .03))], .15, 'head', .014)
    s = c.parts[0]; [s.ell(p + V(0, 0, .20), (.15, .16, .07), 'spine', mat='ice', tint=SNOW, d=('lump', .05, 6)) for p in P[1:8:2]]; return c.finish()

def lost_explorer():
    c = Creature('frost-the-lost-explorer', 3.1, 7000, seed=31, near='lean'); J = biped(c, 3.05, arm=1.0, hunch=15, neck=.9, shoulder=1.08, spread=12, elbow=30, knee=8, finger=.9, asym=.07); u = J['u']; t = (.30, .25, .19)
    human(c, thin=.7, mat='skin', tint=(.56, .60, .63), tris=1700, keep=('head',), face='hollow', mouth=.25, eyes=False); b = c.part('coat', 'cloth', c.height / 170, 1.1, k=.05); coat(c, J, b, t, hem=.82, w=1.12, folds=7, depth=.09, ragged=.05, d=('wrinkle', .014, 6)); trousers(c, J, b, (.24, .22, .19), 1.15, mat='cloth', bmat='leather'); h = hood(c, J, b, t, trim=(.50, .44, .36), deep=.115)
    for s in 'LR': a, f = J['hand.' + s], J['palm.' + s]; b.cap(lerp(J['fore.' + s], a, .85), f, .062 * u, .055 * u, 'hand.' + s, mat='leather', tint=(.26, .19, .13), d=('wrinkle', .008, 9), k=.02); b.cap(f, f + V(0, -.02, -.085) * u, .053 * u, .035 * u, 'hand.' + s, mat='leather', tint=(.26, .19, .13), k=.02); b.cap(J['palm.' + s] + V(0, -.03, .02) * u, J['palm.' + s] + V(0, -.07, -.03) * u, .022 * u, bone='hand.' + s, mat='leather', tint=(.26, .19, .13), k=.01)
    g = c.part('gog', 'leather', .010, .35, k=.012); e = J['eyes']; e = [np.asarray(x) for x in (e if not isinstance(e, dict) else e.values())][:2]; fw = unit(J.get('fwd', V(0, -1, 0)))
    for p in e: g.cap(p - fw * .02, p + fw * .035, .062, .058, 'head', tint=(.22, .16, .11)); g.cap(p + fw * .02, p + fw * .07, .042, bone='head', carve=True, k=.004); g.ell(p + fw * .015, (.045, .03, .045), 'head', mat='black', tint=(.10, .12, .14), k=.002)
    g.cap(e[0], e[1], .022, bone='head', tint=(.2, .15, .1)); m = np.asarray(J['mouth']); s = c.part('snow', 'snow', .016, .5, k=.03); L = ('lump', .03, 8)
    s.ell(m + V(0, .02, -.05), (.085, .06, .07), 'head', tint=SNOW, d=L); icicles(c, s, [m + V(x, -.01, -.07) for x in (-.07, -.035, 0, .04, .07)], .16, 'head', .02, tint=SNOW, mat='snow')
    for sd in 'LR': s.ell(J['arm.' + sd] + V(0, .02, .085 * u), V(.09, .09, .035) * u, 'clav.' + sd, tint=SNOW, d=L)
    s.ell(h + V(0, .05, .125 * u), V(.08, .10, .035) * u, 'head', tint=SNOW, d=L); ch, hp = J['chest'], J['hips']; b.box(ch + V(0, .21 * u, -.02), V(.13, .075, .15) * u, .03, 'chest', mat='leather', tint=(.25, .19, .13), d=('wrinkle', .01, 7), k=.01); b.cap(ch + V(-.17 * u, .22 * u, .17 * u), ch + V(.17 * u, .22 * u, .17 * u), .055 * u, bone='chest', tint=(.38, .34, .27), k=.01)
    b.chain([ch + V(.15 * u, -.10 * u, .17 * u), ch + V(0, -.165 * u, 0), hp + V(-.17 * u, -.09 * u, .06 * u)], .014 * u, 'chest', mat='leather', tint=(.2, .15, .1), k=.006); c.fur('card_fur', ['hips'], 60, (.12, .16), where=lambda p: p[:, 2] < 1.0, tint=(.46, .42, .36), droop=.6, seg=1, part='coat'); return c.finish()

def bone_reindeer():
    c = Creature('frost-bone-reindeer', 3.4, 7000, seed=32); t = (.38, .34, .30); H = 1.95
    J = quadruped(c, H, length=1.18, legs=.66, neck=.50, neckup=34, headlen=.36, tail=.12, thin=.40, girth=.74, ribs=0, foot='hoof', tint=(.24, .21, .19), step=1.1); T = skull(c, 'deer', J['head'], J['nose'], gape=5, eyes=(.65, .75, .8), tris=.4)
    a = c.part('antlers', 'ice', c.height / 190, .7, k=.02); antlers(c, a, (T(.08, .22, .10), T(-.08, .22, .10)), 1.45, tines=6, spread=1.1, mat='ice', tint=(.52, .62, .67)); icicles(c, a, [T(x, y, -.12) for x, y in ((.05, .5), (-.05, .65), (.03, .8))], .16, 'head', .015)
    q = c.part('ribs', 'bone', .015, .9, k=.016); B = dict(tint=(.66, .60, .50), d=('lump', .008, 10)); ch, hp = J['chest'] + V(0, -.12, 0), J['spine'] + V(0, .15, 0)
    for i in range(11):
        p = lerp(ch, hp, i / 10); r = .30 - .012 * abs(i - 4); z = p[2] + .20
        for x in (1, -1):
            if i == 7 and x > 0: continue
            q.chain([V(0, p[1], z), V(x * r * .75, p[1] + .02, z - .05), V(x * r, p[1] + .06, z - .28), V(x * r * .75, p[1] + .10, z - .52), V(x * r * .25, p[1] + .08, z - .62)], [.026, .024, .021, .018, .014], 'spine' if i > 2 else 'chest', **B)
    sp = [J['hips'] + V(0, .1, .16), J['spine'] + V(0, 0, .19), J['chest'] + V(0, 0, .24), J['neck'] + V(0, .06, .13), lerp(J['neck'], J['head'], .5) + V(0, .08, .1), J['head'] + V(0, .06, .03)]
    for i in range(24): u_ = i / 23 * 4.99; k = int(u_); p = lerp(sp[k], sp[k + 1], u_ % 1); q.cap(p, p + V(0, .05, .10), .032, .012, ['hips', 'spine', 'chest', 'neck', 'neck2'][k], **B)
    q.ell(J['hips'] + V(0, 0, .10), (.20, .20, .07), 'hips', **B)
    for s in 'LR': q.cap(J['ffoot.' + s] + V(0, 0, .02), J['ffoot.' + s] + V(0, .0, .45), .03, .036, 'fleg2.' + s, **B); q.cap(J['hfoot.' + s] + V(0, 0, .02), J['hfoot.' + s] + V(0, .10, .50), .03, .036, 'hleg2.' + s, **B)
    c.fur('card_fur', ['neck', 'neck2', 'chest'], 260, (.16, .42), tint=(.52, .49, .44), droop=1., flow=(0, .4, -1), lift=.3, part='body'); c.fur('card_fur', ['hips', 'hleg0.L', 'hleg0.R', 'fleg0.L', 'fleg0.R'], 170, (.15, .26), tint=t, flow=(0, .6, -1), lift=.2, part='body'); return c.finish()

def avalanche_hound():
    c = Creature('frost-avalanche-hound', 2.2, 7000, seed=33); D = ('lump', .06, 5)
    J = quadruped(c, 1.62, length=1.12, legs=.56, neck=.36, neckup=8, headlen=.46, tail=.42, tailup=-30, girth=1.2, thin=1.15, ribs=0, mat='snow', tint=(.62, .63, .64), paws=1.6, crouch=.12); q = c.parts[0]; beasthead(c, 'bear', J['head'], J['nose'], q, mat='snow', tint=(.60, .61, .62), ears=.8, eyes=(.55, .65, .7), gape=16); g = c.rng
    L = [('chest', J['chest'], .34), ('spine', J['spine'], .30), ('hips', J['hips'], .30), ('neck', J['neck'], .26)]
    for bn, p, r in L:
        for i in range(5): v = unit(V(g.normal(), g.normal() * .6, g.uniform(-.2, 1.2))); q.ell(p + v * r * .85, V(.17, .17, .13) * g.uniform(.8, 1.4), bn, tint=SNOW, d=D, k=.05)
    s = c.part('stones', 'stone', .02, .8, k=.02)
    for bn, p, r in L + [('hleg0.L', J['hips'] + V(.2, 0, -.3), .12), ('fleg0.R', J['chest'] + V(-.22, 0, -.35), .12), ('head', J['head'] + V(0, -.1, .08), .12)]:
        for i in range(4): v = unit(V(g.normal(), g.normal() * .6, g.normal() * .8 + .2)); s.box(p + v * r * 1.12, V(.10, .08, .07) * g.uniform(.6, 1.7), .015, bn, rot=tuple(g.uniform(0, 180, 3)), tint=np.array((.30, .30, .31)) * g.uniform(.7, 1.3), d=('crack', .02, 6))
    for sd in 'LR': q.ell(J['fleg1.' + sd] if 'fleg1.' + sd in J else J['ffoot.' + sd] + V(0, 0, .3), (.13, .14, .24), 'fleg2.' + sd, tint=SNOW, d=D); q.ell(J['hfoot.' + sd] + V(0, .05, .28), (.12, .14, .22), 'hleg2.' + sd, tint=SNOW, d=D)
    i = c.part('ici', 'ice', .02, .5, k=.02); icicles(c, i, [lerp(J['chest'], J['hips'], x) + V((-1) ** k * .15, 0, -.34) for k, x in enumerate(np.linspace(-.1, .9, 9))], .32, 'spine', .032); icicles(c, i, [lerp(J['head'], J['nose'], x) + V(y, 0, -.02) for x, y in ((.55, .09), (.7, .08), (.85, .06), (.55, -.09), (.7, -.08), (.85, -.05))], .17, 'head', .02)
    c.fur('card_twig', ['spine', 'hips', 'chest', 'neck'], 30, (.15, .4), tint=(.34, .28, .23), lift=1.2, flow=(0, 1, 0), seg=1); return c.finish()

def frozen_choir():
    c = Creature('frost-frozen-choir', 3.0, 7000, seed=34); J = thing(c, 3.0); q = c.part('block', 'ice', .026, 1., k=.10); D = ('crack', .05, 2.2); I = (.40, .52, .60)
    q.box((0, .30, 1.15), (1.12, .42, 1.25), .10, 's0', rot=(0, 3, 4), tint=I, d=D); q.box((-.55, .28, 1.9), (.45, .36, .72), .08, 's1', rot=(4, -8, 10), tint=I, d=D); q.box((.62, .34, 1.5), (.50, .36, .95), .08, 's1', rot=(0, 9, -14), tint=I, d=D); q.box((.05, .45, 2.3), (.40, .30, .62), .08, 's1', rot=(3, 5, 20), tint=I, d=D)
    f = c.part('men', 'skin', .0135, 1.1, k=.03); r = c.part('robes', 'cloth', .022, .7, k=.05); g = (.42, .47, .50)
    for i, (x, z, s, tl, w) in enumerate(((-.58, 2.12, .34, -13, .7), (.10, 2.45, .36, 6, 1.), (.72, 1.86, .33, 20, .55))):
        b = f'eye{i}'; c.bone(b, (x, -.26, z), (x, -.5, z), 's1'); face(c, f, (x, -.20, z), s, 's1', g, mouth=w, tilt=tl, bone_eye=b); f.cap((x, -.15, z - .14), (x - tl * .002, -.12, z - .36), .065, .085, 's1', tint=g)
        r.robe([(x, -.10, z - .28, .10, .10), (x, -.08, z - .40, .29, .17), (x, -.08, z - .9, .28, .20), (x, -.06, .1, .32, .25)], 's0', folds=7, depth=.13, ragged=.05, tint=((.22, .24, .27), (.26, .25, .24), (.20, .22, .25))[i], d=('wrinkle', .015, 6))
        for sx in (1, -1): h = V(x + sx * .13, -.38, z - .72 - .06 * i + sx * .04); r.chain([V(x + sx * .26, -.12, z - .46), V(x + sx * .28, -.24, z - .80), h], [.075, .065, .055], 's0', tint=(.22, .23, .25), d=('fold', .01, 6)); f.ell(h + V(-sx * .03, -.04, .02), (.045, .04, .06), 's0', tint=g); [f.cap(h + V(-sx * (.03 + .0), -.06, .03) + V((j - 1.5) * .022, 0, .02), h + V(-sx * .05, -.085, .13) + V((j - 1.5) * .026, 0, 0), .011, .008, 's0', tint=g, k=.006) for j in range(4)]
    for (x, z) in ((-1.05, .8), (.43, .45), (-.24, .4), (1.12, .6)): q.box((x, -.12, z), (.10, .12, z * .95), .04, 's0', rot=(3, 4 * x, 20 * x), tint=ICE, d=D)
    sn = c.part('snow', 'snow', .03, .4, k=.08); snowbase(c, sn, 1.35, .2, y=.15); sn.ell((-.6, .32, 2.62), (.36, .30, .08), 's1', tint=SNOW, d=('lump', .05, 5)); sn.ell((.12, .42, 2.92), (.32, .26, .07), 's1', tint=SNOW, d=('lump', .05, 5)); icicles(c, q, [(x, -.12, z) for x, z in ((-.95, 1.6), (-.27, 1.2), (.42, 1.3), (1.0, 1.4), (.3, 2.1))], .4, 's0', .04)
    A = lambda p, k: {f'eye{i}': (0, 0, k * (S_(p, 1, .1 * i) + .6 * twitch(p, .3 + .2 * i, .04))) for i in range(3)}
    c.anim('idle', 6, lambda p: A(p, 9), False); c.anim('near', 4.5, lambda p: A(p, 18 * hold(p) + .01), False); return c.finish()

def snow_owl_witch():
    c = Creature('frost-snow-owl-witch', 3.2, 7000, seed=35, near='rise'); J = biped(c, 3.1, arm=1.12, hunch=32, neck=.8, shoulder=1.05, finger=1.8, spread=13, elbow=34, asym=.06); u = J['u']; t = (.90, .89, .85)
    human(c, 'female', thin=.55, mat='skin', tint=(.32, .30, .28), tris=1500, keep=('hand', 'foot'), eyes=False); n, h, hp = J['neck'], J['head'], J['hips']; b = c.part('cloak', 'feather', c.height / 130, .9, k=.07)
    b.robe([(0, n[1] + .04, n[2] + .12, .09 * u, .10 * u), (0, n[1] + .07, n[2] - .08, .23 * u, .17 * u), (0, J['chest'][1] + .05, J['chest'][2] - .08, .26 * u, .21 * u), (0, .05, hp[2], .24 * u, .21 * u), (0, .08, .18, .30 * u, .28 * u)], ['neck', 'chest', 'spine', 'hips'], folds=7, depth=.10, ragged=.10, tint=(.66, .65, .62), d=('lump', .03, 6))
    for s in 'LR': a, f, g = J['arm.' + s], J['fore.' + s], J['hand.' + s]; b.chain([a, f, lerp(f, g, .7)], [.085 * u, .07 * u, .05 * u], ['arm.' + s, 'fore.' + s], tint=(.66, .65, .62), d=('lump', .02, 7)); c.cards('card_feather', [lerp(f, g, x) for x in np.linspace(-.1, .7, 9)], (.1 if s == 'L' else -.1, .5, -1), (.13, .52), 'fore.' + s, t, .4, 1, .3)
    hc = h + V(0, -.02, .10); T = skull(c, 'owl', hc + V(0, .06, .05), hc + V(.02, -.42, -.10), tint=(.76, .71, .60), eyes=(.85, .7, .4), tris=.6, gape=3)
    b.ell(hc + V(0, .12, .03), V(.085, .085, .105) * u, 'head', tint=(.55, .53, .48))
    c.fur('card_feather', ['neck', 'head'], 130, (.10, .24), where=lambda p: p[:, 1] > hc[1] - .10, tint=t, droop=.4, lift=.5, flow=(0, .5, -.9), seg=1, part='cloak'); c.fur('card_feather', ['chest', 'clav.L', 'clav.R', 'arm.L', 'arm.R'], 430, (.14, .34), tint=t, droop=.4, lift=.25, flow=(0, .1, -1), seg=1, part='cloak'); c.fur('card_feather', ['spine', 'hips', 'fore.L', 'fore.R'], 520, (.17, .44), tint=(.82, .81, .77), droop=.4, lift=.2, flow=(0, .1, -1), seg=1, part='cloak')
    c.fur('card_feather', ['chest', 'spine', 'hips'], 70, (.13, .36), tint=(.24, .22, .20), droop=.4, lift=.3, flow=(0, .1, -1), seg=1, part='cloak'); return c.finish()

def glacier_man():
    c = Creature('frost-glacier-man', 5.4, 10000, seed=36, near='lean'); J = biped(c, 5.5, arm=1.30, leg=.92, hunch=34, neck=.8, shoulder=1.22, head=.80, finger=1.25, spread=9, elbow=14, knee=12, asym=.12); u = J['u']; g = c.rng
    human(c, thin=1.12, mat='stone', tint=(.36, .41, .45), tris=4000, face='gaunt', mouth=.08, eyes=False); n, ch, hp = J['neck'], J['chest'], J['hips']; q = c.part('ice', 'ice', c.height / 210, 1.2, k=.03); I = np.array((.30, .36, .39))
    rk = c.part('rock', 'stone', c.height / 190, .9, k=.05)
    def crust(p, v, b, s, w=None): # broken plate of ice or rock frozen to the body
        p = np.asarray(p, 'f8') - V(*v) * .015 * u; o = g.random() < .4; a = math.degrees(math.atan2(v[0], -v[1])); (rk if o else q).box(p, V(.62 * g.uniform(.7, 1.3), .40, .85 * g.uniform(.7, 1.4)) * s * u, .07, b, rot=(g.uniform(-22, 12), g.uniform(-28, 28), a + g.uniform(-15, 15)), tint=np.array((.30, .33, .35)) * g.uniform(.7, 1.2) if o else I * g.uniform(.7, 1.4), d=('lump', .09, 4), k=.13)
    for k in range(20): x = g.uniform(-.15, .15); y = g.random(); crust(lerp(hp, n, .1 + .75 * y) + V(x * (.8 + .3 * y), -.095 + 1.2 * x * x, 0) * u, V(x * 3, -1, 0), 'hips' if y < .25 else 'spine' if y < .5 else 'chest', g.uniform(.05, .085))
    for k in range(13): x = -.13 + .26 * k / 12; q.cap(hp + V(x, -.085 + 1.8 * x * x, .03) * u, hp + V(x * 1.15, -.10 + 1.8 * x * x, -g.uniform(.10, .26)) * u, .034 * u, .006, 'hips', tint=I * g.uniform(.7, 1.3), d=('crack', .04, 4), k=.05)
    for k in range(26):  # back and shoulders carry the most
        x = g.uniform(-.20, .20); y = g.uniform(0, 1); z = lerp(ch, n, y); crust(z + V(x, .085 + .03 * g.random() - .3 * x * x, g.uniform(-.06, .06)) * u, V(x * 3, 1, .2), 'chest', g.uniform(.05, .11))
    for s, x in (('L', 1), ('R', -1)):
        a, f, h = J['arm.' + s], J['fore.' + s], J['hand.' + s]; t, k_, ft = J['thigh.' + s], J['shin.' + s], J['foot.' + s]
        for y in np.linspace(0, .95, 6 if x > 0 else 4): crust(lerp(a, f, y) + V(x * .035, .02, 0) * u, V(x, .2, 0), 'arm.' + s, g.uniform(.05, .10)); crust(lerp(f, h, y) + V(x * .02, .02, 0) * u, V(x, .3, 0), 'fore.' + s, g.uniform(.045, .08))
        for y in np.linspace(.2, .95, 4): crust(lerp(t, k_, y) + V(x * .05, -.02, 0) * u, V(x, -.2, 0), 'thigh.' + s, g.uniform(.05, .09)); crust(lerp(k_, ft, y) + V(x * .02, -.02, 0) * u, V(x, -.3, 0), 'shin.' + s, g.uniform(.05, .10))
        icicles(c, q, [lerp(f, h, y) + V(0, .03, -.03) * u for y in np.linspace(.0, .95, 9)], .55, 'fore.' + s, .030, tint=I * 1.4); icicles(c, q, [lerp(a, f, y) + V(0, .03, -.04) * u for y in np.linspace(.2, .9, 5)], .40, 'arm.' + s, .028, tint=I * 1.4)
    m = np.asarray(J['mouth']); icicles(c, q, [m + V(x * .012, .006 * abs(x) + .006, -.046) * u for x in np.linspace(-4, 4, 11)], .55, 'head', .024, tint=I * 1.4)
    s = c.part('snow', 'snow', .04, .7, k=.10); L = ('lump', .06, 5); hc = lerp(J['head'], J['top'], .5)
    for _ in range(9): v = unit(V(g.uniform(-1, 1), g.uniform(-.35, 1), g.uniform(.25, 1))); rk.ell(hc + v * V(.050, .066, .066) * u, V(.030, .030, .034) * u * g.uniform(.7, 1.2), 'head', tint=(.27, .30, .32), d=('lump', .05, 5), k=.06)
    s.ell(hc + V(.01, .02, .082) * u, V(.045, .05, .018) * u, 'head', tint=(.62, .64, .66), d=L)
    for _ in range(9): x = g.uniform(-.17, .17); s.ell(n + V(x, .07 - abs(x) * .15, .035 - 1.6 * x * x) * u, V(.06, .06, .025) * u * g.uniform(.7, 1.3), 'chest', tint=(.62, .64, .66), d=L)
    c.fur('card_needle', ['chest', 'spine', 'hips', 'arm.L', 'arm.R'], 260, (.10, .22), tint=(.52, .56, .58), lift=.6, seg=1); return c.finish()

def pale_mother():
    c = Creature('frost-the-pale-mother', 3.8, 10000, seed=37, near='reach'); J = biped(c, 3.75, arm=1.52, hunch=52, neck=1.5, shoulder=.92, head=.92, finger=1.9, spread=9, elbow=14, knee=10, asym=.06); u = J['u']; t = (.60, .59, .57)
    human(c, 'female', thin=.56, mat='skin', tint=t, tris=5200, face='hollow', mouth=.35, eyetint=(.7, .75, .8)); hp, sp = J['hips'], J['spine']; b = c.part('gown', 'cloth', c.height / 150, .8, k=.05); n, ch = J['neck'], J['chest']
    b.robe([(0, n[1] + .06, n[2] - .02, .14 * u, .11 * u), (0, lerp(n, ch, .5)[1] + .02, lerp(n, ch, .5)[2], .165 * u, .13 * u), (0, ch[1], ch[2], .155 * u, .13 * u), (0, hp[1], hp[2], .155 * u, .14 * u), (0, .05, .95, .19 * u, .18 * u), (0, .06, .30, .23 * u, .22 * u)], ['chest', 'chest', 'spine', 'hips', 'hips'], folds=10, depth=.15, ragged=.2, tint=(.40, .41, .42), d=('lump', .014, 7))
    hc = lerp(J['head'], J['top'], .5); W = (.72, .71, .67)
    c.fur('card_hair', ['head'], 230, (.12, 1.25), where=lambda p: (p[:, 1] > hc[1] - .015) & (p[:, 2] > hc[2] - .12), tint=W, droop=1.7, lift=.12, seg=4, flow=(0, .1, -1)); c.fur('card_hair', ['head'], 26, (.09, .95), where=lambda p: (p[:, 1] < hc[1] + .02) & (p[:, 2] > hc[2] + .09), tint=W, droop=1.8, lift=.1, seg=4, flow=(0, -.4, -1)); c.fur('card_hair', ['neck', 'chest'], 90, (.13, .9), where=lambda p: p[:, 1] > n[1] - .05, tint=W, droop=1.4, lift=.12, seg=3, part='gown'); return c.finish()

def ice_serpent():
    c = Creature('frost-ice-serpent', 3.4, 10000, seed=38); J = serpent(c, 3.9, coils=1.15, r=.042, rise=.76, n=16, mat='ice', tint=(.16, .20, .23), length=2.7, d=('crack', .03, 4)); q = J['body']; P = J['pts']; g = c.rng; n = len(P) - 1; hd, dr = J['head'], unit(J['dir']); I = np.array((.46, .55, .60))
    for i in range(n):  # spine of broken lake ice: slabs shoved over each other, dark gaps between them
        a, b = P[i], P[i + 1]; t = unit(b - a); up = V(0, 0, 1) - t * t[2] if abs(t[2]) < .8 else V(0, 1, 0) - t * t[1]; up = unit(up); sd = np.cross(t, up); f = i / n; w = .30 * min(1, .30 + f * 1.6) * (1 if f < .7 else 1 - 1.3 * (f - .7)); bn = f'b{i}' if f'b{i}' in c.bones else c.order[min(i + 1, len(c.order) - 1)]
        for k in (0, .33, .67):
            p = lerp(a, b, k)
            for j in (-2, -1, 0, 1, 2):
                if g.random() < .14: continue
                v = unit(up * math.cos(j * .95) + sd * math.sin(j * .95) + g.normal(0, .12, 3)); s = w * g.uniform(.65, 1.25); e = p + v * w * .50; q.cap(e, e + v * s * .55 - t * s * g.uniform(.7, 1.3), s * .34, .010, bn, mat='ice', tint=I * g.uniform(.55, 1.3), d=('crack', .03, 6), k=.008)
        if f > .5: icicles(c, q, [lerp(a, b, k) - up * w * .5 + sd * g.uniform(-.1, .1) for k in (.2, .7)], .30, bn, .022, tint=I * 1.2)
    no = hd + unit(dr * V(1, 1, 0) + V(0, 0, -.40)) * .95; T = skull(c, 'croc', hd - dr * .05, no, gape=9, tint=(.40, .39, .36), eyes=(.55, .65, .62), tris=.45)
    q.cap(lerp(P[-2], hd, .4), T(0, .14, .0), .16, .11, 'head', tint=(.18, .21, .23), d=('crack', .03, 5)); icicles(c, q, [T(x, y, -.13) for x, y in ((.07, .15), (-.07, .2), (.06, .32), (-.05, .4), (.04, .55), (-.04, .66), (.03, .8))], .32, 'head', .020, tint=I * 1.2)
    s = c.part('snow', 'snow', .04, .4, k=.08); s.ell((0, 0, -.04), (1.4, 1.35, .10), tint=(.55, .56, .57), d=('lump', .09, 3))
    for i in range(0, n - 4): s.ell(P[i] + V(g.normal(0, .06), 0, .13), (.13, .16, .05), c.order[min(i + 1, len(c.order) - 1)], tint=(.60, .62, .63), d=('lump', .03, 7))
    c.fur('card_needle', None, 260, (.05, .10), tint=(.55, .60, .62), lift=.7, seg=1); return c.finish()

def hoarfrost_elk():
    c = Creature('frost-hoarfrost-elk', 4.4, 8500, seed=39); c.remap = {'wetskin': 'fur'}; t = (.48, .45, .42); H = 2.55
    J = quadruped(c, H, length=1.02, legs=.68, neck=.44, neckup=46, headlen=.34, tail=.10, girth=1.1, thin=.82, ribs=.5, foot='hoof', tint=t, step=1.3); beasthead(c, 'deer', J['head'], J['nose'], c.parts[0], tint=(.34, .30, .26), eyes=(.75, .85, .85)); T = skull_t(J)
    a = c.part('antlers', 'bone', c.height / 230, .8, k=.02); antlers(c, a, (T(.08, .14, .13), T(-.08, .14, .13)), 1.95, tines=8, spread=1.35, tint=(.60, .62, .62)); c.fur('card_needle', None, 360, (.09, .20), tint=(.86, .89, .91), lift=1.1, seg=1, part='antlers')
    c.fur('card_fur', ['neck', 'neck2', 'chest'], 270, (.34, .66), tint=(.42, .39, .36), droop=1., flow=(0, .4, -1), lift=.3); c.fur('card_fur', ['spine', 'hips', 'fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R'], 240, (.24, .30), tint=(.44, .42, .40), flow=(0, 1, -.6), lift=.18); c.fur('card_needle', ['spine', 'hips', 'neck', 'chest'], 190, (.11, .18), where=lambda p: p[:, 2] > 2.2, tint=(.82, .85, .88), lift=.9, seg=1, part='body')
    q = c.part('ice', 'ice', .025, .4, k=.02); icicles(c, q, [T(x, y, -.13) for x, y in ((.05, .35), (-.05, .5), (.03, .65), (0, .8))], .32, 'head', .024); icicles(c, q, [lerp(J['neck'], J['head'], x) + V(y, -.12, -.30) for x, y in ((0, .1), (.2, -.1), (.4, .05), (.6, -.05))], .5, 'neck', .035); return c.finish()

def man_in_lake():
    c = Creature('frost-the-man-in-the-lake', 2.6, 10000, seed=40, near='reach'); J = biped(c, 2.45, arm=1.18, leg=.16, hunch=30, neck=1.1, shoulder=1.05, finger=1.5, spread=30, elbow=48, asym=.09); u = J['u']; t = (.17, .20, .22)
    human(c, thin=.72, mat='wetskin', tint=t, tris=5200, keep=('head', 'neck', 'chest', 'spine', 'clav', 'arm', 'fore', 'hand'), face='hollow', mouth=.45, eyetint=(.8, .88, .9)); hc = lerp(J['head'], J['top'], .5); b = c.part('shirt', 'cloth', .018, .5, k=.04); hp, ch, n = J['hips'], J['chest'], J['neck']
    b.robe([(0, n[1] + .03, n[2] - .03, .12 * u, .10 * u), (0, n[1] + .02, n[2] - .12 * u, .19 * u, .125 * u), (0, ch[1], ch[2] - .05, .165 * u, .125 * u), (0, hp[1], .08, .20 * u, .17 * u)], ['chest', 'chest', 'hips'], folds=8, depth=.10, ragged=.05, tint=(.17, .19, .21), d=('wrinkle', .012, 7))
    c.fur('card_hair', ['head'], 150, (.10, .55), where=lambda p: ((p[:, 1] > hc[1] - .01) | (p[:, 2] > hc[2] + .15)) & (p[:, 2] > hc[2] - .1), tint=(.09, .10, .11), droop=1.8, lift=.06, seg=3)
    i = c.part('ice', 'ice', .035, .9, k=.03); g = c.rng; i.ell((0, 0, -.03), (.95, .85, .06), mat='ice', tint=(.05, .07, .09))
    for ring, m, z in ((.98, 9, .10), (1.45, 12, .05)):
        for k in range(m): a = 6.283 * k / m + ring; i.box((math.cos(a) * ring, math.sin(a) * ring * .9, z), (.30, .26, .055), .015, rot=(math.sin(a) * -22 * z * 8, math.cos(a) * 22 * z * -8, g.uniform(0, 90)), tint=np.array((.52, .64, .70)) * g.uniform(.85, 1.15), d=('crack', .025, 4))
    i.box((-1.05, .55, .38), (.34, .07, .50), .02, rot=(24, 22, 40), tint=ICE, d=('crack', .03, 4)); i.box((.95, .7, .3), (.30, .07, .42), .02, rot=(18, -28, -30), tint=ICE, d=('crack', .03, 4)); icicles(c, i, [lerp(J['fore.' + s], J['hand.' + s], y) + V(0, 0, -.03) for s in 'LR' for y in ()], .2, 'root')
    for s in 'LR': icicles(c, i, [lerp(J['arm.' + s], J['fore.' + s], y) + V(0, 0, -.05) for y in (.3, .5, .7, .9)], .2, 'arm.' + s, .016)
    snowbase(c, i, .1, .02); return c.finish()

def winter_king():
    c = Creature('frost-winter-king', 5.8, 8900, seed=41, near='rise'); J = biped(c, 4.75, arm=1.16, hunch=16, neck=1.05, shoulder=1.08, finger=1.5, spread=7, elbow=14, asym=.09); u = J['u']; g = c.rng; C = (.27, .30, .34)
    human(c, thin=.66, mat='skin', tint=(.36, .39, .41), tris=3600, keep=('head', 'neck', 'hand', 'fore', 'arm'), face='gaunt', eyetint=(.30, .35, .38)); n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; b = c.part('robe', 'cloth', c.height / 190, 1.3, k=.06)
    b.robe([(0, n[1] + .03, n[2] + .05, .08 * u, .08 * u), (0, n[1] + .03, n[2] - .08 * u, .19 * u, .13 * u), (0, ch[1], ch[2], .18 * u, .14 * u), (0, .0, hp[2], .16 * u, .14 * u), (.03, .10, .9, .22 * u, .22 * u), (.06, .32, .02, .29 * u, .36 * u)], ['chest', 'chest', 'spine', 'hips', 'hips'], folds=17, depth=.20, ragged=.10, tint=C, d=('fold', .03, 4))
    for s in 'LR': a, f, w = J['arm.' + s], J['fore.' + s], J['hand.' + s]; b.chain([a, f, lerp(f, w, .8)], [.060 * u, .054 * u, .070 * u], ['arm.' + s, 'fore.' + s], tint=C, d=('lump', .03, 5))
    mt = c.part('mantle', 'cloth', c.height / 150, .4, k=.12)
    for x in (1, -1): a = J['arm.L' if x > 0 else 'arm.R']; mt.chain([n + V(x * .02, .04, .0) * u, lerp(n, a, .6) + V(0, .02, .02) * u, a + V(x * .02, .01, -.05) * u], [.085 * u, .092 * u, .078 * u], 'chest', tint=(.30, .30, .30), d=('lump', .05, 4))
    mt.ell(ch + V(0, .10, .08) * u, V(.17, .07, .13) * u, 'chest', tint=(.30, .30, .30), d=('lump', .05, 4))
    q = c.part('armour', 'ice', c.height / 240, 1.0, k=.02); I = np.array((.36, .43, .47))
    for s, x in (('L', 1), ('R', -1)):   # ice that grew: hangs from sleeves and mantle in uneven rows
        a, f, w = J['arm.' + s], J['fore.' + s], J['hand.' + s]; icicles(c, q, [lerp(f, w, y) + V(0, .03, -.05 * u) for y in np.linspace(.05, .8, 9)], .62, 'fore.' + s, .032, tint=I); icicles(c, q, [lerp(a, f, y) + V(x * .05 * u, -.03, -.04 * u) for y in np.linspace(.2, .9, 6)], .45, 'arm.' + s, .03, tint=I)
    for k in range(20): a = g.uniform(-3.0, -.14); z = n[2] - g.uniform(.12, .24) * u; p = V(math.cos(a) * .19 * u, ch[1] + math.sin(a) * .145 * u, z); icicles(c, q, [p], g.uniform(.25, .75), 'chest', .032, tint=I * g.uniform(.8, 1.2))
    hc = lerp(h, J['top'], .5); m = np.asarray(J['mouth']); icicles(c, q, [m + V(x * .011 * u, (.008 * abs(x) + .002) * u, -.022 * u) for x in np.linspace(-4, 4, 9)], .6, 'head', .02, tint=I * 1.2)
    a_ = c.part('crown', 'skin', c.height / 250, .8, k=.02); antlers(c, a_, (hc + V(.055, .0, .07) * u, hc + V(-.055, .0, .07) * u), 1.40, tines=6, spread=1.0, mat='skin', tint=(.44, .42, .39), r=.036)
    M = ['clav.L', 'clav.R', 'chest', 'arm.L', 'arm.R']; w_ = lambda p: p[:, 2] > n[2] - .20 * u
    c.fur('card_fur', ['chest'], 400, (.13, .27), tint=(.46, .44, .41), droop=1., lift=.35, part='mantle'); c.fur('card_fur', ['chest'], 150, (.12, .22), tint=(.58, .59, .59), droop=1., lift=.45, part='mantle')
    c.fur('card_hair', ['head'], 100, (.12, 1.05), where=lambda p: (p[:, 1] > hc[1] - .02) & (p[:, 2] > hc[2] - .15), tint=(.46, .46, .45), droop=1.7, lift=.10, seg=3)
    B = m + np.stack([g.uniform(-.042, .042, 46), g.uniform(.0, .03, 46), g.uniform(-.055, -.022, 46)], 1) * u; c.cards('card_hair', B, np.tile(V(0, -.35, -1), (46, 1)), (.09, .85), 'head', (.50, .50, .49), .6, 2, .25); return c.finish()

def storm():
    c = Creature('frost-the-storm', 5.0, 12000, seed=42); J = floater(c, 5.0, 5); P = J['pts']; q = c.part('snow', 'snow', .035, 1., k=.10); g = c.rng; D = ('lump', .06, 4); B = ['s0', 's1', 's2', 's3', 's4']; rad = lambda z: .22 + .55 * (z / 3.4) ** 1.3 if z < 3.4 else .77
    f = c.part('face', 'snow', .022, .7, k=.05); hc = V(.06, -.42, 4.15); face(c, f, hc, .95, 'head', (.60, .62, .64), mouth=1.0, tilt=9, eyes=False, mat='snow')
    for x in (1, -1): f.ell(hc + V(x * .17 - .01, -.33, .09 - x * .03), (.085, .10, .06), 'head', carve=True, mat='black', k=.02); c.eye(hc + V(x * .165 - .01, -.255, .075 - x * .03), .032, tint=(.7, .8, .85))
    for k in range(9):
        a = k * .70; z = .1 + .18 * k; pts = []
        for i in range(12): a += .42; z += .16 + .02 * (k % 3); r = rad(min(z, 3.6)) * (1 + .12 * math.sin(k * 2 + i)); pts.append(V(math.cos(a) * r, math.sin(a) * r * .9, min(z, 3.75)))
        for i in range(11): q.cap(pts[i], pts[i + 1], .10 * math.sin(3.14 * (i + .3) / 12) + .015, .10 * math.sin(3.14 * (i + 1.3) / 12) + .012, B[min(4, int(pts[i][2] / .85))], tint=np.array((.62, .65, .68)) * g.uniform(.8, 1.15), d=D)
    q.chain([V(0, 0, 0), V(.05, 0, 1.2), V(0, 0, 2.5), V(0, -.05, 3.5)], [.10, .20, .38, .42], B[:3], tint=(.36, .39, .42), d=('lump', .10, 3))
    for x, s in ((1, 'L'), (-1, 'R')):
        A = [V(x * .45, -.05, 3.45), V(x * 1.10, -.25, 3.35 if x > 0 else 3.0), V(x * 1.55, -.75, 3.65 if x > 0 else 2.4), V(x * 1.62, -1.05, 3.80 if x > 0 else 2.0)]; c.limb('arm' + s, A, 's3'); bs = [b for b in c.order if b.startswith('arm' + s)]; q.chain(A, [.24, .15, .09, .07], bs, tint=(.58, .61, .64), d=D); e, v = A[-1], unit(A[-1] - A[-2])
        for i in range(5): w = unit(v + V(.0, 0, 0) + V((i - 2) * .32, -.1, (.35 if x > 0 else -.35) * (1 - abs(i - 2) * .3))); q.chain([e, e + w * .24, e + w * .50 + V(0, -.05, -.10)], [.045, .032, .006], bs[-1], tint=(.60, .63, .66), k=.02)
        c.cards('card_hair', [lerp(A[j], A[j + 1], g.random()) for j in range(3) for _ in range(16)], (x * .5, .9, -.5), (.22, .8), bs[1], (.66, .69, .72), .8, 2, .5)
    for k in range(120): a = g.uniform(0, 6.283); z = g.uniform(.05, 3.8); r = rad(min(z, 3.4)) * g.uniform(.95, 1.2); c.cards('card_hair', [V(math.cos(a) * r, math.sin(a) * r, z)], (-math.sin(a), math.cos(a), .40), (.11, g.uniform(.9, 1.7)), B[min(4, int(z / .85))], (.70, .73, .76), .25, 2, .15)
    c.fur('card_hair', ['head'], 80, (.12, 1.1), where=lambda p: p[:, 1] > hc[1] - .05, tint=(.68, .71, .74), droop=.3, flow=(.9, .7, .1), lift=.3, seg=3, part='face'); return c.finish()

def white_mammoth():
    c = Creature('frost-white-mammoth', 5.4, 10700, seed=43); H = 4.25; t = (.74, .71, .65); J = quadruped(c, H, length=.88, legs=.50, neck=.16, neckup=38, headlen=.26, tail=.30, tailup=-75, girth=1.45, thin=1.35, ribs=0, foot='hoof', tint=t, step=1.0, crouch=.0); q = c.parts[0]; ch, hd = J['chest'], J['head']; o = dict(tint=t, d=('lump', .07, 2.5), k=.3)
    q.ell(ch + V(0, .15, .52), (.72, .85, .62), 'chest', **o); q.ell(J['hips'] + V(0, -.05, -.05), (.72, .75, .72), 'hips', **o)
    for s in 'LR':
        for a, b in (('ffoot.', 'fleg'), ('hfoot.', 'hleg')): p = J[a + s]; q.cap(p + V(0, 0, -.22), p + V(0, .05, .9), .30, .30, b + '2.' + s, tint=(.46, .43, .39), k=.12); q.cap(p + V(0, .05, .8), p + V(0, .05, 1.6), .32, .42, b + '1.' + s, **{**o, 'k': .15}); [q.ell(p + V((i - 1) * .16, -.27, -.26), (.08, .05, .07), a[:5] + '.' + s if False else a + s, mat='bone', tint=(.35, .31, .26), k=.02) for i in range(3)]
    H0 = hd + V(0, -.28, .12); h = dict(bone='head', tint=t, d=('lump', .04, 4)); q.ell(H0 + V(0, .02, .32), (.50, .52, .62), k=.15, **h); q.ell(H0 + V(0, -.22, -.12), (.46, .46, .50), k=.15, **h); q.cap(H0 + V(-.30, -.52, .08), H0 + V(.30, -.52, .08), .13, k=.10, **h)
    TR = [H0 + V(0, -.55, -.15), H0 + V(0, -.86, -.75), H0 + V(.03, -.90, -1.5), H0 + V(.08, -.78, -2.2), H0 + V(.14, -.90, -2.75), H0 + V(.18, -1.15, -2.92)]; tb = c.limb('trunk', TR[:4] , 'head'); q.chain(TR, [.32, .25, .19, .15, .115, .09], [tb[0], tb[1], tb[2], tb[2], tb[2]], tint=(.42, .39, .35), d=('wrinkle', .035, 7), k=.06)
    for x in (1, -1): q.ell(H0 + V(x * .37, -.44, -.03), (.085, .10, .075), 'head', carve=True, k=.04); c.eye(H0 + V(x * .355, -.42, -.03), .052, tint=(.8, .7, .5)); q.chain([H0 + V(x * .44, .05, .16), H0 + V(x * .72, .15, .02), H0 + V(x * .74, .16, -.32)], [.16, .20, .09], 'head', flat=.45, tint=(.48, .45, .41), k=.05)
    k = c.part('tusk', 'bone', .03, .4, k=.03); T = [H0 + V(.27, -.50, -.42), H0 + V(.42, -.85, -1.10), H0 + V(.62, -1.40, -1.62), H0 + V(.60, -2.05, -1.62), H0 + V(.38, -2.45, -1.18), H0 + V(.16, -2.55, -.78)]; k.chain(T, [.13, .125, .11, .09, .06, .02], 'head', tint=(.62, .55, .43), d=('lump', .015, 6)); k.chain([H0 + V(-.27, -.50, -.42), H0 + V(-.36, -.72, -.86)], [.13, .11], 'head', tint=(.55, .48, .38), d=('crack', .03, 8))
    s = c.part('snow', 'snow', .05, .35, k=.1); [s.ell(p, r, b, tint=SNOW, d=('lump', .08, 4)) for p, r, b in ((ch + V(0, .15, 1.10), (.42, .6, .10), 'chest'), (H0 + V(0, .03, .92), (.26, .28, .07), 'head'), (J['hips'] + V(0, -.1, .72), (.40, .5, .08), 'hips'))]
    W = (.84, .82, .77); c.fur('card_fur', ['chest', 'spine', 'hips', 'neck', 'neck2'], 380, (.72, 1.10), tint=W, droop=1.1, lift=.14, flow=(0, .12, -1), seg=2, part='body'); c.fur('card_fur', ['fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R', 'fleg1.L', 'fleg1.R', 'hleg1.L', 'hleg1.R', 'fleg2.L', 'fleg2.R', 'hleg2.L', 'hleg2.R'], 130, (.62, .68), where=lambda p: p[:, 2] > .55, tint=(.72, .70, .65), droop=1.1, lift=.15, flow=(0, 0, -1), seg=2, part='body')
    c.fur('card_fur', ['head'], 110, (.50, .66), where=lambda p: (p[:, 1] > H0[1] - .45) | (p[:, 2] > H0[2] + .40), tint=W, droop=1.1, lift=.18, flow=(0, .1, -1), part='body'); return c.finish()

def thing_in_the_ice():
    c = Creature('frost-the-thing-in-the-ice', 5.0, 14000, seed=44); J = rooted(c, 5.0, bend=.01); g = c.rng; q = c.part('ice', 'ice', .042, 1., k=.05); D = ('crack', .07, 1.8); I = (.40, .54, .62)
    for p, h, r in (((0, .55, 1.9), (1.45, .65, 1.95), (0, 3, 5)), ((-.95, .60, 2.6), (.62, .55, 1.75), (3, -9, 18)), ((.85, .65, 2.9), (.62, .5, 1.9), (0, 8, -16)), ((.05, .75, 3.7), (.55, .42, 1.15), (0, -5, 30)), ((-1.5, .35, .9), (.45, .5, 1.0), (4, -14, 25)), ((1.55, .30, .8), (.42, .5, .95), (4, 16, -20))): q.box(p, h, .06, 's0', rot=r, tint=np.array(I) * g.uniform(.85, 1.15), d=D)
    q.ell((0, -.18, 2.45), (.95, .55, 1.25), 's0', carve=True, k=.12, d=('lump', .1, 3)); b = c.part('thing', 'wetskin', .026, 1.3, k=.07); K = (.115, .125, .14); W = ('wrinkle', .035, 5); b.ell((0, .12, 2.35), (.74, .42, 1.05), 's1', tint=K, d=W); b.ell((.05, -.05, 2.95), (.50, .36, .48), 's2', tint=K, d=W)
    L = [[(-.5, -.1, 3.1), (-1.15, -.22, 3.75), (-1.45, -.32, 2.9), (-1.30, -.42, 2.2)], [(.5, -.1, 3.1), (1.05, -.18, 4.0), (1.42, -.25, 3.2), (1.50, -.38, 2.45)], [(-.5, -.1, 2.4), (-1.25, -.28, 2.0), (-1.55, -.38, 1.2), (-1.25, -.50, .55)], [(.5, -.1, 2.3), (1.20, -.25, 2.1), (1.28, -.42, 1.3), (1.0, -.55, .62)], [(-.3, -.1, 1.7), (-.65, -.35, 1.2), (-.45, -.42, .55), (-.62, -.52, .12)], [(.3, -.1, 1.7), (.55, -.35, 1.1), (.35, -.45, .55), (.48, -.55, .10)]]
    for i, P in enumerate(L):
        P = [V(*p) for p in P]; bn = f'l{i}'; c.bone(bn, P[2], P[3], 's1'); b.chain(P[:3], [.17, .105, .075], 's1', tint=K, d=W); b.cap(P[2], P[3], .075, .055, bn, tint=K, d=W); e, v = P[3], unit(P[3] - P[2])
        for j in range(4): w = unit(v + V((j - 1.5) * .42, -.12, 0)); b.chain([e, e + w * .22, e + w * .46 + V(0, -.05, -.03)], [.038, .028, .008], bn, tint=K, k=.02)
    e0 = V(.05, -.36, 2.98); b.ell(e0, (.27, .16, .20), 's2', carve=True, k=.05); [b.ell(e0 + V(0, .0, z), (.33, .11, .065), 's2', tint=(.15, .15, .16), d=W, k=.04) for z in (.21, -.20)]; c.eye(e0 + V(0, .13, 0), .20, 's2', tint=(.75, .72, .55)); lb = c.part('lid', 'wetskin', .018, .15, k=.02); c.bone('lid', e0 + V(0, .13, 0), e0 + V(0, -.1, 0), 's2'); lb.ell(e0 + V(0, .12, .005), (.235, .235, .225), 'lid', tint=(.14, .14, .15), d=W); lb.box(e0 + V(0, .12, -.27), (.3, .3, .2), .01, 'lid', carve=True, k=.01)
    for x, y, z, h in ((-.62, -.52, 1.4, 1.45), (.75, -.58, 1.0, 1.0), (.1, -.62, .8, .8), (-1.7, -.3, 1.5, 1.4), (1.75, -.25, 1.4, 1.4)): q.box((x, y, z * .9), (.16, .12, h), .03, 's0', rot=(-4, 5 * x, 25 * x), tint=ICE, d=D)
    icicles(c, q, [(x, -.05 - .1 * abs(x), 3.9 - .35 * abs(x)) for x in (-1.3, -1.0, -.75, -.4, -.1, .3, .6, .9, 1.25)], .7, 's0', .07); s = c.part('snow', 'snow', .055, .4, k=.12); snowbase(c, s, 2.0, .34, y=.2); [s.ell(p, r, 's0', tint=SNOW, d=('lump', .09, 3)) for p, r in (((0, .7, 4.80), (.5, .4, .12)), ((-.95, .6, 4.30), (.55, .5, .12)), ((.9, .65, 4.72), (.45, .42, .11)))]
    A = lambda p, k, o: {'lid': (-o, 0, 0), **{f'l{i}': (k * S_(p, 1, .17 * i), 0, k * .6 * S_(p, 1, .3 * i)) for i in range(6)}}
    c.anim('idle', 6, lambda p: A(p, 1.5, 22 + 6 * S_(p) - 26 * twitch(p, .6, .03)), False); c.anim('near', 5, lambda p: A(p, 4, 22 + 62 * hold(p)), False); return c.finish()

def last_expedition():
    c = Creature('frost-the-last-expedition', 3.2, 14000, seed=45); c.kind = 'thing'; c.J = {'n': 0}; g = c.rng; q = c.part('coats', 'cloth', .020, 1.2, k=.05); l = c.part('gear', 'leather', .020, .7, k=.03); s = c.part('snow', 'snow', .024, .6, k=.05); L = ('lump', .035, 7); waist = []
    T = ((.30, .25, .19), (.24, .24, .22), (.33, .28, .22), (.15, .16, .18)); men = ((-.55, -2.35, .98, 14, -6), (.12, -.85, .94, 24, 8), (-.22, .75, 1.0, 18, -4), (.28, 2.35, 1.09, 6, 16))
    for i, (x, y, k, hu, tl) in enumerate(men):
        t = T[i]; b, h = f'm{i}', f'h{i}'; a = math.radians(hu); P = lambda X, Y, Z: V(x + X * k, y + (Y - max(0, Z - 1.5) * math.tan(a)) * k, Z * k); c.bone(b, P(0, 0, 1.5), P(0, 0, 2.4)); c.bone(h, P(0, 0, 2.45), P(0, 0, 2.9), b); O = dict(tint=t, d=('wrinkle', .016, 6)); up = lambda Z: (P(0, 0, Z)[0], P(0, 0, Z)[1], P(0, 0, Z)[2])
        q.robe([(*up(2.52), .15 * k, .15 * k), (*up(2.32), .40 * k, .25 * k), (*up(1.9), .39 * k, .29 * k), (*up(1.45), .36 * k, .28 * k), (*up(.85), .43 * k, .35 * k)], b, folds=7, depth=.09, ragged=.08, **O)
        hd = P(0, -.06, 2.72); R = (0, tl, 0); q.ell(hd, V(.205, .24, .25) * k, h, rot=R, **O); q.ell(hd + V(0, -.23, -.02) * k, V(.115, .20, .15) * k, h, rot=R, carve=True, mat='black', k=.012); A = np.linspace(0, 6.283, 30, endpoint=False); c.cards('card_fur', hd + np.stack([np.cos(A) * .15, np.full(30, -.17), np.sin(A) * .19 - .01], 1) * k, np.stack([np.cos(A), np.full(30, -.5), np.sin(A)], 1), (.13 * k, .15 * k), h, (.48, .43, .37) if i < 3 else (.3, .31, .32), .3, 1, .4)
        for sd, X in (('L', 1), ('R', -1)):
            st = X * (1 if i % 2 == 0 else 1); lg = f'g{i}{sd}'; c.bone(lg, P(X * .17, 0, 1.45), P(X * .18, -.02, .1)); l.chain([P(X * .17, 0, 1.3), P(X * .18, -.05, .72), P(X * .18, .02, .16)], [.17 * k, .13 * k, .115 * k], lg, mat='cloth', tint=np.array(t) * .8, d=('wrinkle', .012, 6)); l.cap(P(X * .18, .02, .42), P(X * .18, .03, .12), .13 * k, .12 * k, lg, tint=(.19, .15, .12)); l.cap(P(X * .18, .03, .10), P(X * .20, -.24, .08), .105 * k, .085 * k, lg, tint=(.19, .15, .12)); s.ell(P(X * .18, -.02, .40), V(.15, .16, .10) * k, lg, tint=SNOW, d=L)
            H = [P(X * .38, 0, 2.18), P(X * (.56 if i < 3 else .50), -.02, 1.72), P(X * (.42 if i < 3 else .50), -.38 if i < 3 else -.08, 1.42 if i < 3 else 1.12)]
            if i == 3: H[2] = P(X * .48, -.10, .98)
            q.chain(H, [.135 * k, .115 * k, .10 * k], b, **O); l.ell(H[2] + unit(H[2] - H[1]) * .10 * k, V(.085, .10, .12) * k, b, tint=(.20, .15, .11)); s.ell(P(X * .34, .02, 2.36), V(.16, .17, .055) * k, b, tint=SNOW, d=L)
        s.ell(hd + V(0, .05, .22) * k, V(.14, .17, .055) * k, h, tint=SNOW, d=L); waist.append(P(0, 0, 1.55)); l.chain([P(.37 * math.cos(z), .29 * math.sin(z), 1.55) for z in np.linspace(0, 6.283, 11)], .026, b, tint=(.42, .36, .26), k=.006)
        if i < 3: l.box(P(0, .40, 1.98), V(.25, .15, .30) * k, .04, b, tint=(.24, .19, .14), d=('wrinkle', .012, 7)); q.cap(P(-.32, .42, 2.36), P(.32, .42, 2.34), .10 * k, bone=b, tint=(.36, .32, .26)); s.ell(P(0, .42, 2.45), V(.28, .12, .05) * k, b, tint=SNOW, d=L)
        icicles(c, s, [hd + V(X, -.20, -.17) * k for X in (-.07, 0, .06)], .16, h, .018, mat='snow', tint=SNOW)
        if i == 3: [c.eye(hd + V(X * .055, -.10, .02), .020, h, tint=(.7, .8, .85)) for X in (1, -1)]
    for i in range(3): a, b = waist[i] + V(0, .28, 0), waist[i + 1] + V(0, -.30, 0); pts = [lerp(a, b, u_) + V(0, 0, -.42 * math.sin(3.14 * u_)) for u_ in np.linspace(0, 1, 6)]; l.chain(pts, .026, [f'm{i}'] * 3 + [f'm{i + 1}'] * 2, tint=(.42, .36, .26), k=.006)
    def walk(p):
        o = {}
        for i in range(4): o[f'm{i}'] = ((2.5 * S_(p, 2), 1.8 * S_(p), 0), (0, 0, .02 * S_(p, 2, .1))); o[f'h{i}'] = (2 * S_(p, 2, .2), 0, 0); o[f'g{i}L'] = (-17 * S_(p), 0, 0); o[f'g{i}R'] = (17 * S_(p), 0, 0)
        return o
    still = lambda p: {**{f'm{i}': (1.2 * S_(p, 1, .1 * i), .8 * S_(p, 1, .3 + .1 * i), 0) for i in range(4)}, **{f'h{i}': (2 * S_(p, 1, .2 * i), 0, 0) for i in range(4)}}
    c.anim('move', 2.2, walk, False); c.anim('idle', 5.2, still, False); c.anim('near', 5, lambda p: {**still(p), 'h3': (-6 * hold(p), 14 * hold(p), 30 * hold(p)), 'h1': (0, 0, -10 * hold(p, .5, .8))}, False); return c.finish()

LIST = [frozen_walker, snow_hare_beast, rotten_snowman, ice_spider, frost_hand, hungry_fox, snow_crawler, frozen_crow, buried_coat, icicle_jaw, sled_bones, blind_seal, yeti, ice_widow, frost_wolf, lost_explorer, bone_reindeer, avalanche_hound, frozen_choir, snow_owl_witch, glacier_man, pale_mother, ice_serpent, hoarfrost_elk, man_in_lake, winter_king, storm, white_mammoth, thing_in_the_ice, last_expedition]
