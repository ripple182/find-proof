from kit import *
import re
ZONE = 'woods'

def skull_fox():
    c = Creature('woods-skull-fox', 1.3, 7000, seed=4)
    fur = (.50, .38, .30)
    J = quadruped(c, .88, length=1.12, legs=.60, neck=.36, neckup=34, headlen=.46, tail=.75, tailup=-38, thin=.66, ribs=.9, tint=fur, step=.9)
    skull(c, 'fox', J['head'], J['nose'], gape=3, eyes=(.8, .62, .35), tris=.55)
    c.fur('card_fur', ['neck', 'neck2', 'chest'], 330, (.055, .12), tint=(.56, .43, .34), flow=(0, .8, -.6), lift=.15)
    c.fur('card_fur', ['spine', 'hips', 'fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R'], 420, (.05, .08), tint=fur, flow=(0, 1, -.5), lift=.1)
    c.fur('card_fur', ['tail0', 'tail1', 'tail2'], 170, (.06, .15), tint=(.48, .37, .30), flow=(0, 1, -.6), lift=.4)
    return c.finish()

def antler_man():
    c = Creature('woods-antler-man', 4.2, 7000, seed=11, near='lean')
    J = biped(c, 3.35, arm=1.22, hunch=30, shoulder=.92, head=.95, finger=1.75, spread=7, elbow=20, neck=1.25); u = J['u']
    human(c, thin=.72, mat='skin', tint=(.42, .38, .33), tris=2300, keep=('fore', 'hand', 'shin', 'foot'), eyes=False)
    n, h = J['neck'], J['head']; b = c.part('cloak', 'fur', c.height / 130, 1., k=.12)
    rows = [(0, n[1] + .02, n[2] + .16 * u, .07 * u, .09 * u), (0, n[1] + .05, n[2] - .06 * u, .17 * u, .15 * u), (0, J['chest'][1] + .02, J['chest'][2], .22 * u, .18 * u), (0, .02, J['hips'][2], .19 * u, .17 * u), (0, .04, .75, .23 * u, .21 * u), (0, .05, .42, .27 * u, .25 * u)]
    b.robe(rows, ['neck', 'chest', 'spine', 'hips', 'hips'], folds=8, depth=.16, ragged=.16, tint=(.34, .28, .22), d=('lump', .04, 3.5))
    for s in 'LR':
        b.chain([J['arm.' + s], lerp(J['arm.' + s], J['fore.' + s], .6), J['fore.' + s], lerp(J['fore.' + s], J['hand.' + s], .35)], [.085 * u, .07 * u, .062 * u, .05 * u], ['arm.' + s, 'arm.' + s, 'fore.' + s], tint=(.34, .28, .22), d=('lump', .04, 4))
        b.ell(J['arm.' + s] + V(0, .04, .0), V(.10, .12, .065) * u, 'clav.' + s, tint=(.42, .46, .26), d=('lump', .05, 5))
    b.cap(n + V(0, .02, .02), h, .085 * u, .06 * u, 'neck', tint=(.3, .25, .2), d=('lump', .02, 6))
    T = skull(c, 'deer', h + V(0, .10, .10), h + V(.03, -.88, -.42), gape=4, tint=(.84, .78, .66), eyes=(.75, .7, .5), tris=.55)
    a = c.part('antlers', 'bone', c.height / 210, .5, k=.02); antlers(c, a, (T(.08, .24, .10), T(-.08, .24, .10)), 1.25, tines=5, spread=1.15)
    c.fur('card_moss', ['clav.L', 'clav.R', 'chest', 'neck', 'arm.L', 'arm.R'], 130, (.24, .75), tint=(.46, .50, .32), droop=1.3, lift=.4, flow=(0, 0, -1), seg=2, part='cloak')
    c.fur('card_fur', ['spine', 'hips', 'chest', 'fore.L', 'fore.R'], 260, (.24, .45), tint=(.42, .34, .26), droop=.9, lift=.22, flow=(0, 0, -1), seg=2, part='cloak')
    return c.finish()

def root_hand():
    c = Creature('woods-root-hand', 2.2, 7000, seed=6); q = c.part('hand', 'bark', c.height / 170, k=.03); bark = ('bark', .012, 13)
    hand_shape(c, q, (0, .05, .50), 1.35, fingers=4, open_=.5, r=.058, strands=3, tint=(.52, .45, .38), d=bark, wob=.07)
    for i in range(9): a = i * .7; q.chain([V(math.cos(a) * .40, math.sin(a) * .36, -.04), V(math.cos(a + .4) * .22, math.sin(a + .4) * .2 + .03, .22), V(math.cos(a + .9) * .16, math.sin(a + .9) * .10 + .05, .55), V(math.cos(a + 1.3) * .20, .05 + math.sin(a + 1.3) * .07, .90)], [.10, .085, .07, .045], ['root', 'root', 'palm'], tint=(.46, .40, .33), d=bark)
    roots(c, q, 10, .55, .85, .06, z=.18, tint=(.46, .40, .33)); q.ell((0, 0, -.05), (.70, .62, .16), mat='mud', tint=(.55, .45, .36), d=('lump', .09, 5), k=.08)
    c.fur('card_moss', ['palm', 'g00', 'g10', 'g20', 'g30', 'g01', 'g11'], 60, (.16, .30), tint=(.44, .50, .30), droop=1.4, lift=.2, flow=(0, 0, -1)); c.cards('card_oakleaves', scatter(c, .75, 26, .14), (0, -.2, .3), (.22, .26), 'root', (.50, .38, .27), .5, 1, .9)
    c.fur('card_twig', None, 26, (.16, .30), tint=(.6, .5, .4), droop=.5, lift=1., seg=1); return c.finish()

def moss_sleeper():
    c = Creature('woods-moss-sleeper', .9, 7000, seed=9); c.kind = 'sleep'; q = c.part('mound', 'moss', .021, k=.09); M = dict(tint=(.50, .54, .38), d=('lump', .035, 5))
    P = {'hips': (.62, .02, .26), 'chest': (-.35, .0, .30), 'head': (-1.12, -.06, .24)}
    c.bone('hips', P['hips'], P['chest']); c.bone('chest', P['chest'], P['head'], 'hips'); c.bone('belly', (.1, 0, .3), (.1, 0, .5), 'hips'); c.bone('head', (-.85, 0, .2), P['head'], 'chest')
    q.ell(P['head'], (.24, .20, .27), 'head', **M); q.cap((-.92, 0, .20), (-.62, 0, .24), .13, .2, 'chest', **M); q.cap((-.55, 0, .30), (-.05, 0, .32), .33, .30, 'chest', **M); q.cap((0, 0, .30), (.62, 0, .24), .29, .27, 'belly', **M)
    for x in (1, -1):
        q.chain([V(-.55, x * .33, .28), V(-.05, x * .50, .15), V(.38, x * .34, .30)], [.13, .10, .08], 'chest', **M); q.chain([V(.62, x * .17, .22), V(1.22, x * .24, .30 if x < 0 else .22), V(1.85, x * .22, .12)], [.18, .13, .09], 'hips', **M); q.cap((1.85, x * .22, .10), (1.95, x * .30, .30), .08, .07, 'hips', **M); c.eye(V(-1.10, -.245, .33) if x < 0 else V(-1.22, -.215, .335), .017, tint=(.0, .0, .0), mat='black')
    f = c.part('face', 'skin', .011, .35, k=.03); fc = V(-1.13, -.13, .30); F = dict(tint=(.42, .44, .34), bone='head'); f.ell(fc, (.125, .125, .165), **F); f.cap(fc + V(0, -.12, .04), fc + V(0, -.155, -.02), .018, .028, **F); f.cap(fc + V(-.07, -.10, .065), fc + V(.07, -.10, .065), .022, **F); f.cap(fc + V(-.03, -.12, -.075), fc + V(.03, -.12, -.075), .014, **F); f.cap(fc + V(-.03, -.135, -.09), fc + V(.03, -.135, -.09), .008, carve=True, mat='black', bone='head', k=.01)
    for x in (1, -1): f.ell(fc + V(x * .05, -.13, .035), (.032, .03, .022), carve=True, bone='head', k=.015); f.ell(fc + V(x * .05, -.103, .033), (.03, .022, .02), k=.006, **F)
    hd = c.part('hand', 'skin', .010, .3, k=.012); w = V(.36, -.36, .33); hd.cap(V(.10, -.44, .22), w, .045, .035, 'chest', tint=(.42, .44, .34)); hd.ell(w + V(.07, .02, .02), (.07, .055, .025), 'belly', tint=(.42, .44, .34))
    for i in range(5): b = w + V(.10, -.03 + .024 * i, .02); hd.chain([b, b + V(.06, .01 * i - .02, .025), b + V(.12, .012 * i - .03, -.015)], [.014, .012, .008], 'belly', tint=(.40, .42, .32))
    roots(c, q, 9, .5, .8, .04, z=.10, center=(.2, 0, 0), mat='moss', tint=(.6, .5, .4)); q.ell((.35, 0, -.05), (1.75, .62, .14), mat='leaves', tint=(.6, .48, .36), d=('lump', .06, 5))
    c.fur('card_moss', ['chest', 'belly', 'hips'], 420, (.13, .16), tint=(.50, .55, .32), droop=.8, lift=.35, flow=(0, 0, -1), seg=1, part='mound'); c.fur('card_twig', ['belly', 'hips', 'chest'], 14, (.16, .30), tint=(.34, .40, .22), droop=.7, lift=1., seg=2, part='mound'); at = scatter(c, 1., 70, .12) * V(1.7, .62, 1) + V(.3, 0, 0); c.cards('card_oakleaves', at, (0, -.3, .3), (.20, .22), 'root', (.50, .38, .27), .4, 1, .9)
    c.anim('idle', 5.6, lambda p: {'belly': ((0, 0, 0), (0, 0, .035 * rise(p))), 'chest': ((0, .8 * S_(p, 1, -.15), 0), (0, 0, .022 * rise(p - .06)))}, False)
    c.anim('near', 4.5, lambda p: {'belly': ((0, 0, 0), (0, 0, .05 * rise(p * 2 % 1))), 'chest': ((0, 0, 0), (0, 0, .03 * rise(p * 2 % 1))), 'head': ((0, 0, -4 * hold(p)), (0, 0, .05 * hold(p)))}, False)
    return c.finish()

# ---------- helpers of this zone ----------
def kids(c, b): return [b] + [x for n, o in c.bones.items() if o['p'] == b for x in kids(c, n)]
def pose(c, J, b, rot):
    """Turns a bone and everything below it around its start (degrees, world axes); call it before human() or chains."""
    R = rotm(rot); o = c.bones[b]['h'].copy(); K = set(kids(c, b)); sd = b[-2:] if b[-2:] in ('.L', '.R') else ''
    for n in K: e = c.bones[n]; e['h'] = o + R @ (e['h'] - o); e['t'] = o + R @ (e['t'] - o)
    for n in list(J):
        base = n.split('.')[0]; ref = {'palm': 'hand', 'toe': 'foot', 'top': 'head'}.get(base, 'f' + base[1:] if re.fullmatch(r't\d', base) else base) + (n[-2:] if '.' in n else '')
        if ref in K and isinstance(J[n], np.ndarray): J[n] = o + R @ (J[n] - o)
def lift(c, J, dz):
    """Raises everything made so far."""
    d = V(0, 0, dz); mv = lambda x: x + d if isinstance(x, np.ndarray) and x.shape == (3,) else type(x)(mv(y) for y in x) if isinstance(x, (tuple, list)) and len(x) and isinstance(x[0], np.ndarray) else x
    for q in c.parts:
        for e in q.P: e['lo'] = e['lo'] + d; e['hi'] = e['hi'] + d; e['f'] = (lambda f: lambda p: f(p - d))(e['f'])
    for n, e in c.bones.items():
        if n != 'root': e['h'] = e['h'] + d; e['t'] = e['t'] + d
    for m in c.meshes: m['v'] = m['v'] + d
    for k in list(J): J[k] = mv(J[k])
