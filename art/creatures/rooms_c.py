"""The Rooms Below, 13-18: The Receptionist, Door Man, Stair Thing, Radiator Dog, The Portrait Guest, Switchboard Lady."""
from kit import *
import kit
from carnival_b import PI, cr, wts, grid, loft, drape, crumple, rope, sheet, bx, beam, lathe, fin, human, loc, wor, refine, trunk, sleeve, legging, shoe, head_at, pose, move, reach, ball
import factory_b as FB   # brings the surface details crease, sag and wear into the kit
CR, SG, WR = FB.CR, FB.SG, FB.WR
CREAM, BRASS, BAKE = V(.70, .64, .50), V(.58, .44, .22), V(.11, .10, .095)
one = lambda P: np.ones(P.shape)
def worn(col, f=2.4, k=.34, s=4): return lambda a, t, p: np.asarray(col) * (1 - k * np.clip(noise(p, f, s) + .15, 0, 1) - .15 * np.clip(noise(p * V(1, 1, .25), 7, 9), 0, 1))[..., None]
def still(c, *names): return {b: (0, 0, 0) for b in names}

def hand_at(c, J, s, wrist, d, nor, curl=.2, bend=25, spread=.02, size=1., tris=330, tint=(.6, .56, .5), sex='male', thin=.75, fingers=True, finger=1.15):
    """A real hand put down as one piece: d = where the fingers point, nor = where the palm looks. Moves the bones along."""
    x = 1 if s == 'L' else -1; t = Creature('tmp', 3., seed=c.seed); j = biped(t, 3., finger=finger, asym=0); k = J['u'] / j['u'] * size; o = j['hand.' + s]; d0 = unit(j['palm.' + s] - o); sd = V(0, 1, 0); sd = unit(sd - d0 * (sd @ d0)); n0 = unit(np.cross(d0, -sd)) * x; new = {}
    for i in range(5): b = j[f'f{i}.{s}']; L = np.linalg.norm(j[f't{i}.{s}'] - b); new[f't{i}.{s}'] = b + unit(d0 * (1 - curl * (.5 if i == 0 else 1)) + n0 * curl * (.9 if i == 0 else 1.2) + sd * (-.75 if i == 0 else (i - 2.5) * spread * 4)) * L
    pose(t, j, new); m = kit.human(t, sex, thin=thin, tint=tint, tris=tris * 2, keep=('hand',), eyes=False); v = m['v'].copy(); dm = m['w'].argmax(1)
    for i in range(5):
        b, e = j[f'f{i}.{s}'], j[f't{i}.{s}']; a = unit(e - b); q = ((v - b) @ a) / np.linalg.norm(e - b); on = (dm == t.order.index(f'f{i}.{s}')) & (q > .42); pv = b + (e - b) * .42; ax = unit(np.cross(a, n0)); g = np.radians(bend * (.6 if i == 0 else 1)) * np.clip((q - .42) / .25, 0, 1); w = v - pv; r_ = w * np.cos(g)[:, None] + np.cross(ax, w) * np.sin(g)[:, None] + ax * (w @ ax)[:, None] * (1 - np.cos(g))[:, None]; v = np.where(on[:, None], pv + r_, v)
    d = unit(d); nor = unit(np.asarray(nor, 'f8') - d * (d @ np.asarray(nor, 'f8'))); th = np.cross(nor, d) * x; R = np.stack([d, nor, -th], 1) @ np.stack([d0, n0, sd], 1).T; T = lambda q: (np.asarray(q) - o) @ R.T * k + np.asarray(wrist, 'f8')
    up = {'hand.' + s: T(o), 'palm.' + s: T(j['palm.' + s])}; up.update({f'{a}{i}.{s}': T(j[f'{a}{i}.{s}']) for a in 'ft' for i in range(5)}); pose(c, J, up); f = m['f'][((v[:, 0] * x) > 0)[m['f']].all(1)]
    if not fingers: f = f[~np.isin(dm, [t.order.index(f'f{i}.{s}') for i in range(5)])[f].any(1)]
    u_, inv = np.unique(f, return_inverse=True); W = np.zeros((len(u_), 32), 'f4')
    for a, b in enumerate(t.order):
        if b in c.order and b.endswith('.' + s) and b.split('.')[0] in ('fore', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4'): W[:, c.order.index(b)] += m['w'][u_][:, a]
    W /= W.sum(1)[:, None] + 1e-9; f = np.asarray(inv).reshape(-1, 3); q = c.mesh(T(v[u_]), f, W, 'skin', m['col'][u_], n=vnorm(T(v[u_]), f)); q['part'] = 'human'; q['own'] = np.full(len(u_), .55); return q
def arm(c, J, s, elbow): pose(c, J, {'fore.' + s: np.asarray(elbow, 'f8')})
def sleeve2(c, J, s, r=1., end=.96, tint=(.4, .4, .4), nu=12, nv=15, amp=.010, puff=1., cuff=None, mat='cloth', wide=.9):
    """Sleeve that rises out of the armhole with a round shoulder."""
    u = J['u']; a, f, h = J['arm.' + s], J['fore.' + s], J['hand.' + s]; x = 1 if s == 'L' else -1; e = lerp(f, h, end); d = unit(f - a); k = lambda p, q: (*p, q * u * r, q * u * r); K = [k(a - d * .016 * u, .004), k(a - d * .006 * u, .036), k(a + d * .018 * u, .053 * puff ** .5), k(a + d * .060 * u, .061 * puff), k(lerp(a, f, .34) + V(.002 * x, 0, 0) * u, .060 * puff), k(lerp(a, f, .64), .053 * puff ** .4), k(lerp(a, f, .90), .049), k(lerp(f, e, .11), .047), k(lerp(f, e, .5), .045), k(e, .041 * (1.06 if cuff is None else .98))]
    g = loft(c, K, ['clav.' + s, 'arm.' + s, 'fore.' + s], nu, nv, crumple(amp * u, (.60, .74, .97), .07, 40, base=.18), tint, mat, tilt=True, hem=.005 * u)
    if cuff is not None: d = unit(h - f); e = lerp(f, h, end); loft(c, [(*(e - d * .012 * u), .041 * u * r, .041 * u * r), (*(e + d * .010 * u), .043 * u * r * wide / .9, .043 * u * r * wide / .9), (*(e + d * .035 * u), .042 * u * r * wide / .9, .042 * u * r * wide / .9)], 'fore.' + s, nu, 4, None, cuff, mat, tilt=True, hem=.006 * u)
    return g
def torso(J, w=1., low=.0, cx=None, deep=1.):
    """Rows of a fitted garment with real shoulders: collar, slope, armhole line, chest, waist, hip."""
    u, n, ch, hp = J['u'], J['neck'], J['chest'], J['hips']; md = lerp(n, ch, .45); wa = lerp(ch, hp, .6); y = lambda a: a if cx is None else cx; return [(0, y(n[1] - .004 * u), n[2] + .030 * u, .058 * u, .062 * u), (0, y(n[1]), n[2] + .004 * u, .086 * u * w, .072 * u * deep), (0, y(n[1] + .006 * u), n[2] - .022 * u, .160 * u * (.4 + .6 * w), .088 * u * deep), (0, y(md[1] + .008 * u), md[2], .176 * u * w, .118 * u * deep), (0, y(ch[1] + .004 * u), ch[2], .170 * u * w, .124 * u * deep), (0, y(wa[1] + .004 * u), wa[2], .146 * u * w, .110 * u * deep), (0, y(hp[1]), hp[2] - low * u, .166 * u * w, .130 * u * deep)]

def done(c, **k):
    """Smaller eye balls than the kit's (80 instead of 192 triangles each), then finish."""
    for m in c.meshes:
        if m['mat'] == 'eye' and len(m['f']) > 100: ce = m['v'].mean(0); R_ = np.linalg.norm(m['v'] - ce, axis=1).max(); v, f = sphere(5, 8); m.update(v=v * R_ + ce, f=f, n=v, w=np.repeat(m['w'][:1], len(v), 0), col=np.repeat(m['col'][:1], len(v), 0), own=np.ones(len(v)))
    return fin(c, **k)
# ---------- combed hair: strands run from the hairline to the bun ----------
def shell(c, ce, R, d, ext, bone, tint, nu=34, nv=7, amp=.006, twist=.25, up=(0, 0, 1), cards=0, mat='rubber', seed=0, size=(.07, .17)):
    """Half a head of hair combed towards direction d. ce = centre, R = radii, ext(u) = angle of the hairline (u 0 = up)."""
    ce, R, d = np.asarray(ce, 'f8'), np.asarray(R, 'f8'), unit(d); e1 = unit(np.asarray(up, 'f8') - d * (d @ np.asarray(up, 'f8'))); e2 = np.cross(d, e1); k = seed * 3.7
    def pos(u, v, off=0.):
        a = u * 2 * PI + twist * (1 - v) ** 2; th = np.radians(4 + (np.vectorize(ext)(u * 2 * PI) - 4) * v); q = d * np.cos(th)[..., None] + (e1 * np.cos(a)[..., None] + e2 * np.sin(a)[..., None]) * np.sin(th)[..., None]
        s = np.stack([np.cos(u * 2 * PI), np.sin(u * 2 * PI), 0 * u], -1); r = .55 * noise(s, 5, k) + .35 * noise(s, 12, k + 1) + .2 * noise(s, 25, k + 2); n = q / R; n = n / np.linalg.norm(n, axis=-1)[..., None]; return ce + q * R + n * (amp * 2.2 * r * np.clip(v * 4, .2, 1) + off - .012 * np.clip((v - .86) / .14, 0, 1))[..., None], n, r
    u, v = np.meshgrid(np.arange(nu) / nu, np.linspace(0, 1, nv), indexing='ij'); P, N, r = pos(u, v); col = np.asarray(tint) * (1 + .9 * r)[..., None] * (.75 + .25 * np.sin(np.pi * np.clip(v, 0, 1)))[..., None]; grid(c, P, wts(c, P, bone), mat, np.clip(col, 0, 1), None, True, 'hair', .6, N)
    if cards:
        g = c.rng; U, W = g.random(cards), g.uniform(.25, 1.0, cards); A, N, r = pos(U, W, .004); B, _, _ = pos(U, W - .1, .004); i = np.arange(cards); dirs = B - A; dirs /= np.linalg.norm(dirs, axis=1)[:, None]; c.cards('card_hair', A, dirs, size, bone, np.asarray(tint) * 1.5, .1, 2, .05, N)
    return pos
def bun(c, at, d, r, bone, tint, nu=22, nv=7, mat='rubber', turns=2.3, flat=.62, up=(0, 0, 1)):
    """A coiled bun with pins."""
    d = unit(d); e1 = unit(np.asarray(up, 'f8') - d * (d @ np.asarray(up, 'f8'))); e2 = np.cross(d, e1); u, v = np.meshgrid(np.arange(nu) / nu, np.linspace(0, 1, nv), indexing='ij'); a = u * 2 * PI; th = v * 1.9; co = .5 + .5 * np.cos(2 * PI * v * turns - a); q = (e1 * np.cos(a)[..., None] + e2 * np.sin(a)[..., None]) * np.sin(th)[..., None] + d * (np.cos(th) * flat)[..., None]; s = 1 + .13 * (co - .5) + .05 * np.sin(a * 5 + v * 9) * v
    P = np.asarray(at) + q * (r * s)[..., None]; col = np.asarray(tint) * (.45 + .85 * co ** .7)[..., None] * (1 + .25 * np.sin(a * 11 + v * 16))[..., None]; grid(c, P, wts(c, P, bone), mat, np.clip(col, 0, 1), None, True, 'hair', .6, q)
    for k in range(0): b = k * 2.9 + .6; p = np.asarray(at) + (e1 * math.cos(b) + e2 * math.sin(b)) * r * .86 + d * r * .35; w = unit(d + .5 * (e1 * math.cos(b) + e2 * math.sin(b))); rope(c, [p, p + w * r * .35, p + w * r * .38 + np.cross(w, e1) * r * .14, p + np.cross(w, e1) * r * .14], .0055, bone, mat, (.30, .27, .22), 3, 6)

# ---------- 13 The Receptionist ----------
def the_receptionist():
    c = Creature('rooms-the-receptionist', 3.0, 7000, seed=131, near='tilt'); J = biped(c, 2.96, arm=1.02, neck=1.25, shoulder=.88, finger=1.15, asym=.03); u = J['u']; n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; pale = (.66, .61, .55)
    for s, x in (('L', 1), ('R', -1)): arm(c, J, s, (x * .55, .03 + .05 * x, 1.90)); hand_at(c, J, s, (x * .60, -.25 + .02 * x, 1.525), (-x * .30 - .05, -1, -.06), (0, 0, -1), .10, 18, .035, .92, 260, pale, 'female')
    c.lod = .8
    # neck: a nape on both sides, no throat
    q = c.part('nape', 'skin', .012, 1., k=.03); cx = h[1] - .004; C0 = V(0, cx, h[2] + .084 * u); o = dict(tint=pale)
    q.cap(n + V(0, cx - n[1], -.03 * u), C0 + V(0, 0, -.03 * u), .047 * u, .050 * u, 'neck', **o); q.cap(n + V(0, cx - n[1], -.05 * u), n + V(0, cx - n[1], -.03 * u), .055 * u, .047 * u, 'chest', **o)
    for y in (1, -1):
        for x in (1, -1): q.cap(n + V(x * .016 * u, cx - n[1] + y * .030 * u, -.03 * u), C0 + V(x * .018 * u, y * .040 * u, -.045 * u), .021 * u, .023 * u, 'neck', k=.02, **o); q.cap(n + V(x * .050 * u, cx - n[1] + y * .010 * u, -.020 * u), h + V(x * .034 * u, cx - h[1] + y * .010 * u, .0), .024 * u, .020 * u, 'neck', k=.04, **o)
        for k in range(3): q.ell(n + V(0, cx - n[1] + y * .043 * u, (-.01 + .030 * k) * u), .0085 * u, 'neck', k=.02, **o)
    q.ell(C0 + V(0, 0, -.01 * u), V(.066, .080, .080) * u, 'head', **o)
    for x in (1, -1):   # ears lie flat, both look the same from the front and the back
        e = C0 + V(x * .074, 0, -.018) * u; q.ell(e, V(.010, .017, .033) * u, 'head', rot=(0, x * 12, 0), k=.010, **o); q.ell(e + V(x * .010, 0, .004) * u, V(.008, .009, .020) * u, 'head', carve=True, k=.01, tint=(.40, .32, .28)); q.ell(e + V(-.002 * x, 0, -.034) * u, .0085 * u, 'head', k=.01, **o)
    hr = V(.35, .265, .19)
    def ext(a): z = math.cos(a); return 92 if z > 0 else 92 - 30 * (-z) ** 1.6 + 6 * math.exp(-((z + .55) / .25) ** 2)
    for y in (1, -1):
        d = V(0, y, .10); R = V(.079, .104, .101) * u; shell(c, C0, R, d, ext, 'head', hr, 31, 7, .0055, .30 * y, mat='fur', seed=3 + y); bun(c, C0 + V(0, y * .082, -.040) * u, V(0, y, -.18), .050 * u, 'head', hr * 1.15, 20, 7, mat='fur', flat=.50)
    # blouse: buttons down the spine, on both sides
    bl = V(.70, .68, .61); tr = torso(J, .90, 0, cx); wz = lerp(ch, hp, .6)[2]; tr[-2] = (0, cx, wz, .134 * u, .101 * u); tr[-1] = (0, cx, hp[2] + .055 * u, .116 * u, .086 * u); back = lambda a, t, p: -.026 * np.exp(-(np.cos(a) / .14) ** 2) * np.exp(-((t - .50) / .22) ** 2) + .016 * np.exp(-((np.abs(np.cos(a)) - .52) / .20) ** 2 - ((t - .46) / .13) ** 2)
    at = loft(c, tr, ['hips', 'spine', 'chest'], 36, 15, lambda a, t, p: back(a, t, p) + drape(17, .013, .55, 1.)(a, t, p) + .005 * np.sin(t * 30 + 3 * np.sin(a * 2)) * np.clip(t * 2 - .3, 0, 1), worn(bl, 3, .22), own=.4)
    for y in (1, -1):
        a0 = y * PI / 2; sheet(c, lambda i, j: np.stack([at(a0 + (k - .5) * .13, .03 + .93 * l, .010) for k, l in zip(i.ravel(), j.ravel())]).reshape(*i.shape, 3), 3, 9, ['hips', 'spine', 'chest'], tint=bl * .94, flip=y < 0)
        for k in range(7): p = at(a0, .09 + .135 * k, .014); ball(c, p, V(.018, .009, .018), 'chest' if k < 4 else 'spine', 'rubber', (.30, .25, .20), (2, 6))
    loft(c, [(0, cx, n[2] + .078 * u, .054 * u, .060 * u), (0, cx, n[2] + .040 * u, .057 * u, .063 * u), (0, cx, n[2] + .006 * u, .088 * u, .078 * u)], ['neck', 'chest'], 26, 4, None, bl * .96, hem=.008)
    for s in 'LR': sleeve2(c, J, s, .88, .90, worn(bl, 3, .22), 13, 17, .011, 1.10, bl * .95)
    # desk: the waist turns to wood and spreads into the counter
    wd, dk = V(.44, .29, .20), V(.30, .19, .13); zt = 1.47; A, B = 1.02, .62
    top = hp[2] + .070 * u; gr = lambda a, t, p: .020 * np.sin(a * 13 + 2.0 * np.sin(a * 2)) * np.clip(1.15 - t, 0, 1) * (.4 + t) + .010 * np.sin(a * 29 + 3 * t)
    loft(c, [(0, cx, top + .05, .147 * u, .114 * u), (0, cx, top - .06, .153 * u, .121 * u), (0, .0, zt + .10, .20 * u, .155 * u), (0, .0, zt + .035, .31 * u, .215 * u), (0, .0, zt + .012, .47 * u, .285 * u)], ['hips', 'root'], 38, 9, gr, lambda a, t, p: wd * (.80 + .35 * np.clip(np.sin(a * 13 + 2 * np.sin(a * 2)), -1, 1) * (1 - t))[..., None], 'wood', own=.35)
    el = lambda k, z: (0, 0, z, A * k, B * k * (1 + .10 * (1 - k))); N = 38; fl = lambda rows, tn, nv, **k: loft(c, [r if len(r) == 5 else el(*r) for r in rows], 'root', N, nv, None, tn, 'wood', own=.3, **k)
    grid_rows = [(.35, zt + .012), (.965, zt + .012), (1.0, zt + .003), (1.015, zt - .020), (1.0, zt - .045), (.955, zt - .060), (.90, zt - .11)]; a = np.arange(N) * 2 * PI / N; P = np.array([[V(math.cos(b) * A * k, math.sin(b) * B * k * (1 + .1 * (1 - k)), z) for k, z in grid_rows] for b in a]); O = P * V(1, 1, 0); O[:, :2] = V(0, 0, 1); grid(c, P, wts(c, P, 'root'), 'wood', wd * 1.05, None, True, 'top', .8, O)
    M = 12
    for i in range(M):   # panelled front all the way round
        b0, b1 = 2 * PI * (i - .5) / M, 2 * PI * (i + .5) / M; bm = (b0 + b1) / 2; E = lambda b, k: V(math.cos(b) * A * k, math.sin(b) * B * k, 0); p0, p1, pm = E(b0, .875), E(b1, .875), (E(b0, .86) + E(b1, .86)) / 2; L = np.linalg.norm(p1 - p0); yaw = math.degrees(math.atan2(*(p1 - p0)[1::-1])); g = c.rng.uniform(.88, 1.1)
        bx(c, pm + V(0, 0, .74), (L / 2 + .01, .022, .68), 'root', (0, 0, yaw), 'wood', dk * g, 0, .8, ao=False); nn = unit(V(*(E(bm, 1) / V(A * A, B * B, 1))[:2], 0)); bx(c, pm + nn * .022 + V(0, 0, .80), (L / 2 - .065, .016, .44), 'root', (0, 0, yaw), 'wood', wd * g, .018 if nn[1] < .3 else 0, .9, ao=False)
        bx(c, E(b0, .895) + V(0, 0, .76), (.030, .030, .62), 'root', (0, 0, yaw - 90 * 2 / M), 'wood', wd * .9 * g, 0, .9, ao=False); bx(c, pm + nn * .035 + V(0, 0, .075), (L / 2 + .018, .030, .075), 'root', (0, 0, yaw), 'wood', dk * .85, 0, .6, ao=False)
    bp = V(-.10, -.47, zt + .012); lathe(c, bp, bp + V(0, 0, .10), [(0, .075), (.14, .075), (.18, .062), (.35, .060), (.62, .045), (.82, .016), (1, .012), (1.05, 0)], 'root', 'rubber', BRASS, 12, own=.6, ao=False); bk = V(.16, -.44, zt + .014)
    for x in (1, -1): sheet(c, lambda i, j, x=x: bk + np.stack([x * i * .145, (j - .5) * .19 + .01 * x * i, .022 * np.sin(np.clip(i, 0, 1) * 2.6) * 1.0 + .012], -1), 5, 2, 'root', tint=V(.66, .60, .46), flip=x < 0, own=.9)
    bx(c, bk + V(0, 0, .002), (.155, .105, .004), 'root', None, 'rubber', (.24, .08, .07), 0); [c.mesh([bk + V(x * .078 + a, -.075 + .030 * k + b, .0365 + .004 * (a * x < 0)) for a, b in ((-.05, -.003), (.05, -.003), (.05, .003), (-.05, .003))], [(0, 1, 2), (0, 2, 3)], 'root', 'rubber', (.14, .13, .15)) for x in (1, -1) for k in range(6)]
    hold2 = lambda p: hold(p, .42, .58); c.anim('idle', 6, lambda p: {**kit._bi(c, p), 'hips': (0, 0, 0), 'spine': (.6 * S_(p, 2), 0, 0), **{b + s: (0, 0, 0) for s in 'LR' for b in ('arm.', 'fore.')}, 'head': (1.5 * S_(p, 2), 3 * twitch(p, .62), 5 * S_(p, 1, .4) + 14 * twitch(p, .7, .04))}, False)
    c.anim('near', 6, lambda p: {**kit._bi(c, p), 'hips': (0, 0, 0), 'spine': (0, 0, 0), 'chest': (0, 0, 0), **{b + s: (0, 0, 0) for s in 'LR' for b in ('arm.', 'fore.')}, 'neck': (0, 0, 40 * hold2(p)), 'head': (0, 5 * hold2(p), 140 * hold2(p)), **{f'f{i}.L': (-9 * max(0, S_(p, 5, -.1 * i)), 0, 0) for i in range(1, 5)}}, False)
    return done(c)
def prox(c, at, h): from carnival_b import prox as px; px(c).box(at, h, .01, 'root')

# ---------- 14 Door Man ----------
def door_man():
    c = Creature('rooms-door-man', 3.9, 7000, seed=141, near='tilt'); J = biped(c, 3.3, arm=1.3, finger=1.55, thin=1) if False else biped(c, 3.3, arm=1.3, finger=1.55, asym=.03); u = J['u']; W, z0, z1, D = .60, 1.28, 3.42, .062; pale = (.52, .50, .47)
    new = {'hips': V(0, .02, 1.34), 'spine': V(0, .02, 1.9), 'chest': V(0, .02, 2.5), 'neck': V(0, .03, 3.34), 'head': V(0, -.07, 3.56), 'top': V(0, -.30, 3.84)}
    for s, x in (('L', 1), ('R', -1)): new.update({'clav.' + s: V(x * .45, .02, 3.05 - .03 * x), 'arm.' + s: V(x * (W + .055), .02, 3.05 - .03 * x), 'thigh.' + s: V(x * .36, .02, 1.25), 'shin.' + s: V(x * .39, -.07, .70), 'foot.' + s: V(x * .41, .06, .155), 'toe.' + s: V(x * .46, -.24, .03)})
    pose(c, J, new); arm(c, J, 'L', (W + .20, .10, 2.20)); arm(c, J, 'R', (-W - .19, .12, 2.15)); hand_at(c, J, 'L', (W + .17, -.08, 1.34), (-.03, -.16, -1), (-1, 0, 0), .16, 22, .03, 1.05, 420, pale, finger=1.6, thin=.6); hand_at(c, J, 'R', (-W - .17, -.05, 1.27), (.04, -.13, -1), (1, 0, 0), .24, 30, .02, 1.05, 420, pale, finger=1.6, thin=.6)
    human(c, thin=.50, tint=pale, tris=520, keep=('foot',), eyes=False); ft = c.meshes[-1]; ft['f'] = ft['f'][(ft['v'][ft['f']][..., 2] > -.03).all(1)]; k_, iv = np.unique(ft['f'], return_inverse=True); ft.update(f=np.asarray(iv).reshape(-1, 3), **{q: ft[q][k_] for q in ('v', 'n', 'w', 'col', 'own')}); m, B = head_at(c, J['head'], 'head', .98, pitch=34, yaw=3, tris=1150, tint=pale, keep=('head', 'neck'), face='gaunt', eyetint=(.55, .52, .45)); c.lod = .8
    # the leaf: stiles, rails, four raised panels, all sharp
    cr_, wd = V(.74, .68, .54), V(.34, .25, .18); b = 'spine'; zm = 2.16; H = (z1 - z0) / 2; zc = (z0 + z1) / 2; K = lambda at, h, t=1., e=.010: bx(c, at, h, b, None, 'paint', cr_ * t * c.rng.uniform(.94, 1.04), e)
    for x in (1, -1): K((x * (W - .10), 0, zc), (.10, D, H))
    K((0, 0, (zm + .1 + z1 - .18) / 2), (.065, D - .002, (z1 - .18 - zm - .1) / 2)); K((0, 0, (z0 + .25 + zm - .1) / 2), (.065, D - .002, (zm - .1 - z0 - .25) / 2)); K((0, 0, z1 - .09), (W - .20, D - .001, .09)); K((0, 0, zm), (W - .20, D - .001, .10)); K((0, 0, z0 + .125), (W - .20, D - .001, .125))
    for za, zb in ((z0 + .25, zm - .10), (zm + .10, z1 - .18)):
        for x in (1, -1):
            xc = x * (W - .20 + .065) / 2; hw = (W - .20 - .065) / 2; hh = (zb - za) / 2; zz = (za + zb) / 2; bx(c, (xc, 0, zz), (hw, .018, hh), b, None, 'paint', cr_ * .80, 0); K((xc, 0, zz), (hw - .055, .040, hh - .055), .97, .026)
            for y in (-1, 1): [bx(c, (xc + sx * (hw - .012), y * .036, zz), (.012, .016, hh), b, None, 'paint', cr_ * .90, 0, ao=False) for sx in (1, -1)]; [bx(c, (xc, y * .036, zz + sz * (hh - .012)), (hw, .016, .012), b, None, 'paint', cr_ * .90, 0, ao=False) for sz in (1, -1)]
    # flakes: bare wood shows, edges of paint stand up
    g = c.rng; V_, F_, N_ = [], [], []; spots = [(g.choice([-1, 1]) * g.uniform(W - .18, W - .03), z0 + (z1 - z0) * g.random() ** 1.7) for _ in range(26)] + [(g.uniform(-.38, .38), z0 + .03 + .2 * g.random()) for _ in range(12)] + [(g.uniform(-.38, .38), zm + g.uniform(-.08, .08)) for _ in range(5)] + [(g.uniform(-.38, .38), z1 - .03 - .12 * g.random()) for _ in range(5)]
    for i, (x, z) in enumerate(spots):
        y = -1 if i % 4 else 1; r = g.uniform(.018, .060) * (1.5 if i % 7 == 0 else 1); k = 8; an = np.arange(k) * 2 * PI / k; rr = r * g.uniform(.45, 1.25, k); px_ = np.clip(x + np.cos(an) * rr * .75, -W + .004, W - .004); pz = np.clip(z + np.sin(an) * rr * 1.7, z0 + .004, z1 - .004); o = len(V_); V_ += [V(a, y * (D + .0022), e) for a, e in zip(px_, pz)] + [V(x, y * (D + .0022), z)]; N_ += [V(0, y, 0)] * (k + 1); F_ += [(o + j, o + (j + 1) % k, o + k) if y > 0 else (o + (j + 1) % k, o + j, o + k) for j in range(k)]
        if i % 3 == 0: j = g.integers(2, 7); e = V(px_[j], y * D, pz[j]); q_ = V(g.uniform(-.03, .03), y * .022, -.045 - .02 * g.random()); sheet(c, lambda a, t, e=e, q_=q_: e + V(1, 0, 0) * ((a - .5) * .045 * (1 - .5 * t))[..., None] + q_ * t[..., None] + V(0, y, 0) * (.012 * np.sin(t * PI))[..., None], 2, 3, b, 'paint', cr_ * .9, th=.004)
    fl = np.array(F_); vv = np.array(V_); nf = np.cross(vv[fl[:, 1]] - vv[fl[:, 0]], vv[fl[:, 2]] - vv[fl[:, 0]]); nn = np.array(N_); w_ = (nf * nn[fl[:, 0]]).sum(1) < 0; fl[w_] = fl[w_][:, ::-1]; mm = c.mesh(vv, fl, b, 'wood', wd * np.array([g.uniform(.7, 1.15) for _ in range(len(vv) // 9) for _ in range(9)])[:, None], n=nn); mm['own'] = np.full(len(vv), .6)
    # knob, keyhole, letter slot, hinges
    kx, kz = -.50, 2.30; kb = c.bone('knob', (kx, -D, kz), (kx, -D - .14, kz), 'spine'); bx(c, (kx, -D - .004, kz - .03), (.048, .006, .125), b, None, 'rubber', BRASS * .8, .004); lathe(c, (kx, -D, kz), (kx, -D - .15, kz), [(0, .040), (.12, .036), (.20, .018), (.45, .017), (.55, .040), (.72, .055), (.86, .050), (.97, .028), (1, .0)], 'knob', 'rubber', BRASS * 1.1, 14); bx(c, (kx, -D - .011, kz - .105), (.008, .003, .020), b, None, 'rubber', (.01,) * 3, 0, ao=False); ball(c, (kx, -D - .010, kz - .084), (.014, .004, .014), b, 'rubber', (.01,) * 3, (4, 6)); lathe(c, (kx, D, kz), (kx, D + .13, kz), [(0, .036), (.45, .017), (.55, .040), (.75, .052), (.97, .028), (1, 0)], 'knob', 'rubber', BRASS, 10)
    bx(c, (0, -D - .006, zm), (.17, .008, .055), b, None, 'rubber', BRASS * .75, .004); bx(c, (0, -D - .013, zm), (.125, .004, .022), b, None, 'rubber', (.012,) * 3, 0, ao=False); bx(c, (0, -D - .022, zm + .018), (.13, .004, .024), b, (-28, 0, 0), 'rubber', BRASS * .9, .002, ao=False)
    q = c.part('joint', 'skin', .013, 1., k=.05); o = dict(tint=pale)
    for s, x in (('L', 1), ('R', -1)):
        a, t = J['arm.' + s], J['thigh.' + s]
        for z, l in ((a[2], 'clav.' + s),): lathe(c, (x * (W + .016), -D + .0, z - .15), (x * (W + .016), -D + .0, z + .15), [(-.04, .006), (0, .016), (.01, .022), (.31, .022), (.32, .016), (.34, .016), (.35, .022), (.65, .022), (.66, .016), (.68, .016), (.69, .022), (.99, .022), (1, .016), (1.05, .006)], b, 'rubber', (.30, .26, .21), 8); bx(c, (x * (W - .050), -D - .004, z), (.055, .006, .145), b, None, 'rubber', (.32, .28, .22), .003); [ball(c, (x * (W - .05 + .02 * ((k % 2) * 2 - 1)), -D - .010, z - .10 + .067 * k), (.011, .004, .011), b, 'rubber', (.2, .17, .14), (2, 5)) for k in range(4)]
        f, w, k, e = J['fore.' + s], J['hand.' + s], J['shin.' + s], J['foot.' + s]; A, F, TH, SH = 'arm.' + s, 'fore.' + s, 'thigh.' + s, 'shin.' + s; dw = unit(w - f)
        q.chain([a + V(-x * .05, 0, .02), a + V(x * .02, 0, -.01), lerp(a, f, .28), lerp(a, f, .62), lerp(a, f, .93)], [.045, .066, .052, .043, .034], A, d=('wrinkle', .006, 9), **o); q.cap(lerp(a, f, .18) + V(0, .018, 0), lerp(a, f, .7) + V(0, .016, 0), .030, .026, A, k=.04, **o); q.ell(f + V(0, .012, 0), (.040, .044, .052), F, k=.04, d=('wrinkle', .008, 14), **o); q.chain([f, lerp(f, w, .25), lerp(f, w, .7), w, w + dw * .05], [.036, .044, .029, .025, .027], F, k=.03, d=('wrinkle', .005, 9), **o); q.cap(lerp(f, w, .1) + V(0, -.012, 0), lerp(f, w, .95) + V(0, -.010, 0), .016, .010, F, k=.02, **o); q.ell(w + V(x * .020, .012, .01), .016, F, k=.02, **o)
        q.chain([t + V(0, 0, .05), t + V(0, 0, -.06), lerp(t, k, .45), lerp(t, k, .92)], [.070, .080, .062, .044], TH, d=('wrinkle', .006, 8), **o); q.cap(lerp(t, k, .1) + V(-x * .02, -.02, 0), lerp(t, k, .85) + V(0, -.022, 0), .050, .030, TH, k=.05, **o); q.ell(k + V(0, -.022, .01), (.044, .038, .052), SH, k=.03, d=('wrinkle', .008, 14), **o); q.chain([k, lerp(k, e, .28) + V(0, .022, 0), lerp(k, e, .7), e + V(0, 0, .0), e + V(0, -.02, -.05)], [.042, .052, .031, .030, .034], SH, k=.03, d=('wrinkle', .005, 9), **o); q.cap(k + V(0, -.03, -.04), e + V(0, -.018, .03), .018, .014, SH, k=.025, **o); q.cap(lerp(k, e, .6) + V(0, .035, 0), e + V(0, .035, -.05), .012, .014, SH, k=.02, **o); bx(c, (t[0], t[1] - .01, z0 - .018), (.12, .075, .016), b, None, 'rubber', (.30, .26, .21), .004)
    nk = J['neck']; q.chain([V(0, .03, z1 - .06), V(0, .045, z1 + .07), J['head'] + V(0, .035, .02)], [.080, .060, .058], ['chest', 'neck'], **o); [q.chain([V(x * .085, .03, z1 - .01), V(x * .05, .03, z1 + .06), J['head'] + V(x * .045, .02, .03)], [.030, .020, .024], 'neck', k=.03, **o) for x in (1, -1)]; [q.ell(V(0, .095 + .012 * k, z1 + .03 + .050 * k), .017, 'neck', k=.03, **o) for k in range(3)]
    R0 = lambda p: {'spine': (0, 0, 0), 'chest': (0, 0, 0), 'neck': (1 * S_(p, 2), 0, 2 * S_(p, 1, .3))}
    def near(p):
        k = hold(p, .20, .86); kn = sum(twitch(p, x, .022) for x in (.38, .46, .54)); o = {**kit._bi(c, p), **R0(p), 'hips': (2 * k, 0, 0), 'neck': (-10 * k, 0, 0), 'head': (-20 * k, 8 * k, 6 * k), 'knob': (0, 70 * (twitch(p, .68, .05) + twitch(p, .78, .05)), 0)}; o['arm.R'] = (-44 * k, -6 * k, 0); o['fore.R'] = ((-112 + 15 * kn) * k, 0, 36 * k); o['hand.R'] = (20 * k, 0, 0); o.update({f'f{i}.R': (0, -75 * k, 0) for i in range(1, 5)}); return o
    c.anim('idle', 6, lambda p: {**kit._bi(c, p), **R0(p), 'hips': ((0, .8 * S_(p), 1.0 * S_(p, 1, .2)), (.012 * S_(p), 0, 0))}, False); c.anim('move', 2.2, lambda p: {**kit._bm(c, p), **R0(p), 'hips': ((3, 2.5 * S_(p), 7 * S_(p)), (0, 0, .03 * S_(p, 2, .1))), 'head': (3 * S_(p, 2), 0, -5 * S_(p))}, False); c.anim('near', 6, near, False); return done(c)

# ---------- 15 Stair Thing ----------
def turned(c, a, b, r, bone, tint, n=7, mat='wood', foot=True):
    """A turned baluster; the lower end is its foot."""
    return lathe(c, a, b, [(0, r * .9), (.11, r * .95), (.125, r * .5), (.34, r * 1.05), (.48, r * .9), (.72, r * .42), (.76, r * .80), (.79, r * .40), (.93, r * .85), (1, r * .35)], bone, mat, tint, n)
def stair_thing():
    c = Creature('rooms-stair-thing', 2.6, 7000, seed=151); g = c.rng; wd, dk, red = V(.46, .32, .22), V(.30, .20, .14), V(.37, .10, .085); N = 10; W = .74
    K = np.array([(-1.62, .92), (-1.32, 1.02), (-1.02, 1.30), (-.72, 1.62), (-.40, 1.90), (-.04, 2.02), (.34, 1.88), (.68, 1.56), (1.00, 1.22), (1.34, .96)]); B = []; c.kind = 'thing'; c.J['n'] = 0
    for i in range(N): B.append(c.bone(f'b{i}', (0, K[i, 0], K[i, 1] - .15), (0, K[i, 0] + .2, K[i, 1] - .15), 'root'))
    c.bone('head', (0, K[0, 0], K[0, 1]), (0, K[0, 0] - .3, K[0, 1]), 'b0'); legs = []
    for i in range(N):
        y, z = K[i]; b = B[i]; t = g.uniform(.88, 1.1); hi = z + .33 if i < 5 else z + .30; up = i < N - 1 and K[i + 1, 1] > z; tl = g.uniform(-1.5, 1.5); ro = (0 if i < 5 else -3, g.uniform(-1, 1), tl)
        if i: bx(c, (0, y, z), (W, .185, .028), b, ro, 'wood', wd * t, 0, .4); bx(c, (0, y - .165, z - .004), (W + .012, .022, .022), b, ro, 'wood', wd * t * 1.12, .009, .6, ao=False)   # tread with its nose
        nz = K[i + 1, 1] if i < N - 1 else z - .25; yr = y + (.155 if up or i == 5 else .17)
        if i and i < N - 1: h_ = abs(nz - z) / 2; bx(c, (0, y + .155, (z + nz) / 2), (W - .03, .013, max(.03, h_ - .01)), b, ro, 'wood', V(.56, .52, .42) * t, 0, .45)   # riser, old cream paint
        for x in (1, -1):   # cheeks: overlapping plates like the sides of a caterpillar
            bx(c, (x * (W - .01), y + .02, z - .20), (.030, .225, .165), b, (0, x * 3, 0), 'wood', dk * t * 1.2, 0, .5); bx(c, (x * (W + .022), y + .02, z - .345), (.016, .215, .018), b, (0, x * 3, 0), 'wood', wd * t, 0, ao=False)
            lb = c.bone(f'l{i}.{"L" if x > 0 else "R"}', (x * (W - .02), y, z - .30), (x * (W + .16), y, 0), b); hipz = z - .30; legs.append((lb, i, x)); fx, fy = x * (W + .12 + .12 * g.random() + .10 * hipz), y + .17 * math.sin(i * 2.1 + (x > 0) * 1.6)
            for e in (-1, 1) if (i in (0, 2, 4, 7, 9)) else (0,): turned(c, V(x * (W - .03), y + e * .09, hipz + .05), V(fx + x * .03 * e, fy + e * .13, .0), .052, lb, wd * g.uniform(.75, 1.25), 6)
    # belly boards in the dark
    for i in range(1, N): bx(c, (0, K[i, 0], K[i, 1] - .30), (W - .05, .19, .012), B[i], (0, 0, 0), 'black', (.02, .018, .016), 0, ao=False)
    # mouth: the first riser is gone, splinters stand in the gap
    y, z = K[0]; h = 'head'; bx(c, (0, y + .05, z + .11), (W, .24, .028), h, (7, 0, 0), 'wood', wd, .012); bx(c, (0, y - .18, z + .135), (W + .012, .022, .024), h, (7, 0, 0), 'wood', wd * 1.15, .009, ao=False); bx(c, (0, y + .22, z - .08), (W - .04, .02, .20), 'b0', None, 'black', (.012, .010, .010), 0); bx(c, (0, y + .0, z - .33), (W - .02, .20, .026), 'b0', (-4, 0, 0), 'wood', dk, .010)
    for k in range(17):
        x = -W + .07 + (2 * W - .14) * k / 16 + g.uniform(-.02, .02); l = g.uniform(.05, .17) * (1.45 if k in (3, 12) else 1); w_ = g.uniform(.030, .062); tp = V(x + g.uniform(-.02, .02), y - .155, z + .11 - l); P = [V(x - w_, y - .15, z + .115), V(x + w_, y - .15, z + .115), tp, V(x - w_, y - .125, z + .115), V(x + w_, y - .125, z + .115)]; c.mesh(P, [(0, 2, 1), (3, 4, 2), (0, 3, 2), (1, 2, 4)], h, 'wood', V(.58, .46, .30) * g.uniform(.75, 1.15))
        if k % 2 and abs(x) > .46: l = g.uniform(.05, .11); P = [V(x - w_, y - .17, z - .31), V(x + w_, y - .17, z - .31), V(x, y - .17, z - .31 + l), V(x - w_, y - .145, z - .31), V(x + w_, y - .145, z - .31)]; c.mesh(P, [(0, 1, 2), (3, 2, 4), (0, 2, 3), (1, 4, 2)], 'b0', 'wood', V(.54, .42, .28) * g.uniform(.75, 1.15))
    for x, s in ((-.30, 1.), (.33, .9)): c.eye(V(x, y + .12, z - .05), .026 * s, 'b0', (.80, .70, .5))
    # runner: over the steps, held by brass rods, out of the mouth and down to the floor
    path = [V(0, K[9, 0] + .20, K[9, 1] + .03), V(0, K[9, 0] - .18, K[9, 1] + .045)]; bn = ['b9', 'b9']
    for i in range(8, 0, -1):
        y_, z_ = K[i]; zz = z_ + .042
        if K[i + 1, 1] < z_: path += [V(0, y_ + .20, zz - .02), V(0, y_ - .17, zz)]
        else: path += [V(0, y_ + .135, zz + .01), V(0, y_ - .17, zz + .006), V(0, y_ - .205, zz - .045)]
        bn += [B[i]] * (2 if K[i + 1, 1] < z_ else 3)
    w0 = .40; L = np.array(path); m = len(L); X = np.linspace(-1, 1, 5); P = np.array([[p + V(x * w0 + .012 * math.sin(i * .9), 0, .005 * math.sin(i * 2.1 + x * 3)) for i, p in enumerate(L)] for x in X]); Wt = np.zeros((5, m, 32), 'f4')
    for i, b in enumerate(bn): Wt[:, i, c.order.index(b)] = 1
    edge = lambda i, j: np.where(((i < 1) | (i > 3))[:, None], V(.40, .33, .20), red * (1 - .25 * np.exp(-((i - 2) / .6) ** 2)[:, None] * -1)); grid(c, P, Wt.reshape(-1, 32), 'carpet', one(P), edge, False, 'runner', .55, np.broadcast_to(V(0, -.5, 1), P.shape).copy())
    tb = c.limb('t', [V(0, y + .15, z - .27), V(0, y - .36, z - .30), V(0, y - .60, .40), V(0, y - .78, .03)], 'b0') if len(c.bones) <= 29 else []
    tg = lambda a, t: np.stack([(a - .5) * 2 * (w0 * (1 - .10 * np.sin(t * PI))) + .05 * np.sin(t * 5), *[np.interp(t, [0, .25, .42, .68, .86, 1], v) for v in ([y + .15, y - .26, y - .44, y - .52, y - .66, y - .98], [z - .27, z - .265, z - .40, .34, .06, .022])]], -1) + np.stack([0 * a, .05 * np.sin(a * PI) * np.sin(t * PI) * -1, .035 * np.sin(a * 2 * PI * 1.5 + t * 4) * np.clip(1 - t, 0, 1)], -1)
    sheet(c, tg, 6, 12, tb or 'b0', 'carpet', one_(1.), face=lambda i, j: np.where(((i < 1) | (i > 4))[:, None], V(.40, .33, .20), red), part='tongue', own=.6, th=.022)
    e0 = tg(np.linspace(.02, .98, 22), np.ones(22)); [rope(c, [p, p + V(.01 * math.sin(k * 3), -.05, -.006), p + V(.02 * math.sin(k * 5), -.10, -.012)], [.008, .006, .002], (tb or ['b0'])[-1], 'carpet', V(.46, .38, .25), 3, 2) for k, p in enumerate(e0)]
    for i in range(1, 5): yy = K[i, 0] + .135; lathe(c, (-w0 - .07, yy, K[i, 1] + .055), (w0 + .07, yy, K[i, 1] + .055), [(0, .018), (.03, .020), (.035, .010), (.965, .010), (.97, .020), (1, .018)], B[i], 'metal', BRASS * 1.15, 5, ao=False)
    # newel posts like two feelers, what is left of the handrail
    for x in (1, -1):
        a, b = V(x * (W - .07), y + .12, z + .12), V(x * (W + .10), y - .05, z + 1.02 - .06 * x); d = b - a; lathe(c, a, b, [(0, .072), (.16, .072), (.17, .05), (.20, .066), (.23, .045), (.40, .058), (.62, .036), (.66, .055), (.70, .055), (.72, .034), (.78, .066), (.90, .066), (.91, .044), (.94, .044)], h, 'wood', wd * 1.05, 9); ball(c, b + d * .03, .088, h, 'wood', wd * 1.15, (7, 10)); r0 = b - d * .17; en = V(x * (W + .03), y + (1.05 if x > 0 else .62), z + (1.62 if x > 0 else 1.30)); rope(c, [r0, lerp(r0, en, .5) + V(0, 0, .03), en], [.045, .045, .036], h, 'wood', wd * 1.1, 6, 5)
        for k in range(3 if x > 0 else 2): p = lerp(r0, en, .28 + .28 * k); turned(c, p + V(0, 0, -.01), p + V(-x * .03, .03, [-.40, -.47, -.30][k]), .030, h, wd * .95, 6)
    def wave(p, amp, k=1, leg=0.):
        o = {}
        for i, b in enumerate(B): s = S_(p, k, i * .135); o[b] = ((3.0 * amp * S_(p, k, i * .135 + .25) * 3, 0, 0), (0, 0, .055 * amp * s * (1 if i else .6)))
        for lb, i, x in legs: s = S_(p, k, i * .135); q = S_(p, k, i * .135 + .25 + (.5 if x > 0 else 0) * (leg > 0)); o[lb] = (15 * leg * q + 1.5 * (1 - leg) * s, -x * 5 * leg * max(0, q), 0)
        return o
    tongue = lambda p, a: {t: (a * S_(p, 1, -.2 * i), 0, a * .7 * S_(p, 1, .3 - .15 * i)) for i, t in enumerate(tb)}
    c.anim('idle', 6, lambda p: {**wave(p, .35), 'head': (-2.5 * max(0, S_(p)) - 7 * twitch(p, .6, .04), 0, 0), **tongue(p, 2)}, False); c.anim('move', 2.4, lambda p: {**wave(p, 1., 1, 1.), 'head': (-3 * S_(p, 2), 0, 0), **tongue(p, 4)}, False); c.anim('near', 5, lambda p: {**wave(p, .3, 2), 'head': (-24 * hold(p) + 1.5 * S_(p, 8) * hold(p), 0, 0), **tongue(p, 5)}, False); return done(c)
def one_(k): return lambda u, v, P: np.ones(P.shape) * k

# ---------- 16 Radiator Dog ----------
def radiator_dog():
    c = Creature('rooms-radiator-dog', 2.0, 7000, seed=161); gs = (.43, .41, .39); cr_ = V(.74, .68, .54); J = quadruped(c, 1.50, length=1.20, legs=.64, neck=.30, neckup=16, headlen=.40, tail=.5, tailup=10, girth=.98, thin=.50, crouch=.10, mat='skin', tint=gs, ribs=.4, paws=1.15); H = J['H']; hp, mid, che, nk, hd, nose = (J[k] for k in ('hips', 'spine', 'chest', 'neck', 'head', 'nose')); q = c.parts[0]; c.lod = 1.; q.P = [P for P in q.P if not P['bone'].startswith('tail')]; q.cell = .013
    hq = c.part('headskin', 'skin', .0095, .62, k=.04); T = beasthead(c, 'wolf', hd, nose, hq, tint=gs, ears=.72, eyes=(.95, .88, .7), gape=17, earlen=.8); L_ = c.J['skL']; hq.cap(hd + V(0, .10, -.02), T(0, .10, -.01), .085, .09, 'head', tint=gs)
    for x in (1, -1):   # hollow cheeks, brow, sinews; teeth of chipped enamel
        hq.ell(T(x * .145, .50, -.03), V(.030, .12, .045) * L_, 'head', carve=True, k=.03, tint=V(*gs) * .6); hq.cap(T(x * .05, .30, .145), T(x * .12, .40, .11), .020 * L_, .026 * L_, 'head', k=.02, tint=gs); hq.cap(T(x * .05, .86, -.045), T(x * .115, .42, -.085), .016 * L_, .020 * L_, 'head', k=.012, tint=V(*gs) * .55)
        for y, l in ((.90, .085), (.78, .035), (.70, .042), (.61, .038), (.53, .034)): a = T(x * (.050 + .055 * (.9 - y)), y, -.055); rope(c, [a, a + V(x * .004, -.004, -l * L_)], [.016 * (1 if y > .85 else .9), .002], 'head', 'paint', cr_ * .95, 4, 2)
        for y, l in ((.80, .075), (.68, .030), (.58, .032)): g_ = math.radians(17); a = T(x * (.045 + .05 * (.9 - y)), .10 + (y - .1) * math.cos(g_), -.075 - (y - .1) * math.sin(g_) * .95); rope(c, [a + V(0, 0, -.01), a + V(x * .004, -.006, l * L_)], [.013, .002], 'head', 'paint', cr_ * .9, 4, 2)
        q.cap(V(x * .150, che[1] + .02, 1.28), V(x * .180, che[1] + .10, .92), .078, .058, 'fleg0.' + 'RL'[x > 0], tint=gs, flat=.75, d=('wrinkle', .008, 9)); q.cap(V(x * .150, hp[1] + .03, 1.30), V(x * .180, hp[1] - .10, .98), .105, .068, 'hleg0.' + 'RL'[x > 0], tint=gs, flat=.72, d=('wrinkle', .008, 9))
    # the radiator: cast sections side by side, each one a pair of ribs
    N = 10; ys = np.linspace(hp[1] - .06, che[1] - .20, N); top = lambda y: np.interp(y, [ys[-1], che[1] + .1, mid[1], ys[0]], [1.50, 1.60, 1.53, 1.50]); bot = lambda y: np.interp(y, [ys[-1], che[1] + .1, mid[1], ys[0]], [.90, .80, .95, 1.06]); wb = lambda y: np.interp(y, [ys[-1], che[1] + .1, mid[1], ys[0]], [.185, .235, .205, .165]); bone = lambda y: 'chest' if y < che[1] + .05 else 'spine' if y < mid[1] + .05 else 'hips'
    for i, y in enumerate(ys):
        t, b, w = top(y), bot(y), wb(y); m_ = 16; a = np.arange(m_) * 2 * PI / m_ + PI / m_; zc, hh = (t + b) / 2, (t - b) / 2; sg = lambda v, e: np.sign(v) * np.abs(v) ** e; P = np.stack([w * sg(np.cos(a), .55), 0 * a + y, zc + hh * sg(np.sin(a), .85)], 1); n_ = np.stack([np.cos(a) / w, 0 * a, np.sin(a) / hh], 1); n_ /= np.linalg.norm(n_, axis=1)[:, None]; k = 7; f = np.arange(k) * 2 * PI / k
        G = np.array([[p + m * math.cos(e) * .050 + V(0, 1, 0) * math.sin(e) * .058 for p, m in zip(P, n_)] for e in f]); O = np.array([[m * math.cos(e) + V(0, 1, 0) * math.sin(e) for m in n_] for e in f]); G = np.concatenate([G, G[:, :1]], 1); O = np.concatenate([O, O[:, :1]], 1); rust = np.clip((noise(G, 6, 3) + .5 * noise(G, 14, 5) - .22) * 5, 0, 1) * .8 + np.clip((b + .10 - G[..., 2]) / .10, 0, 1) * .45; rust = np.clip(rust, 0, 1)[..., None]; col = cr_ * c.rng.uniform(.90, 1.04) * (1 - rust) + V(.40, .23, .14) * rust; grid(c, G, wts(c, G, bone(y)), 'paint', col, None, True, 'rib', .45, O)
        for x in (1, -1): lathe(c, (x * .068, y, b + .02), (x * .068, y, t - .02), [(0, .034), (1, .034)], bone(y), 'paint', cr_ * .72, 6, ao=False)
        if i < N - 1: y2 = ys[i + 1]; [lathe(c, (0, y, z), (0, y2, z2), [(0, .056), (1, .056)], bone(y), 'paint', cr_ * .70, 7, ao=False) for z, z2 in ((t - .03, top(y2) - .03), (b + .03, bot(y2) + .03))]
    hx = lambda a, b, r, bn, t=cr_ * .85: lathe(c, a, b, [(0, 0), (.001, r), (1, r), (1.001, 0)], bn, 'metal', t, 6, ao=False)
    # neck pipes with unions
    z1 = top(ys[-1]) - .03; y1 = ys[-1]; A = V(0, y1, z1); E = hd + V(0, .09, .11); pk = lambda pts, r, bn, t=cr_ * .92, n=8, nv=None: rope(c, pts, r, bn, 'paint', t, n, nv or 3 * len(pts)); nb = ['chest', 'neck', 'neck2', 'head']
    hx(A + V(0, -.02, 0), A + V(0, -.10, .0), .078, 'chest'); m1 = lerp(nk, hd, .42) + V(0, .035, .13); pk([A + V(0, -.05, 0), A + V(0, -.17, .005), m1 + V(0, .05, .0), m1 + V(0, -.05, .06), E], .046, nb); d = unit(E - m1); hx(lerp(m1, E, .52), lerp(m1, E, .52) + d * .085, .070, 'neck2')
    zb = bot(y1) + .02
    for x in (1, -1): a0 = V(x * .10, y1 - .02, zb + .16); p1 = nk + V(x * .115, -.06, -.16); p2 = lerp(nk, hd, .55) + V(x * .085, -.03, -.06); pk([a0, a0 + V(0, -.10, -.02), p1, p2, hd + V(x * .05, .03, -.05)], .027, nb, V(.50, .40, .32), 6); d = unit(p2 - p1); hx(lerp(p1, p2, .35), lerp(p1, p2, .35) + d * .065, .043, 'neck', V(.52, .42, .30))
    # tail pipe with a tap
    z0 = top(ys[0]) - .03; t0 = V(0, ys[0], z0); hx(t0 + V(0, .17, 0), t0 + V(0, .26, 0), .072, 'hips'); t1 = t0 + V(0, .40, -.005); t2 = t1 + V(.0, .09, .09); t3 = t2 + V(.02, .05, .40); pk([t0, t0 + V(0, .18, 0), t1, t2, lerp(t2, t3, .5), t3], [.040, .040, .040, .040, .034, .034], ['tail0', 'tail1', 'tail2'], n=8); hx(t3 - V(.002, .004, .05), t3 + V(.002, .004, .03), .056, 'tail2'); lathe(c, t3 + V(0, 0, .02), t3 + V(.005, .01, .15), [(0, .030), (.5, .026), (.55, .012), (1, .012)], 'tail2', 'metal', BRASS, 7); wc = t3 + V(.005, .01, .15); rope(c, [wc + V(math.cos(a) * .085, math.sin(a) * .085, .004 * math.sin(a * 2)) for a in np.linspace(0, 2 * PI, 13)], .014, 'tail2', 'metal', (.48, .13, .10), 5, 13); [rope(c, [wc - V(math.cos(a), math.sin(a), 0) * .08, wc + V(math.cos(a), math.sin(a), 0) * .08], .010, 'tail2', 'metal', (.45, .13, .10), 4, 2) for a in (0, PI / 2)]
    c.anim('idle', 6, lambda p: {'tail0': (0, 0, 2 * S_(p)), 'tail1': (0, 0, 2 * S_(p)), 'tail2': (0, 0, 5 * S_(p, 3) * hold(p, .4, .5))}); return done(c)

# ---------- 17 The Portrait Guest ----------
def tailor(c, J, at, g, blk, satin, bones=('chest', 'spine', 'neck'), t0=.03, tl=.62, wide=.62):
    for x in (1, -1):
        fl = lambda i, j, x=x: -PI / 2 + x * (g(t0 + tl * j) + i * (wide * math.sin(min(1, .25 + j * 1.1) * PI) ** .7 if j < .93 else .1)); sheet(c, lambda a, b, fl=fl: np.stack([at(fl(i, j), t0 + tl * j, .016 + .022 * math.sin(i * PI)) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3), 5, 11, list(bones), tint=satin, flip=x > 0)
def the_portrait_guest():
    c = Creature('rooms-the-portrait-guest', 3.2, 7000, seed=171, near='tilt'); J = biped(c, 3.14, arm=1.04, neck=1.05, shoulder=1.0, finger=1.12, asym=.03); u = J['u']; n, h, hp, ch = J['neck'], J['head'], J['hips'], J['chest']; fy, fz = -.42, h[2] + .040 * u; iw, ih = .285, .345; skin = (.60, .57, .52)
    for s, x in (('L', 1), ('R', -1)): arm(c, J, s, (x * .67, .02, 2.10 - .02 * x)); hand_at(c, J, s, (x * (iw + .150), fy + .150, fz - .27 - .03 * x), (-x * .06, -1, .22), (-x, 0, -.1), .42, 75, .02, 1.05, 250, skin, thin=.7)
    m, B = head_at(c, h + V(0, -.01, 0), 'head', J['headsize'] / (.17 * 3 / 1.6805), yaw=180, tris=780, tint=skin, keep=('head', 'neck'), face='gaunt', eyetint=(.5, .48, .42)); c.lod = .64
    # hair cut short at the nape, thin at the crown
    v = m['v']; es = B['es']; Lc = lambda p: np.stack([(p - B['mouth']) @ B['R'] @ V(1, 0, 0), (p - B['mouth']) @ B['fwd'], (p - B['mouth'])[:, 2]], 1) / es; refine(m, lambda p: (Lc(p)[:, 1] < -.06) & (Lc(p)[:, 2] > -.04) & (Lc(p)[:, 2] < .05), 1); L = Lc(m['v']); x, f, z = L.T
    hl = lambda x, f, z: np.minimum((z - (.000 + .012 * np.cos(x * 60)) - .9 * np.clip(f + .115, 0, 1) * 1.0), np.where(f > -.06, z - .125, 9)); k = np.clip(hl(x, f, z) / .010 + .5, 0, 1); cw = np.exp(-(((x - .008) / .024) ** 2 + ((z - .165) / .020) ** 2)) * (f < -.05); k = k * (1 - .65 * cw); hc = V(.36, .295, .235); m['col'] = m['col'] * (1 - .6 * k)[:, None]; on = (k[m['f']] > .5).all(1); ids, iv = np.unique(m['f'][on], return_inverse=True); iv = np.asarray(iv).reshape(-1, 3); ed = np.zeros(len(m['v'])); ed[np.unique(m['f'][~on])] = 1; P_ = m['v'][ids] + m['n'][ids] * ((.016 + .008 * noise(m['v'][ids], 16, 3)) * (1 - 1.15 * ed[ids]))[:, None]; hm = c.mesh(P_, iv, m['w'][ids], 'fur', hc * (.85 + .5 * noise(m['v'][ids] * V(1, 1, .3), 22, 5))[:, None] * (1 - .35 * ed[ids])[:, None] * (1 - .35 * cw[ids])[:, None], n=vnorm(P_, iv)); hm['part'] = 'hair'; hm['own'] = np.full(len(ids), .7); m['f'] = m['f'][~on]
    if 0: c.fur('card_hair', ['head'], 150, (.034, .050), where=lambda p: (hl(*Lc(p).T) > .024) & (Lc(p)[:, 1] < -.03) & (np.hypot((Lc(p)[:, 0] - .008) / .020, (Lc(p)[:, 2] - .168) / .018) > 1), tint=hc * 1.35, droop=.02, lift=.01, flow=(0, .0, -1), seg=1, part='human')
    # shirt, jacket
    blk, sat, sh = V(.33, .295, .29), V(.15, .135, .145), V(.70, .66, .55); T0 = torso(J, .96, .05); sleeves = worn(blk, 2.4, .3)
    vs = loft(c, [(*a[:3], a[3] * .92, a[4] * (.96 if k < 4 else .91)) for k, a in enumerate(T0[:6])], ['spine', 'chest', 'neck'], 13, 9, lambda a, t, p: .004 * np.sin(t * 22 + a), worn(sh, 3, .2), ang=(-PI / 2 - .80, -PI / 2 + .80)); [ball(c, vs(-PI / 2, .30 + .16 * i, .006), .014, 'chest', 'paint', (.16, .13, .10), (2, 6)) for i in range(4)]; [rope(c, [vs(-PI / 2 + a, t, .004) for t in np.linspace(.06, .8, 6)], .0055, ['chest', 'spine'], tint=sh * .9, n=3, nv=5) for a in (-.16, .16)]
    loft(c, [(0, h[1] + .010 * u, n[2] + .090 * u, .063 * u, .068 * u), (0, n[1] + .002 * u, n[2] + .050 * u, .066 * u, .072 * u), (0, n[1] + .004 * u, n[2] - .005 * u, .082 * u, .082 * u)], ['neck', 'chest'], 24, 4, None, sh, ang=(-PI / 2 + .20, 1.5 * PI - .20), hem=.006); bw = n + V(0, -.098, .040) * u
    for s in (1, -1): loft(c, [(*(bw + V(s * .006, 0, 0) * u), .011 * u, .011 * u), (*(bw + V(s * .030, -.006, .002) * u), .014 * u, .024 * u), (*(bw + V(s * .060, .002, -.004 * s) * u), .012 * u, .031 * u), (*(bw + V(s * .066, .002, -.004 * s) * u), .003, .027 * u)], 'neck', 10, 6, lambda a, t, p: .006 * np.sin(a * 5), sat, tilt=True, xref=(0, 1, 0))
    ball(c, bw + V(0, -.009, 0) * u, V(.015, .012, .017) * u, 'neck', 'cloth', sat); g = lambda t: np.interp(t, [0, .25, .48, .66, .80, 1], [1.05, .72, .36, .07, .10, .36]); low = torso(J, 1.0, .0); low[-1] = (*low[-1][:3], .176 * u, .140 * u); low += [(0, .015, hp[2] - .11 * u, .194 * u, .158 * u), (0, .02, hp[2] - .21 * u, .200 * u, .165 * u)]
    at = loft(c, low, ['hips', 'spine', 'chest', 'neck', 'thigh.L', 'thigh.R'], 38, 20, lambda a, t, p: .006 * np.sin(t * 30 + 2 * np.sin(a * 2)) * np.exp(-((t - .62) / .2) ** 2) + .007 * np.sin(a * 7 + t * 4) * t, worn(blk, 2.4, .32), ang=lambda t: (-PI / 2 + g(t), 1.5 * PI - g(t)), hem=.010); tailor(c, J, at, g, blk, sat, tl=.58, wide=.52)
    for i in range(2): ball(c, at(-PI / 2 + .20, .68 + .08 * i, .012), .019, 'spine', 'paint', (.10, .09, .09), (3, 6))
    sheet(c, lambda a, b: np.stack([at(-PI / 2 + .78 + (i - .5) * .30, .33 + .05 * j + .012 * i, .008) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3), 4, 3, 'chest', tint=sat); hk = [at(-PI / 2 + .78 + d, .335 - e, .012) for d, e in ((-.13, 0), (-.08, .055), (-.02, .01), (.04, .06), (.12, .0))]; c.mesh(hk, [(0, 1, 2), (2, 3, 4)], 'chest', 'cloth', sh * .9)
    for s in 'LR': sleeve2(c, J, s, .98, .92, sleeves, 13, 18, .011, 1.02, sh); legging(c, J, s, (.082, .074, .062, .057, .060), worn(blk * .9, 2.4, .25), 12, 14, .009, .93)
    for s, x in (('L', 1), ('R', -1)): pass
    sho = c.part('shoes', 'paint', .016, .6, k=.03); [shoe(sho, J, s, (.10, .085, .08), .95, 1.18, mat='paint') for s in 'LR']
    # gilt frame on its own bone, rests of the canvas in it
    gd = V(.60, .44, .20); fb = c.bone('frame', (0, fy, fz), (0, fy - .1, fz), 'chest'); F0 = V(0, fy, fz); prof = [(0, .030), (.008, -.016), (.022, -.016), (.034, -.002), (.060, -.010), (.082, -.050), (.100, -.052), (.114, -.004), (.114, .034), (.0, .034)]
    cor = [(iw, ih), (-iw, ih), (-iw, -ih), (iw, -ih)]
    for k in range(4):   # four mitred mouldings with carved waves
        (x0, z0), (x1, z1) = cor[k], cor[(k + 1) % 4]; s0, s1 = V(np.sign(x0), 0, np.sign(z0)), V(np.sign(x1), 0, np.sign(z1)); nl = 11 if k % 2 == 0 else 13; t = np.linspace(0, 1, nl); out = unit(V((x0 + x1) / 2, 0, (z0 + z1) / 2)); G = np.array([[F0 + lerp(V(x0, 0, z0) + s0 * a, V(x1, 0, z1) + s1 * a, e) + V(0, d - (.010 * abs(math.sin(e * PI * 5.5)) if 3 < i < 7 else 0), 0) for i, (a, d) in enumerate(prof)] for e in t]); O = np.array([[V(0, -1, 0) + out * (.6 if i > 5 else -.3) for i in range(len(prof))] for _ in t]); O[:, -1] = V(0, 1, 0)
        grid(c, G, wts(c, G, 'frame'), 'paint', one(G) * gd * (.62 + .5 * np.clip(-(G[..., 1:2] - fy) / .056, 0, 1)) * (1 - .35 * np.clip(noise(G, 6, 2) * 2, 0, 1))[..., None], None, False, 'frame', .5, O)
    for xx, zz in cor:   # leaf carving on the corners
        ce = F0 + V(xx, -.045, zz) + V(np.sign(xx), 0, np.sign(zz)) * .070; dg = math.atan2(zz, xx)
        for a_, l in ((0, .095), (.80, .090), (-.80, .090), (2.3, .065), (-2.3, .065)): a_ += dg; di = V(math.cos(a_), 0, math.sin(a_)); sd = V(-di[2], 0, di[0]); c.mesh([ce, ce + di * l * .5 + sd * .030 + V(0, .012, 0), ce + di * l + V(0, .02, 0), ce + di * l * .5 - sd * .030 + V(0, .012, 0), ce + di * l * .45 + V(0, -.028, 0), ce - di * .02 + V(0, -.012, 0)], [(5, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 5)], 'frame', 'paint', gd * 1.1)
        ball(c, ce + V(0, -.018, 0), (.026, .022, .026), 'frame', 'paint', gd * 1.2, (3, 6))
    g_ = c.rng
    for k in range(4):   # torn canvas along the edge
        (x0, z0), (x1, z1) = cor[k], cor[(k + 1) % 4]; out = unit(V((x0 + x1) / 2, 0, (z0 + z1) / 2)); M = 11; e = np.linspace(0, 1, M); dp = .018 + .045 * g_.random(M) ** 2 + .10 * np.exp(-(e / .10) ** 2) * (k in (1, 2)) + .08 * np.exp(-((e - 1) / .12) ** 2) * (k in (0, 1)); G = np.array([[F0 + lerp(V(x0, .018, z0), V(x1, .018, z1), a) + out * .006, F0 + lerp(V(x0, .018, z0), V(x1, .018, z1), a) - out * d * .6 + V(0, .004, 0), F0 + lerp(V(x0, .018, z0), V(x1, .018, z1), np.clip(a + g_.uniform(-.02, .02), .01, .99)) - out * d + V(0, g_.uniform(-.02, .03), 0)] for a, d in zip(e, dp)]); G[..., 0] = np.clip(G[..., 0], -iw, iw); G[..., 2] = np.clip(G[..., 2], fz - ih, fz + ih); grid(c, G, wts(c, G, 'frame'), 'cloth', one(G) * V(.27, .24, .17) * np.array([1., .95, 1.7])[None, :, None], None, False, 'canvas', .5, np.broadcast_to(V(0, -1., 0), G.shape).copy())
    fix = lambda p: {**{f'{b}.{s}': (0, 0, 0) for b in ('arm', 'fore', 'hand', 'clav') for s in 'LR'}, **{f'f{i}.{s}': (-3 * twitch(p, .3 + .06 * i, .03), 0, 0) for i in range(5) for s in 'LR'}}
    c.anim('idle', 7, lambda p: {**kit._bi(c, p), **fix(p), 'head': (1.2 * S_(p, 2), 2 * S_(p), 5 * S_(p, 1, .4) + 16 * twitch(p, .62, .03))}, False); c.anim('near', 7, lambda p: {**kit._bi(c, p), **fix(p), 'spine': (2 * hold(p), 0, 0), 'chest': (2 * hold(p), 0, 0), 'neck': (0, 0, 16 * hold(p, .5, .72)), 'head': (0, 4 * hold(p), 44 * hold(p, .5, .72) + 1.2 * S_(p, 9) * hold(p))}, False); return done(c, mats={'eye': 'paint'})

# ---------- 18 Switchboard Lady ----------
def switchboard_lady():
    c = Creature('rooms-switchboard-lady', 3.2, 7000, seed=181, near='tilt'); J = biped(c, 3.16, arm=1.06, neck=1.28, shoulder=.92, hunch=7, finger=.6, asym=.04); u = J['u']; n, h, hp, ch = J['neck'], J['head'], J['hips'], J['chest']; pale = (.60, .56, .52); gr = V(.43, .425, .42)
    for s, x in (('L', 1), ('R', -1)): arm(c, J, s, J['arm.' + s] + V(x * .17, .04, -.50)); hand_at(c, J, s, J['arm.' + s] + V(x * .22, -.27 - .03 * x, -.84 + .05 * x), (x * .08, -.72, -.70), (-x * .5, .3, -.8), .12, 10, .05, 1., 260, pale, 'female', fingers=False)
    es = u; J.update(fwd=V(0, -1, 0), mouth=h + V(0, -.1105, .049) * u, es=es); c.lod = .74; w_ = lambda x, f, z: wor(J, x, f, z)
    fi = np.radians([2, 14, 26, 36, 43, 48, 53, 60, 72, 88, 106]); th = np.arange(20) * 2 * PI / 20; FI, TH = np.meshgrid(fi, th); b_ = np.clip(1 - (FI / np.radians(51)) ** 2, 0, 1) ** .62; sx = .068 * (1 - .24 * np.clip(-np.sin(TH), 0, 1) * np.sin(FI)); rim = np.exp(-((np.degrees(FI) - 52) / 5) ** 2)
    G = np.array([[w_(sx[i, j] * math.sin(FI[i, j]) * math.cos(TH[i, j]), -.060 + .060 * math.cos(FI[i, j]) + .004 * rim[i, j] - .078 * b_[i, j], .022 + .100 * math.sin(FI[i, j]) * math.sin(TH[i, j])) for j in range(len(fi))] for i in range(20)]); dk_ = (1 - .93 * np.clip(b_ * 1.5, 0, 1) ** .7)[..., None]; grid(c, G, wts(c, G, 'head'), 'skin', np.array(pale) * dk_, None, True, 'face', .9, np.broadcast_to(V(0, -1., 0), G.shape).copy())   # a smooth bowl where the face was
    nk = c.part('neck', 'skin', .012, .45, k=.03); nk.cap(n + V(0, .0, -.05 * u), h + V(0, .030, -.012 * u), .040 * u, .038 * u, 'neck', tint=pale); [nk.cap(n + V(x * .030, -.038 * u, .0), h + V(x * .050, .012, .02), .013 * u, .016 * u, 'neck', k=.02, tint=pale) for x in (1, -1)]
    # dress
    wr = worn(gr, 2.2, .30); tr = torso(J, .88, -.03); tr[-1] = (*tr[-1][:3], .124 * u, .098 * u); at = loft(c, tr, ['hips', 'spine', 'chest', 'neck'], 30, 14, lambda a, t, p: .005 * np.sin(t * 26 + 3 * np.sin(a)) + .012 * np.clip(t - .6, 0, 1) * np.sin(a * 15), wr)
    sk = loft(c, [(0, hp[1], hp[2] + .055 * u, .130 * u, .102 * u), (0, hp[1], hp[2] - .05 * u, .165 * u, .135 * u), (0, .01, hp[2] - .25 * u, .190 * u, .165 * u), (0, .03, .95, .215 * u, .195 * u), (0, .04, .42, .250 * u, .235 * u)], ['hips', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R'], 44, 12, drape(11, .060, .06, .4), wr, hem=.014)
    rope(c, [V(math.cos(a) * .140 * u, hp[1] + math.sin(a) * .112 * u, hp[2] + .058 * u) for a in np.linspace(-PI / 2, 1.5 * PI, 20)], .026, 'hips', 'rubber', (.13, .11, .10), 5, 26); bx(c, (0, hp[1] - .118 * u, hp[2] + .058 * u), (.040, .010, .034), 'hips', None, 'rubber', BRASS * .8, .004)
    for x in (1, -1): sheet(c, lambda a, b, x=x: np.stack([at(-PI / 2 + x * (.04 + 1.25 * i), .02 + (.24 + .06 * math.sin(i * PI)) * j, .012 + .010 * j) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3), 8, 4, ['chest', 'neck'], tint=V(.58, .56, .50), flip=x > 0)
    [ball(c, at(-PI / 2, .33 + .11 * i, .006), .016, 'chest' if i < 4 else 'spine', 'rubber', (.13, .12, .12), (2, 6)) for i in range(6)]; sheet(c, lambda a, b: np.stack([at(-PI / 2 + (i - .5) * .10, .17 + .8 * j, .003) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3), 2, 7, ['spine', 'chest'], tint=gr * .86)
    for s in 'LR': sleeve2(c, J, s, .88, .93, wr, 13, 17, .011, 1.10, gr * .8)
    st = c.part('legs', 'skin', .016, .5, k=.03)
    for s in 'LR': st.chain([J['shin.' + s], lerp(J['shin.' + s], J['foot.' + s], .35), J['foot.' + s] + V(0, 0, .02)], [.050 * u, .046 * u, .026 * u], 'shin.' + s, tint=(.36, .32, .29))
    sho = c.part('shoes', 'rubber', .016, .5, k=.02); [shoe(sho, J, s, (.10, .09, .085), .80, 1.05, mat='rubber', up=.06) for s in 'LR']
    # hair: pinned waves of the forties, a roll over the forehead, hanging curls beside the hollow
    hr = V(.40, .31, .235); hv = dict(tint=hr); tw = ('twist', .0045, 34); hp_ = c.part('hair', 'fur', .0105, 1.9, k=.014)
    hp_.ell(w_(0, -.100, .056), V(.090, .090, .088) * u, 'head', d=('wrinkle', .004, 16), **hv); hp_.ell(w_(0, -.138, -.015), V(.074, .046, .060) * u, 'head', d=('wrinkle', .004, 16), **hv); hp_.ell(w_(0, .020, .012), V(.064, .078, .104) * u, 'head', carve=True, k=.012, tint=hr * .6); hp_.ell(w_(0, -.01, .030), V(.060, .100, .088) * u, 'head', carve=True, k=.010, tint=hr * .3)
    hp_.chain([w_(.070, -.050, .100), w_(.040, -.022, .124), w_(-.010, -.014, .130), w_(-.046, -.026, .120), w_(-.072, -.052, .098)], np.array([.014, .022, .025, .021, .014]) * u, 'head', d=tw, **hv)
    for x in (1, -1):   # set waves fall beside the hollow and roll in at the jaw
        for df, dx, q0 in ((0, 0, 1.), (-.040, .007, 1.05), (-.078, .0, 1.)): hp_.chain([w_(x * (a + dx), f + df, z) for a, f, z in ((.064, -.040, .098), (.083, -.040, .066), (.074, -.030, .034), (.088, -.040, .002), (.078, -.030, -.030), (.086, -.038, -.058), (.068, -.030, -.078))], np.array([.014, .019, .018, .020, .019, .022, .017]) * u * q0, 'head', d=tw, **hv)
    hp_.chain([w_(.074, -.110, -.072), w_(.045, -.160, -.076), w_(0, -.176, -.078), w_(-.045, -.160, -.076), w_(-.074, -.110, -.072)], [.022 * u] * 5, 'head', d=tw, **hv)
    # headset: steel band, two ear pieces, horn in front of the hollow
    rope(c, [wor(J, math.cos(a) * .108, -.082, .040 + math.sin(a) * .114) for a in np.linspace(0, PI, 13)], .0095, 'head', 'rubber', (.50, .48, .45), 4, 15)
    for x in (1, -1): a, b = wor(J, x * .092, -.080, .034), wor(J, x * .126, -.080, .034); lathe(c, a, b, [(0, .030 * es), (.3, .034 * es), (.6, .034 * es), (.7, .026 * es), (1, .020 * es), (1.01, 0)], 'head', 'rubber', BAKE * 1.9, 11)
    hn = wor(J, .030, .034, -.044); rope(c, [wor(J, .118, -.080, .030), wor(J, .116, -.02, -.030), wor(J, .080, .026, -.050), hn], .0065, 'head', 'rubber', (.40, .38, .35), 4, 11); ha = unit(J['fwd'] * .7 - V(.5, 0, 0)); lathe(c, hn - ha * .012 * es, hn + ha * .030 * es, [(0, 0), (.01, .008 * es), (.45, .009 * es), (1, .020 * es), (1.04, .020 * es), (.7, 0)], 'head', 'rubber', BAKE * 1.9, 9); rope(c, [wor(J, -.114, -.080, .010), wor(J, -.110, -.050, -.100), at(-PI / 2 - .75, .16, .035), at(-PI / 2 - .62, .40, .012), at(-PI / 2 - .60, .68, .012), at(-PI / 2 - .9, .96, .016)], .010, ['head', 'chest', 'spine'], 'cloth', (.16, .13, .11), 4, 15)
    # cables for fingers
    g = c.rng; cols = [V(.42, .13, .10), V(.44, .35, .16), V(.17, .25, .19), V(.24, .17, .13), V(.34, .33, .30), V(.17, .20, .27)]; pal = c.part('palms', 'skin', .010, .6, k=.014)
    for s, x in (('L', 1), ('R', -1)):
        w, p = J['hand.' + s], J['palm.' + s]; d = unit(p - w); sd = unit(J['f4.' + s] - J['f1.' + s])
        for i in range(5):
            f0 = J[f'f{i}.{s}']; dr = unit(J[f't{i}.{s}'] - f0); pal.chain([lerp(p, f0, .55), f0 + dr * .02, f0 + dr * .06], [.022 * u, .015 * u, .012 * u], ['hand.' + s], tint=pale)
            for k in range(3 if i in (2, 3) else 2):
                a0 = f0 + dr * .035 + V(*g.normal(0, .009, 3)); th = g.uniform(-2.9, .25) if x > 0 else g.uniform(PI - .25, PI + 2.9); rad = g.uniform(.16, .50); far = g.uniform(.25, .75); o_ = V(math.cos(th), math.sin(th), 0); ft = V(a0[0], a0[1], 0) + o_ * rad; sd_ = V(-o_[1], o_[0], 0) * g.choice([-1, 1]); cl = cols[int(g.integers(6))] * g.uniform(.85, 1.15); rc = g.uniform(.0105, .0145)
                pts = [a0, a0 + dr * .08 + V(0, 0, -.05), a0 * V(1, 1, 0) + o_ * rad * .42 + sd_ * .05 + V(0, 0, a0[2] * .58), a0 * V(1, 1, 0) + o_ * rad * .86 + V(0, 0, a0[2] * .17), ft + o_ * .10 + V(0, 0, .016), ft + o_ * (.10 + far * .5) + sd_ * .14 + V(0, 0, .016), ft + o_ * (.10 + far * .8) + sd_ * .05 + V(0, 0, .016)]; M = 11; X = cr(np.array(pts), np.linspace(0, 6, M)); X[:, 2] = np.maximum(X[:, 2], rc); G = np.gradient(X, axis=0); G /= np.linalg.norm(G, axis=1)[:, None]; A = np.cross(G, V(.3, 1, .1)); A /= np.linalg.norm(A, axis=1)[:, None]; C = np.cross(G, A); ca = np.arange(3) * 2 * PI / 3 + .5; O = np.stack([A * math.cos(q) + C * math.sin(q) for q in ca]); P = X[None] + O * rc; W = np.zeros((3, M, 32), 'f4'); fw = np.clip(X[:, 2] / a0[2], 0, 1) ** .9; W[:, :, c.order.index('hand.' + s)] = fw; W[:, :, 0] = 1 - fw
                grid(c, P, W.reshape(-1, 32), 'cloth', np.clip(cl * (.82 + .36 * (np.arange(M) % 2))[None, :, None] * one(P), 0, 1), None, True, 'cable', .65, O); e2 = X[-1]; dd = unit((X[-1] - X[-2]) * V(1, 1, 0)); lathe(c, e2 - dd * .01, e2 + dd * .12, [(0, .017), (.48, .017), (.49, .009), (1, .007)], 'root', 'rubber', BRASS * 1.1, 4, ao=False, tints=[BAKE * 1.4, BAKE * 1.4, BRASS * 1.2])
    c.anim('idle', 6, lambda p: {**kit._bi(c, p), 'arm.L': (1 * S_(p), 0, 0), 'arm.R': (1 * S_(p, 1, .3), 0, 0), 'fore.L': (-1.5 * S_(p, 1, .2), 0, 0), 'fore.R': (-1.5 * S_(p, 1, .5), 0, 0), 'head': (2 * S_(p, 2), 6 * twitch(p, .62) - 4 * twitch(p, .67, .03), 4 * S_(p, 1, .4))}, False); c.anim('near', 5, lambda p: {**kit._bi(c, p), 'spine': (3 * hold(p), 0, 0), 'chest': (3 * hold(p), 0, 0), 'neck': (-3 * hold(p), 5 * hold(p), 0), 'head': (-2 * hold(p), 18 * hold(p), 4 * hold(p)), 'arm.L': (-14 * hold(p), 0, 0), 'fore.L': (-30 * hold(p), 0, 0), 'hand.L': (-10 * hold(p), 0, 0), 'arm.R': (-4 * hold(p), 0, 0), 'fore.R': (-8 * hold(p), 0, 0)}, False); return done(c)
LIST = [the_receptionist, door_man, stair_thing, radiator_dog, the_portrait_guest, switchboard_lady]
