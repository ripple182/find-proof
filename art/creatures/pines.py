from kit import *
ZONE = 'pines'
BK = ('bark', .018, 9)

# ----- shared helpers -----
def sheet(c, fn, nu, nv, w, mat, tint, keep=None, part='sheet', th=.006, own=.5):
    """Thin two-sided surface (wing, canvas). fn(u, v) -> points; w = bone name or fn(u, v) -> {bone: weight}."""
    u, v = [a.ravel() for a in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')]; P = fn(u, v); i = np.arange(nu * nv).reshape(nu, nv); a, b, d, e = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    f = np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)])
    if keep is not None: ok = keep(u, v); f = f[ok[f].all(1)]
    W = np.zeros((len(u), 32), 'f4')
    if isinstance(w, str): W[:, c.order.index(w)] = 1
    else:
        for k, x in w(u, v).items(): W[:, c.order.index(k)] += x
    n = vnorm(P, f); T = np.asarray(tint(u, v) if callable(tint) else np.ones((len(u), 3)) * np.asarray(tint)); m = c.mesh(np.concatenate([P + n * th, P - n * th]), np.concatenate([f, f[:, ::-1] + len(P)]), np.concatenate([W, W]), mat, np.concatenate([T, T])); m['part'] = part; m['own'] = np.full(len(P) * 2, own); return m

def coat(c, J, q, hem, tint, mat='cloth', w=1., flare=1.25, folds=8, depth=.10, ragged=.05, sleeve=.86, sr=1., d=('fold', .02, 5), collar=1., lower=('hips', 'hips'), back=0.):
    """Coat with sleeves on a biped; hem = height of the lower edge."""
    u = J['u']; n, ch, hp = J['neck'], J['chest'], J['hips']; o = dict(mat=mat, tint=tint, d=d)
    rows = [(0, n[1] + .01, n[2] + .045 * u * collar, .068 * u, .075 * u), (0, n[1] + .02 * u, n[2] - .03 * u, .165 * u * w, .12 * u * w), (0, lerp(n, ch, .5)[1] + .01, lerp(n, ch, .5)[2], .20 * u * w, .135 * u * w), (0, ch[1] + .01, ch[2], .175 * u * w, .135 * u * w), (0, hp[1] + .01, hp[2], .165 * u * w, .135 * u * w), (0, .02 + back, lerp(hp, V(0, 0, hem), .5)[2], .19 * u * w * (1 + flare) / 2, .16 * u * w * (1 + flare) / 2), (0, .03 + back * 2, hem, .20 * u * w * flare, .175 * u * w * flare)]
    q.robe(rows, ['chest', 'chest', 'chest', 'spine', *lower], folds=folds, depth=depth, ragged=ragged, **o)
    for s in 'LR':
        a, f, h = J['arm.' + s], J['fore.' + s], J['hand.' + s]; e = lerp(f, h, sleeve); r = u * sr
        q.cap(J['clav.' + s] + V(0, .01, -.01) * u, a, .075 * r, .072 * r, 'clav.' + s, **o); q.chain([a, lerp(a, f, .55), f, lerp(f, h, .5), e], [.072 * r, .062 * r, .058 * r, .054 * r, .056 * r], ['arm.' + s, 'arm.' + s, 'fore.' + s, 'fore.' + s], **o); q.cap(lerp(f, h, sleeve - .08), lerp(f, h, sleeve + .3), .038 * r, bone='fore.' + s, carve=True, mat='black', k=.008)

def legs(c, J, q, tint, mat='cloth', r=1., boots=(.24, .19, .15), bm='leather', d=('fold', .02, 6)):
    """Trousers and heavy worn boots."""
    u = J['u']
    for s in 'LR':
        t, k, a, o = J['thigh.' + s], J['shin.' + s], J['foot.' + s], J['toe.' + s]; q.chain([t + V(0, 0, .02), k, lerp(k, a, .55), lerp(k, a, .86)], [.088 * u * r, .064 * u * r, .056 * u * r, .062 * u * r], ['thigh.' + s, 'shin.' + s], mat=mat, tint=tint, d=d)
        if boots: q.cap(lerp(k, a, .75), a + V(0, 0, -.02 * u), .047 * u, .046 * u, 'shin.' + s, mat=bm, tint=boots, k=.01); q.chain([a + V(0, .015 * u, -.035 * u), lerp(a, o, .6) + V(0, 0, -.005 * u), o + V(0, -.01 * u, .018 * u)], [.048 * u, .046 * u, .036 * u], 'foot.' + s, mat=bm, tint=boots, d=('wrinkle', .008, 9), k=.03)

def hat(c, q, at, r, tint, mat='cloth', tilt=(8, 3, 0), crown=.8, brim=1.75):
    """Wide felt hat with a pinched crown and a sagging brim."""
    R = rotm(tilt); p = lambda *a: at + R @ (V(*a) * r); o = dict(mat=mat, tint=tint, bone='head')
    q.ell(at, V(brim, brim * 1.05, .10) * r, rot=tilt, d=('lump', .06 * r, 1.6 / r), k=.02, **o); q.cap(p(0, 0, .15), p(0, .05, crown), .98 * r, .70 * r, flat=.92, k=.03, **o); q.cap(p(0, -.5, crown + .75), p(0, .5, crown + .75), .22 * r, bone='head', carve=True, k=.10 * r)
    q.ell(p(0, 0, .22), V(1.06, 1.06, .16) * r, rot=tilt, mat='leather', tint=np.array(tint) * .5, bone='head', k=.004)

def void(c, q, at, r, bone='head'): q.ell(at, r, bone, mat='black', tint=(.02, .02, .02), k=.004)

def stub(c, q, at, a, L, r, bone, tint, up=.25, needles=0):
    """Broken dead pine branch, a = direction in degrees."""
    g = c.rng; p = np.asarray(at, 'f8'); d = unit(V(math.cos(math.radians(a)), math.sin(math.radians(a)), up)); pts = [p, p + d * L * .5 + V(0, 0, .03), p + d * L + g.normal(0, .05 * L, 3)]; q.chain(pts, [r, r * .7, r * .22], bone, mat='bark', tint=tint, d=('bark', .008, 14), k=.03)
    if L > .35: b = lerp(pts[0], pts[1], .8); q.cap(b, b + unit(d + V(-d[1], d[0], .3)) * L * .4, r * .45, r * .1, bone, mat='bark', tint=tint, k=.01)
    if needles: t = g.random(needles); c.cards('card_pine', np.array([lerp(pts[0], pts[2], .3 + .7 * x) for x in t]), np.array([unit(d + g.normal(0, .5, 3)) for _ in t]), (.22, .42), bone, (.34, .42, .28), .5, 1, .4)
    return pts

# ----- common -----
def pine_stalker():
    c = Creature('pines-pine-stalker', 3.6, seed=3, near='lean'); J = biped(c, 3.45, arm=1.28, leg=1.12, hunch=7, shoulder=.62, neck=1.5, finger=1.8, spread=1.5, elbow=3, knee=2, asym=.07); u = J['u']; t = (.50, .43, .37); q = c.part('body', 'bark', .021, k=.05); o = dict(tint=t, d=BK)
    q.chain([J['hips'] - V(0, 0, .06), J['spine'], J['chest'], J['neck'] - V(0, 0, .06), J['head'], J['top'] + V(.02, .02, .06)], [.17, .15, .17, .13, .105, .085], ['hips', 'spine', 'chest', 'neck', 'head'], **o); h, tp = J['head'], J['top']
    for a, z in ((20, .1), (140, .0), (260, .06)): q.cap(tp + V(math.cos(a) * .05, math.sin(a) * .05, 0), tp + V(math.cos(a) * .06, math.sin(a) * .06, .13 + z), .04, .006, 'head', **o)
    m = lerp(h, tp, .45); q.cap(m + V(-.07, -.10, .07), m + V(.07, -.10, .055), .028, bone='head', **o); q.cap(m + V(0, -.10, .05), m + V(.01, -.135, -.05), .016, .024, 'head', **o); q.cap(m + V(.005, -.13, -.12), m + V(-.005, -.12, -.21), .020, .026, 'head', carve=True, mat='black', k=.01)
    for x in (1, -1): q.ell(m + V(x * .043, -.135, .03), (.026, .035, .018), 'head', carve=True, mat='black', k=.01); c.eye(m + V(x * .041, -.105, .029), .0125, tint=(.7, .65, .5))
    for s, x in (('L', 1), ('R', -1)):
        q.chain([J['neck'] - V(0, 0, .05), J['arm.' + s], J['fore.' + s], J['hand.' + s], J['palm.' + s]], [.09, .068, .052, .036, .042], ['clav.' + s, 'arm.' + s, 'fore.' + s, 'hand.' + s], k=.025, **o); q.chain([J['thigh.' + s], J['shin.' + s], J['foot.' + s]], [.125, .085, .07], ['thigh.' + s, 'shin.' + s], **o)
        for i in range(5): a, b = J[f'f{i}.{s}'], J[f't{i}.{s}']; q.chain([J['palm.' + s], a, lerp(a, b, .5) + V(0, -.012, 0), b], [.022, .017, .013, .004], [f'hand.{s}', f'f{i}.{s}', f'f{i}.{s}'], tint=t, k=.008, d=('bark', .004, 22))
        for i in range(5): a = -1.6 + i * .7 + x * .2; f = J['foot.' + s]; q.chain([f + V(0, 0, .04), f + V(math.cos(a) * .14, math.sin(a) * .16, -.04), f + V(math.cos(a) * .32, math.sin(a) * .36, -.09)], [.055, .035, .008], 'foot.' + s, tint=t, k=.02, d=BK)
    for a, b, k, L in ((-160, 'chest', 'neck', .55), (35, 'chest', 'chest', .34), (60, 'head', 'head', .30), (200, 'neck', 'head', .22), (170, 'hips', 'spine', .24)): stub(c, q, J[k] + V(math.cos(math.radians(a)) * .1, .03, .04), a, L, .028, b, t, .3, 5 if L > .3 else 0)
    c.fur('card_needle', ['chest', 'neck', 'clav.L', 'clav.R', 'head'], 90, (.16, .26), tint=(.40, .40, .26), droop=.8, lift=.5, flow=(0, 0, -1), seg=1, where=lambda p: p[:, 1] > -.12); c.fur('card_moss', ['thigh.L', 'shin.L', 'hips', 'fore.R'], 60, (.12, .2), tint=(.45, .5, .32), droop=1, flow=(0, 0, -1), seg=1); return c.finish()

def night_raccoon():
    c = Creature('pines-night-raccoon', 1.1, seed=5); t = (.44, .405, .365); J = quadruped(c, .98, length=1.1, legs=.44, neck=.26, neckup=26, headlen=.40, tail=.85, tailup=-16, girth=1.15, crouch=.35, foot='hand', paws=1.15, tint=t, ribs=0, step=.8); q = c.parts[0]; T = beasthead(c, 'fox', J['head'], J['nose'], q, tint=(0.744, 0.69, 0.612), ears=.72, eyesize=1.1, eyes=(1, .85, .5))
    q.ell(T(0, .15, .03), V(.17, .14, .14) * J['headlen'], 'head', tint=(.32, .29, .26), k=.03)
    for x in (1, -1): q.ell(T(x * .10, .44, .02), V(.07, .10, .055) * J['headlen'], 'head', tint=(.05, .045, .04), k=.006); q.ell(T(x * .125, .43, .055), .032 * J['headlen'], 'head', carve=True, k=.01)
    c.fur('card_hair', ['spine', 'hips', 'chest', 'neck', 'neck2', 'fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R'], 1250, (.04, .095), tint=(0.528, 0.48, 0.432), flow=(0, 1, -.55), lift=.13, seg=1); c.fur('card_hair', ['head', 'neck2'], 200, (.025, .05), tint=(0.576, 0.528, 0.468), flow=(0, 1, -.2), lift=.25, seg=1, where=lambda p: p[:, 1] > T(0, .30, 0)[1])
    y0 = J['hips'][1]; ring = lambda p: ((p[:, 1] - y0) * 9 % 1) < .5
    for k, tt in ((ring, (.52, .47, .40)), (lambda p: ~ring(p), (.10, .09, .08))): c.fur('card_hair', ['tail0', 'tail1', 'tail2'], 170, (.045, .10), where=k, tint=tt, flow=(0, 1, -.2), lift=.25, seg=1)
    return c.finish()

def deadpine(c, q, x=.0, y=.35, H=2.6, r=.13, tint=(.45, .40, .35), bones=('s0', 's1', 's2'), lean=.0):
    pts = [V(x + lean * i / 6 + c.rng.normal(0, .02), y + c.rng.normal(0, .02), H * i / 6 - .05) for i in range(7)]; q.chain(pts, [r, r * .62], [bones[min(2, i // 2)] for i in range(6)], mat='bark', tint=tint, d=('bark', .02, 9)); roots(c, q, 6, .2, .5, r * .4, bone='root', z=.12, center=(x, y, 0), tint=tint); return pts

def bat_thing():
    c = Creature('pines-bat-thing', 2.2, seed=8); thing(c, 2.2); w = (.42, .37, .33); q = c.part('tree', 'bark', .02, .55); P = deadpine(c, q, .62, .30, 2.25, .10, lean=-.12)
    q.chain([P[5], V(.2, .1, 2.14), V(-.2, .02, 2.10), V(-.75, .02, 2.2)], [.055, .05, .04, .012], 's2', tint=w, d=('bark', .01, 12)); stub(c, q, P[4], -20, .5, .03, 's2', w); stub(c, q, P[2], 150, .22, .025, 's1', w)
    top = V(0, .02, 2.06); c.bone('hang', top, (0, 0, 1.3), 's2'); c.bone('face', (0, -.02, .98), (0, -.3, .85), 'hang'); c.bone('wing.L', (.16, 0, 1.15), (.1, 0, 2), 'hang'); c.bone('wing.R', (-.16, 0, 1.15), (-.1, 0, 2), 'hang')
    b = c.part('bat', 'fur', .013, 1., k=.05); f = (.24, .20, .18); b.chain([V(0, .06, 1.92), V(0, .04, 1.55), V(0, .02, 1.22), V(0, 0, 1.02)], [.10, .16, .20, .15], 'hang', tint=f, d=('lump', .02, 7)); sk = dict(mat='skin', tint=(.22, .17, .155))
    for x in (1, -1):
        b.chain([V(x * .07, .04, 1.9), V(x * .085, .02, 2.02), V(x * .08, -.0, 2.14)], [.03, .018, .016], 'hang', **sk)
        for i in range(3): b.chain([V(x * .08 + (i - 1) * .025, .03, 2.10), V(x * .08 + (i - 1) * .028, -.045, 2.12), V(x * .08 + (i - 1) * .028, -.06, 2.06)], [.012, .010, .004], 'hang', k=.004, **sk)
        s = 'wing.' + ('L' if x > 0 else 'R'); el, wr = V(x * .33, -.02, 1.50), V(x * .20, -.22, .92); b.chain([V(x * .18, 0, 1.12), el, wr], [.04, .028, .026], s, k=.02, **sk); b.chain([wr, wr + V(-x * .05, -.05, -.05), wr + V(-x * .05, -.10, -.02)], [.018, .012, .003], s, k=.005, **sk)
        for i, (px, py) in enumerate(((.04, -.17), (.20, -.13), (.27, .02), (.18, .16))): b.chain([wr, lerp(wr, V(x * px, py, 1.98), .5) + V(x * .07, -.05, 0), V(x * px * .6, py * .7, 1.96 - .05 * i)], [.017, .012, .006], s, k=.006, **sk)
        def wing(u, v, x=x): a = -1.75 + u * 3.3; R = (.20 + .09 * np.sin(v * 3.1)) * (1 + .10 * np.abs(np.sin(u * 9.4))) * (1 - .45 * v ** 3); z = .95 + v * 1.04 - .10 * np.abs(np.sin(u * 9.4)) * (v < .06) - .06 * np.abs(np.sin(u * 9.4)) * (1 - v); return np.stack([x * (np.cos(a) * R * 1.05 + .02), np.sin(a) * R * .95, z], 1)
        sheet(c, wing, 20, 12, s, 'skin', (.17, .125, .115), own=.35)
    T = beasthead(c, 'ape', V(0, .06, .92), V(0, -.33, .80), b, 'face', mat='skin', tint=(.62, .55, .48), ears=1.5, earlen=1.5, eyesize=.7, eyes=(.9, .7, .4)); b.ell(T(0, .85, .06), V(.045, .04, .055), 'face', mat='skin', tint=(.5, .40, .36), k=.02)
    c.fur('card_fur', ['hang', 'face'], 260, (.07, .12), tint=(.34, .28, .24), flow=(0, .5, -1), lift=.35, where=lambda p: (p[:, 1] > -.02) | (p[:, 2] > 1.0), part='bat')
    an = lambda k: lambda p: {'hang': (1.5 * S_(p), 2.5 * S_(p, 1, .2), 6 * S_(p) * (1 - k)), 'face': (4 * S_(p, 2) - 12 * k * hold(p), 14 * k * hold(p), 10 * S_(p, 1, .3) * (1 - k)), 'wing.L': ((0, 0, 0), (.035 * rise(p) + .10 * k * hold(p), 0, 0)), 'wing.R': ((0, 0, 0), (-.035 * rise(p) - .10 * k * hold(p), 0, 0))}
    c.anim('idle', 5, an(0)); c.anim('near', 5, an(1)); return c.finish()

def antler_hound():
    c = Creature('pines-antler-hound', 1.8, seed=12); t = (.62, .52, .44); J = quadruped(c, 1.22, length=1.12, legs=.68, neck=.40, neckup=22, headlen=.40, tail=.6, tailup=-68, thin=.50, ribs=1.5, tint=t, step=1.); q = c.parts[0]; T = beasthead(c, 'wolf', J['head'], J['nose'], q, tint=(.66, .56, .47), ears=.8, eyes=(.9, .75, .45), gape=7); a = c.part('antlers', 'bone', .009, .45, k=.02); antlers(c, a, (T(.07, .20, .10), T(-.07, .20, .10)), .56, tines=4, spread=.9, tint=(.52, .44, .35), r=.034)
    c.fur('card_fur', ['neck', 'neck2', 'chest', 'spine', 'hips'], 420, (.06, .10), tint=(.76, .64, .54), flow=(0, 1, -.5), lift=.14, where=lambda p: p[:, 2] > .85); c.fur('card_fur', ['tail0', 'tail1', 'tail2'], 60, (.06, .10), tint=t, flow=(0, .5, -1), lift=.3); return c.finish()

def needle_hedgehog():
    c = Creature('pines-needle-hedgehog', .9, seed=4); t = (.30, .25, .21); J = spider(c, .62, legs=10 if 0 else 8, span=1.25, body=.40, thick=.075, mat='fur', tint=t, knee=.80, abdomen=1.15, legmat='skin', wob=.02); q = J['body']; ce = J['chest']
    q.ell(ce + V(0, .20, .07), (.34, .52, .30), 'hips', tint=(.22, .18, .14), k=.08, d=('lump', .03, 6)); q.ell(ce + V(0, -.12, .05), (.27, .30, .24), 'chest', tint=(.24, .2, .16), k=.08); hd = J['head']; T = beasthead(c, 'fox', hd + V(0, .02, .02), hd + V(0, -.40, -.12), q, tint=(.75, .62, .50), ears=.6, eyes=(.8, .7, .5), eyesize=.95)
    for s, x in (('L', 1), ('R', -1)):
        for i in range(4):
            p = J[f'leg{i}.{s}'][3]
            for a in (-.5, 0, .5): q.cap(p + V(0, 0, .015), p + V(x * .03 + math.sin(a) * .06, -.09, -.005), .013, .004, f'leg{i}b.{s}', mat='skin', tint=(.36, .28, .24), k=.008)
    back = lambda p: (p[:, 2] > .36) & (p[:, 1] > hd[1] + .10)
    c.fur('card_needle', ['hips', 'chest'], 620, (.13, .27), where=back, tint=(.80, .72, .48), flow=(0, 1, .35), lift=.95, droop=.05, seg=1); c.fur('card_pine', ['hips', 'chest'], 130, (.16, .30), where=back, tint=(.36, .33, .20), flow=(0, 1, .2), lift=.8, droop=.15, seg=1); c.fur('card_fur', ['head', 'chest'], 160, (.05, .08), tint=(.8, .66, .53), flow=(0, 1, -.4), lift=.25, seg=1, where=lambda p: p[:, 2] < .5); return c.finish()

def empty_raincoat():
    c = Creature('pines-empty-raincoat', 2.9, seed=6, near='lean'); J = biped(c, 2.75, arm=1.12, hunch=16, spread=6, elbow=6, shoulder=.95, asym=.09); u = J['u']; y = (.74, .62, .25); q = c.part('coat', 'skin', .017, k=.04); d = ('fold', .03, 4.5); coat(c, J, q, .52, y, 'skin', 1.0, 1.25, 7, .13, .07, 1.12, .95, d, collar=1.2); h = J['head']
    q.ell(h + V(0, .03, .10 * u), V(.115, .13, .145) * u, 'head', tint=y, d=('fold', .02, 6), k=.05); q.cap(h + V(0, .05, .20 * u), h + V(.03, .16, .24 * u), .06 * u, .03 * u, 'head', tint=y, k=.05); q.ell(h + V(.01, -.10 * u, .085 * u), V(.088, .15, .115) * u, 'head', carve=True, mat='black', k=.02)
    for z in np.linspace(.95, J['neck'][2] - .12, 5): fy = np.interp(z, [.5, J['hips'][2], J['chest'][2], J['neck'][2]], [-.40, -.235, -.29, -.36]); q.ell((.03, fy, z), (.028, .02, .028), 'spine', mat='metal', tint=(.3, .28, .25), k=.003)
    for s in 'LR': f = J['foot.' + s] + V(0, 0, 0); q.cap(f + V(0, 0, .30), f + V(0, 0, -.03), .115, .088, 'shin.' + s, tint=(.16, .18, .14), k=.02, d=('wrinkle', .012, 7)); q.chain([f + V(0, .02, -.07), f + V(0, -.14, -.075), f + V(0, -.27, -.08)], [.085, .085, .07], 'foot.' + s, tint=(.16, .18, .14), k=.03); q.ell(f + V(0, 0, .42), (.085, .085, .16), 'shin.' + s, carve=True, mat='black', k=.01)
    c.fur('card_moss', ['clav.L', 'clav.R', 'head', 'chest'], 26, (.12, .2), tint=(.42, .46, .28), droop=1, flow=(0, 0, -1), seg=1); c.fur('card_needle', ['clav.L', 'clav.R', 'head', 'hips'], 26, (.12, .18), tint=(.45, .36, .22), droop=.5, lift=.4, seg=1); c.dirt = .6; return c.finish()

def torn_tent():
    c = Creature('pines-torn-tent', 2., seed=7); thing(c, 2.); c.bone('push', (.55, -.1, .8), (.9, -.2, .8)); c.bone('flap', (0, -1.05, 1.6), (0, -1.1, .3)); t = np.array((.40, .39, .30)); L0, W0, H0 = 1.15, 1.12, 1.78
    def side(x):
        def f(u, v):
            y = -L0 + 2 * L0 * u; sag = .16 * np.sin(np.pi * u) ** 1.2; z = (H0 - sag) * (1 - v) ** 1.0; X = x * (W0 * v - .17 * np.sin(np.pi * v) * (1 + .4 * np.sin(u * 9))); n = noise(np.stack([y, z, v * 0 + x], 1), 2.2, 3); b = np.exp(-((u - .45) / .10) ** 2 - ((v - .52) / .13) ** 2) + .7 * np.exp(-((u - .63) / .07) ** 2 - ((v - .42) / .08) ** 2) if x > 0 else 0 * u
            return np.stack([X + x * (.05 * n + .30 * b + .02 * np.sin(u * 40) * v), y + .04 * n, z + .03 * n * (1 - v) + .14 * b], 1)
        return f
    tint = lambda u, v: t * (1 - .45 * np.clip(noise(np.stack([u * 5, v * 4, u * 0], 1), 1.2, 5) + .3 * v, 0, 1))[:, None]
    wp = lambda u, v: (lambda b: {'push': b, 's1': (1 - b) * (1 - v), 'root': (1 - b) * v})(np.clip(1.2 * np.exp(-((u - .5) / .2) ** 2 - ((v - .5) / .22) ** 2), 0, 1))
    sheet(c, side(1), 26, 16, wp, 'cloth', tint); hole = lambda u, v: ~(((u - .3) / .10) ** 2 + ((v - .42 - .5 * (u - .3)) / .20) ** 2 < 1); sheet(c, side(-1), 26, 16, lambda u, v: {'s1': 1 - v, 'root': v}, 'cloth', tint, keep=hole)
    for x in (1, -1):
        def front(u, v, x=x): z = 1.70 * (1 - v); w = W0 * v * .97 - .13 * np.sin(np.pi * v); op = (.10 + .34 * v ** 1.3) if x > 0 else (.02 + .10 * v); X = x * (op * w + (1 - op) * w * u + .012); return np.stack([X, -L0 + .03 + .10 * np.sin(u * 14 + v * 3) * v * (1 - u) - .16 * (1 - u) * v, z + .02], 1)
        sheet(c, front, 9, 14, lambda u, v: {'flap': (1 - u) * v, 'root': 1 - (1 - u) * v}, 'cloth', tint, keep=(lambda u, v: v < .90 + .12 * np.sin(u * 17)))
    sheet(c, lambda u, v: np.stack([(u * 2 - 1) * W0 * v * .95, np.full(len(u), L0 - .03), 1.72 * (1 - v)], 1), 6, 6, 'root', 'cloth', t * .8); q = c.part('in', 'black', .03, .5, k=.01); q.cap((0, -.55, .06), (0, .9, .06), .5, bone='root', mat='black', tint=(.02, .02, .02)); q.cap((0, -.5, .5), (0, .9, .5), .52, .52, mat='black', tint=(.02, .02, .02), bone='root'); q.cap((0, -.48, 1.0), (0, .9, 1.0), .24, mat='black', bone='root', tint=(.02, .02, .02))
    w = c.part('wood', 'wood', .016, .8, k=.01); wt = dict(mat='wood', tint=(.46, .38, .30), d=('bark', .006, 16)); w.cap((.02, -L0 - .02, 0), (0, -L0 + .02, 1.98), .032, .026, 's1', **wt); w.cap((0, L0 + .02, 0), (.03, L0, 1.92), .032, .026, 's1', **wt)
    for x, y in ((1, -1), (-1, -1), (1, 1), (-1, 1)): w.cap((0, y * L0, 1.78), (x * .95, y * 1.62, .04), .008, bone='root', mat='straw', tint=(.5, .44, .34)); w.cap((x * .93, y * 1.58, -.05), (x * 1.0, y * 1.68, .16), .022, .018, 'root', **wt)
    c.cards('card_needle', np.concatenate([V(x * .55 * a, y, 1.72 * (1 - .5 * a) + .02)[None] for x, a, y in zip(c.rng.choice([-1, 1], 40), c.rng.random(40), c.rng.uniform(-1, 1, 40))]), (0, -.3, .1), (.16, .2), 's1', (.5, .38, .22), .5, 1, 1.); c.cards('card_grass', scatter(c, 1.5, 34, 0), (0, 0, 1), (.2, .28), 'root', (.4, .42, .26), .5, 1, .4)
    an = lambda k: lambda p: {'push': ((3 * S_(p, 2), 0, 0), (.05 * S_(p) + .16 * rise(p) + k * .22 * hold(p), -.10 * S_(p, 1, .2), .10 * S_(p, 1, .4))), 's1': ((0, 0, 0), (0, 0, .025 * S_(p, 2))), 'flap': (4 * S_(p) - 10 * k * hold(p), 0, 5 * S_(p, 1, .3))}
    c.anim('idle', 5.5, an(0), False); c.anim('near', 4.5, an(1), False); return c.finish()

def trunk_face():
    c = Creature('pines-trunk-face', 3.4, seed=15); J = rooted(c, 3.4, .02); t = (.52, .43, .36); q = c.part('trunk', 'bark', .024, k=.07); D = ('bark', .035, 6.5); P = J['pts']; q.chain([P[0] + V(0, 0, .45), *P[1:], P[-1] + V(.03, .02, .25)], [.56, .43, .40, .385, .36, .34, .30], ['s0', 's1', 's2', 's3', 's4', 'head'], tint=t, d=D); o = dict(tint=t, d=('bark', .015, 11), k=.07)
    for i in range(9): a = i * .7; q.cap(P[-1] + V(math.cos(a) * .24, math.sin(a) * .24, .1), P[-1] + V(math.cos(a) * .27, math.sin(a) * .27, .28 + .28 * c.rng.random()), .075, .01, 'head', tint=(.62, .5, .38), d=BK, k=.03)
    q.ell(P[-1] + V(0, 0, .45), (.22, .22, .22), 'head', carve=True, mat='black', k=.04); Y = -.41
    q.chain([V(-.23, Y + .06, 2.24), V(-.10, Y - .04, 2.15), V(0, Y - .03, 2.08)], [.05, .075, .05], 's3', **o); q.chain([V(.24, Y + .06, 2.16), V(.11, Y - .04, 2.12), V(0, Y - .03, 2.08)], [.05, .08, .05], 's3', **o); q.chain([V(0, Y - .03, 2.1), V(.02, Y - .10, 1.85), V(.03, Y - .11, 1.74)], [.05, .06, .075], 's3', **o)
    for x in (1, -1): q.ell(V(x * .125, Y - .02, 2.035), (.075, .10, .05), 's3', carve=True, mat='black', k=.03); c.eye(V(x * .12, Y + .045, 2.035), .022, 's3', (.6, .5, .35)); q.chain([V(x * .20, Y + .02, 1.88), V(x * .235, Y + .0, 1.5), V(x * .16, Y - .0, .98)], [.05, .075, .05], ['s3', 's2'], **o)
    q.chain([V(.01, Y - .05, 1.60), V(-.02, Y - .04, 1.30), V(.02, Y - .02, 1.02)], [.07, .125, .06], 's2', carve=True, mat='black', k=.03)
    for i in range(6): x = (i - 2.5) * .035; q.chain([V(x, Y + .0, 1.66), V(x * 1.4, Y + .01, 1.3), V(x, Y + .02, .98)], [.012, .005, .012], 's2', tint=(.36, .27, .2), k=.01)
    for a, z, b, L in ((160, 2.75, 's4', .8), (15, 2.5, 's4', .6), (60, 3., 's4', .6), (200, 1.5, 's2', .3), (-20, 1.75, 's2', .24), (110, 2.1, 's3', .4)): stub(c, q, V(math.cos(math.radians(a)) * .3, math.sin(math.radians(a)) * .3, z), a, L, .05, b, t, .05, 7 if L > .5 else 0)
    roots(c, q, 9, .8, 1., .10, z=.30, tint=t); c.fur('card_moss', ['s0', 's1'], 110, (.16, .22), tint=(.5, .55, .34), droop=1, flow=(0, 0, -1), seg=1); c.cards('card_needle', scatter(c, 1.1, 50, .04), (0, -.3, .15), (.2, .26), 'root', (.5, .36, .22), .4, 1, 1.); return c.finish()

def pale_moth_man():
    c = Creature('pines-pale-moth-man', 2.6, seed=10, near='rise'); J = biped(c, 2.5, arm=1.2, hunch=26, finger=1.6, shoulder=.85, spread=5, elbow=38, neck=1.1); u = J['u']; human(c, thin=.56, tint=(.46, .44, .41), tris=3150, eyetint=(.8, .6, .4)); n = J['neck'] + V(0, .10, -.12 * u); h = J['head']
    for s, x in (('L', 1), ('R', -1)):
        b = 'wing.' + s; c.bone(b, n, n + V(x * .8, .3, 0), 'chest'); base = np.array((.47, .43, .37))
        def tint(u_, v_, k=0): e = np.exp(-((u_ - .62) / .10) ** 2 - ((v_ - .48) / .15) ** 2); ed = np.exp(-((u_ - .62) / .19) ** 2 - ((v_ - .48) / .27) ** 2); band = .5 + .5 * np.sin(u_ * 26 + 3 * np.sin(v_ * 5)); return np.clip(base * (1 - .28 * band - .3 * (u_ > .9))[:, None] * (1 + .35 * (ed - e))[:, None] * (1 - .85 * e)[:, None], .02, 1)
        def fore(a, v, x=x): L = 1.28 * a; w = (.10 + .62 * a ** .8) * (1 - .10 * np.abs(np.sin(v * 9)) * (a > .9)); tip = .42 * a ** 1.6; return n + np.stack([x * (L * (1 - .20 * v) + .03), .10 + .42 * a - .10 * np.sin(3 * v) * a, tip - w * v * 1.05 - .55 * a * a + .02 * np.sin(v * 25)], 1)
        def hind(a, v, x=x): L = .80 * a; return n + np.stack([x * (L * (1 - .25 * v) + .02), .13 + .30 * a, -.12 - (.25 + .85 * a ** .7) * v - .28 * a + .02 * np.sin(v * 22)], 1)
        rag = lambda a, v: ~((a > .84) & (np.sin(v * 23 + x) > .55)); sheet(c, fore, 15, 11, b, 'fur', tint, keep=rag, own=.6); sheet(c, hind, 11, 11, b, 'fur', tint, own=.6, keep=lambda a, v: ~((v > .88) & (np.sin(a * 31) > .4)))
        r = J['top'] + V(x * .05, -.05, -.02); c.cards('card_feather', [r], [V(x * .5, -.5, .75)], (.13, .52), 'head', (.42, .38, .32), .5, 4, 0., V(0, -1, .3))
    c.fur('card_fur', ['neck', 'chest', 'clav.L', 'clav.R'], 230, (.11, .20), tint=(.62, .58, .50), droop=.5, lift=.55, flow=(0, .2, -1), where=lambda p: p[:, 2] > J['chest'][2] + .12); c.fur('card_fur', ['hips', 'thigh.L', 'thigh.R', 'spine'], 170, (.08, .16), tint=(.48, .44, .38), droop=.4, flow=(0, 0, -1))
    f = lambda k: lambda p: {'wing.L': (0, 0, 7 * S_(p) + 5 * S_(p, 6) * twitch(p, .7, .1) - 26 * k), 'wing.R': (0, 0, -7 * S_(p) - 5 * S_(p, 6) * twitch(p, .7, .1) + 26 * k)}
    c.anim('idle', 5, f(0)); c.anim('move', 1.6, f(0)); c.anim('near', 5, lambda p: f(hold(p))(p)); return c.finish()

def hanging_sack():
    c = Creature('pines-hanging-sack', 2.6, seed=13); thing(c, 2.6); q = c.part('tree', 'bark', .022, .6, k=.03); P = deadpine(c, q, .75, .30, 2.55, .15); w = (.45, .4, .35); A = V(-.05, 0, 2.40); q.chain([P[5] - V(0, 0, .1), V(.4, .16, 2.40), A, V(-.45, -.05, 2.52)], [.07, .06, .05, .012], 's2', tint=w, d=('bark', .012, 11))
    for z, a, L in ((4, 40, .5), (3, -30, .45), (2, 170, .2), (5, 80, .4)): stub(c, q, P[z], a, L, .035, 's1', w, .2, 5 if L > .42 else 0)
    c.bone('sack', A, A - V(0, 0, 1.3), 's2'); c.bone('in0', (-.2, -.2, 1.0), (-.4, -.3, 1.0), 'sack'); c.bone('in1', (.1, -.2, .7), (.2, -.4, .7), 'sack'); s = c.part('sack', 'sack', .016, 1., k=.10); t = dict(tint=(.50, .42, .32), d=('fold', .028, 5)); X = -.05
    s.cap((X, 0, 1.78), (X, 0, 1.60), .075, .09, 'sack', k=.06, **t); s.cap((X, 0, 1.50), (X + .02, .0, .82), .17, .35, 'sack', **t); s.ell((X + .03, .0, .72), (.37, .33, .34), 'sack', **t)
    for i in range(9): a = i * .7; s.cap((X, 0, 1.76), (X + math.cos(a) * .15, math.sin(a) * .13, 1.96 + .06 * (i % 3)), .04, .025, 'sack', k=.03, **t)
    s.ell((X - .27, -.17, 1.0), (.12, .12, .15), 'in0', **t); s.cap((X + .08, -.22, .70), (X + .16, -.37, .80), .09, .055, 'in1', k=.07, **t); s.ell((X + .30, -.02, .62), .11, 'in1', **t)
    for i in range(4): s.cap((X - .17 + i * .03, -.27, .62 + i * .015), (X - .20 + i * .045, -.36, .76 + .02 * (i % 3)), .028, .018, 'in0', k=.035, **t)
    s.ell((X, 0, .42), (.25, .22, .10), 'sack', mat='sack', tint=(.22, .17, .13), k=.1); r = c.part('rope', 'straw', .010, .35, k=.01); rt = dict(tint=(.52, .43, .30), d=('twist', .012, 12))
    r.cap(A + V(0, 0, .03), (X, 0, 1.74), .024, bone='sack', **rt); [r.ell((X, 0, 1.70 + .038 * i), (.10, .10, .024), 'sack', **rt) for i in range(3)]; r.cap((X + .08, -.05, 1.72), (X + .13, -.10, 1.42), .017, .012, 'sack', **rt); [r.ell(A + V(.03 * i - .03, 0, 0), (.025, .068, .068), 's2', **rt) for i in range(3)]
    c.cards('card_needle', scatter(c, .9, 40, .04) + V(.3, .1, 0), (0, -.3, .15), (.2, .26), 'root', (.5, .36, .22), .4, 1, 1.)
    an = lambda k: lambda p: {'sack': (2 * S_(p), 3 * S_(p, 1, .25) + 3 * k * S_(p, 4) * hold(p), 14 * S_(p, 1, .1)), 'in0': ((0, 0, 0), (-.06 * rise(p) - .04 * S_(p, 3), -.05 * rise(p + .3) - .06 * k * hold(p), .10 * S_(p, 1, .4))), 'in1': ((0, 0, 0), (.06 * S_(p, 2), -.08 * rise(p + .6) - .08 * k * hold(p), .08 * S_(p, 1)))}
    c.anim('idle', 6, an(0)); c.anim('near', 5, an(1)); return c.finish()

def cave_cricket():
    c = Creature('pines-cave-cricket', 1.1, seed=9); t = (.56, .47, .37); d = ('rib', .010, 8); J = spider(c, .74, legs=4, span=1.25, body=.24, thick=.052, mat='skin', tint=t, knee=1.05, abdomen=1.0, d=d, wob=.02); q = J['body']; ce = J['chest']; hd = J['head']
    for i in range(8): a = i / 7; q.ell(ce + V(0, .02 + .66 * a, .06 + .20 * math.sin(a * 2.7 + .2) - .16 * a), V(.185 - .10 * a * a, .085, .20 - .10 * a), 'chest' if i < 2 else 'hips', rot=(-30 + 70 * a, 0, 0), tint=np.array(t) * (1 - .22 * (i % 2)), k=.012, d=('lump', .008, 14))
    q.ell(hd + V(0, -.06, -.05), (.115, .10, .17), 'head', tint=np.array(t) * .85, k=.04, rot=(18, 0, 0))
    for x in (1, -1):
        c.eye(hd + V(x * .092, -.10, .03), .030, tint=(.10, .08, .06)); q.chain([hd + V(x * .04, -.14, .06), hd + V(x * .22, -.55, .42), hd + V(x * .52, -.95, .36), hd + V(x * .95, -1.15, .02)], [.013, .009, .006, .003], 'head', tint=np.array(t) * .75, k=.004); q.chain([hd + V(x * .05, -.13, -.17), hd + V(x * .08, -.24, -.24), hd + V(x * .05, -.27, -.36)], [.018, .014, .007], 'head', tint=t, k=.01); q.cap(ce + V(x * .05, .66, .0), ce + V(x * .12, 1.0, .06), .014, .003, 'hips', tint=t, k=.01)
        s = 'L' if x > 0 else 'R'; h0, kn, an, to = ce + V(x * .15, .20, .02), ce + V(x * .40, .62, .52), V(x * .46, 1.02, .05), V(x * .50, .80, .012); c.bone('hl0.' + s, h0, kn, 'chest'); c.bone('hl1.' + s, kn, an, 'hl0.' + s); q.chain([h0, lerp(h0, kn, .3), lerp(h0, kn, .72), kn], [.07, .095, .05, .032], 'hl0.' + s, tint=t, k=.03, d=('rib', .006, 14)); q.chain([kn, lerp(kn, an, .5) + V(0, .02, 0), an], [.03, .022, .018], 'hl1.' + s, tint=np.array(t) * .85, k=.01); q.cap(an, an + V(x * .05, .16, -.03), .014, .004, 'hl1.' + s, tint=t, k=.01)
        for i in range(6): p = lerp(kn, an, .2 + .13 * i); q.cap(p, p + V(x * .015, .05, .02), .008, .002, 'hl1.' + s, tint=np.array(t) * .5, k=.004)
    c.anim('idle', 4.5, lambda p: {'head': (3 * S_(p, 3) * rise(p), 0, 5 * S_(p, 2))}); c.dirt = .45; return c.finish()

def squirrel_swarm():
    c = Creature('pines-squirrel-swarm', 1.5, 6100, seed=14); thing(c, 1.5); q = c.part('heap', 'fur', .0125, k=.028); g = c.rng; t = (.30, .25, .22); q.ell((0, .06, .32), (.42, .38, .42), 's0', tint=t, k=.08, d=('lump', .05, 5)); q.ell((0, .06, .72), (.25, .24, .34), 's1', tint=t, k=.08, d=('lump', .05, 5)); N = 13; bn = []
    for i in range(N):
        a = -1.57 + i * 2.4; z = [.16, .28, .20, .45, .55, .50, .75, .85, .80, 1.02, 1.08, .35, .62][i]; R = np.interp(z, [0, .5, .9, 1.2], [.60, .45, .28, .13]); ou = V(math.cos(a), math.sin(a) * .95, 0); tn = V(-ou[1], ou[0], 0) * (1 if i % 2 else -1); p = V(0, .04, z) + ou * R; f = unit(ou * .55 + tn * g.uniform(-.2, .6) + V(0, -.45, g.uniform(-.15, .5))); b = c.bone(f'q{i}', p, p + f * .2, f's{min(2, int(z / .45))}'); bn.append(b); tt = np.array(t) * g.uniform(.8, 1.5); o = dict(tint=tt, bone=b)
        q.chain([p - f * .24 - V(0, 0, .07), p - f * .07 + V(0, 0, .03), p + f * .10], [.075, .07, .05], b, tint=tt); h = p + f * .19 + V(0, 0, .04); q.ell(h, .052, **o); nd = unit(f + V(0, -.25, -.25)); q.cap(h, h + nd * .085, .038, .017, **{**o, 'k': .015}); sd = unit(np.cross(nd, V(0, 0, 1)))
        for x in (1, -1):
            q.cap(h + sd * x * .03 + V(0, 0, .035), h + sd * x * .045 - nd * .015 + V(0, 0, .10), .016, .004, k=.008, **o); c.eye(h + sd * x * .036 + nd * .036 + V(0, 0, .014), .0105, b, (.9, .75, .45)); s0 = p + f * .08 + sd * x * .04; e = s0 + f * .08 + sd * x * .07 - V(0, 0, .10); q.chain([s0, e, e + f * .06 - V(0, 0, .07)], [.024, .014, .010], b, tint=tt, k=.012)
            for k in range(3): q.cap(e + f * .06 - V(0, 0, .07), e + f * .10 + sd * (k - 1) * .02 - V(0, 0, .10), .006, .002, k=.004, **o)
        tp = p - f * .25 - V(0, 0, .04); T = [tp + (V(0, 0, 1) * k * .085 - f * (.10 * math.sin(k * .8))) for k in range(5)]; di = [unit(T[k + 1] - T[k] + g.normal(0, .035, 3) - f * .03) for k in range(4) for _ in range(5)]; c.cards('card_fur', np.array([T[k] for k in range(4) for _ in range(5)]), np.array(di), (.10, .19), b, tt * 1.5, .3, 1, .5)
    c.fur('card_fur', None, 140, (.055, .085), tint=(.42, .35, .31), flow=(0, .3, -1), lift=.3, seg=1); c.anim('idle', 4, lambda p: {b: ((7 * S_(p, 1 + i % 3, i * .37), 0, 9 * S_(p, 1 + i % 2, i * .61)), (.012 * S_(p, 2, i * .3), 0, .014 * S_(p, 3, i * .7))) for i, b in enumerate(bn)}); c.anim('near', 3, lambda p: {b: ((-12 * hold(p) + 3 * S_(p, 5, i * .2) * hold(p), 0, 0), (0, 0, .02 * hold(p))) for i, b in enumerate(bn)}); return c.finish()

# ----- rare -----
def sasquatch():
    c = Creature('pines-sasquatch', 4.4, seed=21, near='rise'); J = biped(c, 4.3, arm=1.22, leg=.92, hunch=30, shoulder=1.28, neck=.7, head=1.1, finger=1.1, spread=11, elbow=16, knee=10, asym=.06); u = J['u']; t = (.33, .275, .23); human(c, thin=1.25, tint=(.20, .16, .135), tris=1300, keep=('hand', 'foot'), eyes=False); q = c.part('body', 'fur', .028, k=.12); o = dict(tint=t, d=('lump', .045, 2.6)); J_ = J
    q.chain([J['hips'] - V(0, 0, .03), J['spine'], J['chest'], lerp(J['chest'], J['neck'], .7)], [.165 * u, .165 * u, .19 * u, .16 * u], ['hips', 'spine', 'chest'], **o); q.cap(J['neck'] + V(0, .06, -.02), J['head'] + V(0, .03, .05), .12 * u, .085 * u, 'neck', **o)
    for s, x in (('L', 1), ('R', -1)):
        q.ell(J['arm.' + s] + V(-x * .03, 0, -.01), V(.10, .105, .11) * u, 'clav.' + s, **o); q.chain([J['arm.' + s], lerp(J['arm.' + s], J['fore.' + s], .5), J['fore.' + s], lerp(J['fore.' + s], J['hand.' + s], .35), J['hand.' + s]], [.085 * u, .078 * u, .06 * u, .066 * u, .04 * u], ['arm.' + s, 'arm.' + s, 'fore.' + s, 'fore.' + s], **o); q.chain([J['thigh.' + s], lerp(J['thigh.' + s], J['shin.' + s], .4), J['shin.' + s], lerp(J['shin.' + s], J['foot.' + s], .35), J['foot.' + s] + V(0, 0, .02)], [.115 * u, .115 * u, .078 * u, .08 * u, .048 * u], ['thigh.' + s, 'thigh.' + s, 'shin.' + s, 'shin.' + s], **o); q.ell(lerp(J['chest'], J['neck'], .5) + V(x * .08 * u, -.10 * u, .0), V(.09, .06, .08) * u, 'chest', **o)
    h = J['head']; f = c.part('face', 'skin', .012, .55, k=.05); at = h + V(0, -.02, .14); T = beasthead(c, 'ape', at, at + V(0, -.50, -.17), f, tint=(0.432, 0.348, 0.294), ears=.35, eyes=(.8, .5, .25), eyesize=.62); q.ell(at + V(0, .14, .15), V(.205, .24, .25), 'head', tint=t, k=.08); q.ell(at + V(0, .20, .24), (.15, .18, .17), 'head', tint=t, k=.1)
    for s, x in (('L', 1), ('R', -1)): q.cap(J['neck'] + V(0, .08, .04), J['arm.' + s] + V(0, .04, .03), .115 * u, .085 * u, 'clav.' + s, k=.16, **o)
    fc = T(0, .55, 0)[1]; body = lambda p: ~((p[:, 1] < at[1] + .06) & (p[:, 2] > at[2] - .30) & (np.abs(p[:, 0]) < .19) & (p[:, 2] < at[2] + .16))
    c.fur('card_hair', None, 1150, (.11, .30), tint=(0.48, 0.402, 0.336), droop=.5, lift=.08, flow=(0, .15, -1), seg=1, part='body', where=body); c.fur('card_hair', ['head', 'neck', 'clav.L', 'clav.R', 'fore.L', 'fore.R'], 300, (.09, .34), tint=(0.384, 0.324, 0.276), droop=.8, lift=.16, flow=(0, .3, -1), seg=1, part='body', where=body); return c.finish()

def radio_head():
    c = Creature('pines-radio-head', 3.5, seed=22, near='tilt'); J = biped(c, 3.05, arm=1.12, hunch=12, shoulder=.95, neck=1.5, finger=1.35, spread=4, elbow=8); u = J['u']; human(c, thin=.62, tint=(.50, .44, .38), tris=1700, keep=('hand', 'neck'), eyes=False); q = c.part('clothes', 'cloth', .019, 1., k=.04); legs(c, J, q, (.27, .25, .20)); g = (.33, .31, .22); coat(c, J, q, .95, g, 'cloth', .95, 1.2, 8, .11, .04); n = J['neck']
    for x in (1, -1): q.cap(n + V(x * .035, -.10, .06), n + V(x * .13, -.23, -.20), .05, .03, 'chest', tint=(.28, .26, .19), k=.02); q.box(J['chest'] + V(x * .16, -.265, .02), (.075, .025, .085), .02, 'chest', (6, 0, 0), tint=(.29, .27, .19), k=.01)
    q.ell(J['hips'] + V(0, .0, .10), V(.178, .148, .024) * u, 'hips', mat='leather', tint=(.24, .17, .12), k=.006); q.box(J['hips'] + V(0, -.27, .10), (.05, .02, .04), .01, 'hips', mat='metal', tint=(.5, .42, .3), k=.003)
    r = c.part('radio', 'metal', .010, .8, k=.006); h = J['head'] + V(0, -.03, .20); rot = (10, 7, -4); R = rotm(rot); p = lambda *a: h + R @ V(*a); gm = (.36, .37, .28); r.box(h, (.27, .16, .20), .03, 'head', rot, tint=gm, d=('lump', .008, 7)); r.box(p(0, -.150, 0), (.235, .022, .165), .01, 'head', rot, tint=(.24, .24, .19)); r.box(p(0, .0, .205), (.20, .05, .012), .01, 'head', rot, tint=(.2, .16, .12), mat='leather')
    r.ell(p(-.115, -.17, -.02), (.088, .03, .088), 'head', rot, tint=(.10, .09, .08)); [r.box(p(-.115, -.183, -.085 + i * .032), (.088 * math.cos((i - 2) * .55), .007, .006), .004, 'head', rot, tint=(.42, .38, .28)) for i in range(5)]
    r.ell(p(.105, -.165, .065), (.078, .022, .055), 'head', rot, mat='skin', tint=(.95, .74, .40)); r.cap(p(.10, -.19, .03), p(.135, -.19, .10), .004, bone='head', tint=(.1, .05, .04)); [r.cap(p(.05 + i * .055, -.17, -.075), p(.05 + i * .055, -.215, -.075), .021, .018, 'head', tint=(.16, .14, .12)) for i in range(3)]; r.box(p(.10, -.172, .125), (.10, .02, .008), .004, 'head', rot, tint=gm)
    r.chain([p(.23, .05, .18), p(.27, .06, .52), p(.22, .08, .72), p(.32, .10, .80)], [.010, .007, .006, .004], 'head', tint=(.5, .48, .42)); r.chain([p(-.22, .08, -.15), p(-.33, .10, -.32), n + V(-.18, .1, .02), n + V(-.05, .15, -.25)], [.013] * 4, ['head', 'neck', 'chest'], mat='leather', tint=(.10, .09, .08)); r.chain([p(.18, .10, -.18), p(.22, .15, -.32), n + V(.10, .16, -.1)], [.011] * 3, ['head', 'chest'], mat='leather', tint=(.16, .08, .06))
    c.fur('card_moss', ['clav.L', 'clav.R', 'hips'], 26, (.12, .2), tint=(.42, .46, .28), droop=1, flow=(0, 0, -1), seg=1, part='clothes'); c.anim('idle', 5, lambda p: {'head': (3 * S_(p, 11) * twitch(p, .6, .05), 9 * twitch(p, .6, .06), 0)}); return c.finish()

def the_hiker():
    c = Creature('pines-the-hiker', 3.2, seed=23, near='tilt'); J = biped(c, 3.0, arm=1.05, hunch=26, finger=1.2, spread=9, elbow=34, knee=8); u = J['u']; human(c, thin=.7, tint=(.36, .33, .30), tris=1300, keep=('hand',), eyes=False); q = c.part('clothes', 'cloth', .019, 1., k=.04); legs(c, J, q, (.33, .27, .20), r=1.1, boots=(.28, .20, .14)); coat(c, J, q, 1.18, (.34, .20, .16), 'cloth', 1.02, 1.1, 7, .10, .04); n, h = J['neck'], J['head']
    q.robe([(0, h[1] + .02, h[2] + .02, .10 * u, .105 * u), (0, n[1], n[2] + .01, .13 * u, .14 * u), (0, n[1] - .02, n[2] - .12 * u, .17 * u, .165 * u)], ['neck', 'chest'], folds=6, depth=.2, ragged=.2, tint=(.30, .29, .24)); q.ell(h + V(0, .03, .11), V(.10, .11, .125) * u, 'head', tint=(.15, .13, .11), k=.03); void(c, q, h + V(0, -.07, .10), V(.082, .085, .11) * u); hat(c, q, h + V(0, .0, .215), .108 * u, (.33, .27, .20), tilt=(16, 4, 0), brim=1.9)
    bp = J['chest'] + V(0, .40, .16); g = (.36, .33, .22); rt = (22, 3, 0); q.box(bp, (.27, .15, .34), .09, 'chest', rt, mat='cloth', tint=g, d=('fold', .025, 5)); q.box(bp + V(0, .10, .30), (.28, .20, .08), .07, 'chest', rt, mat='cloth', tint=np.array(g) * .8, d=('fold', .02, 5), k=.02); q.cap(bp + V(-.42, -.06, .47), bp + V(.42, -.06, .50), .125, bone='chest', tint=(.30, .31, .33), d=('twist', .02, 6), k=.01); q.box(bp + V(0, .25, -.02), (.16, .06, .14), .05, 'chest', rt, mat='cloth', tint=g, k=.02)
    for x in (.24, -.22): q.ell(bp + V(x, -.06, .48), (.02, .14, .14), 'chest', mat='leather', tint=(.2, .14, .1), k=.004)
    for x in (1, -1): q.chain([n + V(x * .15, .20, .03), n + V(x * .19, -.12, .02), J['chest'] + V(x * .20, -.26, .10), J['chest'] + V(x * .27, .05, -.06)], [.032] * 4, 'chest', mat='leather', tint=(.22, .15, .10), k=.006)
    q.cap(bp + V(.36, .02, -.30), bp + V(.37, .02, -.14), .075, .07, 'chest', mat='leather', tint=(.42, .40, .36), k=.006)
    w = J['palm.L']; q.chain([V(w[0] + .06, w[1] - .10, 0), w + V(.01, -.03, 0), w + V(-.04, .01, .75)], [.022, .028, .034], ['hand.L', 'hand.L'], mat='skin', tint=(.40, .29, .20), d=('bark', .008, 12), k=.004); c.fur('card_moss', ['clav.L', 'clav.R', 'chest'], 40, (.13, .24), tint=(.42, .46, .28), droop=1, flow=(0, 0, -1), seg=1, part='clothes'); return c.finish()

def repose(c, J, new):
    """Move joints (before human()); the bones follow."""
    J.update(new)
    for b in c.order:
        k, _, sd = b.partition('.'); e = ('.' + sd) if sd else ''
        if k in NEXT: c.bones[b]['h'], c.bones[b]['t'] = np.array(J[b], 'f8'), np.array(J[NEXT[k] + e], 'f8')

def shift(c, J, d): repose(c, J, {k: v + d for k, v in J.items() if isinstance(v, np.ndarray) and v.shape == (3,)})

def owlface(c, q, at, R, tint, bone='head', eyes=(.95, .7, .3), yaw=0, n=44, ring=1.7, card=(.17, .52)):
    """Heart-shaped face of an owl: two rings of small feathers, deep eyes, hooked bill. at = head centre, R = head radius."""
    M = rotm((0, 0, yaw)); T = lambda *a: at + M @ (V(*a) * R); o = dict(bone=bone, tint=tint); q.ell(T(0, .1, .05), V(1.02, .92, 1.05) * R, **o)
    for x in (1, -1):
        q.ell(T(x * .42, -.80, .12), V(.40, .22, .46) * R, bone, tint=np.array(tint) * 1.15, k=.12 * R); q.ell(T(x * .37, -1.02, .16), V(.17, .20, .15) * R, bone, carve=True, mat='black', k=.05 * R); c.eye(T(x * .36, -.88, .16), .10 * R, bone, eyes)
        a = np.linspace(0, 6.28, n, endpoint=False); ro = np.array([M @ V(x * .0 + math.cos(b), -.18 + .1 * abs(math.cos(b)), math.sin(b)) for b in a]); c.cards('card_feather', np.array([T(x * .39 + .25 * math.cos(b), -.98, .14 + .27 * math.sin(b)) for b in a]), ro, (card[0] * R, card[1] * R), bone, np.minimum(np.array(tint) * ring, 1), .25, 1, .12, M @ V(0, -1, 0))
        q.cap(T(x * .10, -.98, .34), T(x * .60, -.92, .62), .10 * R, .05 * R, bone, tint=np.array(tint) * .8, k=.06 * R)
    q.chain([T(0, -.98, .12), T(0, -1.20, -.06), T(0, -1.18, -.32)], [.13 * R, .10 * R, .02 * R], bone, mat='scales', tint=(.22, .19, .16), k=.03 * R); return T

def lantern(c, q, at, bone, s=1.):
    """Old storm lantern hanging from the point at."""
    m = dict(bone=bone, mat='metal', tint=(.34, .29, .24), k=.004); p = lambda x, y, z: at + V(x, y, z) * s
    q.chain([p(-.10, 0, -.14), p(-.07, 0, -.02), p(0, 0, .02), p(.07, 0, -.02), p(.10, 0, -.14)], [.010 * s] * 5, bone, mat='metal', tint=(.34, .29, .24), k=.004); q.cap(p(0, 0, -.13), p(0, 0, -.17), .05 * s, .085 * s, **m); q.cap(p(0, 0, -.42), p(0, 0, -.47), .09 * s, .11 * s, **m); q.cap(p(0, 0, -.22), p(0, 0, -.37), .066 * s, .072 * s, bone, mat='skin', tint=(1, .78, .42), k=.003)
    for i in range(4): a = .78 + i * 1.571; q.cap(p(math.cos(a) * .088, math.sin(a) * .088, -.17), p(math.cos(a) * .10, math.sin(a) * .10, -.43), .009 * s, **m)

def white_wolf():
    c = Creature('pines-white-wolf', 2.3, seed=31); t = (.68, .64, .57); J = quadruped(c, 1.86, length=1.10, legs=.66, neck=.42, neckup=10, headlen=.40, tail=.62, tailup=-62, thin=.66, ribs=1.1, tint=t, step=1.05); q = c.parts[0]; T = beasthead(c, 'wolf', J['head'], J['nose'], q, tint=(0.708, 0.661, 0.578), ears=.95, eyes=None); L = J['headlen']
    for x in (1, -1): p = T(x * .105, .43, .058); q.ell(p, V(.055, .06, .036) * L, 'head', tint=(.25, .2, .18), k=.01); c.eye(p + V(0, -.012, .0), .042 * L, tint=(1, 1, 1)); c.eye(p + V(x * .004, -.030, .001), .020 * L, tint=(.35, .5, .6))
    q.cap(T(0, .62, .055), T(0, .95, .03), .045 * L, .04 * L, 'head', tint=(.50, .46, .41), k=.05)
    c.fur('card_hair', ['neck', 'neck2', 'chest'], 620, (.075, .19), tint=(0.779, 0.732, 0.637), flow=(0, 1, -.7), lift=.14, seg=1); c.fur('card_hair', ['spine', 'hips', 'fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R'], 760, (.065, .14), tint=(0.708, 0.661, 0.578), flow=(0, 1, -.5), lift=.09, seg=1); c.fur('card_hair', ['spine', 'chest', 'neck'], 150, (.06, .15), tint=(0.472, 0.437, 0.389), flow=(0, 1, -.3), lift=.14, seg=1, where=lambda p: np.abs(p[:, 0]) < .09); c.fur('card_hair', ['tail0', 'tail1', 'tail2'], 170, (.08, .20), tint=(0.661, 0.614, 0.543), flow=(0, .8, -1), lift=.2, seg=1); c.dirt = .75; return c.finish()

def long_legged_elk():
    c = Creature('pines-long-legged-elk', 4.8, seed=32); t = (.66, .54, .43); J = quadruped(c, 3.35, length=.56, legs=.80, neck=.30, neckup=42, headlen=.205, tail=.08, tailup=-60, girth=.62, thin=.72, foot='hoof', tint=t, ribs=.7, step=.55); q = c.parts[0]; T = beasthead(c, 'deer', J['head'], J['nose'], q, tint=(.62, .5, .4), ears=1.1, eyes=(.9, .8, .6)); a = c.part('antlers', 'bone', .02, .5, k=.02); antlers(c, a, (T(.09, .2, .1), T(-.09, .2, .1)), 1.45, tines=6, spread=1.2, tint=(.55, .46, .36))
    c.fur('card_fur', ['neck', 'neck2', 'chest'], 330, (.17, .38), tint=(.50, .38, .29), flow=(0, .4, -1), lift=.25, droop=.8); c.fur('card_fur', ['spine', 'hips', 'fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R'], 330, (.12, .20), tint=(.74, .61, .48), flow=(0, 1, -.6), lift=.12); c.fur('card_moss', ['spine', 'chest'], 24, (.16, .45), tint=(.5, .54, .36), droop=1.2, flow=(0, 0, -1)); return c.finish()

def the_climber():
    c = Creature('pines-the-climber', 3., 7600, seed=33); J = biped(c, 2.75, arm=1.22, leg=.95, spread=112, elbow=136, shoulder=.95, finger=1.7, neck=1.35, hunch=0, asym=.08); u = J['u']; new = {}
    for s, x, up in (('L', 1, .10), ('R', -1, -.06)): h = J['thigh.' + s]; k = h + V(x * .27, -.08, -.20 + up) * u; f = k + V(-x * .10, -.12, -.36) * u; new.update({'shin.' + s: k, 'foot.' + s: f, 'toe.' + s: f + V(x * .03, -.03, -.16) * u})
    repose(c, J, new); human(c, thin=.60, tint=(.60, .57, .51), tris=4600, mouth=.35, jaw=.35, eyetint=(.9, .8, .6)); hi, ni = c.order.index('head'), c.order.index('neck'); pv = J['neck']; Z = 3.05
    for m in c.meshes:
        a = np.radians(158) * np.clip(m['w'][:, hi] + .45 * m['w'][:, ni], 0, 1); ca, sa = np.cos(a), np.sin(a); d = m['v'] - pv; m['v'] = np.stack([d[:, 0] * ca - d[:, 1] * sa, d[:, 0] * sa + d[:, 1] * ca, d[:, 2]], 1) + pv; n = m['n']; m['n'] = np.stack([n[:, 0] * ca - n[:, 1] * sa, n[:, 0] * sa + n[:, 1] * ca, n[:, 2]], 1)
        m['v'] = m['v'] * V(1, -1, -1) + V(0, 0, Z); m['n'] = m['n'] * V(1, -1, -1)
    for b, e in c.bones.items():
        if b != 'root': e['h'] = e['h'] * V(1, -1, -1) + V(0, 0, Z); e['t'] = e['t'] * V(1, -1, -1) + V(0, 0, Z)
    q = c.part('trunk', 'bark', .024, k=.05); t = (.55, .46, .39); q.chain([V(0, .52, .25), V(.02, .52, 1.1), V(-.01, .53, 2.2), V(.03, .54, 3.3)], [.36, .31, .28, .25], 'root', tint=t, d=('bark', .03, 7)); roots(c, q, 7, .5, .7, .08, z=.22, center=(0, .5, 0), tint=t)
    for a, z, L in ((10, 2.9, .6), (165, 3.05, .7), (100, 2.2, .4), (200, .8, .2)): stub(c, q, V(math.cos(math.radians(a)) * .2, .52 + math.sin(math.radians(a)) * .2, z), a, L, .035, 'root', t, .05, 6 if L > .5 else 0)
    c.fur('card_hair', ['head'], 70, (.09, .42), where=lambda p: (p[:, 1] > c.bones['head']['h'][1] + .03), tint=(.13, .12, .11), droop=1.6, flow=(0, 0, -1), lift=.2, part='human'); c.kind = 'thing'; c.J['n'] = 0
    an = lambda k: lambda p: {'chest': (1.2 * S_(p, 2), 0, 1.5 * S_(p)), 'head': (6 * k * hold(p), 8 * twitch(p, .55, .04) + 22 * k * hold(p), 5 * S_(p) + 10 * twitch(p, .56, .05)), 'neck': (0, 0, 3 * S_(p)), 'hand.L': (0, 5 * twitch(p, .3, .04), 0), 'fore.R': (0, 0, 3 * S_(p, 1, .4) + 7 * k * hold(p))}
    c.anim('idle', 5.5, an(0), False); c.anim('near', 4.5, an(1), False); return c.finish()

def widow_spider():
    c = Creature('pines-widow-spider', 2.4, seed=34); t = (.20, .165, .15); J = spider(c, 1.72, legs=8, span=1.55, body=.27, thick=.058, mat='fur', tint=t, knee=1.38, abdomen=1.55, d=('lump', .02, 5), wob=.015); q = J['body']; hd, ab = J['head'], J['abdomen']; q.ell(hd + V(0, -.05, .06), (.23, .22, .20), 'head', tint=(.24, .19, .17), k=.08)
    for x in (1, -1):
        for a, b, r in ((.055, .10, .034), (.14, .13, .022), (.10, .03, .020), (.18, .05, .016)): p = hd + V(x * a, -.245 + a * .32, b + .02); q.ell(p, r * 1.25, 'head', carve=True, k=.01); c.eye(p + V(0, .012, 0), r, tint=(.55, .42, .35))
        q.chain([hd + V(x * .08, -.18, -.03), hd + V(x * .10, -.34, -.12), hd + V(x * .09, -.36, -.28)], [.085, .078, .045], 'head', tint=(.22, .17, .15), k=.03); q.chain([hd + V(x * .09, -.36, -.27), hd + V(x * .06, -.40, -.38), hd + V(x * .03, -.34, -.47)], [.032, .022, .004], 'head', mat='wetskin', tint=(.10, .07, .06), k=.01); q.chain([hd + V(x * .17, -.08, -.04), hd + V(x * .30, -.36, .10), hd + V(x * .27, -.62, -.18), hd + V(x * .22, -.68, -.42)], [.045, .036, .030, .016], 'head', tint=t, k=.02)
    for x in (1, -1): q.ell(ab + V(x * .15, .10, .52), (.10, .16, .06), 'hips', tint=(.62, .55, .46), k=.02)
    q.ell(ab + V(0, .36, .40), (.07, .14, .06), 'hips', tint=(.6, .52, .44), k=.02); lg = [f'leg{i}{p}.{s}' for i in range(4) for p in 'ab' for s in 'LR']
    c.fur('card_fur', lg, 620, (.055, .12), tint=(.36, .29, .26), flow=(0, .2, -1), lift=.75, seg=1); c.fur('card_fur', ['hips', 'chest', 'head'], 460, (.08, .17), tint=(.33, .27, .24), flow=(0, 1, -.3), lift=.5, seg=1); return c.finish()

def owl_man():
    c = Creature('pines-owl-man', 3.6, 7600, seed=35, near='tilt'); J = biped(c, 3.45, arm=1.15, hunch=16, shoulder=.92, neck=.8, finger=1.5, spread=3, elbow=8, head=1.15, asym=.06); u = J['u']; t = (.50, .42, .34); n, h = J['neck'], J['head']; q = c.part('body', 'feather', .021, k=.07); hc = h + V(.02, -.03, .16)
    q.robe([(0, n[1], n[2] + .10, .10 * u, .10 * u), (0, n[1] + .02, n[2] - .08 * u, .20 * u, .155 * u), (0, .0, J['chest'][2], .225 * u, .18 * u), (0, .02, J['hips'][2], .20 * u, .175 * u), (0, .05, 1.0, .17 * u, .16 * u), (0, .10, .55, .12 * u, .14 * u)], ['chest', 'chest', 'spine', 'hips', 'hips'], folds=7, depth=.08, ragged=.12, tint=t, d=('lump', .03, 5)); q.cap(n, hc, .13 * u, .13 * u, 'neck', tint=t); owlface(c, q, hc, .30, (.46, .39, .32), yaw=9)
    for x in (1, -1): b = hc + V(x * .16, -.02, .24); c.cards('card_feather', [b, b + V(x * .02, .02, 0), b + V(-x * .02, 0, 0)], [V(x * .35, .1, 1), V(x * .5, .2, .9), V(x * .2, 0, 1)], (.09, .30), 'head', (.5, .4, .32), .1, 2, .05)
    for s, x in (('L', 1), ('R', -1)):
        a, f, w = J['arm.' + s], J['fore.' + s], J['hand.' + s]; q.chain([a, f, w], [.075 * u, .062 * u, .035 * u], ['arm.' + s, 'fore.' + s], tint=t, d=('lump', .02, 6))
        for r, (A, B, L, bb, m) in enumerate(((a, f, .62, 'arm.' + s, 9), (f, w, 1.0, 'fore.' + s, 11), (a, f, .36, 'arm.' + s, 9), (f, w, .5, 'fore.' + s, 9))): at = np.array([lerp(A, B, (i + .5) / m) for i in range(m)]) + V(x * .05, .04 - .03 * (r > 1), 0); c.cards('card_feather', at, [V(-x * .02, .30, -1)] * m, (.17, L), bb, np.array(t) * (1.5 if r < 2 else 1.2), .12, 2, .06, V(x, -.35, .1))
        c.parts[0].chain([w, J['palm.' + s]], [.03 * u, .026 * u], 'hand.' + s, mat='scales', tint=(.45, .4, .33), k=.01)
        for i in range(5): A, B = J[f'f{i}.{s}'], J[f't{i}.{s}']; q.chain([J['palm.' + s], A, B], [.02 * u, .012 * u, .003 * u], [f'hand.{s}', f'f{i}.{s}'], mat='scales', tint=(.4, .35, .29), k=.008)
        fo = J['foot.' + s]; q.chain([J['shin.' + s] + V(0, 0, .1), lerp(J['shin.' + s], fo, .5), fo], [.08 * u, .035 * u, .024 * u], 'shin.' + s, mat='scales', tint=(.46, .4, .32), k=.02)
        for a_ in (-.55, 0, .5, 3.1): d = V(math.sin(a_), -math.cos(a_), 0); q.chain([fo, fo + d * .17 - V(0, 0, .08), fo + d * .30 - V(0, 0, .125), fo + d * .38 - V(0, 0, .15)], [.045, .036, .025, .004], 'foot.' + s, mat='scales', tint=(.42, .36, .3), k=.012)
    c.fur('card_feather', ['chest', 'spine', 'hips', 'neck', 'clav.L', 'clav.R'], 400, (.12, .24), tint=(.76, .65, .52), droop=.25, lift=.2, flow=(0, .1, -1), seg=1, part='body'); return c.finish()

# ----- epic -----
def night_shift_ranger():
    c = Creature('pines-night-shift-ranger', 3.2, 9500, seed=41, near='rise'); J = biped(c, 3.0, arm=1.12, hunch=13, shoulder=1.0, finger=1.25, spread=5, elbow=12, neck=1.15, asym=.06); u = J['u']; human(c, thin=.66, tint=(.44, .41, .37), tris=1900, keep=('hand', 'neck'), eyes=False); q = c.part('clothes', 'cloth', .017, 1., k=.04); g = (.42, .38, .27); legs(c, J, q, (.40, .35, .25), r=1.05, boots=(.36, .25, .17)); coat(c, J, q, 1.02, g, 'cloth', 1.0, 1.25, 8, .08, .02); n, h = J['neck'], J['head']; ch = J['chest']
    for s in 'LR': k, a = J['shin.' + s], J['foot.' + s]; q.cap(lerp(k, a, .12), lerp(k, a, .85), .066 * u, .050 * u, 'shin.' + s, mat='leather', tint=(.36, .25, .17), d=('wrinkle', .01, 8), k=.01)
    q.ell(J['hips'] + V(0, .0, .14), V(.182, .152, .026) * u, 'hips', mat='leather', tint=(.32, .22, .15), k=.005); q.box(J['hips'] + V(.02, -.275, .14), (.05, .02, .042), .01, 'hips', mat='metal', tint=(.55, .47, .32), k=.003); q.chain([n + V(-.22, -.05, -.06), ch + V(0, -.27, .05), J['hips'] + V(.26, -.10, .17)], [.028] * 3, ['chest', 'spine'], mat='leather', tint=(.32, .22, .15), k=.004)
    for x in (1, -1): q.cap(n + V(x * .04, -.10, .05), n + V(x * .15, -.21, -.10), .05, .03, 'chest', tint=(.38, .34, .24), k=.015); q.box(ch + V(x * .17, -.255, .09), (.075, .022, .08), .02, 'chest', (6, 0, 0), tint=np.array(g) * .88, k=.008); q.box(ch + V(x * .17, -.27, .15), (.08, .018, .025), .01, 'chest', (6, 0, 0), tint=np.array(g) * .75, k=.003)
    q.ell(ch + V(.17, -.29, .22), (.038, .012, .045), 'chest', mat='metal', tint=(.62, .54, .36), k=.003); q.ell(h + V(0, .04, .13), V(.085, .10, .12) * u, 'head', mat='cloth', tint=(.10, .09, .08), k=.03); void(c, q, h + V(0, -.05, .11), V(.078, .085, .115) * u); hat(c, q, h + V(0, -.01, .235), .102 * u, (.50, .40, .28), tilt=(13, -4, 0), crown=.78, brim=2.05)
    lantern(c, c.part('lantern', 'metal', .010, .35, k=.004), J['palm.R'] + V(.0, -.04, -.03), 'hand.R', 1.15); c.dirt = .5; return c.finish()

def pine_giant():
    c = Creature('pines-pine-giant', 5.6, 10000, seed=42, near='lean'); J = biped(c, 5.2, arm=1.30, leg=.92, hunch=26, shoulder=1.45, head=.8, neck=.8, finger=1.4, spread=12, elbow=14, knee=6, asym=.10); u = J['u']; t = (.54, .45, .38); q = c.part('body', 'bark', .034, k=.09); D = ('bark', .035, 5); g = c.rng; o = dict(tint=t, d=D)
    for i in range(7): a = i * .9; e = V(math.cos(a) * .24, math.sin(a) * .17, 0); q.chain([J['hips'] + e * .9 - V(0, 0, .15), J['spine'] + e * 1.1, J['chest'] + e * 1.7, J['neck'] + e * 1.9 + V(0, .05, g.uniform(-.25, .3))], [.22, .21, .24, .13], ['hips', 'spine', 'chest'], tint=np.array(t) * g.uniform(.8, 1.15), d=D, k=.05)
    h = J['head']; q.chain([J['neck'] - V(0, 0, .1), h + V(0, 0, .05), h + V(.02, .02, .55)], [.24, .24, .20], ['neck', 'head'], **o)
    for i in range(7): a = i * .9; q.cap(h + V(math.cos(a) * .12, math.sin(a) * .12, .5), h + V(math.cos(a) * .17, math.sin(a) * .17, .72 + .4 * g.random()), .075, .01, 'head', tint=(.6, .49, .38), d=BK, k=.03)
    q.cap(h + V(-.18, -.21, .36), h + V(.18, -.21, .33), .07, bone='head', **o); q.cap(h + V(0, -.24, .08), h + V(.02, -.22, -.12), .045, .06, 'head', carve=True, mat='black', k=.02)
    for x in (1, -1): q.ell(h + V(x * .10, -.25, .24), (.055, .08, .035), 'head', carve=True, mat='black', k=.02); c.eye(h + V(x * .10, -.185, .24), .020, tint=(.8, .6, .35))
    for s, x in (('L', 1), ('R', -1)):
        a, f, w, p = (J[k + s] for k in ('arm.', 'fore.', 'hand.', 'palm.')); q.cap(J['neck'] + V(x * .1, 0, -.1), a, .26, .24, 'clav.' + s, **o); q.chain([a + V(x * .05, .05, .25), a, f, w, p], [.10, .24, .17, .13, .13], ['arm.' + s, 'arm.' + s, 'fore.' + s, 'hand.' + s], **o); q.chain([a + V(x * .1, .1, .1), f + V(x * .12, .06, .1), w + V(x * .02, .05, .1)], [.11, .10, .05], ['arm.' + s, 'fore.' + s], tint=np.array(t) * .8, d=D, k=.03)
        for i in range(5): A, B = J[f'f{i}.{s}'], J[f't{i}.{s}']; q.chain([p, A, lerp(A, B, .5) + V(0, -.03, 0), B], [.075, .06, .045, .010], [f'hand.{s}', f'f{i}.{s}', f'f{i}.{s}'], tint=t, k=.02, d=BK)
        th, kn, fo = J['thigh.' + s], J['shin.' + s], J['foot.' + s]; q.chain([th, kn, fo], [.29, .23, .22], ['thigh.' + s, 'shin.' + s], **o); q.chain([th + V(x * .15, 0, 0), kn + V(x * .13, -.05, .1), fo + V(x * .1, 0, .1)], [.13, .10, .12], ['thigh.' + s, 'shin.' + s], tint=np.array(t) * .82, d=D, k=.03)
        for i in range(6): b = -1.6 + i * .95; q.chain([fo + V(0, 0, .12), fo + V(math.cos(b) * .32, math.sin(b) * .32, -.06), fo + V(math.cos(b) * .62, math.sin(b) * .62, -.17)], [.14, .08, .015], 'foot.' + s, tint=t, k=.05, d=BK)
        for i in range(5): stub(c, q, a + V(x * .05, g.uniform(-.1, .2), .15), 90 - x * g.uniform(20, 130), g.uniform(.5, 1.1), .05, 'clav.' + s, t, g.uniform(.2, .9), 9)
        stub(c, q, lerp(a, f, .6), 90 - x * 80, .5, .04, 'arm.' + s, t, .1, 7); stub(c, q, lerp(f, w, .4), 90 - x * 60, .35, .035, 'fore.' + s, t, .1, 5)
    c.fur('card_pine', ['clav.L', 'clav.R', 'chest', 'neck', 'arm.L', 'arm.R', 'fore.L', 'fore.R'], 330, (.26, .55), tint=(.38, .46, .30), droop=.7, lift=.55, flow=(0, .1, -1), seg=1, where=lambda p: (p[:, 1] > -.25) | (np.abs(p[:, 0]) > .5)); c.fur('card_moss', ['hips', 'spine', 'thigh.L', 'thigh.R', 'fore.L', 'fore.R'], 120, (.2, .5), tint=(.5, .55, .36), droop=1.2, flow=(0, 0, -1), seg=1); return c.finish()

def horned_shadow():
    c = Creature('pines-horned-shadow', 4., 9500, seed=43, near='tilt'); J = biped(c, 3.35, arm=1.32, leg=1.12, hunch=17, shoulder=1.0, neck=1.35, finger=1.9, spread=7, elbow=16, asym=.09); u = J['u']; k = (.16, .15, .15); human(c, thin=.56, mat='wetskin', tint=k, tris=4200, keep=('arm', 'fore', 'hand', 'chest', 'spine', 'hips', 'thigh', 'shin', 'foot', 'neck', 'clav'), eyes=False); h = J['head']; q = c.part('head', 'fur', .014, 1., k=.05); at = h + V(0, .10, .13); T = beasthead(c, 'goat', at, at + V(.03, -.56, -.27), q, tint=k, ears=.9, eyes=(.55, .42, .25), eyesize=.7); q.cap(J['neck'], at, .085 * u, .07 * u, 'neck', tint=k)
    for x in (1, -1):
        P = [T(x * .07, .16, .10)]; d = unit(V(x * .30, .25, 1))
        for i in range(9): P.append(P[-1] + d * .145); d = unit(d + V(x * (.16 - .02 * i), .16 - .055 * i, -.10 + .02 * i))
        P = P if x > 0 else P[:-1]; q.chain(P, list(np.linspace(.062, .010, len(P))), 'head', mat='bone', tint=(.22, .19, .17), d=('rib', .012, 16), k=.01)
    c.fur('card_hair', ['chest', 'clav.L', 'clav.R', 'neck', 'arm.L', 'arm.R', 'spine', 'hips'], 420, (.16, .62), tint=(.10, .095, .09), droop=1.1, lift=.25, flow=(0, .3, -1), seg=2); c.fur('card_hair', ['thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'fore.L', 'fore.R'], 220, (.12, .34), tint=(.10, .095, .09), droop=1., lift=.2, flow=(0, .3, -1), seg=1); return c.finish()

def the_choir():
    c = Creature('pines-the-choir', 3., 10000, seed=44); b = c.limb('s', [V(0, 0, 0), V(0, 0, .4), V(0, 0, .8)]); q = c.part('root', 'bark', .021, .8, k=.05); nq = c.part('necks', 'skin', .015, .7, k=.05); g = c.rng; t = (.52, .43, .35); q.ell((0, .02, .28), (.52, .46, .38), 's0', tint=t, d=('bark', .04, 6)); roots(c, q, 11, .7, 1.0, .09, z=.30, tint=t); heads = []
    for i, (x, y, z, ti, fw) in enumerate(((0, .10, 2.62, 4, 10), (-.62, -.02, 2.18, -16, 22), (.60, .05, 2.32, 14, 18), (-.27, -.34, 1.62, 10, 30), (.36, -.38, 1.45, -12, 34))):
        e = V(x, y, z); r0 = V(x * .30, .04 + y * .4, .45); m = lerp(r0, e, .55) + V(x * .30, .12, -.05); m2 = lerp(r0, e, .85) + V(x * .08, .10, 0); B = c.limb(f'n{i}', [r0, m, e], 's0'); h = c.bone(f'h{i}', e, e + V(0, -.1, .2), B[-1]); heads.append(h); sk = np.array((.60, .56, .49)) * g.uniform(.85, 1.08); nq.chain([r0, m, m2, e], [.10, .062, .055, .060], [B[0], B[1], B[1]], tint=sk, d=('wrinkle', .009, 12))
        for a in (0, 2.1, 4.2): q.chain([r0 + V(math.cos(a) * .12, math.sin(a) * .12, -.1), lerp(r0, m, .35) + V(math.cos(a + 1) * .09, math.sin(a + 1) * .09, 0), lerp(r0, m, .8) + V(math.cos(a + 2) * .06, math.sin(a + 2) * .06, 0)], [.06, .035, .008], [B[0], B[0]], tint=t, d=BK, k=.02)
        for a in (.6, -.6): nq.cap(m2 + V(math.sin(a) * .045, -.045, 0), e + V(math.sin(a) * .07, -.03, .02), .014, .02, B[1], tint=sk, k=.03)
        tc = Creature('tmp', 3., seed=i + 3); tj = biped(tc, 3.0, asym=0); human(tc, 'female' if i in (2, 3) else 'male', thin=.6, tint=sk, tris=1050, keep=('head',), mouth=[.9, .7, 1, .8, .6][i], jaw=[.7, .3, .4, .2, .8][i], eyetint=(.55, .5, .42)); R = rotm((fw - 8, ti, x * 22)); o = tj['head']
        for m_ in tc.meshes: mm = c.mesh((m_['v'] - o) @ R.T + e, m_['f'], h, m_['mat'], m_['col'], n=m_['n'] @ R.T); mm['part'] = 'human' + str(i); mm['own'] = np.full(len(mm['v']), .6)
        c.fur('card_hair', [h], 26, (.08, .34), tint=(.30, .27, .24), where=lambda p, e=e: (p[:, 1] > e[1] + .02) & (p[:, 2] > e[2] + .08), droop=1.5, lift=.15, flow=(0, .1, -1), part='human' + str(i))
    c.fur('card_moss', ['s0'], 90, (.16, .28), tint=(.48, .53, .34), droop=1., flow=(0, 0, -1), seg=1, part='root'); c.cards('card_needle', scatter(c, 1.1, 40, .04), (0, -.3, .15), (.2, .26), 'root', (.6, .44, .28), .4, 1, 1.); c.kind = 'thing'; c.J = {'H': 3., 'n': 0}
    an = lambda k: lambda p: {**{f'n{i}0': (2 * S_(p, 1, i * .13), 2.5 * S_(p, 1, i * .21), 0) for i in range(5)}, **{f'h{i}': (-5 * rise(p + i * .04) + 9 * k * hold(p), 3 * S_(p, 1, i * .2) + (-1) ** i * 11 * k * hold(p), 4 * S_(p, 1, .3 + i * .17)) for i in range(5)}}
    c.anim('idle', 6, an(0), False); c.anim('near', 5, an(1), False); return c.finish()

def skin_walker_bear():
    c = Creature('pines-skin-walker-bear', 3., 9000, seed=45, near='reach'); J = biped(c, 3.0, arm=1.22, leg=.84, hunch=32, shoulder=.95, neck=2.3, finger=.8, spread=6, elbow=34, knee=20, head=1.0, asym=.08); u = J['u']; t = (.36, .305, .255); q = c.part('body', 'fur', .019, k=.08); o = dict(tint=t, d=('lump', .025, 4))
    q.chain([J['hips'], J['spine'], J['chest'], J['neck'] - V(0, 0, .05)], [.125 * u, .10 * u, .155 * u, .12 * u], ['hips', 'spine', 'chest'], tint=t, d=('rib', .020, 6)); q.cap(J['neck'], J['head'], .095 * u, .07 * u, 'neck', **o); h = J['head']; T = beasthead(c, 'bear', h + V(0, .08, .03), h + V(.03, -.64, -.22), q, tint=(0.45, 0.362, 0.294), ears=.7, eyes=(.8, .6, .35), eyesize=.62, gape=13)
    for s, x in (('L', 1), ('R', -1)):
        a, f, w, p = (J[k + s] for k in ('arm.', 'fore.', 'hand.', 'palm.')); q.cap(J['clav.' + s], a, .10 * u, .085 * u, 'clav.' + s, **o); q.chain([a, f, w, p], [.078 * u, .05 * u, .034 * u, .045 * u], ['arm.' + s, 'fore.' + s, 'hand.' + s], **o); th, kn, fo, to = (J[k + s] for k in ('thigh.', 'shin.', 'foot.', 'toe.')); q.chain([th, kn, fo], [.095 * u, .055 * u, .036 * u], ['thigh.' + s, 'shin.' + s], **o); q.chain([fo - V(0, -.05, .06), to + V(0, 0, .03)], [.05 * u, .045 * u], 'foot.' + s, **o)
        for i in range(5): A, B = J[f'f{i}.{s}'], J[f't{i}.{s}']; q.cap(p, B, .020 * u, .016 * u, f'f{i}.{s}', tint=t, k=.02); q.chain([B, B + V(0, -.035, -.05), B + V(0, -.03, -.12)], [.017, .013, .002], f'f{i}.{s}', mat='bone', tint=(.24, .20, .17), k=.004); z = to + V((i - 2) * .036, -.05, .02); q.chain([z, z + V(0, -.07, .0), z + V(0, -.12, -.03)], [.018, .012, .002], 'foot.' + s, mat='bone', tint=(.24, .2, .17), k=.01)
    c.fur('card_hair', None, 1750, (.065, .16), tint=(0.5, 0.425, 0.35), droop=.5, lift=.08, flow=(0, .25, -1), seg=1, part='body', where=lambda p: p[:, 1] > h[1] - .16); c.fur('card_hair', ['arm.L', 'arm.R', 'fore.L', 'fore.R', 'chest', 'neck'], 300, (.06, .26), tint=(0.388, 0.325, 0.275), droop=1., lift=.16, flow=(0, .1, -1), seg=2, part='body', where=lambda p: p[:, 1] > h[1] + .1); return c.finish()

# ----- legendary -----
def the_moon_eater():
    c = Creature('pines-the-moon-eater', 6., 9000, seed=51, near='lean'); J = biped(c, 8.3, arm=1.30, leg=.80, hunch=52, shoulder=1.25, neck=1.0, finger=1.5, spread=15, elbow=22, asym=.05); u = J['u']; dz = V(0, .55, -(J['hips'][2] - .36 * u)); shift(c, J, dz); new = {}
    for s, x in (('L', 1), ('R', -1)):
        h = J['thigh.' + s]; k = h + V(x * .20, -.27, .10) * u; f = V(k[0] + x * .02 * u, k[1] + .20 * u, .085 * u); new.update({'shin.' + s: k, 'foot.' + s: f, 'toe.' + s: V(f[0] + x * .03 * u, f[1] - .17 * u, .02 * u)}); a = J['arm.' + s]; e = a + V(x * .16, -.02, -.29) * u; w = V(e[0] - x * .02 * u, e[1] - .16 * u, .12 * u); p = w + V(0, -.07, -.075) * u; new.update({'fore.' + s: e, 'hand.' + s: w, 'palm.' + s: p})
        for i in range(5): b = p + V((i - 2) * .030 * -x, -.01, -.005) * u; new[f'f{i}.{s}'] = b; new[f't{i}.{s}'] = V(b[0] + (i - 2) * .02 * -x * u, b[1] - (.13 if i else .07) * u, .015 * u)
    repose(c, J, new); human(c, thin=.95, tint=(.24, .21, .19), tris=3000, keep=('hand', 'foot'), eyes=False); q = c.part('body', 'fur', .042, .8, k=.18); t = (.30, .25, .22); o = dict(tint=t, d=('lump', .06, 1.8)); q.chain([J['hips'], J['spine'], J['chest'], lerp(J['chest'], J['neck'], .75) + V(0, .1, 0)], [.17 * u, .165 * u, .19 * u, .17 * u], ['hips', 'spine', 'chest'], **o); q.cap(J['neck'], J['head'], .12 * u, .085 * u, 'neck', **o)
    for s in 'LR': a, f, w, th, kn, fo = (J[k + s] for k in ('arm.', 'fore.', 'hand.', 'thigh.', 'shin.', 'foot.')); q.cap(J['clav.' + s], a, .12 * u, .10 * u, 'clav.' + s, **o); q.chain([a, f, w], [.095 * u, .062 * u, .042 * u], ['arm.' + s, 'fore.' + s], **o); q.chain([th, kn, fo], [.125 * u, .085 * u, .048 * u], ['thigh.' + s, 'shin.' + s], **o)
    h = J['head']; at = h + V(0, -.02, .42); T = skull(c, 'ape', at, at + V(.10, -.92, -1.18), gape=12, tint=(.95, .92, .84), eyes=(.8, .75, .6), tris=.45, cracks=1.4)
    c.fur('card_hair', ['chest', 'spine', 'hips', 'neck', 'clav.L', 'clav.R', 'arm.L', 'arm.R'], 400, (.42, .95), tint=(.26, .22, .195), droop=1., lift=.22, flow=(0, .5, -1), seg=2, part='body'); c.fur('card_fur', ['fore.L', 'fore.R', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'arm.L', 'arm.R', 'hips'], 260, (.36, .55), tint=(.44, .36, .31), droop=.9, lift=.25, flow=(0, .3, -1), seg=2, part='body'); return c.finish()

def static():
    c = Creature('pines-static', 3.6, 12500, seed=52, near='rise'); J = biped(c, 3.5, arm=1.2, hunch=9, leg=1.08, finger=1.5, spread=6, elbow=8, neck=1.2, asym=.08); m = human(c, thin=.62, mat='stone', tint=(.46, .47, .48), tris=6000, face='blank', eyes=False); g = c.rng; v = m['v']; b = np.floor(v[:, 2] * 15).astype(int); off = g.normal(0, 1, 80) * (g.random(80) < .33); v[:, 0] += off[b] * .022; v[:, 1] += off[(b + 9) % 80] * .012; st = g.uniform(.40, 1.05, 400)[np.floor(v[:, 2] * 62).astype(int)]; m['col'] = np.clip(m['col'] * st[:, None], .03, 1)
    f = m['f']; ce = v[f].mean(1); n = noise(ce, 4.5, 3) + .35 * noise(ce * V(.6, .6, 5), 4, 8); m['f'] = f[n < .80 - .55 * np.clip((1.0 - ce[:, 2]) / 1.0, 0, 1)]
    h = J['head']; F = J['fwd']
    for x in (1, -1): c.eye(h + V(x * .058, -.125, .135), .012, tint=(.75, .8, .8))
    al = ['chest', 'spine', 'hips', 'arm.L', 'arm.R', 'fore.L', 'fore.R', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'neck', 'clav.L', 'clav.R']
    c.fur('card_hair', al + ['hand.L', 'hand.R', 'head'], 1300, (.03, .17), tint=(.52, .53, .54), droop=-.2, lift=.03, flow=(.25, .5, 1), seg=1, part='human', where=lambda p: ~((p[:, 1] < h[1] - .02) & (p[:, 2] > h[2] - .12)))
    c.fur('card_hair', al, 420, (.022, .34), tint=(.40, .41, .42), droop=-.5, lift=.10, flow=(.25, .6, 1), seg=2, part='human', where=lambda p: p[:, 1] > h[1] - .05)
    j = lambda p, k: {'hips': ((0, 0, 0), (.05 * k * S_(p, 13) * (twitch(p, .3, .06) + twitch(p, .75, .04)), 0, .02 * S_(p, 2))), 'head': (0, 14 * k * S_(p, 17) * twitch(p, .32, .05), 25 * k * twitch(p, .76, .03)), 'chest': ((0, 0, 0), (.035 * k * S_(p, 19) * twitch(p, .5, .08), 0, 0)), 'fore.L': (0, 0, 9 * k * S_(p, 21) * twitch(p, .3, .05))}
    c.anim('idle', 4, lambda p: j(p, 1)); c.anim('move', 2.4, lambda p: j(p, .8)); c.anim('near', 4, lambda p: j(p, 1.8)); return c.finish()

def queen_of_owls():
    c = Creature('pines-queen-of-owls', 4.6, 10500, seed=53); t = (.40, .35, .295); J = bird(c, 3.95, lean=18, legs=.17, neck=.10, fat=.98, wings='folded', tint=t, headr=.15); q = J['body']; feathers(c, J, tint=(.44, .38, .315), size=.10, rows=3, n=12, body=False); h = J['head'] + V(0, -.06, .16); T = owlface(c, q, h, .50, (.36, .31, .265), eyes=(.7, .45, .2), n=90, ring=1.3, card=(.08, .24))
    c.fur('card_feather', ['chest', 'hips', 'neck'], 1350, (.15, .29), tint=(.54, .465, .38), droop=.2, lift=.10, flow=(0, .3, -1), seg=1, part='body'); c.fur('card_feather', ['head'], 380, (.08, .15), tint=(.50, .435, .36), droop=.2, lift=.12, flow=(0, 1, -.4), seg=1, part='body', where=lambda p: p[:, 1] > h[1] - .28); g = c.rng
    for x in (1, -1):
        for i in range(7): b = T(x * (.50 + .04 * i), -.30 + .06 * i, .78); c.cards('card_feather', [b], [V(x * (.45 + .05 * i), .10, 1)], (.10, .62 - .05 * i), 'head', (.27, .235, .20), .15, 3, .06, V(0, -1, .2))
        for a in (-.6, -.1, .4, 3.1): f = c.bones['leg1.' + ('L' if x > 0 else 'R')]['t']; d = V(math.sin(a), -math.cos(a), 0); q.chain([f + V(0, 0, .06), f + d * .24 + V(0, 0, .04), f + d * .42 + V(0, 0, .0), f + d * .52 - V(0, 0, .06)], [.09, .075, .05, .006], 'leg1.' + ('L' if x > 0 else 'R'), mat='scales', tint=(.40, .34, .28), k=.02)
    w = c.part('crown', 'wood', .017, .5, k=.012)
    for i in range(26): a = i * .242 + g.normal(0, .08); b = T(math.cos(a) * .62, .08 + math.sin(a) * .60, .74 + .05 * math.sin(a * 3)); e = T(math.cos(a + .6) * .70, .08 + math.sin(a + .6) * .68, .84 + g.uniform(-.05, .1)); w.cap(b, e, .024, .013, 'head', mat='bark', tint=(.5, .42, .34), d=('bark', .005, 14))
    for i in range(13): a = i * .483 + g.normal(0, .1); b = T(math.cos(a) * .64, .08 + math.sin(a) * .62, .78); L = g.uniform(.35, .85) * (1.25 if math.sin(a) < 0 else 1); m = b + V(math.cos(a) * .10, math.sin(a) * .10, L * .55) + g.normal(0, .03, 3); w.chain([b, m, m + V(math.cos(a) * .10 + g.normal(0, .06), math.sin(a) * .08, L * .45)], [.030, .020, .005], 'head', mat='bark', tint=(.54, .45, .36), d=('bark', .006, 14)); w.cap(m, m + V(g.normal(0, .12), g.normal(0, .08), L * .32), .014, .003, 'head', mat='bark', tint=(.5, .42, .34))
    c.fur('card_moss', ['head', 'wing0.L', 'wing0.R'], 34, (.16, .42), tint=(.5, .54, .36), droop=1.3, flow=(0, 0, -1), seg=2, where=lambda p: p[:, 1] > h[1] + .1); return c.finish()

# ----- secret -----
def the_tower_keeper():
    c = Creature('pines-the-tower-keeper', 7., 13500, seed=61, near='lean'); J = biped(c, 6.9, arm=1.38, leg=1.36, hunch=24, shoulder=.74, neck=1.9, head=.78, finger=1.9, spread=3, elbow=9, knee=4, step=1.1, asym=.05); u = J['u']; human(c, thin=.60, tint=(.60, .56, .49), tris=4600, keep=('head', 'neck', 'hand'), jaw=.5, eyetint=(.85, .8, .65)); q = c.part('clothes', 'cloth', .032, 1., k=.06); g = (.27, .26, .24); legs(c, J, q, (.24, .22, .20), r=.72, boots=(.20, .18, .16), bm='cloth', d=('fold', .03, 3.5)); coat(c, J, q, 2.15, g, 'cloth', .74, 1.35, 9, .13, .09, .80, .72, ('fold', .035, 3)); n, ch = J['neck'], J['chest']
    for x in (1, -1): q.cap(n + V(x * .05, -.13, .10), n + V(x * .20, -.24, -.30), .075, .04, 'chest', tint=(.22, .21, .19), k=.02)
    for i in range(5): z = lerp(J['hips'], n - V(0, 0, .25), i / 5); q.ell(V(.03, z[1] - .137 * u * .74 - .045, z[2]), (.035, .025, .035), 'spine' if i < 3 else 'chest', mat='metal', tint=(.55, .47, .34), k=.004)
    k = J['hips'] + V(.42, -.10, -.05); q.ell(k, (.02, .10, .10), 'hips', mat='metal', tint=(.4, .35, .3), k=.004); [q.cap(k + V(0, (i - 1) * .04, -.09), k + V(.02, (i - 1) * .08, -.32), .018, .022, 'hips', mat='metal', tint=(.42, .36, .3), k=.004) for i in range(3)]
    lantern(c, c.part('lantern', 'metal', .018, .3, k=.006), J['palm.L'] + V(0, -.05, -.10), 'hand.L', 1.7); c.fur('card_hair', ['head'], 90, (.13, .62), where=lambda p: (p[:, 1] > J['head'][1] - .02) & (p[:, 2] < J['head'][2] + .42), tint=(.42, .40, .37), droop=1.5, lift=.12, flow=(0, .2, -1), part='human'); c.fur('card_moss', ['clav.L', 'clav.R', 'chest', 'hips'], 60, (.2, .5), tint=(.45, .5, .34), droop=1.2, flow=(0, 0, -1), seg=1, part='clothes'); return c.finish()

def the_missing_camper():
    c = Creature('pines-the-missing-camper', 2.9, 12500, seed=62, near='rise'); J = biped(c, 3.75, arm=1.06, hunch=36, shoulder=.94, finger=1.25, neck=1.1, asym=.05); u = J['u']; shift(c, J, V(0, .30, .43 * u - J['hips'][2])); new = {}
    for s, x in (('L', 1), ('R', -1)):
        h = J['thigh.' + s]; k = h + V(x * .055, -.39, .055) * u; f = V(k[0] + x * .02 * u, k[1] + (.02 if x > 0 else .09) * u, .085 * u); new.update({'shin.' + s: k, 'foot.' + s: f, 'toe.' + s: V(f[0] + x * .03 * u, f[1] - .15 * u, .02 * u)}); a = J['arm.' + s]; e = a + V(x * .07, -.10, -.26) * u; w = V(x * .055 * u, k[1] - .02 * u, k[2] + .11 * u); p = w + V(-x * .01, -.07, -.05) * u; new.update({'fore.' + s: e, 'hand.' + s: w, 'palm.' + s: p})
        for i in range(5): b = p + V(-x * .01, (i - 2) * .012, .022 - .018 * i) * u; new[f'f{i}.{s}'] = b; new[f't{i}.{s}'] = b + V(-x * .035, -.045, -.045) * u
    repose(c, J, new); human(c, thin=.72, tint=(.50, .49, .47), tris=4200, keep=('head', 'neck', 'hand'), face='blank', eyes=False); q = c.part('clothes', 'cloth', .019, 1., k=.05); g = (.42, .42, .40); n = J['neck']; legs(c, J, q, (.33, .32, .30), r=1.05, boots=(.30, .25, .20), bm='cloth'); coat(c, J, q, J['hips'][2] - .20, g, 'cloth', 1.02, 1.05, 7, .09, .06)
    q.robe([(0, n[1] - .06, n[2] + .14, .085 * u, .09 * u), (0, n[1] - .01, n[2] + .02, .12 * u, .115 * u), (0, n[1] + .01, n[2] - .10, .14 * u, .13 * u)], ['neck', 'chest'], folds=5, depth=.2, ragged=.1, tint=(.36, .30, .27)); q.ell(n + V(0, .22, -.10), (.24, .16, .20), 'chest', tint=np.array(g) * .9, d=('fold', .03, 5), k=.06)
    L = c.part('log', 'bark', .025, .5, k=.03); z = J['hips'][2] - .22; y = J['hips'][1] + .06; L.cap((-.95, y, z * .5 + .02), (.98, y + .06, z * .5), z * .52, z * .47, 'root', tint=(.52, .43, .36), d=('bark', .025, 8)); L.cap((.80, y + .06, z * .5), (1.6, y + .1, z * .5), z * .9, bone='root', carve=True, mat='wood', k=.01); L.cap((-1.7, y, z * .5), (-.85, y, z * .5), z * .9, bone='root', carve=True, mat='wood', k=.01); stub(c, L, V(.6, y - .1, z * .8), -50, .3, .05, 'root', (.5, .42, .35), .4)
    lantern(c, c.part('lantern', 'metal', .011, .4, k=.004), V(0, J['palm.L'][1] - .07 * u, J['palm.L'][2] - .01), 'hand.L', 1.25); c.fur('card_hair', ['head'], 150, (.09, .30), where=lambda p: p[:, 2] + .55 * p[:, 1] > J['head'][2] + .55 * J['head'][1] + .17, tint=(.30, .29, .28), droop=1.1, lift=.15, flow=(0, .5, -1), part='human')
    c.fur('card_moss', ['root'], 60, (.14, .24), tint=(.5, .55, .36), droop=1, flow=(0, 0, -1), seg=1, part='log'); c.cards('card_needle', scatter(c, 1.2, 50, .04), (0, -.3, .15), (.2, .26), 'root', (.6, .44, .28), .4, 1, 1.)
    c.anim('near', 5, lambda p: {'neck': (-12 * hold(p), 0, 0), 'head': (-20 * hold(p), 7 * hold(p), 0)}, False); return c.finish()

LIST = [pine_stalker, night_raccoon, bat_thing, antler_hound, needle_hedgehog, empty_raincoat, torn_tent, trunk_face, pale_moth_man, hanging_sack, cave_cricket, squirrel_swarm, sasquatch, radio_head, the_hiker, white_wolf, long_legged_elk, the_climber, widow_spider, owl_man, night_shift_ranger, pine_giant, horned_shadow, the_choir, skin_walker_bear, the_moon_eater, static, queen_of_owls, the_tower_keeper, the_missing_camper]