def bundle(c, q, pts, r, bones, n=5, tint=(.5, .42, .34), wob=.5, mat=None, d=('bark', .006, 14), over=.12):
    """A limb made of many thin twigs that run along the points."""
    g = c.rng
    for i in range(n):
        a = 6.283 * i / n + g.random(); P = []; rr = np.linspace(r[0], r[1], len(pts)) if len(r) == 2 else r
        for j, p in enumerate(pts): a += g.uniform(.3, 1.1); P.append(np.asarray(p) + V(math.cos(a), math.sin(a), g.normal(0, .3)) * rr[j] * g.uniform(.5, 1.1))
        P[-1] = P[-1] + unit(P[-1] - P[-2]) * g.uniform(-.3, 1) * over; q.chain(P, np.array(rr) * g.uniform(.28, .52), bones, tint=np.array(tint) * g.uniform(.7, 1.25), d=d, k=min(rr) * .35, mat=mat)
def dark(c, at, r, bone):
    """Black inside of a hole."""
    v, f = sphere(8, 12); c.mesh(v * r + np.asarray(at), f, bone, 'black', (.02, .02, .02), n=v)
def litter(c, r, n=26, z=.03): c.cards('card_oakleaves', scatter(c, r, n, z), (0, -.3, .4), (.2, .24), 'root', (.6, .45, .32), .4, 1, .9)
SK_ = (.46, .44, .39)

def pale_hare():
    c = Creature('woods-pale-hare', 1.6, 7000, seed=3); J = rooted(c, 1.02, .03, 4); P = J['pts']; q = c.part('body', 'skin', 1.6 / 190, k=.05); t = (.60, .52, .46); o = dict(tint=t); w = ('wrinkle', .008, 13)
    q.ell((0, .10, .26), (.17, .22, .24), 's0', d=w, **o); q.cap((0, .08, .30), (0, .0, .66), .135, .105, 's1', flat=.8, d=('rib', .010, 13), **o); q.cap((0, 0, .66), (0, -.02, .80), .10, .062, 's2', flat=.85, d=w, **o); q.cap((0, -.0, .78), (0, -.05, .96), .058, .05, 's3', d=w, **o)
    for x in (1, -1):
        s = 'LR'[x < 0]; k = V(x * .27, -.20, .52 + .03 * x); h = V(x * .23, .22, .10); f = V(x * .22, -.42, .035)
        c.bone('hl.' + s, (x * .12, .12, .28), k, 's0'); q.ell((x * .17, .06, .30), (.10, .20, .19), 'hl.' + s, rot=(38, 0, 0), d=w, **o); q.cap((x * .15, .12, .28), k, .11, .05, 'hl.' + s, d=w, **o); q.cap(k, h, .045, .024, 'hl.' + s, k=.03, **o); q.chain([h, V(x * .23, -.05, .045), f], [.030, .030, .026], 'hl.' + s, k=.02, **o)
        for i in range(3): q.cap(f + V((i - 1) * .022, .03, 0), f + V((i - 1) * .034, -.09, -.012), .016, .008, 'hl.' + s, k=.01, **o)
        a = V(x * .10, -.03, .66); e = V(x * .145, .03, .40); ha = V(x * .085, -.20, .09); c.bone('ar.' + s, a, ha, 's2'); q.chain([a, e, ha], [.045, .026, .017], 'ar.' + s, k=.03, **o)
        for i in range(4): q.cap(ha, ha + V((i - 1.5) * .022, -.045, -.07), .012, .006, 'ar.' + s, k=.008, **o)
    H = P[-1] + V(0, -.05, .09); T = beasthead(c, 'deer', H + V(0, .10, .01), H + V(.03, -.30, -.09), q, tint=t, ears=0, eyes=(.7, .6, .5), eyesize=1.25)
    for x in (1, -1):
        b = T(x * .15, .06, .08); m = b + V(x * .10, .09, .17); e = b + V(x * (.15 if x > 0 else .30), .17, .36 if x > 0 else .20); q.chain([b, m, e], [.026, .042, .008], 'head', k=.012, **o); q.chain([b + V(0, -.035, .05), m + V(0, -.045, 0), lerp(m, e, .8) + V(0, -.025, 0)], [.014, .026, .008], 'head', carve=True, k=.012, tint=(.45, .30, .27))
    c.fur('card_hair', None, 70, (.03, .09), tint=(.5, .47, .42), droop=.4, lift=.7, seg=1); return c.finish()

def bark_crawler():
    c = Creature('woods-bark-crawler', 1.0, 7000, seed=8); t = (.52, .43, .34); d = ('bark', .022, 9); J = spider(c, .62, legs=12, span=1.75, body=.24, thick=.075, mat='bark', tint=t, knee=1.35, abdomen=1.75, d=d, wob=.05); q = J.get('body') if isinstance(J.get('body'), Part) else c.parts[0]; g = c.rng
    for i in range(16):
        y = -.22 + i * .068; x = g.uniform(-.10, .10); z = .50 + .10 * math.sin((y + .2) * 2.6); q.box((x, y, z + .05), (.10 * g.uniform(.6, 1.1), .10, .012), .008, 'chest' if y < .1 else 'hips', rot=(-28 + g.normal(0, 9), x * 260, g.normal(0, 22)), tint=np.array(t) * g.uniform(.7, 1.25), d=('bark', .014, 14), k=.012)
    for x in (1, -1): q.chain([V(x * .04, -.22, .44), V(x * .10, -.40, .50), V(x * .20, -.62, .62), V(x * .22, -.80, .56)], [.018, .013, .008, .004], 'head', tint=t, k=.01); q.chain([V(x * .06, -.24, .40), V(x * .10, -.36, .33), V(x * .02, -.44, .29)], [.03, .02, .006], 'head', tint=(.3, .25, .2), k=.01); c.eye(V(x * .055, -.315, .455), .012, tint=(.6, .5, .3))
    c.fur('card_twig', None, 60, (.09, .20), tint=(.55, .46, .38), droop=.2, lift=.9, seg=1); c.fur('card_moss', ['chest', 'hips'], 70, (.10, .13), tint=(.5, .58, .33), droop=1, lift=.3); return c.finish()

def faceless_fawn():
    c = Creature('woods-faceless-fawn', 1.9, 7000, seed=12); t = (.55, .41, .30); J = quadruped(c, 1.22, length=.92, legs=.70, neck=.50, neckup=58, headlen=.36, tail=.16, tailup=-60, thin=.62, foot='hoof', tint=t, ribs=.6)
    q = c.parts[0]; pose_h = J['head']; T = beasthead(c, 'deer', J['head'], J['nose'] + V(.05, .03, -.06), q, tint=t, ears=1.25, eyes=None); q.ell(T(0, .52, .0), V(.105, .13, .125), 'head', tint=t); q.ell(T(0, .98, -.03), V(.10, .20, .115), 'head', carve=True, k=.03); dark(c, T(0, .74, -.03), V(.086, .022, .100), 'head')
    f = dict(seg=2, droop=.3); body = ['spine', 'hips', 'chest', 'hleg0.L', 'hleg0.R', 'fleg0.L', 'fleg0.R']
    c.fur('card_fur', body, 420, (.07, .10), tint=t, flow=(0, 1, -.5), lift=.14, **f); c.fur('card_fur', ['neck', 'neck2'], 170, (.07, .11), tint=(.58, .45, .34), flow=(0, .5, -1), lift=.2, **f)
    c.fur('card_fur', ['spine', 'hips'], 46, (.055, .05), where=lambda p: p[:, 2] > .98, tint=(1., .94, .82), flow=(0, 1, -.4), lift=.12, seg=1); c.fur('card_fur', ['tail0', 'tail1', 'tail2'], 50, (.07, .13), tint=(.8, .74, .66), flow=(0, .6, -1), lift=.4); return c.finish()

def twig_walker():
    c = Creature('woods-twig-walker', 3.2, 7000, seed=21, near='tilt'); J = biped(c, 3.1, arm=1.3, leg=1.06, hunch=16, neck=1.3, finger=1.9, spread=10, elbow=18, shoulder=.9); pose(c, J, 'head', (6, 24, 8)); u = J['u']; q = c.part('body', 'bark', 3.2 / 230, k=.02); g = c.rng; t = (.56, .46, .37)
    for s in 'LR':
        x = 1 if s == 'L' else -1; bundle(c, q, [J['arm.' + s], J['fore.' + s], J['hand.' + s], J['palm.' + s]], (.05 * u, .022 * u), ['arm.' + s, 'fore.' + s, 'hand.' + s], 5, t); bundle(c, q, [J['hips'] + V(x * .05, 0, .05), J['thigh.' + s], J['shin.' + s], J['foot.' + s]], [.05 * u, .062 * u, .042 * u, .03 * u], ['hips', 'thigh.' + s, 'shin.' + s], 6, t)
        for i in range(5): q.chain([J['hand.' + s], J[f'f{i}.{s}'], lerp(J[f'f{i}.{s}'], J[f't{i}.{s}'], .55) + V(0, .012, 0), J[f't{i}.{s}']], [.016 * u, .012 * u, .009 * u, .003 * u], ['hand.' + s, f'f{i}.{s}'], tint=t, k=.01)
        for a in (-.5, -.1, .4, 2.6): q.chain([J['foot.' + s] + V(0, 0, .08), J['foot.' + s] + V(math.sin(a) * .10, -math.cos(a) * .12, -.06), J['foot.' + s] + V(math.sin(a) * .22, -math.cos(a) * .32, -.15)], [.04, .028, .008], 'foot.' + s, tint=t, k=.02)
        for i in range(6): z = lerp(J['spine'], J['neck'], .15 + i * .14); w = [.10, .13, .15, .155, .14, .11][i] * u; q.chain([z + V(0, .05 * u, .03), z + V(x * w, .03 * u, .0), z + V(x * w * .8, -.08 * u, -.05), z + V(x * .02, -.10 * u, -.09 + g.normal(0, .02))], [.014 * u, .013 * u, .010 * u, .005 * u], 'chest' if i > 1 else 'spine', tint=np.array(t) * g.uniform(.8, 1.2), k=.012)
        q.chain([J['neck'], J['clav.' + s], J['arm.' + s]], [.03 * u, .028 * u, .035 * u], 'clav.' + s, tint=t, k=.02)
    bundle(c, q, [J['hips'], J['spine'], J['chest'], J['neck'], J['head']], [.06 * u, .05 * u, .05 * u, .045 * u, .035 * u], ['hips', 'spine', 'chest', 'neck'], 6, t); hc = J['head'] + V(.02, -.03, .10) * u; f = J['head'] + V(0, 0, 0)
    q.ell(hc, V(.062, .075, .115) * u, 'head', tint=(.46, .38, .3), d=('bark', .018, 9)); q.ell(hc + V(.0, -.07, .0) * u, V(.036, .05, .075) * u, 'head', carve=True, mat='black', k=.03)
    for i in range(12): a = i * .55; b = hc + V(math.cos(a) * .055, .02 + math.sin(a) * .06, -.06) * u; q.chain([b, b + V(math.cos(a) * .02, 0, .10) * u, b + V(math.cos(a) * g.uniform(.0, .09), .03, g.uniform(.16, .30)) * u], [.013 * u, .010 * u, .003 * u], 'head', tint=np.array(t) * g.uniform(.7, 1.2), k=.01)
    c.fur('card_twig', None, 90, (.12, .28), tint=(.58, .48, .4), droop=.3, lift=.8, seg=1); c.fur('card_moss', ['clav.L', 'clav.R', 'chest', 'arm.L', 'fore.R', 'hips'], 60, (.12, .34), tint=(.52, .58, .36), droop=1.3, lift=.3, flow=(0, 0, -1)); c.fur('card_straw', ['spine', 'hips'], 50, (.10, .34), tint=(.5, .42, .32), droop=.8, lift=.3, flow=(0, 0, -1)); return c.finish()

def blind_owl():
    c = Creature('woods-blind-owl', 2.4, 7000, seed=14); c.J['x'] = 0; J = bird(c, 1.85, lean=14, legs=.17, neck=.10, fat=1.28, tint=(.40, .34, .28), headr=.19); J = c.J; lift(c, J, .50); q = c.parts[0]; h = J['head'] + V(0, -.02, .04); t = (.50, .43, .35)
    q.ell(h, (.30, .27, .27), 'head', tint=t); 
    for x in (1, -1): q.ell(h + V(x * .115, -.20, .03), (.145, .075, .175), 'head', rot=(0, x * 14, -x * 18), tint=(.62, .55, .46), k=.03); q.ell(h + V(x * .105, -.275, .055), (.055, .04, .035), 'head', carve=True, k=.03, tint=(.30, .25, .22)); q.cap(h + V(x * .06, -.275, .047), h + V(x * .15, -.262, .050), .008, .006, 'head', carve=True, mat='black', k=.006); q.cap(h + V(x * .03, -.25, .13), h + V(x * .24, -.16, .25), .03, .012, 'head', tint=(.34, .28, .23), k=.03)
    q.chain([h + V(0, -.24, .03), h + V(0, -.33, -.03), h + V(0, -.32, -.12)], [.042, .036, .008], 'head', mat='bone', tint=(.25, .22, .2), k=.015)
    b = c.part('branch', 'bark', .016, .45, k=.05); o = dict(tint=(.52, .46, .40), d=('bark', .02, 8)); b.chain([V(-1.15, .22, .30), V(-.6, .10, .42), V(0, .04, .43), V(.55, .06, .38), V(1.0, .2, .46)], [.12, .10, .085, .065, .03], 'root', **o); b.chain([V(-.75, .2, .40), V(-.85, .25, .15), V(-.8, .2, -.05)], [.10, .11, .15], 'root', **o); b.chain([V(.35, .05, .40), V(.62, -.12, .62), V(.70, -.10, .85)], [.04, .025, .008], 'root', **o)
    feathers(c, J, (.44, .37, .30), size=.15, ruff=270); c.fur('card_feather', ['head'], 170, (.10, .13), tint=(.58, .50, .41), flow=(0, .6, -.5), lift=.15, where=lambda p: p[:, 1] > h[1] - .20, part='body'); c.fur('card_moss', None, 40, (.12, .26), tint=(.5, .58, .34), droop=1.3, part='branch')
    c.anim('near', 5., lambda p: {'head': (0, 14 * hold(p), 150 * hold(p, .4, .7))}); return c.finish()

def leaf_prowler():
    c = Creature('woods-leaf-prowler', 1.4, 7000, seed=16); t = (.42, .32, .24); J = quadruped(c, .98, length=1.45, legs=.60, neck=.34, neckup=2, headlen=.30, tail=.95, tailup=-10, thin=.8, crouch=.9, tint=t, mat='leaves', ribs=0, paws=1.3)
    beasthead(c, 'cat', J['head'], J['nose'], c.parts[0], tint=(.30, .23, .18), ears=1.1, eyes=(.75, .65, .35)); l = dict(droop=.5, seg=1)
    c.fur('card_oakleaves', ['spine', 'hips', 'chest', 'neck', 'fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R'], 620, (.15, .17), tint=(.62, .46, .33), flow=(0, 1, -.35), lift=.32, **l); c.fur('card_oakleaves', ['tail0', 'tail1', 'tail2', 'neck2', 'fleg1.L', 'fleg1.R', 'hleg1.L', 'hleg1.R'], 260, (.10, .13), tint=(.50, .37, .27), flow=(0, 1, -.4), lift=.4, **l); c.fur('card_oakleaves', ['head'], 60, (.07, .09), tint=(.5, .37, .27), flow=(0, 1, .1), lift=.2, where=lambda p: p[:, 1] > J['head'][1] - .10, **l); c.fur('card_twig', ['spine', 'hips'], 22, (.10, .24), tint=(.5, .42, .34), lift=.8, seg=1); return c.finish()

def bone_chime():
    c = Creature('woods-bone-chime', 3.0, 7000, seed=18); c.kind = 'thing'; g = c.rng; q = c.part('tree', 'bark', .015, .8, k=.03); pts = [V(-.75, .1, 0), V(-.82, .1, .8), V(-.70, .06, 1.7), V(-.36, .02, 2.5), V(.15, 0, 2.86), V(.62, 0, 2.72), V(.95, -.02, 2.32)]; b = c.limb('s', pts); o = dict(tint=(.56, .49, .42), d=('bark', .012, 10)); q.chain(pts, [.10, .078, .066, .052, .036, .022, .008], b, **o); c.J = {'H': 3., 'n': 6, 'pts': pts}
    for i, (a, d, l) in enumerate(((1, (-.5, -.1, .5), .5), (2, (.7, .3, .5), .6), (2, (-.6, .2, .6), .55), (3, (-.3, -.3, .9), .4), (4, (.3, .3, .5), .45), (5, (.5, -.3, .3), .35))): p = pts[a]; e = p + unit(V(*d)) * l; q.chain([p, lerp(p, e, .5) + g.normal(0, .03, 3), e + V(0, 0, .06)], [.028, .016, .004], b[min(a, 5)], **o)
    roots(c, q, 6, .3, .6, .05, z=.12, center=(-.75, .1, 0), tint=(.5, .43, .36)); names = []; bn = c.part('bones', 'bone', .009, 1., k=.012); K = (.74, .68, .56)
    spots = [(-.30, 2.52, 1.70), (.02, 2.80, 1.15), (.30, 2.84, 1.95), (.60, 2.72, 1.35), (.92, 2.35, 1.62)]
    for i, (x, z0, z1) in enumerate(spots):
        s = min(5, 3 + i // 2); n = c.bone(f'h{i}', (x, 0, z0), (x, 0, z1), b[s]); names.append(n); q.cap((x, 0, z0), (x, 0, z1), .007, .007, n, mat='leather', tint=(.3, .25, .2), k=.004)
        for j in range(3 if i % 2 else 2):
            z = lerp(z0, z1, .35 + .22 * j); a = g.random() * 6; L = g.uniform(.09, .17); d = V(math.cos(a), math.sin(a), g.normal(0, .35)) * L; m = V(x, 0, z); bn.cap(m - d, m + d, .014, .012, n, tint=K, k=.008)
            for y in (-1, 1): bn.ell(m + y * d + V(0, 0, .009), .021, n, tint=K); bn.ell(m + y * d - V(0, 0, .010), .019, n, tint=K)
    skull(c, 'deer', V(.02, .10, 1.18), V(.10, -.30, .92), bone='h1', gape=0, jaw=False, tint=(.76, .70, .58), tris=.45); skull(c, 'fox', V(.60, .08, 1.36), V(.52, -.16, 1.22), bone='h3', tris=.3, tint=(.70, .63, .5)); skull(c, 'bird', V(.92, .06, 1.62), V(.98, -.16, 1.50), bone='h4', tris=.2, tint=(.7, .64, .52))
    for i, z, sz in ((0, 1.70, .62), (2, 1.95, .55)): x = spots[i][0]; antlers(c, bn, (V(x + .02, 0, z), V(x - .02, 0, z)), sz, bone=f'h{i}', tines=4, tint=(.66, .57, .45))
    c.fur('card_moss', b[1:5], 70, (.13, .38), tint=(.5, .57, .36), droop=1.4, part='tree'); litter(c, .9)
    turn = lambda k: lambda p: {n: (3 * S_(p, 1, i * .2) * k, 3 * S_(p, 1, i * .27) * k, (26 + 9 * i) * S_(p, 1, i * .31) * k) for i, n in enumerate(names)}
    c.anim('idle', 6, turn(1)); c.anim('near', 5, turn(1.7)); return c.finish()

def gill_cluster():
    c = Creature('woods-gill-cluster', 1.3, 7000, seed=19); c.kind = 'thing'; g = c.rng; q = c.part('log', 'bark', .015, .5, k=.05); q.chain([V(.05, .30, -.05), V(0, .30, .5), V(-.06, .34, 1.02)], [.34, .27, .20], 'root', tint=(.40, .34, .28), d=('bark', .035, 7)); q.ell((-.08, .30, 1.10), (.15, .15, .2), carve=True, mat='black', k=.03); roots(c, q, 7, .5, .6, .06, tint=(.4, .34, .28), center=(0, .3, 0))
    f = c.part('gills', 'skin', .0085, 1.2, k=.02); names = []
    for i, (x, z, R, tl, yw) in enumerate(((-.16, .30, .36, 34, 12), (.24, .52, .33, 40, -22), (-.24, .74, .27, 38, 24), (.06, .96, .24, 42, -4), (.36, .20, .22, 30, -34), (-.42, .50, .18, 40, 40), (.28, .86, .15, 44, -30))):
        n = c.bone(f'g{i}', (x, .14, z), (x, -.2, z + .15)); names.append(n); M = rotm((-tl, 0, yw)); o = V(x, .10, z); at = lambda *a: o + M @ (V(*a) * R); t = np.array((.66, .58, .47)) * g.uniform(.85, 1.08); f.ell(at(0, -.62, .05), V(1., .85, .20) * R, n, rot=(-tl, 0, yw), tint=t * (.72, .66, .6), d=('lump', .022, 7)); f.ell(at(0, -.66, -.15), V(.92, .80, .19) * R, n, rot=(-tl, 0, yw), carve=True, tint=t * .42, k=.012); f.cap(at(0, .15, -.1), at(0, -.35, -.02), .30 * R, .12 * R, n, tint=t * .7, k=.05)
        m = 15
        for j in range(m): a = math.radians(-82 + 164 * j / (m - 1)) + g.normal(0, .03); e = at(math.sin(a) * .88, -.60 - math.cos(a) * .74 * (1 if abs(a) < 1.2 else .7), -.03); f.chain([at(0, -.12, -.10), lerp(at(0, -.12, -.12), e, .5) - M @ V(0, 0, .055 * R), e], [.018 * R, .026 * R, .016 * R], n, tint=t * g.uniform(.8, 1.1), k=.006)
    c.fur('card_moss', None, 110, (.10, .15), tint=(.48, .56, .32), droop=1.1, part='log'); litter(c, .7, 30); mv = lambda k: lambda p: {n: ((9 * k * S_(p, 1, i * .13), 0, 0)) for i, n in enumerate(names)}
    c.anim('idle', 5, mv(1)); c.anim('near', 4, mv(1.8)); return c.finish()

def stump_maw():
    c = Creature('woods-stump-maw', 1.5, 7000, seed=23); J = rooted(c, 1.35, .04, 5); q = c.part('body', 'bark', .0105, k=.05); g = c.rng; t = (.44, .37, .30); d = ('bark', .035, 6); S = ['s0', 's1', 's2', 's3', 's4']; q.chain([p + V(0, .05, 0) for p in J['pts']], [.56, .47, .43, .42, .45, .43], S, tint=t, d=d)
    q.ell((.03, .02, 1.36), (.30, .27, .30), 's4', carve=True, mat='black', k=.05)
    for i in range(11): a = i * .571; b = V(math.cos(a) * .37, math.sin(a) * .35 + .0, 1.05); q.chain([b, b + V(math.cos(a) * .02, math.sin(a) * .02, g.uniform(.12, .36))], [.075, .012], 's4', tint=np.array(t) * g.uniform(.8, 1.2), d=('bark', .02, 9), k=.03)
    q.chain([V(.05, -.42, 1.40), V(-.03, -.40, 1.12), V(-.06, -.40, .86)], [.05, .07, .10], 's3', carve=True, mat='black', k=.02); q.ell((0, -.40, .68), (.35, .30, .27), 's2', carve=True, mat='black', k=.03, rot=(0, 9, 0)); dark(c, (0, -.09, .68), (.36, .10, .28), 's2'); tq = c.part('teeth', 'bark', .008, .35)
    for i in range(13):
        x = -.29 + i * .048 + g.normal(0, .008); hh = .23 * math.sqrt(max(.05, 1 - (x / .34) ** 2)); u_ = i % 2; z = .66 + x * .15 + (hh if u_ else -hh); y = -.44 + abs(x) * .35; L = g.uniform(.14, .27) * (1 if abs(x) < .24 else .6); s = -1 if u_ else 1; tq.chain([V(x, y + .05, z - s * .05), V(x + g.normal(0, .02), y - .03, z + s * L * .5), V(x + g.normal(0, .035), y + .02, z + s * L)], [.032, .021, .004], 's3' if u_ else 's1', tint=(.66, .56, .44), d=('bark', .006, 16), k=.012)
    roots(c, q, 11, .85, .75, .10, z=.24, tint=(.44, .37, .3)); c.fur('card_moss', None, 170, (.12, .17), tint=(.50, .58, .33), droop=1.1, part='body', where=lambda p: noise(p, 2.2, 4) > .05); litter(c, .95, 24)
    c.fur('card_fern', ['s0', 'root'], 12, (.18, .34), tint=(.42, .5, .28), lift=.9); c.anim('near', 4, lambda p: {'s2': (-5 * hold(p), 0, 0), 's3': (-9 * hold(p), 0, 3 * hold(p))}); return c.finish()

def night_stag():
    c = Creature('woods-night-stag', 3.6, 7000, seed=25); t = (.52, .44, .37); J = quadruped(c, 2.05, length=1.08, legs=.66, neck=.52, neckup=36, headlen=.33, tail=.12, tailup=-65, thin=.52, foot='hoof', tint=t, ribs=1.5); q = c.parts[0]; T = beasthead(c, 'deer', J['head'], J['nose'] + V(.05, .03, -.12), q, tint=(.52, .44, .37), ears=1.1, eyes=(.75, .7, .55)); L = c.J['skL']
    a = c.part('antlers', 'bark', .015, .5, k=.02); antlers(c, a, (T(.09, .12, .15), T(-.09, .12, .15)), 1.55, tines=7, spread=1.25, tint=(.55, .47, .38), mat='bark', branch=1.35, r=.024)
    c.fur('card_twig', None, 70, (.16, .34), tint=(.55, .46, .38), droop=.2, lift=.9, seg=1, part='antlers'); c.fur('card_moss', None, 46, (.14, .46), tint=(.48, .55, .36), droop=1.5, flow=(0, 0, -1), part='antlers')
    c.fur('card_fur', ['neck', 'neck2', 'chest'], 260, (.14, .30), tint=(.56, .47, .39), flow=(0, .4, -1), lift=.25, droop=.8, part='body'); c.fur('card_fur', ['spine', 'hips', 'hleg0.L', 'hleg0.R', 'fleg0.L', 'fleg0.R'], 260, (.10, .13), tint=t, flow=(0, 1, -.5), lift=.1, part='body'); return c.finish()

def the_whisperer():
    c = Creature('woods-the-whisperer', 3.1, 7000, seed=27, near='lean'); J = biped(c, 2.95, arm=1.12, hunch=26, finger=1.5, spread=4, elbow=62, neck=1.1); pose(c, J, 'head', (4, -13, 6)); u = J['u']; human(c, thin=.68, tint=(.52, .48, .42), tris=2800, keep=('head', 'neck', 'hand', 'fore'), eyes=False, face='blank', mouth=.35); n, h = J['neck'], J['head']; b = c.part('cloak', 'bark', 3.1 / 190, 1., k=.05); g = c.rng; t = (.42, .35, .28); d = ('bark', .022, 7); m = J['mouth']
    b.robe([(0, n[1] + .06, n[2] + .06 * u, .12 * u, .11 * u), (0, J['chest'][1] + .02, J['chest'][2] + .05, .22 * u, .17 * u), (0, .0, J['hips'][2], .19 * u, .17 * u), (0, .03, .7, .22 * u, .2 * u), (0, .04, .10, .27 * u, .25 * u)], ['chest', 'spine', 'hips', 'hips'], folds=11, depth=.12, ragged=.08, tint=t, d=d)
    hc = h + V(0, .01, .085) * u; b.ell(hc, V(.120, .135, .150) * u, 'head', tint=t, d=d); b.ell(hc + V(0, -.13, -.085) * u, V(.082, .13, .085) * u, 'head', carve=True, k=.02, mat='black'); b.cap(hc + V(0, .05, .0) * u, n + V(0, .05, .0), .11 * u, .12 * u, 'neck', tint=t, d=d)
    for i in range(9): a = math.radians(-100 + 25 * i); p = hc + V(math.sin(a) * .115, -math.cos(a) * .125, .03) * u; b.chain([p + V(0, 0, .11) * u * .7, p, p + V(0, -.012, -(.05 + .05 * abs(math.sin(a)))) * u], [.022 * u, .026 * u, .010 * u], 'head', tint=np.array(t) * g.uniform(.75, 1.3), d=('bark', .014, 11), k=.015)
    for s in 'LR': b.chain([J['arm.' + s], J['fore.' + s], lerp(J['fore.' + s], J['hand.' + s], .75)], [.075 * u, .065 * u, .062 * u], ['arm.' + s, 'fore.' + s], tint=t, d=d)
    for i in range(18): a = g.uniform(-2.6, 2.6); z = g.uniform(.5, J['chest'][2] + .2); b.box((math.sin(a) * .22 * u, .0 - math.cos(a) * .20 * u - .1 * (z > 1.6), z), (.07, .02, .19), .012, 'hips' if z < 1.6 else 'chest', rot=(g.normal(8, 6), g.normal(0, 8), math.degrees(a)), tint=np.array(t) * g.uniform(.75, 1.35), d=('bark', .02, 10), k=.015)
    c.fur('card_moss', ['chest', 'spine', 'hips'], 80, (.13, .3), tint=(.5, .57, .36), droop=1.3, part='cloak'); litter(c, .7, 14); return c.finish()

def root_spider():
    c = Creature('woods-root-spider', 2.0, 7000, seed=29); t = (.54, .44, .35); J = spider(c, 1.25, legs=8, span=1.55, body=.33, thick=.05, mat='mud', tint=(.42, .34, .27), knee=1.38, abdomen=1.55, d=('lump', .09, 4), legmat='bark', wob=.07); q = c.parts[0]; g = c.rng
    for i, (n, b) in enumerate([(n, b) for n, b in c.bones.items() if n.startswith('leg')]):
        q.chain([b['h'] + g.normal(0, .03, 3), lerp(b['h'], b['t'], .5) + g.normal(0, .05, 3), b['t'] + g.normal(0, .02, 3)], [.035, .026, .014], n, mat='bark', tint=np.array(t) * g.uniform(.8, 1.2), d=('bark', .008, 12), k=.012)
    ab = c.bones['hips']['t']; ce = c.bones['chest']['h']
    for i in range(16): a = i * .39 + g.random() * .3; r = V(.56, .72, .55); p = [ab + V(math.cos(a + w) * math.sin(e), math.cos(e) * -1, math.sin(a + w) * math.sin(e)) * r for w, e in ((0, .4), (.3, 1.1), (.7, 1.8), (.9, 2.5))]; q.chain(p, [.045, .04, .03, .012], 'hips', mat='bark', tint=np.array(t) * g.uniform(.8, 1.2), d=('bark', .01, 10), k=.02)
    hd = c.bones['head']['t']
    for i in range(9): x = (i - 4) * .05; q.chain([hd + V(x, .05, 0), hd + V(x * 1.5, -.18, -.10 + g.normal(0, .03)), hd + V(x * 1.1, -.22, -.36 - g.random() * .2)], [.035, .024, .005], 'head', mat='bark', tint=t, k=.012)
    for x, z, r in ((.07, .08, .022), (-.08, .07, .019), (.13, .13, .013), (-.03, .14, .014)): q.ell(hd + V(x, -.17, z), r * 1.7, 'head', carve=True, k=.02); c.eye(hd + V(x, -.15, z), r, tint=(.6, .5, .35))
    c.fur('card_twig', None, 60, (.14, .34), tint=(.5, .42, .34), droop=.9, lift=.6, flow=(0, 0, -1)); c.fur('card_moss', ['hips', 'chest'], 130, (.16, .24), tint=(.5, .58, .33), droop=1.2, where=lambda p: p[:, 2] > 1.0); c.fur('card_grass', ['hips'], 40, (.14, .28), tint=(.42, .46, .28), lift=1, flow=(0, 0, 1), where=lambda p: p[:, 2] > 1.3); return c.finish()

def bough(c, q, p, d, L, r, bone, depth=2, up=.25, tint=(.5, .44, .38), sp=1.):
    """Dead branch that forks into thinner ones."""
    g = c.rng; pts = [np.asarray(p, 'f8')]; d = unit(d)
    for i in range(4): d = unit(d + g.normal(0, .24, 3) + V(0, 0, up * .4)); pts.append(pts[-1] + d * L / 4)
    q.chain(pts, [r, r * .82, r * .64, r * .46, r * (.10 if depth == 0 else .3)], bone, tint=np.array(tint) * g.uniform(.85, 1.15), d=('bark', r * .22, 9), k=r * .5)
    if depth:
        for i in (2, 3, 4): bough(c, q, pts[i], d * .8 + g.normal(0, .62 * sp, 3), L * g.uniform(.45, .68), r * [0, 0, .55, .42, .3][i], bone, depth - 1, up, tint, sp)
def shroom(c, q, p, n, r, h, bone, tint=(.60, .50, .40)):
    """Mushroom with stem, sagging cap and gills in shadow; n = direction it grows."""
    n = unit(n); g = c.rng; t = np.array(tint) * g.uniform(.8, 1.15); e = np.asarray(p) + n * h; ro = (math.degrees(math.asin(np.clip(-n[1], -1, 1))) + g.normal(0, 7), math.degrees(math.atan2(n[0], max(.05, n[2]))), 0)
    q.chain([p, lerp(p, e, .55) + V(0, 0, -.02 * h), e], [r * .34, r * .27, r * .30], bone, mat='skin', tint=t * 1.05, k=r * .1); q.ell(e, V(1, 1, .55) * r, bone, rot=ro, mat='skin', tint=t * .85, d=('lump', r * .14, 1.4 / r), k=r * .1); q.ell(e - n * r * .42, V(.88, .88, .42) * r, bone, rot=ro, carve=True, mat='skin', tint=t * .35, k=r * .06); q.cap(e - n * r * .45, e - n * r * .05, r * .15, r * .18, bone, mat='skin', tint=t, k=r * .05)
def lids(c, q, p, out, r, bone, tint):
    """Closed eye in bark: two swollen lids and the slit between them."""
    out = unit(out); s = unit(np.cross(V(0, 0, 1), out)); p = np.asarray(p, 'f8'); q.ell(p, V(1, 1, .8) * r, bone, tint=tint, k=r * .5, d=('wrinkle', r * .12, 2.2 / r))
    arc = lambda w, dz, o: [p + s * r * w * a + V(0, 0, dz - .22 * (1 - a * a)) * r + out * r * o * (1 - .45 * a * a) for a in (-1, -.5, 0, .5, 1)]
    q.chain(arc(1.0, .52, .86), [r * .12, r * .2, r * .22, r * .2, r * .1], bone, tint=tint, k=r * .15); q.chain(arc(.95, -.0, 1.0), [r * .03, r * .06, r * .07, r * .06, r * .03], bone, carve=True, mat='black', k=r * .04); q.chain(arc(.95, -.22, .84), [r * .06, r * .13, r * .15, r * .13, r * .06], bone, tint=tint, k=r * .12)

def weeping_oak():
    c = Creature('woods-weeping-oak', 4.2, 7000, seed=31); g = c.rng; J = biped(c, 6.4, hunch=8, head=1.25); pose(c, J, 'head', (6, 10, 0)); lift(c, J, 1.62 - J['head'][2]); J['neck'] = J['neck'] + 0; human(c, 'male', thin=.6, mat='bark', tint=(.62, .54, .46), tris=1500, keep=('head',), eyes=False, face='gaunt', mouth=.35); h = J['head']; E = J['eyes']; m = J['mouth']; c.kind = 'rooted'; c.J['pts'] = [V(0, 0, z) for z in (0, 1, 2)]; c.J['n'] = 0
    q = c.part('trunk', 'bark', 4.2 / 260, 1., k=.07); t = (.50, .44, .37); by = h[1] + .16; q.chain([V(.02, by + .10, -.05), V(0, by + .04, .7), V(-.03, by + .06, 1.4), V(.02, by + .16, 2.15), V(.10, by + .12, 2.75)], [.54, .40, .40, .40, .30], 'root', tint=t, d=('bark', .05, 5))
    for x in (1, -1): q.chain([V(x * .30, h[1] - .06, 2.45), V(x * .37, h[1] - .20, 1.9), V(x * .33, h[1] - .20, 1.45), V(x * .16, h[1] - .20, 1.18)], [.10, .12, .11, .09], 'root', tint=t, d=('bark', .03, 7), k=.05)
    q.chain([V(-.32, h[1] - .12, 2.40), V(0, h[1] - .32, 2.42), V(.32, h[1] - .10, 2.38)], [.10, .11, .10], 'root', tint=t, d=('bark', .03, 7)); q.chain([V(-.2, h[1] - .20, 1.22), V(.2, h[1] - .20, 1.20)], [.11, .12], 'root', tint=t, d=('bark', .03, 7))
    for e in E: q.chain([e + V(0, -.06, -.03), e + V(.01, -.10, -.22), e + V(0, -.09, -.48), e + V(.02, -.04, -.85), e + V(.0, .02, -1.2)], [.030, .024, .028, .020, .006], 'root', mat='wetskin', tint=(.05, .045, .04), k=.008); q.ell(e + V(0, -.02, 0), (.075, .06, .045), 'root', mat='black', k=.01)
    for d, z, L, r in (((-.9, .1, .8), 2.6, 1.25, .16), ((.8, -.1, .9), 2.65, 1.2, .17), ((.1, .5, 1), 2.7, 1.15, .13), ((-.9, -.4, .25), 2.2, .85, .09)): bough(c, q, V(np.sign(d[0]) * .12, by + .1, z), d, L, r, 'root', 2, tint=t)
    roots(c, q, 9, .8, .8, .10, z=.25, center=(0, by, 0), tint=t); c.fur('card_moss', None, 120, (.14, .40), tint=(.52, .56, .40), droop=1.4, flow=(0, 0, -1), part='trunk', where=lambda p: (p[:, 2] > 2.4) | (p[:, 2] < .5)); litter(c, 1.1)
    st = lambda k: lambda p: {'head': ((2 * k * S_(p), 1.5 * k * S_(p, 1, .2), 0), (0, 0, 0))}; c.anim('idle', 6, st(.5), False); c.anim('near', 5, st(1.3), False); return c.finish()

def crow_mother():
    c = Creature('woods-crow-mother', 3.4, 7000, seed=33, near='lean'); J = biped(c, 3.2, arm=1.15, hunch=34, finger=1.6, neck=1.2, spread=9, elbow=50); pose(c, J, 'head', (0, 16, 14)); u = J['u']; human(c, 'female', thin=.62, tint=(.30, .28, .27), tris=1300, keep=('hand',), eyes=False); n, h = J['neck'], J['head']; b = c.part('cloak', 'feather', 3.4 / 150, .7, k=.08); t = (.20, .20, .22)
    b.robe([(0, n[1] + .05, n[2] + .10 * u, .10 * u, .10 * u), (0, n[1] + .07, n[2] - .05 * u, .21 * u, .16 * u), (0, J['chest'][1] + .03, J['chest'][2], .24 * u, .19 * u), (0, .03, J['hips'][2], .22 * u, .20 * u), (0, .06, .55, .30 * u, .28 * u), (0, .10, .06, .40 * u, .40 * u)], ['neck', 'chest', 'spine', 'hips', 'hips'], folds=8, depth=.13, ragged=.06, tint=t)
    b.cap(n + V(0, .04, 0), h + V(0, .05, .06) * u, .10 * u, .085 * u, 'neck', tint=t); b.ell(h + V(0, .05, .07) * u, V(.085, .10, .095) * u, 'head', tint=t)
    for s in 'LR': b.chain([J['arm.' + s], J['fore.' + s], J['hand.' + s]], [.085 * u, .075 * u, .055 * u], ['arm.' + s, 'fore.' + s], tint=t)
    d = unit(J['top'] - J['head']); skull(c, 'bird', h + V(0, .05, .06) * u, h + V(.05, -.42, -.16) * u, tint=(.70, .65, .55), eyes=(.7, .6, .4), tris=.45, long=1.15)
    c.fur('card_feather', ['chest', 'clav.L', 'clav.R', 'neck', 'arm.L', 'arm.R'], 300, (.16, .34), tint=(.24, .24, .27), droop=.4, lift=.30, flow=(0, .2, -1), seg=1, part='cloak'); c.fur('card_feather', ['hips', 'spine', 'fore.L', 'fore.R'], 480, (.17, .42), tint=(.21, .21, .24), droop=.3, lift=.14, flow=(0, .1, -1), seg=1, part='cloak'); c.fur('card_feather', ['head'], 60, (.07, .17), tint=(.24, .24, .27), droop=.2, lift=.5, flow=(0, 1, .1), seg=1, part='cloak'); return c.finish()

def branch_hanger():
    c = Creature('woods-branch-hanger', 3.8, 7000, seed=35); J = biped(c, 2.35, arm=1.55, leg=.98, finger=1.7, spread=7, elbow=6, knee=16, hunch=10, shoulder=.9); u = J['u']; pose(c, J, 'arm.L', (0, -172, 0)); pose(c, J, 'arm.R', (0, 170, 0)); pose(c, J, 'head', (24, 22, 0)); pose(c, J, 'thigh.L', (-8, 0, 0)); pose(c, J, 'foot.L', (42, 0, 0)); pose(c, J, 'foot.R', (48, 0, 0)); top = (J['palm.L'] + J['palm.R']) / 2; lift(c, J, 3.50 - top[2]); human(c, thin=.56, tint=(.62, .58, .51), tris=4600, eyetint=(.6, .55, .45), mouth=.25)
    q = c.part('bough', 'bark', .017, .8, k=.05); t = (.48, .42, .36); y = (J['palm.L'][1] + J['palm.R'][1]) / 2 + .03; zl, zr = J['palm.L'][2] + .0, J['palm.R'][2] + .0; xl, xr = J['palm.L'][0], J['palm.R'][0]
    q.chain([V(-1.25, y + .35, -.05), V(-1.30, y + .30, 1.2), V(-1.18, y + .22, 2.4), V(-1.0, y + .10, 3.1), V(xr, y, zr), V(xl, y, zl), V(1.15, y + .05, 3.75)], [.26, .19, .17, .15, .085, .07, .02], 'root', tint=t, d=('bark', .03, 7)); bough(c, q, V(-1.1, y + .15, 2.8), (-.5, .2, 1), .9, .09, 'root', 1, tint=t); bough(c, q, V(xl + .1, y, zl), (.7, -.3, .6), .6, .045, 'root', 1, tint=t); roots(c, q, 7, .4, .6, .07, z=.15, center=(-1.25, y + .35, 0), tint=t)
    r = c.part('rag', 'sack', .016, .3); r.robe([(0, J['hips'][1], J['hips'][2] + .10, .16 * u, .125 * u), (0, J['hips'][1] - .02, J['hips'][2] - .20 * u, .20 * u, .16 * u), (0, J['hips'][1] - .04, J['hips'][2] - .42 * u, .20 * u, .17 * u)], ['hips', 'hips'], folds=9, ragged=.3, tint=(.36, .32, .27))
    c.fur('card_hair', ['head'], 90, (.09, .55), where=lambda p: p[:, 1] > J['head'][1] - .07, tint=(.16, .14, .12), droop=1.5, lift=.2, flow=(0, 0, -1), part='human'); c.fur('card_moss', None, 60, (.14, .42), tint=(.5, .55, .38), droop=1.4, flow=(0, 0, -1), part='bough'); litter(c, .9, 14)
    m = lambda k: lambda p: {'head': (3 * S_(p) - 16 * k * hold(p), 5 * S_(p, 1, .2) - 12 * k * hold(p), 10 * k * hold(p)), 'thigh.L': (4 * S_(p, 1, .1), 0, 0), 'thigh.R': (4 * S_(p, 1, .3), 0, 0), 'shin.L': (3 * S_(p, 1, .3), 0, 0), 'shin.R': (3 * S_(p, 1, .5), 0, 0)}
    c.anim('idle', 6, m(0), False); c.anim('near', 5, m(1), False); return c.finish()

def bramble_boar():
    c = Creature('woods-bramble-boar', 2.0, 7000, seed=37); t = (.48, .40, .34); J = quadruped(c, 1.42, length=1.12, legs=.48, neck=.26, neckup=-6, headlen=.50, tail=.25, tailup=-70, girth=1.5, thin=.95, foot='hoof', tint=t, ribs=.2); q = c.parts[0]; g = c.rng; H = 1.42; q.ell(J['chest'] + V(0, .02, .16), (.27, .42, .28), 'chest', tint=t, d=('lump', .03, 6)); T = beasthead(c, 'boar', J['head'], J['nose'] + V(0, 0, -.08), q, tint=(.48, .40, .35), ears=1.1, eyes=(.7, .5, .3))
    b = c.part('thorns', 'bark', .011, .8, k=.02); w = (.55, .44, .33)
    for x in (1, -1): b.chain([T(x * .10, .80, -.10), T(x * .22, .86, -.03), T(x * .27, .84, .12), T(x * .22, .74, .26 if x > 0 else .18)], [.040, .036, .026, .005], 'head', tint=(.62, .52, .40), d=('bark', .006, 14)); b.chain([T(x * .10, .62, -.10), T(x * .19, .66, .0), T(x * .19, .62, .08)], [.028, .020, .004], 'head', tint=(.6, .5, .38))
    B = (('hips', J['hips'], J['spine']), ('spine', J['spine'], J['chest']), ('chest', J['chest'], J['neck']))
    for i in range(24):
        n, p0, p1 = B[i % 3]; a = g.uniform(-1.9, 1.9); pts = []; da = g.uniform(.25, .6) * g.choice([-1, 1]); y0 = lerp(p0, p1, g.random())
        for j in range(5): R = (.30 if n != 'chest' else .36) + .07 * math.sin(j * 1.9 + i) + .03 * j; pts.append(y0 + V(math.sin(a) * R * .82, (j - 2) * .10 * (1 if i % 2 else -1), math.cos(a) * R + .05)); a += da * .6
        pts[-1] = pts[-1] + V(0, .1, .12); b.chain(pts, [.022, .020, .018, .013, .004], n, tint=np.array(w) * g.uniform(.65, 1.15), d=('bark', .005, 14), k=.012)
        for j in (1, 2, 3): o = unit(pts[j] - y0); b.cap(pts[j], pts[j] + o * .075 + V(0, .03, 0), .013, .002, n, tint=(.6, .48, .36), k=.006)
    c.fur('card_fur', None, 330, (.09, .19), tint=(.52, .43, .36), flow=(0, 1, -.35), lift=.30, part='body'); c.fur('card_twig', ['chest', 'spine', 'hips'], 90, (.15, .30), tint=(.50, .40, .32), flow=(0, .8, .5), lift=.9, seg=1, part='body'); c.fur('card_leaf', ['chest', 'spine', 'hips'], 60, (.10, .13), tint=(.38, .42, .26), lift=.7, seg=1, part='thorns'); return c.finish()

def the_tall_neighbor():
    c = Creature('woods-the-tall-neighbor', 5.2, 10000, seed=39, near='tilt'); J = biped(c, 5.2, arm=1.5, leg=1.16, hunch=17, neck=1.55, head=.80, finger=1.8, spread=4, elbow=9, shoulder=.86, asym=.06); pose(c, J, 'head', (4, 19, -8)); u = J['u']; human(c, thin=.52, tint=(.52, .50, .46), tris=7200, headscale=.9, eyetint=(.8, .78, .7), mouth=.12)
    b = c.part('rag', 'sack', .024, .45, k=.05); y = J['hips'][1]; z = J['hips'][2]; b.robe([(0, y, z + .10 * u, .135 * u, .105 * u), (0, y, z - .05 * u, .165 * u, .125 * u), (0, y - .02, z - .30 * u, .17 * u, .14 * u), (0, y, z - .52 * u, .18 * u, .15 * u)], ['hips'] * 3, folds=11, depth=.14, ragged=.28, tint=(.36, .33, .29), d=('lump', .02, 6))
    c.fur('card_hair', ['head'], 60, (.10, .42), where=lambda p: p[:, 1] > J['head'][1] - .03, tint=(.20, .19, .17), droop=1.5, lift=.15, flow=(0, 0, -1), part='human'); c.fur('card_rag', ['hips'], 30, (.2, .5), tint=(.34, .31, .27), droop=1.2, lift=.1, flow=(0, 0, -1), part='rag'); return c.finish()

def three_eyed_wolf():
    c = Creature('woods-three-eyed-wolf', 2.4, 10000, seed=41); t = (.36, .34, .33); J = quadruped(c, 1.80, length=1.12, legs=.60, neck=.42, neckup=12, headlen=.42, tail=.62, tailup=-55, thin=.80, crouch=.15, tint=t, ribs=.7, paws=1.25); q = c.parts[0]; T = beasthead(c, 'wolf', J['head'], J['nose'], q, tint=t, ears=1.1, eyes=(.85, .7, .35), gape=6); L = c.J['skL']
    p = T(.022, .30, .175); q.ell(p, (.075, .055, .055), 'head', k=.03, tint=t); q.ell(p + V(0, -.045, .02), (.036, .030, .046), 'head', carve=True, k=.012); c.eye(p + V(0, -.024, .012), .036, 'head', (.85, .7, .35))
    f = lambda on, n, s, ti, **k: c.fur('card_fur', on, n, s, tint=ti, part='body', **k); f(['neck', 'neck2', 'chest'], 330, (.19, .36), (.40, .37, .35), flow=(0, 1, -.45), lift=.34); f(['spine', 'hips'], 270, (.18, .25), t, flow=(0, 1, -.4), lift=.2); f(['fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R'], 150, (.15, .2), t, flow=(0, .7, -1), lift=.16); f(['tail0', 'tail1', 'tail2'], 130, (.18, .32), t, flow=(0, .7, -.8), lift=.4); f(['head'], 90, (.07, .13), (.40, .37, .35), flow=(0, 1, .0), lift=.15, where=lambda p: p[:, 1] > T(0, .30, 0)[1]); return c.finish()

def mother_of_roots():
    c = Creature('woods-mother-of-roots', 4.4, 10000, seed=43, near='reach'); g = c.rng; J = biped(c, 4.2, arm=1.25, hunch=14, finger=1.9, neck=1.25, shoulder=.85, spread=12, elbow=26); pose(c, J, 'head', (6, -16, 6)); u = J['u']; human(c, 'female', thin=.66, mat='bark', tint=(.66, .56, .46), tris=3300, keep=('head', 'neck', 'chest', 'hand', 'fore', 'arm', 'clav'), eyetint=(.6, .55, .45)); q = c.part('roots', 'bark', 4.4 / 250, 1.1, k=.03); t = (.56, .46, .37); d = ('bark', .012, 9)
    q.chain([J['neck'] + V(0, .03, -.12) * u, J['chest'], J['spine'], J['hips']], [.10 * u, .125 * u, .095 * u, .13 * u], ['chest', 'chest', 'spine'], tint=(.42, .34, .28), d=('twist', .03, 4))
    for i in range(26):
        a = i * .2417 * 1. + g.normal(0, .08); s, k = math.sin(a), -math.cos(a); y = J['hips'][1]; z = J['hips'][2]; q.chain([J['chest'] + V(s * .115, k * .10, .06) * u, J['spine'] + V(math.sin(a + .5) * .095, -math.cos(a + .5) * .09, 0) * u, V(math.sin(a + .7) * .15 * u, y - math.cos(a + .7) * .13 * u, z), V(math.sin(a + .8) * .22 * u, .02 - math.cos(a + .8) * .2 * u, z * .55), V(math.sin(a + .9) * .30 * u, .03 - math.cos(a + .9) * .28 * u, z * .16), V(math.sin(a + 1.1) * g.uniform(.38, .55) * u, .04 - math.cos(a + 1.1) * g.uniform(.38, .55) * u, -.02)], np.array([.018, .024, .034, .036, .032, .008]) * u * g.uniform(.7, 1.25), ['chest', 'spine', 'hips', 'hips', 'root'], tint=np.array(t) * g.uniform(.7, 1.2), d=d)
    for s in 'LR': bundle(c, q, [J['clav.' + s], J['arm.' + s], J['fore.' + s], J['hand.' + s]], [.03 * u, .062 * u, .048 * u, .032 * u], ['clav.' + s, 'arm.' + s, 'fore.' + s], 5, t)
    hc = J['head'] + V(0, .03, .10) * u
    for i in range(9): a = -1.5 + i * .375; q.chain([hc + V(math.sin(a) * .07, .02, .05) * u, hc + V(math.sin(a) * .11, .03, .13) * u, hc + V(math.sin(a) * g.uniform(.14, .26), .05, g.uniform(.2, .34)) * u], [.018 * u, .012 * u, .003 * u], 'head', tint=t, d=d)
    c.fur('card_moss', ['head'], 170, (.17, 1.35), where=lambda p: (p[:, 1] > J['head'][1] - .10) & (p[:, 2] > J['head'][2] + .06 * u), tint=(.52, .55, .40), droop=1.6, lift=.25, flow=(0, .1, -1), seg=4, part='human'); c.fur('card_moss', ['chest', 'hips', 'arm.L', 'arm.R'], 130, (.17, .5), tint=(.48, .54, .36), droop=1.4, flow=(0, 0, -1), part='roots'); litter(c, 1.2, 20); return c.finish()

def hollow_bear():
    c = Creature('woods-hollow-bear', 3.0, 10000, seed=45); g = c.rng; t = (.50, .40, .32); J = quadruped(c, 2.15, length=1.05, legs=.50, neck=.34, neckup=30, headlen=.36, tail=.08, girth=1.45, thin=1.0, tint=t, ribs=.2, paws=1.6); q = c.parts[0]; beasthead(c, 'bear', J['head'], J['nose'], q, tint=t, eyes=(.65, .5, .3), gape=7); H = 2.15; o = J['chest'] + V(.0, -.20, -.10) * H; q.ell(J['chest'] + V(0, -.04, -.02) * H, V(.24, .24, .29) * H, 'chest', tint=t); q.ell(o + V(.02, .0, 0), V(.155, .30, .20) * H, 'chest', carve=True, mat='black', k=.04, rot=(0, 10, 0)); dark(c, o + V(.02, .16, 0) * H, V(.165, .10, .21) * H, 'chest')
    b = c.part('rim', 'bark', .015, .6, k=.03); w = (.52, .43, .34)
    for i in range(22): a = i * .2856; s, k = math.sin(a), math.cos(a); p = o + V(s * .175, -.055 + .05 * abs(s), k * .215) * H; b.chain([p + V(s * .05, .07, k * .05) * H, p, p + V(-s * g.uniform(.03, .08), -.015, -k * g.uniform(.03, .10)) * H], [.07, .055, .008], 'chest', tint=np.array(w) * g.uniform(.65, 1.2), d=('bark', .02, 8), k=.03)
    for i in range(5): x = (i - 2) * .11; b.chain([o + V(x, .12, .46), o + V(x * 1.1 + g.normal(0, .03), .10, .0), o + V(x * .8, .13, -.46)], [.035, .018, .03], 'chest', tint=(.30, .25, .2), k=.02)
    f = lambda on, n, s, ti, **k: c.fur('card_fur', on, n, s, tint=ti, part='body', **k); far = lambda p: (((p - o) / (V(.21, .3, .26) * H)) ** 2).sum(1) > 1; f(['neck', 'neck2', 'chest'], 280, (.22, .32), (.56, .45, .36), flow=(0, 1, -.6), lift=.25, where=far); f(['spine', 'hips'], 290, (.23, .28), t, flow=(0, 1, -.5), lift=.2); f(['fleg0.L', 'fleg0.R', 'fleg1.L', 'fleg1.R', 'hleg0.L', 'hleg0.R', 'hleg1.L', 'hleg1.R'], 250, (.19, .25), (.46, .37, .30), flow=(0, .4, -1), lift=.2)
    c.fur('card_moss', ['chest', 'spine'], 60, (.18, .28), tint=(.48, .54, .32), droop=1.2, where=lambda p: p[:, 2] > 1.95, part='body'); [shroom(c, b, o + V(x, y, z), V(x * 2, -1, .5), r, .07, 'chest') for x, y, z, r in ((.40, -.02, .22, .09), (.44, .0, .06, .07), (-.42, .0, -.16, .08))]; return c.finish()

def mushroom_monk():
    c = Creature('woods-mushroom-monk', 3.2, 10000, seed=47, near='rise'); g = c.rng; J = biped(c, 3.45, hunch=58, arm=1.05, neck=1.1, elbow=70, spread=3, finger=1.35); u = J['u']; human(c, thin=.7, tint=(.45, .40, .34), tris=1300, keep=('hand',), eyes=False, eyetint=(.5, .45, .35)); n, h = J['neck'], J['head']; b = c.part('robe', 'sack', 3.2 / 190, 1., k=.05); t = (.40, .34, .27); d = ('lump', .02, 6)
    b.robe([(0, J['chest'][1] + .05, J['chest'][2] + .18 * u, .15 * u, .16 * u), (0, J['chest'][1] + .05, J['chest'][2], .20 * u, .19 * u), (0, .0, J['hips'][2], .19 * u, .19 * u), (0, -.02, .7, .23 * u, .23 * u), (0, .0, .05, .30 * u, .30 * u)], ['chest', 'spine', 'hips', 'hips'], folds=10, depth=.15, ragged=.08, tint=t, d=d); b.cap(J['chest'] + V(0, .03, .05), n + V(0, .05, .0), .19 * u, .16 * u, 'chest', tint=t, d=d); hc = h + V(0, -.04, .07) * u; b.cap(n + V(0, .03, 0), hc + V(0, .06, .01) * u, .13 * u, .125 * u, 'neck', tint=t, d=d); b.ell(hc, V(.125, .15, .15) * u, 'head', tint=t, d=('fold', .012, 5)); b.ell(hc + V(0, -.115, -.045) * u, V(.085, .12, .115) * u, 'head', carve=True, mat='black', k=.03); dark(c, hc + V(0, -.050, -.045) * u, V(.090, .030, .118) * u, 'head'); [c.eye(hc + V(x * .032, -.073, -.02) * u, .013, 'head', (.6, .52, .4)) for x in (1, -1)]
    for s in 'LR': b.chain([J['arm.' + s], J['fore.' + s], lerp(J['fore.' + s], J['hand.' + s], .85)], [.075 * u, .066 * u, .070 * u], ['arm.' + s, 'fore.' + s], tint=t, d=('fold', .015, 4))
    m = c.part('fungus', 'skin', .012, 1.1, k=.02); up = unit(n - J['chest']); 
    for i in range(20):
        k = g.random(); p = lerp(J['spine'], h, k) + V(g.uniform(-.19, .19), 0, 0) * u; p = p + V(0, .11, .13) * u * (1 if k < .8 else .8); r = g.uniform(.055, .17) * (1.1 - .3 * k); shroom(c, m, p, V(g.normal(0, .3), .45 + g.normal(0, .2), 1), r, r * g.uniform(.9, 1.7), 'spine' if k < .33 else 'chest' if k < .8 else 'neck', tint=((.62, .50, .38), (.52, .40, .30), (.70, .62, .52))[i % 3])
    for x, y, r, l in ((0, .02, .26, .20), (.13, .06, .13, .16), (-.14, .03, .16, .13), (.05, -.06, .09, .13), (-.07, -.05, .07, .17), (.17, -.01, .07, .1)): shroom(c, m, hc + V(x, y + .03, .085) * u, V(x * 2.2, -.05 + y, 1), r, l * .8, 'head', tint=(.60, .47, .35))
    c.fur('card_moss', ['chest', 'spine', 'hips'], 90, (.14, .24), tint=(.48, .54, .33), droop=1.2, part='robe'); c.fur('card_rag', ['hips'], 40, (.18, .4), tint=(.36, .31, .25), droop=1.1, lift=.12, flow=(0, 0, -1), part='robe'); litter(c, .8, 12); return c.finish()

def the_forest_king():
    c = Creature('woods-the-forest-king', 6.0, 12000, seed=49, near='lean'); g = c.rng; J = biped(c, 5.1, arm=1.28, hunch=24, shoulder=1.35, head=.95, finger=1.5, neck=.9, spread=13, elbow=16, asym=.06); pose(c, J, 'head', (0, 8, -8)); u = J['u']; human(c, thin=1.25, mat='bark', tint=(.58, .50, .41), tris=5200, eyetint=(.75, .62, .35), mouth=.1); q = c.part('wood', 'bark', 6. / 270, 1.2, k=.06); t = (.50, .43, .35); d = ('bark', .04, 4)
    for s in 'LR':
        x = 1 if s == 'L' else -1; A, F, W = J['arm.' + s], J['fore.' + s], J['hand.' + s]; q.ell(A + V(x * .02, .03, .03) * u, V(.12, .13, .10) * u, 'clav.' + s, tint=t, d=d); bundle(c, q, [A, F, lerp(F, W, .9)], [.085 * u, .066 * u, .045 * u], ['arm.' + s, 'fore.' + s], 6, t, d=('bark', .02, 6)); bundle(c, q, [J['thigh.' + s], J['shin.' + s], J['foot.' + s]], [.105 * u, .078 * u, .062 * u], ['thigh.' + s, 'shin.' + s], 7, t, d=('bark', .02, 6))
        for a in (-1.2, -.5, .1, .7, 2.4, 3.6): f = J['foot.' + s]; q.chain([f + V(0, 0, .10), f + V(math.sin(a) * .16, -math.cos(a) * .18, -.10), f + V(math.sin(a + .2) * .42, -math.cos(a + .2) * .5, -f[2])], [.13, .09, .015], 'foot.' + s, tint=t, d=('bark', .02, 7))
        bough(c, q, A + V(x * .02, .06, .08) * u, (x * .7, .3, .9), .75, .075, 'clav.' + s, 1, tint=t)
    B = [J['hips'], J['spine'], J['chest'], J['neck']]; 
    for i in range(18): a = i * .349; w = V(math.sin(a), -math.cos(a) * .72, 0); q.chain([B[0] + w * .15 * u - V(0, 0, .12 * u), B[1] + w * .135 * u, B[2] + w * .165 * u, B[3] + w * .11 * u + V(0, .02, -.05) * u], [.035 * u, .04 * u, .042 * u, .02 * u], ['hips', 'spine', 'chest'], tint=np.array(t) * g.uniform(.7, 1.2), d=('bark', .025, 6), k=.04)
    hc = J['head'] + V(0, .015, .10) * u; a = c.part('crown', 'bark', .02, .6, k=.03); antlers(c, a, (hc + V(.055, .01, .065) * u, hc + V(-.055, .01, .065) * u), 1.55, tines=7, spread=1.35, branch=1.3, mat='bark', tint=(.56, .48, .38), r=.040)
    for i in range(11): z = -1.7 + i * .34; p = hc + V(math.sin(z) * .066, -math.cos(z) * .07, .055) * u; a.chain([p - V(0, 0, .04) * u, p + V(math.sin(z) * .02, -math.cos(z) * .015, .04) * u, p + V(math.sin(z) * .06, -math.cos(z) * .02, g.uniform(.08, .17)) * u], [.05, .036, .006], 'head', tint=t, d=('bark', .01, 9))
    c.fur('card_moss', ['head', 'neck'], 90, (.16, .75), where=lambda p: (p[:, 1] < J['head'][1] - .10) & (p[:, 2] < J['head'][2] + .045 * u), tint=(.55, .57, .43), droop=1.5, lift=.3, flow=(0, 0, -1), seg=3, part='human'); c.fur('card_moss', ['clav.L', 'clav.R', 'chest', 'arm.L', 'arm.R', 'fore.L', 'fore.R', 'hips'], 210, (.22, .62), tint=(.48, .54, .35), droop=1.4, flow=(0, 0, -1), part='wood'); c.fur('card_oakleaves', None, 90, (.22, .24), tint=(.5, .38, .27), lift=.8, seg=1, part='crown'); c.fur('card_fern', ['clav.L', 'clav.R'], 26, (.3, .55), tint=(.42, .48, .28), lift=.9, part='wood'); return c.finish()

def the_watcher_under_the_hill():
    c = Creature('woods-the-watcher-under-the-hill', 3.0, 12000, seed=51); g = c.rng; c.kind = 'rooted'; c.bone('lid', (0, .9, 1.4), (0, -.9, 2.0)); c.bone('low', (0, .5, .9), (0, -1.1, .8)); c.bone('head', (0, -.62, 1.42), (0, -1.2, 1.42)); c.J = {'H': 3., 'pts': [], 'n': 0}
    q = c.part('hill', 'moss', .024, 1., k=.12); M = dict(tint=(.56, .58, .40), d=('lump', .10, 2.2)); E = V(.06, -.72, 1.36); R = .60
    q.ell((0, .35, .25), (2.35, 1.75, 1.15), 'root', **M); q.ell((-.1, .25, 1.45), (1.45, 1.25, 1.30), 'lid', **M); q.ell((.95, .5, 1.1), (1.0, 1.0, .9), 'root', **M); q.ell((-1.2, .3, .8), (.9, .95, .75), 'root', **M)
    q.ell(E + V(0, -.30, 0), (.70, .62, .40), 'lid', carve=True, mat='leather', tint=(.16, .13, .11), k=.10)
    q.box((0, 0, -2.08), (5, 5, 2), .02, carve=True)
    lid = c.part('lids', 'mud', .013, .7, k=.04); L = dict(tint=(.50, .47, .36), d=('wrinkle', .022, 9)); arc = lambda z0, b, w, o: [E + V(math.sin(a) * w, -math.cos(a) * o, z0 + b * math.cos(a) ** 1.4) for a in np.linspace(-1.35, 1.35, 9)]
    for i, (z, b, r) in enumerate(((.05, .42, .055), (.10, .52, .075), (.17, .63, .11))): lid.chain(arc(z, b, .70 + .06 * i, .62 - .05 * i), [r * .6, r, r, r, r * 1.1, r, r, r, r * .6], 'lid', **L)
    for i, (z, b, r) in enumerate(((-.05, -.36, .05), (-.10, -.46, .07), (-.17, -.56, .10))): lid.chain(arc(z, b, .70 + .06 * i, .61 - .05 * i), [r * .6, r, r, r, r * 1.1, r, r, r, r * .6], 'low', **L)
    v, f = sphere(28, 40); n = v; rr = np.sqrt(v[:, 0] ** 2 + v[:, 2] ** 2) + (v[:, 1] > 0) * 2; an = np.arctan2(v[:, 2], v[:, 0]); st = .75 + .35 * noise(np.stack([np.cos(an) * 6, np.sin(an) * 6, rr * 2], -1), 1.) + .2 * np.sin(an * 37); iris = np.clip((.72 - rr) / .05, 0, 1)[:, None]; pup = (np.clip(1.25 - np.sqrt((v[:, 0] / .42) ** 2 + (v[:, 2] / .17) ** 2), 0, .3) / .3 * (v[:, 1] < 0))[:, None]
    col = V(.50, .42, .35) * (1 - iris) + V(1.0, .72, .34) * st[:, None] * iris * (1 - .5 * np.clip((rr - .5) / .2, 0, 1))[:, None]; col = col * (1 - pup) + V(.01, .01, .01) * pup; c.mesh(v * R + E, f, 'head', 'wetskin', col.clip(0, 1), n=n)
    o = dict(tint=(.52, .44, .36), d=('bark', .025, 7)); w = c.part('roots', 'bark', .021, .8, k=.05)
    for i in range(17): a = -2.0 + i * .25 + g.normal(0, .06); top = V(math.sin(a) * .5, .1 - .2 * math.cos(a), 2.70 + g.normal(0, .06)); m1 = V(math.sin(a) * 1.25, .1 - math.cos(a) * 1.0, 2.15); m2 = V(math.sin(a) * 1.62, .1 - math.cos(a) * 1.30, 1.55 + g.normal(0, .1)); e = V(math.sin(a) * 1.75, 0 - math.cos(a) * 1.40, g.uniform(.75, 1.3)) if abs(a) < .75 else V(math.sin(a) * 2.2, .1 - math.cos(a) * 1.6, .1); short = abs(a) < .62; w.chain([top, m1] + ([V(math.sin(a) * 1.3, -.05 - math.cos(a) * 1.28, 2.0 + g.normal(0, .06)), V(math.sin(a) * 1.3, -.02 - math.cos(a) * 1.36, 1.86 - g.random() * .12)] if short else [m2, e]), [.08, .075, .05, .012], 'lid', **o)
    roots(c, w, 14, 3.1, 1.1, .11, z=.35, center=(0, .3, 0), tint=(.5, .42, .34)); bough(c, w, V(.3, .3, 2.6), (.3, .1, 1), .5, .06, 'lid', 1); bough(c, w, V(-.7, .5, 2.4), (-.4, .1, 1), .4, .05, 'lid', 1)
    c.fur('card_moss', None, 90, (.16, .30), tint=(.5, .54, .34), droop=1.2, lift=.3, flow=(0, 0, -1), seg=1, part='lids', where=lambda p: np.abs(p[:, 2] - E[2]) > .5)
    c.fur('card_moss', None, 460, (.28, .38), tint=(.54, .58, .36), droop=1.1, lift=.3, flow=(0, 0, -1), seg=1, part='hill'); c.fur('card_grass', None, 170, (.24, .40), tint=(.46, .48, .30), lift=.9, flow=(0, -.3, 1), seg=1, part='hill'); c.fur('card_fern', None, 60, (.28, .55), tint=(.42, .48, .27), lift=.9, droop=.8, part='hill', where=lambda p: np.linalg.norm(p - E, axis=1) > 1.0); c.cards('card_oakleaves', scatter(c, 2.4, 60, .05), (0, -.3, .4), (.22, .25), 'root', (.6, .45, .32), .4, 1, .9)
    c.anim('idle', 6, lambda p: {'lid': (1.2 * S_(p) + 7 * twitch(p, .7, .03), 0, 0), 'low': (-3 * twitch(p, .7, .03), 0, 0), 'head': (2 * S_(p, 1, .2), 0, 9 * S_(p))}, False); c.anim('near', 5, lambda p: {'lid': ((-7 * hold(p), 0, 0), (0, 0, .10 * hold(p))), 'low': (3 * hold(p), 0, 0), 'head': (3 * hold(p), 0, 3 * S_(p, 3) * hold(p))}, False); return c.finish()

def moth_widow():
    c = Creature('woods-moth-widow', 4.4, 9500, seed=53, near='reach'); g = c.rng; J = biped(c, 3.5, arm=1.2, hunch=12, finger=1.7, neck=1.3, shoulder=.85, spread=12, elbow=34, knee=14); pose(c, J, 'head', (8, 14, 0)); [pose(c, J, 'foot.' + s, (40, 0, 0)) for s in 'LR']; lift(c, J, .55); u = J['u']; human(c, 'female', thin=.6, tint=(.62, .58, .52), tris=4200, eyetint=(.35, .3, .3), keep=('head', 'neck', 'hand', 'fore', 'arm', 'clav', 'chest'))
    b = c.part('gown', 'fur', .021, .9, k=.05); t = (.52, .48, .43); y = J['chest'][1]; b.robe([(0, J['neck'][1] + .02, J['neck'][2] - .05 * u, .13 * u, .10 * u), (0, y, J['chest'][2], .165 * u, .135 * u), (0, .0, J['spine'][2], .12 * u, .11 * u), (0, .02, J['hips'][2] - .1, .17 * u, .15 * u), (0, .10, 1.2, .20 * u, .19 * u), (0, .22, .22, .26 * u, .24 * u)], ['chest', 'spine', 'hips', 'hips', 'hips'], folds=10, depth=.16, ragged=.16, tint=t, d=('lump', .015, 7))
    root = J['chest'] + V(0, .12, .12) * u
    def wing(x, top, bone):
        nu, nv = 19, 17; U, W = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); a0, a1 = ((62, -8) if top else (-2, -72)); an = np.radians(a0 + (a1 - a0) * W); rad = (2.25 * (1 - .42 * W ** 1.5) if top else 1.75 * (.72 + .42 * np.sin(W * 2.7))); tear = .06 * noise(np.stack([W * 9, W * 0 + x * 3, W * 0 + top], -1), 1.) + .035 * np.sin(W * 40); r = U * rad * (1 + tear * U ** 3)
        P = np.stack([x * np.cos(an) * r, .12 + .38 * (r / 2.2) ** 1.4 + .05 * np.sin(W * 18) * U + .04 * noise(np.stack([r * 3, W * 5, r * 0], -1), 1.), np.sin(an) * r], -1) + root + V(0, 0 if top else .05, .08 if top else -.12)
        ey = np.sqrt(((U - .62) * rad) ** 2 + ((W - (.45 if top else .5)) * rad * .95) ** 2) / (.33 if top else .26); n1 = noise(P, 7.) * .5 + noise(P, 19.) * .4; base = V(.60, .54, .46) * (1 + .30 * n1)[..., None]; bands = (.82 + .18 * np.sin(U * 26 + 3 * W + n1 * 2.5)) * (1 - .45 * np.clip((U - .82) / .1, 0, 1)); col = base * bands[..., None]; vein = np.abs(np.sin(W * 24)) < .16; col = col * np.where(vein, .72, 1)[..., None]
        for lo, hi, cc in ((.0, 1.0, (.20, .16, .13)), (.0, .80, (.56, .44, .30)), (.0, .56, (.07, .06, .06)), (.0, .16, (.55, .53, .48))): m = np.clip((hi - ey) / .07, 0, 1)[..., None]; col = col * (1 - m) + np.array(cc) * (1 + .3 * n1)[..., None] * m
        v = P.reshape(-1, 3); q = np.arange(nu * nv).reshape(nu, nv); A, B_, C, D = q[:-1, :-1].ravel(), q[1:, :-1].ravel(), q[1:, 1:].ravel(), q[:-1, 1:].ravel(); f = np.concatenate([np.stack([A, B_, C], 1), np.stack([A, C, D], 1)]); f2 = f[:, ::-1]; col = col.reshape(-1, 3).clip(.02, 1); front = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])[:, 1].sum() < 0; f, f2 = (f, f2) if front else (f2, f); c.mesh(v, f, bone, 'skin', col); c.mesh(v + V(0, .012, 0), f2, bone, 'skin', col * .7)
    for s, x in (('L', 1), ('R', -1)): n = c.bone('wing.' + s, root, root + V(x * 1.5, .3, .5), 'chest'); wing(x, True, n); wing(x, False, n)
    hc = J['head'] + V(0, -.02, .11) * u
    for x in (1, -1): p = [hc + V(x * .035, -.045, .055) * u, hc + V(x * .10, -.10, .19) * u, hc + V(x * .22, -.12, .27) * u, hc + V(x * .34, -.10, .27) * u]; b.chain(p, [.016, .013, .010, .004], 'head', tint=(.4, .35, .3), k=.01); at = np.array([lerp(p[i], p[i + 1], k) for i in range(3) for k in np.linspace(0, .95, 9)]); [c.cards('card_feather', at, unit(V(x * .4, 0, z)), (.035, .15), 'head', (.55, .49, .42), .2, 1, .1) for z in (1, -1)]
    c.fur('card_hair', ['head'], 230, (.10, .85), where=lambda p: (p[:, 1] > J['head'][1] - .12) & (p[:, 2] > J['head'][2] + .07 * u), tint=(.60, .57, .52), droop=1.6, lift=.15, flow=(0, .3, -1), seg=3, part='human'); c.fur('card_fur', ['chest', 'neck', 'clav.L', 'clav.R'], 330, (.13, .24), tint=(.66, .61, .54), droop=.6, lift=.45, flow=(0, .1, -1), part='gown'); c.fur('card_fur', ['hips', 'spine'], 300, (.14, .28), tint=(.55, .50, .44), droop=.6, lift=.15, flow=(0, 0, -1), seg=1, part='gown')
    def fly(k, sp): return lambda p: {'hips': ((2 * S_(p), 0, 0), (0, 0, .09 * S_(p))), 'wing.L': (0, -k * S_(p, sp) * .3, k * S_(p, sp)), 'wing.R': (0, k * S_(p, sp) * .3, -k * S_(p, sp)), 'head': (3 * S_(p, 1, .3), 4 * S_(p, 1, .1), 0), 'arm.L': (3 * S_(p, 1, .4), 0, 0), 'arm.R': (3 * S_(p, 1, .6), 0, 0), 'shin.L': (4 * S_(p, 1, .5), 0, 0)}
    c.anim('idle', 5, fly(13, 2), False); c.anim('move', 3, fly(20, 3), False); return c.finish()

def the_first_tree():
    c = Creature('woods-the-first-tree', 7.0, 11500, seed=55, near='lean'); g = c.rng; J = biped(c, 5.2, arm=1.35, leg=.72, hunch=20, shoulder=1.5, neck=.7, head=1., finger=2., spread=20, elbow=22, asym=.10); u = J['u']; q = c.part('tree', 'bark', 7. / 330, 1.25, k=.07); t = (.54, .48, .41); d = ('bark', .06, 3.5); S = ['hips', 'spine', 'chest', 'neck']; ax = [J['hips'] + V(0, 0, -.05), J['spine'], J['chest'], J['neck'], J['head'] + V(.1, 0, .15)]; q.chain(ax, [.62, .56, .60, .60, .42], S, tint=t, d=d)
    for s in 'LR':
        x = 1 if s == 'L' else -1; h, k, f = J['thigh.' + s] + V(x * .16, 0, 0), J['shin.' + s] + V(x * .22, -.05, 0), J['foot.' + s] + V(x * .26, 0, 0); q.chain([h, k, f], [.36, .25, .27], ['thigh.' + s, 'shin.' + s], tint=t, d=('bark', .04, 5)); bundle(c, q, [h, k, f], [.34, .27, .27], ['thigh.' + s, 'shin.' + s], 5, t, d=('bark', .025, 6))
        for a in np.arange(7) * .9 + g.random(): e = f + V(math.sin(a) * g.uniform(.6, 1.0), -math.cos(a) * g.uniform(.6, 1.0), -f[2]); q.chain([f + V(0, 0, .15), lerp(f, e, .45) + V(0, 0, .06), lerp(f, e, .8) + V(g.normal(0, .06), 0, -.05), e], [.17, .12, .07, .012], 'foot.' + s, tint=t, d=('bark', .02, 7))
        A, F, W = J['arm.' + s], J['fore.' + s], J['hand.' + s]; q.chain([J['neck'] + V(x * .2, 0, -.2), A, F, W], [.36, .24, .17, .12], ['clav.' + s, 'arm.' + s, 'fore.' + s], tint=t, d=('bark', .03, 5))
        for i in range(5): q.chain([W, J[f'f{i}.{s}'], lerp(J[f'f{i}.{s}'], J[f't{i}.{s}'], .5) + V(0, .05, .03), J[f't{i}.{s}'], J[f't{i}.{s}'] + V(g.normal(0, .06), -.06, -.28)], [.085, .06, .048, .03, .006], ['hand.' + s, f'f{i}.{s}'], tint=t, d=('bark', .01, 9), k=.03)
        bough(c, q, F, (x * .8, .3, .35), .8, .08, 'fore.' + s, 1, tint=t)
    top = ax[-1]
    for v, L, r in (((-.8, .1, .7), 1.7, .22), ((.75, -.1, .8), 1.8, .23), ((.1, .4, 1), 1.75, .2), ((-.3, -.4, .9), 1.3, .13), ((.9, .3, .25), 1.2, .12)): bough(c, q, top + V(v[0] * .25, v[1] * .2, -.1), v, L, r, 'head', 2, tint=t)
    for z, a, r in ((.93, -.12, .20), (.86, .55, .13), (.80, -.62, .15), (.70, .16, .16), (.60, -.30, .11), (.58, .62, .14), (.46, .08, .12), (.42, -.62, .10), (.30, .38, .10)):
        P = lerp(J['hips'], J['head'] + V(0, 0, .1), z); n = V(math.sin(a), -math.cos(a), .0); b = 'hips' if z < .2 else 'spine' if z < .42 else 'chest' if z < .85 else 'neck'; lids(c, q, P + n * (.58 if z < .85 else .52), n, r, b, np.array(t) * 1.12)
    c.fur('card_moss', ['head', 'fore.L', 'fore.R', 'arm.L', 'arm.R', 'clav.L', 'clav.R'], 200, (.20, .80), tint=(.52, .55, .42), droop=1.5, flow=(0, 0, -1)); c.fur('card_twig', ['head', 'fore.L', 'fore.R'], 170, (.24, .5), tint=(.50, .44, .38), droop=.3, lift=.9, seg=1); c.fur('card_moss', ['foot.L', 'foot.R', 'shin.L', 'shin.R', 'hips'], 120, (.2, .25), tint=(.48, .54, .32), droop=1.); return c.finish()

def the_one_who_follows():
    c = Creature('woods-the-one-who-follows', 3.3, 11000, seed=57, near='tilt'); g = c.rng; J = biped(c, 3.2, arm=1.12, hunch=15, finger=1.45, spread=5, elbow=13, asym=.07); pose(c, J, 'head', (5, 13, 9)); u = J['u']; t = (.21, .195, .185); human(c, thin=.78, mat='bark', tint=t, tris=5600, face='hollow', eyes=False); E = J['eyes']; fw = J['fwd']; [c.eye(e + fw * .004, .017, 'head', (.75, .72, .62)) for e in E]; q = c.part('bark', 'bark', .015, .9, k=.03); d = ('bark', .018, 8); B = [J['hips'], J['spine'], J['chest'], J['neck']]
    for i in range(16): a = i * .3927; w = V(math.sin(a), -math.cos(a) * .72, 0); q.chain([B[0] + w * .13 * u - V(0, 0, g.uniform(.05, .3) * u), B[1] + w * .115 * u, B[2] + w * .135 * u, B[3] + w * .085 * u + V(0, .02, -.04) * u], [.012 * u, .024 * u, .026 * u, .010 * u], ['hips', 'spine', 'chest'], tint=np.array(t) * g.uniform(.7, 1.5), d=d)
    for s in 'LR': bundle(c, q, [J['arm.' + s], J['fore.' + s], J['hand.' + s]], [.052 * u, .042 * u, .026 * u], ['arm.' + s, 'fore.' + s], 5, t); bundle(c, q, [J['thigh.' + s], J['shin.' + s], J['foot.' + s]], [.075 * u, .055 * u, .035 * u], ['thigh.' + s, 'shin.' + s], 5, t)
    f = lambda k, on, n, s, **o: c.fur(k, on, n, s, tint=(.10, .095, .09), **o); f('card_hair', ['chest', 'spine', 'clav.L', 'clav.R', 'arm.L', 'arm.R'], 210, (.13, .70), droop=.9, lift=.12, flow=(0, .5, -1), part='bark'); f('card_hair', ['hips', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'fore.L', 'fore.R'], 200, (.13, .60), droop=.8, lift=.10, flow=(0, .4, -1), part='bark'); f('card_hair', ['head'], 90, (.09, .5), droop=1.2, lift=.12, flow=(0, .5, -1), where=lambda p: p[:, 1] > J['head'][1] - .06, part='human'); f('card_rag', ['hips', 'chest', 'thigh.L', 'thigh.R'], 50, (.2, .6), droop=.9, lift=.14, flow=(0, .3, -1), part='bark'); return c.finish()

LIST = [pale_hare, bark_crawler, root_hand, faceless_fawn, moss_sleeper, twig_walker, blind_owl, leaf_prowler, bone_chime, gill_cluster, skull_fox, stump_maw,
        antler_man, night_stag, the_whisperer, root_spider, weeping_oak, crow_mother, branch_hanger, bramble_boar,
        the_tall_neighbor, three_eyed_wolf, mother_of_roots, hollow_bear, mushroom_monk, the_forest_king, the_watcher_under_the_hill, moth_widow, the_first_tree, the_one_who_follows]
