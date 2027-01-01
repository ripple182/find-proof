"""The Rooms Below, 19-24. Cloth, iron and brass are direct meshes (helpers of carnival_b), flesh is the kit's body or sculpted parts."""
from kit import *
import kit
from carnival_b import (PI, cr, wts, colour, grid, loft, drape, crumple, rope, sheet, bx, beam, lathe, fin, human, loc, wor, refine, trunk, sleeve, legging, head_at, pose, reach, ruff, ball, strap)

# ---------- helpers ----------
def worn(col, f=2.6, a=.34, s=4, dust=.14):
    """Uneven old cloth: blotches, and streaks that run down."""
    return lambda A, t, p: np.array(col) * (1 - a * np.clip(noise(p, f, s) + .15, 0, 1) - .22 * np.clip(noise(p * V(1, 1, .25), f * 2.8, s + 5), 0, 1) + dust * np.clip(noise(p, f * .7, s + 9), 0, 1))[..., None]
def handy(q, w, d, thumb, nor, S, bone, fb=None, tint=(.5, .48, .44), mat=None, long=1., curl=(18, 24, 18), spread=5., fat=1., nails=None, tcurl=14, bend=None):
    """One hand from simple flesh: wrist w, direction d, thumb = side of the thumb, nor = where the palm looks. S = length of a normal hand. fb = five finger bones (thumb first). Returns [(base, tip)] x 5."""
    d = unit(d); thumb = unit(thumb - d * (np.asarray(thumb) @ d)); nor = unit(np.asarray(nor) - d * (np.asarray(nor) @ d) - thumb * (np.asarray(nor) @ thumb)); w = np.asarray(w, 'f8'); o = dict(mat=mat, tint=tint); out = []; fb = fb or [bone] * 5
    q.cap(w - d * .06 * S, w + d * .16 * S, .105 * S * fat, .125 * S * fat, bone, k=.06 * S, **o)
    for i, a in enumerate((.17, .06, -.055, -.16)): q.chain([w + d * .10 * S + thumb * a * .45 * S, w + d * .30 * S + thumb * a * .9 * S - nor * .015 * S, w + d * (.50 - abs(a) * .2) * S + thumb * a * S], np.array([.085, .072, .066]) * S * fat, bone, k=.07 * S, **o)
    q.ell(w + d * .22 * S + thumb * .15 * S + nor * .05 * S, V(.10, .10, .10) * S * fat, bone, k=.08 * S, **o)
    for i in range(5):
        if i: a = (.17, .06, -.055, -.16)[i - 1]; b = w + d * (.50 - abs(a) * .2) * S + thumb * a * S; L = (.44, .50, .46, .36)[i - 1] * S * long; e = unit(d + thumb * math.tan(math.radians(spread * (1.9, .6, -.7, -2.1)[i - 1]))); c_ = curl if bend is None else bend[i - 1]; r = (.060, .061, .058, .051)[i - 1] * S * fat; fr = (.44, .32, .24)
        else: b = w + d * .14 * S + thumb * .15 * S + nor * .03 * S; L = .44 * S * (.5 + .5 * long); e = unit(d * .75 + thumb * .75 + nor * .25); c_ = (0, tcurl, tcurl); r = .064 * S * fat; fr = (.40, .34, .26)
        ax = unit(np.cross(e, nor)); P = [b]; x = e; Q = []
        for k in range(3): x = np.array(Matrix.Rotation(math.radians(c_[k]), 3, Vector(ax))) @ x; P.append(P[-1] + x * L * fr[k]); Q.append(x)
        q.chain([P[0], lerp(P[0], P[1], .5), P[1]], [r * 1.02, r * .90, r * .98], fb[i], k=.012 * S + .008, **o); q.cap(P[1], P[2], r * .96, r * .82, fb[i], k=.006, **o); q.cap(P[2], P[3], r * .84, r * .62, fb[i], k=.006, **o)
        if nails: u_ = unit(np.cross(ax, Q[2])); u_ = u_ * (1 if u_ @ nor < 0 else -1); q.ell(lerp(P[2], P[3], .80) + u_ * r * .50, r * .50, fb[i], tint=nails, k=.002, mat=mat)
        out.append((P[0], P[3]))
    return out
def lace(q, a, toe, u, bone, shin, tint, k=None, long=1., mat='leather', wide=1., sock=None, high=.34):
    """Old lace-up shoe in any direction: welt, heel, toe cap, tongue, laces. a = ankle, toe = where it points, k = knee."""
    a, toe = np.asarray(a, 'f8'), np.asarray(toe, 'f8'); f = unit((toe - a) * V(1, 1, 0)); y = math.degrees(math.atan2(f[0], -f[1])); g = V(a[0], a[1], 0); P = lambda s, z, x=0.: g + f * s * u + V(-f[1], f[0], 0) * x * u + V(0, 0, z * u); t = np.array(tint); w = wide; L = .165 * long; o = dict(mat=mat)
    q.chain([P(-.040, .060), P(.02, .066), P(.085 * long, .048), P(L - .03, .036)], np.array([.038, .040, .038 * w, .034 * w]) * u, bone, tint=t, k=.03 * u, d=('wrinkle', .0035 * u, 16 / u), **o); q.ell(P(L - .018, .036), V(.042 * w, .046, .030) * u, bone, (0, 0, y), tint=t * 1.12, k=.004 * u, **o)
    q.cap(P(-.02, .070), P(-.012, .125), .041 * u, .040 * u, bone, tint=t, k=.02 * u, **o); q.cap(P(-.012, .122), P(-.011, .130), .0425 * u, .0425 * u, bone, tint=t * .7, k=.003 * u, **o)
    q.box(P(.075 * long, .010), V(.044 * w, .125 * long, .0085) * u, .006 * u, bone, (0, 0, y), tint=t * .45, k=.003 * u, **o); q.box(P(-.030, .016), V(.037, .036, .017) * u, .005 * u, bone, (0, 0, y), tint=t * .40, k=.002 * u, **o)
    for i in range(4): s = .030 + .020 * i; z = .112 - .013 * i; q.cap(P(s, z, .022), P(s + .006, z, -.022), .0052 * u, bone=bone, tint=t * .5, k=.002 * u, **o)
    if sock is not None: q.cap(a + V(0, 0, .02) * u, lerp(a, k, high), .033 * u, .036 * u, shin, mat='cloth', tint=sock, k=.004 * u, d=('rib', .003 * u, 9))
def graft(c, t, T, R, names):
    """Takes the finished flesh of a helper creature t over into c. names(bone of t) -> bone of c. T(p) moves points."""
    out = []
    for m in t.meshes:
        W = np.zeros((len(m['v']), 32), 'f4')
        for i, b in enumerate(t.order):
            if m['w'][:, i].any(): W[:, c.order.index(names(b))] += m['w'][:, i]
        q = c.mesh(T(m['v']), m['f'], W, m['mat'], m['col'], n=m['n'] @ R.T); q['part'] = 'human'; q['own'] = np.full(len(q['v']), .5); out.append(q)
    return out
def turn(e, R):   # the same movement seen from a turned body
    return tuple(np.degrees(np.array(Matrix(R @ rotm(e) @ R.T).to_euler())))
def backlegs(o):   # feet point the other way, so knees and ankles do too
    for s in 'LR':
        for b in ('shin.', 'foot.'):
            if b + s in o: o[b + s] = (-o[b + s][0], *o[b + s][1:])
    return o

# ---------- 19 Walking Bed ----------
def walking_bed():
    c = Creature('rooms-walking-bed', 2.3, 7000, seed=41); c.kind = 'thing'; c.J = {'n': 0}; g = c.rng; iron, brass = (.50, .49, .43), (.62, .47, .23); W_, Lb, Z = .60, 1.38, 1.17
    c.bone('bed', (0, 0, Z), (0, 0, Z + .2)); c.bone('hip', (0, -.1, Z + .1), (0, -.1, Z + .4), 'bed'); c.bone('belly', (0, .45, Z + .1), (0, .45, Z + .4), 'bed'); c.bone('pillow', (0, 1.16, Z + .15), (0, 1.0, Z + .5), 'bed'); legs = {}; c.lod = .33
    for s, x in (('L', 1), ('R', -1)):
        for e, y in (('f', -1), ('h', 1)):
            h = V(x * W_, y * Lb, Z - .05); j = g.normal(0, .02, 3); kn = V(x * (W_ + .17), y * Lb + (-.30 if y < 0 else -.24), .74) + j; hk = V(x * (W_ + .13), y * Lb + (.10 if y < 0 else .22), .37) + j; ft = V(x * (W_ + .14), y * Lb + (.0 if y < 0 else .06), .085) + j * V(1, 1, 0); n = e + s
            c.bone(n + '0', h, kn, 'bed'); c.bone(n + '1', kn, hk, n + '0'); c.bone(n + '2', hk, ft, n + '1'); legs[n] = (h, kn, hk, ft); r = .042
            rope(c, [h + V(0, 0, .03), lerp(h, kn, .5) + V(x * .04, 0, .02), kn], [r * 1.05, r, r * .98], n + '0', 'paint', iron, 8, 5); rope(c, [kn, lerp(kn, hk, .5) + V(0, .03 * y, 0), hk], [r * .95, r * .85, r * .8], n + '1', 'paint', iron, 8, 5); rope(c, [hk, ft + V(0, 0, .05)], [r * .8, r * .62], n + '2', 'paint', iron, 8, 2)
            ball(c, kn, .062, n + '1', 'paint', np.array(iron) * .8, (5, 7)); ball(c, hk, .048, n + '2', 'paint', np.array(iron) * .8, (4, 7)); ball(c, h + V(0, 0, .0), .060, n + '0', 'paint', np.array(iron) * .8, (4, 7))
            lathe(c, ft + V(0, 0, .09), ft + V(0, 0, -.005), [(0, .034), (.4, .042), (1, .030)], n + '2', 'metal', brass, 9, ao=False); w0 = ft + V(0, .035, -.045); lathe(c, w0 - V(.020, 0, 0), w0 + V(.020, 0, 0), [(0, 0), (0, .038), (.2, .042), (.8, .042), (1, .038), (1, 0)], n + '2', 'metal', (.25, .23, .2), 12, ao=False)   # castor
    # frame, head and foot end: bent pipe, bars, knobs
    for x in (1, -1): beam(c, V(x * W_, -Lb, Z), V(x * W_, Lb, Z), .022, .05, 'bed', 'paint', iron)
    for y in np.linspace(-.9, .9, 3): beam(c, V(-W_, y, Z - .03), V(W_, y, Z - .03), .020, .010, 'bed', 'paint', np.array(iron) * .8, ao=False)
    for y, top, tilt in ((Lb, 2.06, .09), (-Lb, 1.66, -.06)):
        f = lambda x, z: V(x, y + tilt * (z - Z), z); arch = [f(-W_, Z - .05), f(-W_, top - .26), f(-W_ * .93, top - .07), f(-W_ * .55, top + .02), f(0, top + .055), f(W_ * .55, top + .02), f(W_ * .93, top - .07), f(W_, top - .26), f(W_, Z - .05)]; rope(c, arch, .034, 'bed', 'paint', iron, 8, 21); rope(c, [f(-W_, top - .26), f(W_, top - .26)], .020, 'bed', 'paint', iron, 6, 2)
        for i in range(7): x = (i - 3) / 3 * W_ * .76; zt = top + .05 - .07 * (abs(i - 3) / 3) ** 2 * 1.2; rope(c, [f(x, Z), f(x, zt)], .0125, 'bed', 'paint', iron, 6, 2); y < 0 and ball(c, f(x, top - .26), .026, 'bed', 'metal', brass, (3, 5))
        for x in (-W_, W_): ball(c, f(x, top - .26), .046, 'bed', 'metal', brass, (5, 8))
    # mattress with ticking
    mt = Z + .17; tick = lambda i, j: np.where((np.floor(i).astype(int) % 3 == 0)[:, None], V(.24, .27, .33), V(.60, .57, .49)); R4 = lambda a: np.sign(a) * np.abs(a) ** .5
    def mat_(a, b): th = a * 2 * PI; k = np.interp(b, [0, .06, .94, 1], [.90, 1, 1, .90]); return np.stack([R4(np.cos(th)) * (W_ - .03) * k, (b - .5) * 2 * (Lb - .05), Z + .105 + R4(np.sin(th)) * .095 * k - .02 * np.sin(b * PI)], -1)
    sheet(c, mat_, 28, 4, 'bed', 'cloth', face=tick, flip=True)
    # the sleeper under the blanket: too long for the bed
    def body(x, y):
        H = np.interp(y, [-1.40, -1.28, -1.18, -1.0, -.5, .0, .35, .72, .95], [.20, .32, .25, .15, .18, .24, .22, .28, .20]); w = np.interp(y, [-1.5, -1.3, -1.0, -.4, .0, .35, .72, .95], [.17, .17, .18, .21, .235, .21, .33, .20]); h = H * np.exp(-np.abs(x / w) ** 3.2); lg = np.interp(y, [-1.5, -.3, .0], [1, .8, 0]); h = h * (1 - .30 * lg * np.exp(-(x / .085) ** 2)); kn = .26 * np.exp(-((x - .14) / .19) ** 2 - ((y + .50) / .30) ** 2); return h + kn
    e0 = W_ + .035
    def blanket(a, b):
        s = (a - .5) * 2; y = -1.56 + 2.26 * b; end = np.clip(-1.36 - y, 0, 1); y = np.maximum(y, -1.37 - .05 * end); hang = (.40 + .07 * np.sin(y * 3.1 + s) + .13 * (s > 0) * np.exp(-((y + .2) / .5) ** 2)); ss = np.abs(s) * (e0 + hang); over = np.clip(ss - e0, 0, 9); x = np.sign(s) * np.minimum(ss, e0); z = mt + .02 + body(x, y) * (1 - np.clip(end / .13, 0, 1) ** 1.5); rd = np.clip((np.abs(x) - e0 + .08) / .08, 0, 1); z = z - .035 * rd ** 2; fold = np.sin(y * 15 + 2.2 * np.sin(y * 4 + s)) * .6 + np.sin(y * 27 + 2) * .3; x = x + np.sign(s) * (.012 + fold * .034 * np.clip(over / .25, 0, 1) + .02 * np.clip(over / .1, 0, 1)); z = z - over - end * 2.1 * (over <= 0)
        p = np.stack([x, y, 0 * x], -1); q = np.stack([x, y + 1.3 * np.abs(x), 0 * x], -1); cr_ = (1 - np.minimum(1, np.abs(noise(p * V(1, 1, 1), 5.5, 3) + .35 * noise(p, 12, 5)) * 2.4)) ** 2; ten = np.sin(np.arctan2(y + .50, x - .13) * 9 + 1) * .010 * np.exp(-((np.hypot(x - .13, y + .5) - .22) / .14) ** 2); z = z + (.016 * cr_ + ten) * (over <= 0); return np.stack([x, y, z], -1)
    wool = np.array((.53, .51, .45)); st = lambda y: np.maximum(np.exp(-((y + 1.18) / .050) ** 6), np.exp(-((y + 1.01) / .022) ** 6)); br = lambda P: np.clip(.62 + (P[..., 2] - mt) * 1.6, .55, 1.08)
    def btint(a, b, P): y = P[..., 1]; k = (1 - .35 * np.clip(noise(P, 2.2, 4) + .1, 0, 1) - .15 * np.clip(noise(P, 7, 9), 0, 1)); dn = np.clip(.5 + .5 * np.sin(y * 15 + 2.2 * np.sin(y * 4 + (a - .5) * 2)), 0, 1); ov = np.clip(np.abs(a - .5) * 2 * (e0 + .4) - e0, 0, 1) > 0; return (wool * (k * br(P) * np.where(ov, .62 + .45 * dn, 1))[..., None]) * (1 - st(y)[..., None]) + st(y)[..., None] * V(.33, .14, .14) * k[..., None]
    sheet(c, blanket, 31, 24, ['bed', 'hip', 'belly'], 'cloth', btint, own=.55)
    def turnback(a, b):   # linen folded back over the edge of the blanket
        s = (a - .5) * 2; ss = np.abs(s) * (e0 + .30 + .03 * np.sin(s * 3)); over = np.clip(ss - e0, 0, 9); x = np.sign(s) * np.minimum(ss, e0 + .02); y = .46 + .44 * b + .025 * np.sin(s * 5); z = mt + .045 + body(x, y) + .022 * np.sin(np.clip(b * 1.15, 0, 1) * PI) - over + .008 * np.sin(x * 21 + y * 9) + .006 * np.sin(x * 37 + 2); x = x + np.sign(s) * over * .16; return np.stack([x, y, z], -1)
    sheet(c, turnback, 27, 5, ['bed', 'belly'], 'cloth', lambda a, b, P: np.ones(P.shape) * V(.66, .63, .55) * (1 - .3 * np.clip(noise(P, 3, 7) + .1, 0, 1))[..., None] * br(P)[..., None], own=.55)
    # pillow with a face that presses from inside
    C_ = V(0, 1.12, mt + .315); R = rotm((50, 0, 0)); sq = lambda a: np.sign(a) * np.abs(a) ** .8; fx, fz = .175, .225
    def face(x, z):
        x, z = x / fx, z / fz; b = lambda px, pz, rx, rz: np.exp(-((x - px) / rx) ** 2 - ((z - pz) / rz) ** 2); return .075 * np.exp(-(np.abs(x / 1.05) ** 3 + np.abs(z / 1.12) ** 3)) + .020 * (b(.42, .30, .36, .16) + b(-.42, .30, .36, .16)) + .042 * b(0, -.06, .15, .26) + .014 * b(0, .18, .12, .25) - .050 * (b(.42, .06, .25, .17) + b(-.42, .06, .25, .17)) + .018 * (b(.62, -.22, .22, .18) + b(-.62, -.22, .22, .18)) - .052 * b(.02, -.60, .26, .17) + .016 * b(0, -.92, .3, .12)
    def pil(a, b, sg=1): x, z = (a - .5) * 2, (b - .5) * 2; e = np.clip(1 - np.abs(x) ** 3.5, 0, 1) ** .5 * np.clip(1 - np.abs(z) ** 3.5, 0, 1) ** .5; px = x * .53 * (1 - .07 * (1 - z * z)) ; pz = z * .345 * (1 - .07 * (1 - x * x)); rad = np.sin(np.arctan2(z * 1.2, x) * 13 + 1) * .010 * np.clip(np.hypot(x, z) - .45, 0, 1) * e * 2; t_ = e * (.135 + .0) + (face(px + .01, pz) + rad if sg > 0 else 0); return C_ + np.stack([px, pz, t_ * sg], -1) @ rotm((40, 0, 0)).T
    def ptint(a, b, P): x, z = (a - .5) * 2 * .53, (b - .5) * 2 * .345; f = face(x, z); k = np.clip(.40 + f * 7.2, .16, 1.08); st_ = np.exp(-((x - .02) / .09) ** 2 - ((z + .135) / .05) ** 2); base = np.ones(P.shape) * V(.70, .67, .58) * (1 - .22 * np.clip(noise(P, 4, 7), 0, 1))[..., None]; near_ = np.exp(-(np.abs(x / (fx * 1.5)) ** 4 + np.abs(z / (fz * 1.5)) ** 4)); return base * (1 + (k - 1) * near_)[..., None] * (1 - st_[..., None] * V(.15, .24, .38))
    sheet(c, pil, 24, 21, 'pillow', 'cloth', ptint, own=.8); sheet(c, lambda a, b: pil(a, b, -1), 7, 5, 'pillow', 'cloth', (.5, .47, .4), flip=True); ed = [pil(np.array(a), np.array(b)) for a, b in [(i / 8, 0) for i in range(8)] + [(1, i / 5) for i in range(5)] + [(1 - i / 8, 1) for i in range(8)] + [(0, 1 - i / 5) for i in range(6)]]; rope(c, ed, .011, 'pillow', 'cloth', (.52, .49, .42), 4, 27)
    # an arm that slid out
    q = c.part('arm', 'skin', .0115, 1., k=.03); c.bone('arm', (-W_, .10, Z - .1), (-W_ - .10, .02, .62), 'bed'); c.bone('hand', (-W_ - .10, .02, .62), (-W_ - .10, -.02, .35), 'arm'); sk = (.50, .48, .44); q.chain([V(-W_ + .10, .12, Z - .09), V(-W_ - .005, .10, Z - .17), V(-W_ - .07, .06, .84), V(-W_ - .10, .02, .60)], [.055, .055, .046, .034], 'arm', tint=sk); handy(q, V(-W_ - .10, .02, .60), V(.02, -.16, -1), V(0, -1, 0), V(1, 0, 0), .33, 'hand', tint=sk, long=1.45, fat=.86, curl=(10, 20, 16), nails=(.30, .26, .21))
    br_ = lambda p: max(0., S_(p, 1)) ; B = lambda p, k=1.: {'belly': ((0, 0, 0), (0, 0, .022 * k * S_(p, 2))), 'hip': ((0, 0, 0), (0, 0, .006 * S_(p, 2, -.1))), 'pillow': ((2.2 * k * S_(p, 2, -.06), 0, 1.5 * S_(p)), (0, -.020 * k * S_(p, 2, -.06), .018 * k * S_(p, 2, -.06)))}
    c.anim('idle', 6, lambda p: {**B(p), 'bed': (.5 * S_(p), .7 * S_(p, 1, .2), 0), 'arm': (1.5 * S_(p), 0, 0), 'hand': (5 * S_(p, 1, .2) - 16 * twitch(p, .55, .04), 0, 0)}, add=False)
    def mv(p):
        o = {**B(p), 'bed': ((1.2 * S_(p, 2), 1.8 * S_(p), 1.2 * S_(p, 1, .2)), (0, 0, .016 * S_(p, 2, .1))), 'arm': (7 * S_(p, 1, .3), 0, 0), 'hand': (9 * S_(p, 1, .15), 0, 0), 'hip': (0, 1.5 * S_(p), 0)}
        for n, a in (('fL', .25), ('fR', .75), ('hL', .0), ('hR', .5)): l = max(0, S_(p, 1, a + .25)); o[n + '0'] = (-15 * S_(p, 1, a) - 8 * l, 0, 0); o[n + '1'] = (26 * l, 0, 0); o[n + '2'] = (-24 * l + 9 * S_(p, 1, a), 0, 0)
        return o
    c.anim('move', 1.9, mv, add=False)
    c.anim('near', 5, lambda p: {**B(p, 1 + .8 * hold(p)), 'bed': ((3.0 * hold(p), 0, 0), (0, 0, -.02 * hold(p))), 'pillow': ((15 * hold(p) + 1.5 * S_(p, 4), 5 * hold(p), -9 * hold(p)), (0, -.05 * hold(p), .05 * hold(p))), 'belly': ((0, 0, 0), (0, 0, .07 * hold(p) + .02 * S_(p, 3))), 'hip': ((0, 0, 0), (0, 0, .03 * hold(p))), 'arm': (0, 9 * hold(p), 0), 'hand': (-20 * hold(p), 0, 0), 'fL0': (-3 * hold(p), 0, 0), 'fR0': (-3 * hold(p), 0, 0)}, add=False)
    c.dirt = .42; return fin(c)

# ---------- 20 The Lost Guest ----------
def case(c, top, yaw, half, bone, col, strapc, labels, lean=0.):
    """Old fibre suitcase hanging from its handle at `top` (middle of the grip). Labels = [(x, z, w, h, turn, colour)] on the broad side."""
    L, D, H = half; R = rotm((lean, 0, yaw)); O = np.asarray(top) + R @ V(0, 0, -H - .075); P = lambda x, y, z: O + R @ V(x, y, z); e = (lean, 0, yaw); brs = (.58, .45, .24)
    bx(c, O, (D, L, H), bone, e, 'leather', col, .022); bx(c, P(0, 0, 0), (D + .004, L + .004, .008), bone, e, 'metal', (.22, .19, .15), .002, ao=False) if 0 else None
    bx(c, P(D * .28, 0, 0), (.005, L + .006, H + .006), bone, e, 'metal', (.20, .17, .14), .001, ao=False)
    for y in (-1, 1):
        for z in (-1, 1): bx(c, P(0, y * (L - .050), z * (H - .050)), (D + .010, .060, .060), bone, e, 'leather', np.array(col) * .55, .014, ao=False)
        bx(c, P(0, y * L * .52, 0), (D + .012, .026, H + .012), bone, e, 'leather', strapc, .006, ao=False); bx(c, P(-D - .016, y * L * .52, H * .35), (.006, .036, .030), bone, e, 'metal', brs, .002, ao=False); bx(c, P(D + .016, y * L * .52, H * .35), (.006, .036, .030), bone, e, 'metal', brs, .002, ao=False); bx(c, P(D * .28, y * L * .28, H + .006), (.030, .034, .010), bone, e, 'metal', brs, .003, ao=False); bx(c, P(0, y * .115, H + .012), (.018, .024, .016), bone, e, 'metal', brs, .004, ao=False)
    rope(c, [P(0, -.115, H + .015), P(0, -.100, H + .062), P(0, 0, H + .078), P(0, .100, H + .062), P(0, .115, H + .015)], [.013, .018, .022, .018, .013], bone, 'leather', np.array(strapc) * .8, 7, 9)
    for sd in (-1, 1):
        for x, z, w, h, t, k in labels: bx(c, P(sd * (D + .0035), x, z), (.003, w, h), bone, tuple(np.degrees(np.array(Matrix(R @ rotm((t, 0, 0))).to_euler()))), 'cloth', k, .001, ao=False)
    for x, z, w, h, t, k in labels[:1]: bx(c, P(0, -L - .005, .02), (.060, .003, .075), bone, tuple(np.degrees(np.array(Matrix(R @ rotm((0, 7, 0))).to_euler()))), 'cloth', k, .001, ao=False); bx(c, P(0, -L - .009, .045), (.040, .002, .012), bone, e, 'cloth', np.array(k) * .35, .001, ao=False)
    return P
def the_lost_guest():
    c = Creature('rooms-the-lost-guest', 3.3, 7000, seed=43, near='lean'); J = biped(c, 2.98, hunch=17, shoulder=.93, neck=1.1, spread=4, elbow=5, knee=3, asym=.07); u = J['u']; n, h, hp, ch = J['neck'], J['head'], J['hips'], J['chest']; coat, lin = (.42, .31, .21), (.27, .20, .14)
    for s, x in (('L', 1), ('R', -1)):   # feet point away from you
        t = J['thigh.' + s]; pose(c, J, {'shin.' + s: V(x * .105 * u, .055 * u, .47 * u), 'foot.' + s: V(x * .115 * u, -.045 * u + .05 * (x > 0), .085 * u), 'toe.' + s: V(x * .150 * u, .105 * u + .05 * (x > 0), .02 * u)}); a = J['arm.' + s]; gr = V(x * (.50 + .03 * (x > 0)), -.10 - .04 * x, .735 - .06 * (x < 0)); wr = gr + V(-x * .012, .03, .135); el = lerp(a, wr, .50) + V(x * .05, .05, 0); pose(c, J, {'fore.' + s: el, 'hand.' + s: wr, 'palm.' + s: gr}); J['grip.' + s] = gr
        for i in range(5): c.order.remove(f'f{i}.{s}'); del c.bones[f'f{i}.{s}']
        c.bone('case.' + s, gr, gr - V(0, 0, .3), 'hand.' + s)
    c.lod = .36; q = c.part('flesh', 'skin', .0105, 1., k=.03); sk = (.52, .49, .45)
    # overcoat, double breasted, sagging
    op = lambda t: (-PI / 2 + np.interp(t, [0, .2, .45, .62, 1], [.62, .30, .02, .02, .34]), 1.5 * PI - np.interp(t, [0, .2, .45, .62, 1], [.62, .30, .02, .02, .05])); tr = trunk(J, 1.04, .05)[:-1]
    fo = lambda a, t, p: drape(10, .070, .50, .7)(a, t, p) + .009 * np.sin(p[..., 2] * 17 + 2.5 * np.sin(a)) * np.clip(t * 4, 0, 1) + .006 * np.sin(a * 9 + t * 11)
    at = loft(c, tr + [(0, hp[1], hp[2] - .03 * u, .182 * u, .150 * u), (.01, -.005, lerp(hp, (0, 0, .62), .5)[2], .205 * u, .180 * u), (.02, .0, .60, .232 * u, .210 * u)], ['hips', 'spine', 'chest', 'neck', 'thigh.L', 'thigh.R'], 72, 34, fo, worn(coat), ang=op, hem=.012, own=.45, jag=lambda a: .035 * np.sin(a * 3 + 1) + .02 * np.sin(a * 11))
    rope(c, [at(op(t)[0], t, .008) for t in np.linspace(.30, 1, 11)], .013, ['chest', 'spine', 'hips', 'thigh.L', 'thigh.R'], tint=np.array(coat) * .7, n=5, nv=20)
    for x in (1, -1):   # wide lapels, turned up collar
        E = lambda a, b, x=x: np.stack([at(-PI / 2 + x * (op(.05 + .40 * j)[0] + PI / 2 + i * .60 * math.sin(min(1, .30 + j * .9) * PI) ** .6), .05 + .40 * j, .018 + .022 * math.sin(i * PI)) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3); sheet(c, E, 7, 12, ['chest', 'spine', 'neck'], tint=lambda a, b, P: np.ones(P.shape) * np.array(coat) * (.72 + .2 * a)[..., None], flip=x > 0)
        for i, t in enumerate((.46, .545, .63)): w_ = .30 - .02 * i; p = at(-PI / 2 + x * w_, t, .010); b = 'spine' if t < .5 else 'hips'; lathe(c, p, p + unit(V(x * .35, -1, .05)) * .016, [(0, .030), (.7, .030), (1, .022), (1, .004)], b, 'leather', (.17, .12, .09), 8, own=.4, ao=False)
        sheet(c, lambda a, b, x=x: np.stack([at(-PI / 2 + x * (.62 + .62 * i), .655 + .052 * j - .012 * i, .020 + .006 * j) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3), 6, 3, ['hips'], tint=np.array(coat) * .72, flip=x > 0)
    cz = n[2] + .03 * u; K = lambda a, b: np.stack([np.cos(a * 2 * PI * .86 - PI / 2 + .44) * (.118 + .048 * b + .008 * np.sin(a * 17)) * u, n[1] - .018 * u + np.sin(a * 2 * PI * .86 - PI / 2 + .44) * (.112 + .050 * b) * u - .03 * u * b, cz - .035 * u + (.135 + .035 * np.sin(a * PI)) * u * b - .03 * u * b * np.cos((a - .5) * 2 * PI) ** 2], -1); sheet(c, K, 27, 5, ['neck', 'chest'], tint=lambda a, b, P: np.ones(P.shape) * np.array(coat) * (.66 + .30 * b)[..., None], th=.022, flip=True)
    # shirt collar and tie with nobody in them
    lathe(c, n + V(0, -.02, .03) * u, n + V(0, -.040, .110) * u, [(0, .074 * u), (.5, .070 * u), (1, .072 * u), (1, .060 * u), (.3, .058 * u)], 'neck', 'cloth', (.62, .59, .50), 16, own=.6, ao=False); kt = n + V(0, -.100, .040) * u; loft(c, [(*(kt + V(0, 0, .022) * u), .022 * u, .014 * u), (*(kt + V(0, -.006, -.010) * u), .014 * u, .012 * u), (*(kt + V(0, -.018, -.07) * u), .024 * u, .007 * u), (*(kt + V(.004, -.030, -.20) * u), .030 * u, .006 * u)], ['neck', 'chest'], 12, 8, None, (.34, .12, .12))
    v = c.part('void', 'black', .022, .30, k=.05); hc = lerp(h, J['top'], .42) + V(0, -.018, 0) * u; v.ell(hc, V(.082, .094, .100) * u, 'head', tint=(.014, .012, .012)); v.cap(n, hc, .056 * u, .060 * u, 'neck', tint=(.014, .012, .012))
    # felt hat with a ribbon; the bow is on the wrong side
    T = rotm((15, 5, 3)); hr = .096 * u; A0 = hc + V(0, -.006, .050) * u; H = lambda x, y, z: A0 + T @ (V(x, y, z) * hr)
    def hat(a, b):
        th = a * 2 * PI; i = b * 8; r = np.interp(i, np.arange(9), [1.72, 1.74, 1.30, 1.02, .98, .90, .80, .52, .01]); z = np.interp(i, np.arange(9), [-.06, -.02, -.02, .05, .45, .95, 1.22, 1.20, 1.06]); br = np.clip((r - 1.02) / .7, 0, 1); z = z + br * (.10 * np.cos(2 * th) - .16 * np.clip(-np.sin(th), 0, 1) + .03 * np.sin(5 * th)); pin = np.exp(-((z - 1.1) / .28) ** 2) * (1 - br) * np.clip(r, 0, 1); x = np.cos(th) * r * .92 * (1 - .22 * pin * np.clip(-np.sin(th), 0, 1)); y = np.sin(th) * r * 1.08; z = z + .10 * pin * np.abs(np.cos(th)) - .16 * np.exp(-(x / .25) ** 2) * np.clip(1.3 - r, 0, 1) * (z > 1); return A0 + np.stack([x, y, z], -1) * hr @ T.T
    sheet(c, hat, 29, 17, 'head', tint=lambda a, b, P: np.ones(P.shape) * V(.33, .26, .19) * (1 - .35 * np.clip(noise(P, 5, 3) + .1, 0, 1))[..., None] * np.interp(b, [0, .12, .34, .42, 1], [.75, 1, .9, 1, 1])[..., None], part='hat', flip=False); sheet(c, lambda a, b: A0 + np.stack([np.cos(a * 2 * PI) * 1.74 * .92 * (1 - .6 * b), np.sin(a * 2 * PI) * 1.74 * 1.08 * (1 - .6 * b), -.07 + .10 * np.cos(4 * PI * a) * (1 - b) - .16 * np.clip(-np.sin(a * 2 * PI), 0, 1) * (1 - b) + .03 * np.sin(10 * PI * a) * (1 - b)], -1) * hr @ T.T, 29, 3, 'head', tint=(.10, .08, .07), flip=True)
    rope(c, [H(math.cos(a) * .95, math.sin(a) * 1.12, .16) for a in np.linspace(0, 6.283, 17)], .028, 'head', tint=(.13, .10, .09), n=5, nv=18); [bx(c, H(x * .12, -1.16, .17), V(.11, .03, .09) * hr, 'head', (15, 5, 3 + x * 14), 'cloth', (.14, .11, .10), .002, ao=False) for x in (-1, 1)]
    # arms pulled long: the sleeve stops, the wrist goes on
    for s, x in (('L', 1), ('R', -1)):
        a, f, w, gr = J['arm.' + s], J['fore.' + s], J['hand.' + s], J['grip.' + s]; k = lambda p, r: (*p, r * u, r * u); e = lerp(f, w, .40); loft(c, [k(lerp(J['clav.' + s], a, .30) + V(0, .008, -.030) * u, .060), k(a + V(-.012 * x, .004, -.010) * u, .068), k(lerp(a, f, .35), .061), k(lerp(a, f, .75), .054), k(f, .052), k(lerp(f, e, .6), .052), k(e, .054)], ['clav.' + s, 'arm.' + s, 'fore.' + s], 20, 36, crumple(.020, (.45, .72, .93), .12, 40), worn(coat), tilt=True, hem=.012); loft(c, [k(lerp(f, w, .30), .056), k(lerp(f, w, .36), .057), k(lerp(f, w, .41), .058)], 'fore.' + s, 20, 4, None, np.array(coat) * .68, tilt=True, hem=.010)
        loft(c, [k(lerp(f, w, .38), .040), k(lerp(f, w, .46), .040), k(lerp(f, w, .50), .041)], 'fore.' + s, 16, 4, None, (.60, .57, .48), tilt=True, hem=.006); q.chain([lerp(f, w, .36), lerp(f, w, .62), lerp(f, w, .85), w], np.array([.033, .030, .024, .022]) * u, 'fore.' + s, tint=sk); yw = (-26 if x > 0 else 24); ax = rotm((0, 0, yw)) @ V(0, 1, 0)
        handy(q, w, gr - w + V(0, 0, 0), ax, V(-x, 0, 0), .34, 'hand.' + s, tint=sk, long=1.15, fat=.95, curl=(50, 78, 60), spread=1, nails=(.33, .28, .22), tcurl=30)
    cream, teal, red = (.62, .57, .44), (.22, .34, .32), (.46, .17, .13)
    case(c, J['grip.L'] - V(0, 0, .035), -26, (.46, .155, .285), 'case.L', (.36, .25, .17), (.22, .14, .09), [(.10, .06, .085, .060, 8, cream), (-.20, -.10, .060, .075, -12, teal), (.28, -.12, .050, .050, 20, red)]); case(c, J['grip.R'] - V(0, 0, .035), 24, (.40, .145, .255), 'case.R', (.30, .29, .22), (.20, .15, .10), [(-.06, .03, .095, .055, -9, teal), (.20, -.08, .055, .070, 14, cream)], lean=0)
    # hotel key with a brass number plate on the left case
    g0 = J['grip.L'] + rotm((0, 0, -26)) @ V(0, -.13, -.06); rope(c, [g0, g0 + V(.0, -.05, -.05), g0 + V(-.0, -.07, -.16)], .006, 'case.L', 'cloth', (.5, .44, .33), 4, 5); kp = g0 + V(0, -.355, -.10) * 0 + V(0, -.075, -.215); lathe(c, kp + V(0, .007, 0), kp - V(0, .007, 0), [(0, 0), (0, .058), (1, .058), (1, .048), (.8, .046), (.8, 0)], 'case.L', 'metal', (.66, .50, .25), 16, ao=False); rope(c, [kp + V(.014 * math.cos(a) * 1.0, -.010, .012 + .016 * math.sin(a)) for a in np.linspace(0, 6.283, 9)] + [kp + V(.012, -.010, -.014), kp + V(-.004, -.010, -.032)], .0045, 'case.L', 'black', (.03, .03, .03), 4, 15)
    sh = c.part('shoes', 'leather', .0125, 1., k=.03)
    for s in 'LR': legging(c, J, s, (.086, .074, .064, .060, .066), (.25, .24, .23), 18, 22, .012, .80); lace(sh, J['foot.' + s], J['toe.' + s], u, 'foot.' + s, 'shin.' + s, (.30, .19, .12), J['shin.' + s], sock=(.30, .27, .22))
    def still(o, p, k=0.):   # the cases stay upright and heavy
        for s, x in (('L', 1), ('R', -1)): a = 2.2 * S_(p, 1, .25 * x) * k; o['clav.' + s] = (0, 0, 0); o['arm.' + s] = (a, 0, 0); o['fore.' + s] = (-a * .6, 0, 0); o['hand.' + s] = (0, 0, 0); o['case.' + s] = (-2.0 * a * .4, 2.5 * S_(p, 1, .1 * x) * k, 0)
        return o
    c.anim('idle', 6, lambda p: still({**kit._bi(c, p), 'head': (3 * S_(p), 0, 16 * hold(p, .2, .35) - 18 * hold(p, .55, .8))}, p, .3), add=False); c.J['step'] = 2.0; c.anim('move', 2.0, lambda p: still({k: (tuple(np.array(v) * .8) if np.ndim(v[0]) == 0 else v) for k, v in backlegs(kit._bm(c, p)).items()}, p, 1), add=False); c.anim('near', 5, lambda p: still({**kit._bn(c, p), 'neck': (5 * hold(p), 0, 0), 'head': (-7 * hold(p) + 2 * S_(p, 2) * hold(p), 15 * hold(p), 0), 'spine': (4 * hold(p), 0, 0), 'chest': (3 * hold(p), 0, 0)}, p, .4), add=False)
    c.dirt = .40; return fin(c, mats=None)

# ---------- 21 The Night Porter ----------
def the_night_porter():
    c = Creature('rooms-the-night-porter', 4.7, 10000, seed=44, near='lean'); J = biped(c, 4.32, arm=1.16, leg=1.10, hunch=34, shoulder=.94, neck=1.15, head=.9, finger=1.5, spread=7, elbow=14, knee=3, asym=.05, step=2.2); u = J['u']; n, h, hp, ch = J['neck'], J['head'], J['hips'], J['chest']; red, dk, gold = (.46, .13, .13), (.16, .09, .09), (.70, .53, .25)
    for s, x in (('L', 1), ('R', -1)): pose(c, J, {'shin.' + s: V(x * .108 * u, .075 * u, .54 * u), 'foot.' + s: V(x * .105 * u, -.050 * u + .06 * (x < 0), .085 * u), 'toe.' + s: V(x * .135 * u, .100 * u + .06 * (x < 0), .02 * u)})
    al, ar = J['arm.L'], J['arm.R']; wl = al + V(.10, -.36, -.30) * u; wr = ar + V(-.06, -.03, -.645) * u; pose(c, J, {'fore.L': al + V(.10, -.02, -.325) * u, 'hand.L': wl, 'palm.L': wl + V(0, -.1, 0) * u, 'fore.R': ar + V(-.065, .05, -.325) * u, 'hand.R': wr, 'palm.R': wr - V(0, 0, .1) * u}); c.lod = .62
    # jacket: two rows of buttons, braid, stand collar
    T0 = trunk(J, .97, .07); T0[-1] = (*T0[-1][:3], .178 * u, .142 * u); at = loft(c, T0, ['hips', 'spine', 'chest', 'neck'], 60, 30, lambda a, t, p: .011 * np.sin(t * 40 + 2.5 * np.sin(a * 2)) * np.exp(-((t - .78) / .2) ** 2) + .007 * np.sin(a * 11 + t * 6) + .008 * np.sin(t * 23 + 3 * np.sin(a)), worn(red, 1.9, .42), hem=.014)
    rope(c, [at(a, .995, .008) for a in np.linspace(0, 6.283, 30)], .014, 'hips', 'metal', gold, 4, 40); edge = lambda t: -PI / 2 + .07; rope(c, [at(edge(t), t, .006) for t in np.linspace(.06, 1, 12)], .010, ['chest', 'spine', 'hips'], tint=np.array(red) * .55, n=4, nv=22)
    bt = np.linspace(.14, .90, 8)
    for i, t in enumerate(bt):
        b = 'chest' if t < .5 else 'spine' if t < .8 else 'hips'; w_ = np.interp(t, [.1, .5, .9], [.62, .50, .36])
        for x in (1, -1): p = at(-PI / 2 + x * w_, t, .004); q_ = at(-PI / 2 + x * w_, t, .05); ax = unit(q_ - p); lathe(c, p, p + ax * .030, [(0, .034), (.45, .036), (.8, .025), (1, .0)], b, 'metal', np.array(gold) * c.rng.uniform(.7, 1.1), 9, own=.5, ao=False)
        for dt in (-.010, .010): rope(c, [at(-PI / 2 + a, t + dt + .008 * math.sin(a * 5), .008) for a in np.linspace(-w_ + .07, w_ - .07, 7)], .0075, b, 'metal', np.array(gold) * .72, 3, 9)
    fw = unit(h - n); S0 = n - fw * .01 * u; loft(c, [(*(n + V(0, -.040, .085) * u), .062 * u, .068 * u), (*(n + V(0, -.012, .035) * u), .068 * u, .076 * u), (*(n + V(0, .004, -.012) * u), .084 * u, .088 * u)], ['neck', 'chest'], 26, 6, lambda a, t, p: .004 * np.sin(a * 7), np.array(red) * .85, hem=.008)
    rope(c, [n + V(math.cos(a) * .065, -.041 + math.sin(a) * .071, .083) * u for a in np.linspace(0, 6.283, 17)], .012, 'neck', 'metal', gold, 4, 22)
    for s, x in (('L', 1), ('R', -1)):
        a, f, w = J['arm.' + s], J['fore.' + s], J['hand.' + s]; sleeve(c, J, s, .88, 1.10, .93, worn(red, 1.9, .42), 20, 34, .013, dk, puff=1.10); d = unit(w - f); X_ = unit(np.cross(d, V(0, 1, .02))); Y_ = np.cross(d, X_)
        for k in (.095, .125): e = f + (w - f) * (.93) - d * k * u; rope(c, [e + (X_ * math.cos(t) + Y_ * math.sin(t)) * .0485 * u for t in np.linspace(0, 6.283, 13)], .009, 'fore.' + s, 'metal', gold, 4, 14)
        e = a + V(-x * .016, .004, .036) * u; bx(c, e, V(.060, .046, .016) * u, 'clav.' + s, (8, x * 17, 0), 'cloth', dk, .012, ao=False); rope(c, [e + rotm((8, x * 17, 0)) @ V(p_, r_, .015) * u for p_, r_ in ((-.06, -.046), (.06, -.046), (.06, .046), (-.06, .046), (-.06, -.046))], .009, 'clav.' + s, 'metal', gold, 4, 9); N_ = 13; A = np.linspace(-PI / 2, PI / 2, N_)
        for t in A: p = e + rotm((8, x * 17, 0)) @ V(x * (.060 + .010 * math.cos(t)), math.sin(t) * .046, -.002) * u; rope(c, [p, p + V(x * .010, 0, -.045) * u], .0085, 'clav.' + s, 'metal', np.array(gold) * c.rng.uniform(.6, .95), 3, 2)
        legging(c, J, s, (.088, .074, .060, .056, .064), worn((.30, .15, .16), 2., .4), 20, 32, .013, .95); t_, k_, o_ = J['thigh.' + s], J['shin.' + s], J['foot.' + s]; side = lambda p, r: p + V(x * r, .004, 0) * u; rope(c, [side(t_, .090), side(lerp(t_, k_, .5), .0745), side(k_, .0625), side(lerp(k_, o_, .5), .058), side(lerp(k_, o_, .95), .064)], .013, ['hips', 'thigh.' + s, 'shin.' + s], 'metal', np.array(gold) * .7, 4, 14)
    sh = c.part('shoes', 'leather', .0165, .8, k=.03); [lace(sh, J['foot.' + s], J['toe.' + s], u, 'foot.' + s, 'shin.' + s, (.15, .12, .11), J['shin.' + s], long=1.15) for s in 'LR']
    gl = c.part('gloves', 'cloth', .0125, 1.45, k=.03); wh = (.74, .71, .63); GL = handy(gl, wl, V(-.06, -1, .10), V(1, -.05, .1), V(0, .15, 1), .245 * u, 'hand.L', [f'f{i}.L' for i in range(5)], wh, long=1.55, fat=.94, curl=(6, 16, 14), spread=8); GR = handy(gl, wr, V(-.02, -.10, -1), V(0, 1, 0), V(1, 0, 0), .245 * u, 'hand.R', [f'f{i}.R' for i in range(5)], wh, long=1.55, fat=.94, curl=(12, 18, 12), spread=4)
    for s, G, w in (('L', GL, wl), ('R', GR, wr)):
        for i, (a, b) in enumerate(G): c.bones[f'f{i}.{s}'].update(h=a, t=b)
        f = J['fore.' + s]; d = unit(w - f); gl.cap(w - d * .05 * u, w - d * .01 * u, .037 * u, .034 * u, 'hand.' + s, tint=wh, k=.02, d=('wrinkle', .004 * u, 8)); gl.cap(w - d * .058 * u, w - d * .052 * u, .040 * u, .040 * u, 'hand.' + s, tint=np.array(wh) * .8, k=.004)
    # the desk bell
    ax = unit(V(.05, -.42, 1)); B0 = h + V(0, -.02, .0) * u; rr = .170 * u; br = np.array((.66, .52, .28)); lathe(c, n + V(0, -.01, .03) * u, B0 + ax * .02, [(0, .040 * u), (.25, .030 * u), (.5, .036 * u), (.62, .026 * u), (.8, .034 * u), (1, .034 * u)], 'neck', 'metal', br * .55, 12)
    lathe(c, B0, B0 + ax * .16, [(0, 0), (0, rr * .92), (.10, rr * 1.02), (.30, rr * 1.04), (.42, rr * .99), (.55, rr * .93), (.66, rr * .55), (.72, rr * .22), (1, rr * .18)], 'head', 'metal', br * .62, 30, own=.25); D0 = B0 + ax * .125; HH = rr * 1.02
    prof = [(0, rr * .90), (.0, rr * 1.05), (.035, rr * 1.07), (.075, rr * 1.045), (.10, rr * .99)] + [(.10 + .84 * math.sin(a), rr * .985 * math.cos(a)) for a in np.linspace(.10, 1.36, 9)] + [(.945, rr * .20), (.965, rr * .18), (1.0, rr * .16), (1.0, 0)]; dome = lathe(c, D0, D0 + ax * HH, prof, 'head', 'metal', br, 36, own=.6); v = dome['v']; t = (v - D0) @ ax / HH; k = np.clip(noise(v, 3.2, 3) * 1.6 + .1, 0, 1)[:, None]; gr_ = np.clip(noise(v, 7, 8) * 2 - .2, 0, 1)[:, None] * np.clip(1 - t * 1.6, .15, 1)[:, None]; dome['col'] = dome['col'] * (1 - .55 * k) * (1 - gr_ * V(.45, .18, .25)); ring = np.exp(-((t - .30) / .012) ** 2) + np.exp(-((t - .345) / .008) ** 2); dome['col'] *= (1 - .6 * np.clip(ring, 0, 1))[:, None]
    lathe(c, B0 + ax * .105, B0 + ax * .135, [(0, rr * .93), (1, rr * .93)], 'head', 'black', (.01, .01, .01), 24, ao=False); tp = D0 + ax * HH; c.bone('ding', tp, tp + ax * .1, 'head'); lathe(c, tp - ax * .02, tp + ax * .125, [(0, .026 * u), (.55, .024 * u), (.55, .050 * u), (.72, .054 * u), (.90, .044 * u), (1, .018 * u), (1, 0)], 'ding', 'metal', br * 1.05, 16, own=.5, ao=False)
    dg = lambda p, *at_: ((0, 0, 0), tuple(-ax * .055 * sum(twitch(p, a, .022) for a in at_)))
    c.anim('idle', 6, lambda p: {**kit._bi(c, p), 'ding': dg(p, .62), 'head': (2 * S_(p) + 4 * twitch(p, .64, .03), 4 * S_(p, 1, .2) + 7 * twitch(p, .68, .05), 3 * S_(p, 1, .4)), 'fore.L': (2 * S_(p, 2), 0, 0)}, add=False)
    c.anim('move', 2.2, lambda p: {**{k: (tuple(np.array(v) * .85) if np.ndim(v[0]) == 0 else v) for k, v in backlegs(kit._bm(c, p)).items()}, 'arm.L': (-4 + 4 * S_(p, 2), 0, 0), 'fore.L': (3 * S_(p, 2, .2), 0, 0), 'head': (3 * S_(p, 2), 6 * S_(p), 0), 'ding': dg(p, .25, .75)}, add=False)
    c.anim('near', 5, lambda p: {**kit._bn(c, p), 'ding': dg(p, .30, .42), 'head': (11 * hold(p) + 5 * twitch(p, .32, .03) + 5 * twitch(p, .44, .03), 15 * hold(p), 0), 'arm.L': (-9 * hold(p), 0, 0), 'fore.L': (-7 * hold(p), 0, 0), 'hand.L': (6 * hold(p), 0, 0), **{f'f{i}.L': (26 * hold(p, .45 + .05 * i, .72) * (i > 0), 0, 0) for i in range(5)}}, add=False)
    c.dirt = .38; return fin(c)

# ---------- 22 Back-to-Back ----------
def back_to_back():
    c = Creature('rooms-back-to-back', 3.9, 10000, seed=45); c.kind = 'thing'; yaw = 62; R0 = rotm((0, 0, yaw)); R1 = rotm((0, 0, yaw + 180)); lin = [(.62, .59, .50), (.52, .54, .51)]; Js = []
    hp0 = None
    for k, (R, H, hu, sd) in enumerate(((R0, 3.86, 25, 5), (R1, 3.72, 31, 9))):
        t = Creature('tmp', 3.9, seed=sd); J = biped(t, H, arm=1.14, leg=1.06, hunch=hu, shoulder=.84, neck=1.35, head=.98, finger=1.3, spread=7, elbow=16, knee=5, asym=.06); u = J['u']
        # the spine is shared: each leans away from it only above the shoulders
        sh = V(0, -.092 * u, 0); nw = {b: v + sh for b, v in J.items() if isinstance(v, np.ndarray) and v.shape == (3,)}; nw['top'] = nw['head'] + rotm(((34, 46)[k], 0, 0)) @ (nw['top'] - nw['head']); nw['head'] = nw['head'] + V(0, -.02, -.01) * u; pose(t, J, nw)
        if k == 0:
            reach(t, J, 'L', J['arm.L'] + V(.10, -.03, -.31) * u, J['arm.L'] + V(.12, -.17, -.57) * u, (.05, -.55, -1), .25, .05); reach(t, J, 'R', J['arm.R'] + V(-.10, .02, -.315) * u, J['arm.R'] + V(-.09, -.06, -.61) * u, (-.02, -.20, -1), .18, .04)
        else:
            reach(t, J, 'L', J['arm.L'] + V(.16, .02, -.28) * u, J['arm.L'] + V(.25, -.06, -.55) * u, (.15, -.25, -1), .12, .06); reach(t, J, 'R', J['arm.R'] + V(-.09, .0, -.32) * u, J['arm.R'] + V(-.10, -.05, -.62) * u, (-.02, -.15, -1), .2, .03)
            for s, x in (('L', 1), ('R', -1)): pose(t, J, {'shin.' + s: J['shin.' + s] + V(0, -.05, .03) * u, 'foot.' + s: J['foot.' + s] + V(0, .06 if x > 0 else -.02, .035) * u, 'toe.' + s: J['toe.' + s] + V(0, .07 if x > 0 else 0, .0) * u})
        pal = (.62, .58, .53) if k == 0 else (.55, .55, .53); m = human(t, 'male', thin=.60, tint=pal, tris=1900 if k == 0 else 1700, keep=('head', 'neck', 'hand', 'fore', 'shin', 'foot'), face='gaunt', mouth=.10 if k == 0 else .45, jaw=.25 + .2 * k, eyetint=(.6, .58, .5)); q = loc(J, m['v']); fr = q[:, 1] > -.06
        ey = sum(np.exp(-((q[:, 0] - x * .032) / .021) ** 2 - ((q[:, 2] - .066) / .017) ** 2) for x in (1, -1)) * fr; m['col'] *= 1 - .55 * ey[:, None] * V(.9, 1, .95); J['P'] = lambda p, R=R: np.asarray(p) @ R.T; pre = 'ab'[k]; par = {'hips': 'root', 'spine': 'hips', 'chest': 'spine'}
        for b in t.order:
            kk, _, s = b.partition('.'); P = J['P']
            if kk in ('hips', 'spine', 'chest') and k == 0: c.bone(b, P(J[b]) * V(0, 0, 1), P(J[NEXT_(kk)]) * V(0, 0, 1), par[kk])
            elif kk in ('neck', 'head', 'arm', 'fore', 'hand', 'thigh', 'shin', 'foot'): nm = pre + b if not (k == 0 and kk == 'head') else 'head'; pa = {'neck': 'chest', 'head': pre + 'neck', 'arm': 'chest', 'fore': pre + 'arm.' + s, 'hand': pre + 'fore.' + s, 'thigh': 'hips', 'shin': pre + 'thigh.' + s, 'foot': pre + 'shin.' + s}[kk]; c.bone(nm, P(J[b]), P(J[NEXT_(kk) + ('.' + s if s else '')]), pa)
        def nm(b, k=k, pre=pre):
            kk, _, s = b.partition('.'); kk = 'hand' if kk[0] == 'f' and kk[1:].isdigit() else 'chest' if kk == 'clav' else kk; return kk if kk in ('hips', 'spine', 'chest') else 'head' if kk == 'head' and k == 0 else pre + kk + ('.' + s if s else '')
        ms = graft(c, t, J['P'], R, nm); J['m'] = ms[0]; J['R'] = R; J['nm'] = nm; Js.append(J)
    c.lod = .44
    # two night shirts, sewn together along the sides
    for k, J in enumerate(Js):
        u, n, ch, hp, P = J['u'], J['neck'], J['chest'], J['hips'], J['P']; pre = 'ab'[k]; col = lin[k]; Rk = J['R']; yb = .0; md = lerp(n, ch, .5)
        rows = [(0, n[1] + .004 * u, n[2] + .018 * u, .060 * u, .062 * u), (0, n[1] + .012 * u, n[2] - .022 * u, .115 * u, .092 * u), (0, md[1] + .02 * u, md[2], .172 * u, .128 * u), (0, ch[1] + .01 * u, ch[2], .172 * u, .135 * u), (0, hp[1] + .01 * u, hp[2] + .02 * u, .172 * u, .140 * u), (0, hp[1] + .0 * u, hp[2] - .20 * u, .190 * u, .165 * u), (0, hp[1] - .01 * u, (.335 + .05 * k) * u, .215 * u, .190 * u)]
        t_ = Creature('tmp', 3.9); t_.lod = c.lod; t_.bones = c.bones; t_.order = c.order; T_ = lambda A, t, p, col=col: worn(col, 2.2, .30, 4 + k)(A, t, p) * (1 - np.clip((t - .72) / .28, 0, 1) * .35 * np.clip(noise(p, 2.1, 12 + k) + .5, 0, 1))[..., None]
        fold = lambda a, t, p, k=k: drape(13, .085, .30, 1.3 * k, .7)(a, t, p) + .008 * np.sin(a * 15 + t * 7) * np.clip(t * 5, 0, 1) + .010 * np.sin(p[..., 2] * 9 + 3 * np.sin(a * 2)) * np.exp(-((t - .5) / .25) ** 2)
        at = loft(t_, rows, ['hips', 'spine', 'chest'], 62, 36, fold, T_, ang=(-PI - .18, .18), hem=.014, jag=lambda a, k=k: .05 * np.sin(a * 5 + k) + .025 * np.sin(a * 17))
        # placket, buttons, small collar
        rope(t_, [at(-PI / 2 + .05, t, .006) for t in np.linspace(.03, .44, 7)], .009, ['chest', 'spine'], tint=np.array(col) * .62, n=4, nv=11); [ball(t_, at(-PI / 2, .08 + .085 * i, .008), (.020, .010, .020), 'chest', 'porcelain', (.55, .52, .44), (4, 6)) for i in range(4 + k)]
        loft(t_, [(0, n[1] - .018 * u, n[2] + .050 * u, .062 * u, .066 * u), (0, n[1] - .004 * u, n[2] + .018 * u, .066 * u, .070 * u)], ['chest'], 22, 4, lambda a, t, p: .006 * np.sin(a * 6), np.array(col) * .86, ang=(-PI / 2 + .30, 1.5 * PI - .25), hem=.008)
        for s in 'LR':
            x = 1 if s == 'L' else -1; a, f, h_ = J['arm.' + s], J['fore.' + s], J['hand.' + s]; kk = lambda p, r: (*p, r * u, r * u); e = lerp(f, h_, .50 if (k, s) != (1, 'L') else .28); loft(t_, [kk(lerp(J['clav.' + s], a, .35) + V(0, .006, -.026) * u, .056), kk(a + V(0, .004, -.008) * u, .058), kk(lerp(a, f, .4), .060), kk(lerp(a, f, .8), .056), kk(f, .056), kk(lerp(f, e, .6), .062), kk(e, .068)], ['chest', f'{pre}arm.{s}', f'{pre}fore.{s}'], 20, 26, lambda a, t, p: crumple(.016, (.55, .78), .12, 40)(a, t, p) + .012 * np.sin(a * 6 + t * 5) * t, T_, tilt=True, hem=.010)
        # weights were measured in the turned pose, so turn first and measure again
        for m in t_.meshes:
            m['v'] = m['v'] @ Rk.T; m['n'] = m['n'] @ Rk.T; c.meshes.append(m)
        J['at'] = at
    for m in c.meshes:
        if m.get('part') == 'human' or m['mat'] == 'eye': continue
        pass
    # the cloth between them has grown shut; rough stitches on top
    A0, A1 = Js
    for x in (1, -1):
        def web(a, b, x=x): return np.stack([(lambda p, q, i, j: lerp(p, q, i) + A0['P'](V(x, 0, 0)) * (-.075 * math.sin(i * PI) + .022 * math.sin(j * 31 + i * 3) * math.sin(i * PI)))(A0['P'](A0['at'](-PI / 2 + x * 1.55, .05 + .93 * j, -.012)), A1['P'](A1['at'](-PI / 2 - x * 1.55, .05 + .93 * j, -.012)), i, j) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3)
        sheet(c, web, 5, 13, ['hips', 'spine', 'chest'], tint=(.42, .41, .36), flip=x < 0, own=.3)
    for x in (1, -1):
        for i in range(18):
            t = .08 + .050 * i; a = A0['P'](A0['at'](-PI / 2 + x * 1.50, t, .012)); b = A1['P'](A1['at'](-PI / 2 - x * 1.50, t + .034 * (-1) ** i, .012)); m = lerp(a, b, .5) - A0['P'](V(x, 0, 0)) * .030; rope(c, [a, m, b], .0085, 'chest' if t < .4 else 'spine' if t < .55 else 'hips', tint=(.24, .20, .17), n=3, nv=3)
    for J, k in ((A0, 0), (A1, 1)):   # thin hair
        m = J['m']; P = J['P']; Ri = J['R']; hq = lambda p, J=J, Ri=Ri: loc(J, p @ Ri); c.fur('card_hair', ['head' if k == 0 else 'bhead'], 95, (.075, .36), where=lambda p, hq=hq: (hq(p)[:, 1] < -.062) & (hq(p)[:, 2] > -.01) & (hq(p)[:, 2] < .17), tint=(.30, .27, .23) if k == 0 else (.42, .41, .38), droop=1.5, lift=.10, flow=P(V(0, .2, -1)), part='human')
    def walk(p):
        o = {'hips': (turn((1.5 * S_(p, 2), 3 * S_(p), 3 * S_(p)), R0), (0, 0, .020 * S_(p, 2, .1))), 'chest': turn((2, 0, -4 * S_(p)), R0), 'head': turn((3 * S_(p, 2), 0, 4 * S_(p)), R0), 'bhead': turn((8 * S_(p, 1, .1), 7 * S_(p, 2), 9 * S_(p, 1, .3)), R1), 'bneck': turn((4 * S_(p), 0, 0), R1)}
        for s, a in (('L', 0), ('R', .5)):
            o['athigh.' + s] = turn((-2 - 17 * S_(p, 1, a), 0, 0), R0); o['ashin.' + s] = turn((4 + 24 * max(0, S_(p, 1, a + .22)), 0, 0), R0); o['afoot.' + s] = turn((9 * S_(p, 1, a + .1), 0, 0), R0); o['aarm.' + s] = turn((9 * S_(p, 1, a), 0, 0), R0); o['afore.' + s] = turn((-6 + 5 * S_(p, 1, a), 0, 0), R0)
            l = max(0, S_(p, 1, a + .55)); o['bthigh.' + s] = turn((6 + 12 * S_(p, 1, a + .55), 0, 0), R1); o['bshin.' + s] = turn((10 + 14 * l, 0, 0), R1); o['bfoot.' + s] = turn((-12 * l, 0, 0), R1); o['barm.' + s] = turn((-6 + 8 * S_(p, 1, a + .2), 0, 0), R1); o['bfore.' + s] = turn((-8 - 6 * S_(p, 1, a), 0, 0), R1)
        return o
    def calm(p, h_=0.):
        o = {'hips': turn((0, .9 * S_(p), 0), R0), 'chest': turn((-1.2 * S_(p, 2), 0, .8 * S_(p)), R0), 'aneck': turn((1.5 * S_(p, 2, .1) - 12 * h_, 0, 0), R0), 'head': turn((-15 * h_ + 2 * S_(p), 10 * h_, 4 * S_(p, 1, .3) - 30 * h_), R0), 'bneck': turn((1.5 * S_(p, 2, .4) + 6 * h_, 0, 0), R1), 'bhead': turn((2 * S_(p, 1, .5) - 10 * twitch(p, .5, .05), 8 * twitch(p, .62, .05) - 12 * h_, 52 * h_), R1)}
        for s, x in (('L', 1), ('R', -1)): o['aarm.' + s] = turn((1.4 * S_(p, 1, .1 * x) - 8 * h_, 0, 0), R0); o['afore.' + s] = turn((-2 + 1.5 * S_(p) - 13 * h_, 0, 0), R0); o['barm.' + s] = turn((1.5 * S_(p, 1, .4), -5 * x * h_, 0), R1); o['bfore.' + s] = turn((-3 * S_(p, 1, .2) - 24 * h_, 0, 0), R1); o['ahand.' + s] = turn((5 * S_(p, 1, .3 * x), 0, 0), R0); o['bhand.' + s] = turn((-9 * twitch(p, .3, .05) - 14 * h_, 0, 0), R1)
        return o
    c.anim('idle', 6, lambda p: calm(p), add=False); c.anim('move', 2.1, walk, add=False); c.anim('near', 5, lambda p: calm(p, hold(p, .3, .8)), add=False); c.dirt = .40; return fin(c, mats={'porcelain': 'cloth'})
def NEXT_(k): return kit.NEXT[k]

# ---------- 23 Chandelier Widow ----------
def drops(c, P, size, bone, tint, flat=False, mat='ice', long=1.7, axis=None):
    """Cut glass drops hanging at the points P (their upper end)."""
    P = np.atleast_2d(P).astype('f8'); S = np.ones(len(P)) * size; v0 = np.array([(0, 0, 0), *[(math.cos(a) * .5, math.sin(a) * .5, -.95 * long * .62) for a in np.arange(5) * 1.2566], (0, 0, -long)]); f0 = np.array([(0, 1 + i, 1 + (i + 1) % 5) for i in range(5)] + [(6, 1 + (i + 1) % 5, 1 + i) for i in range(5)]); v = []; f = []; n = []; col = []; W = []; o = 0
    for i, p in enumerate(P):
        R = rotm((c.rng.normal(0, 4), c.rng.normal(0, 4), c.rng.uniform(0, 360))); q = v0 @ R.T * S[i] + p; cc = np.array(tint) * c.rng.uniform(.6, 1.15)
        if flat: a = q[f0]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-9; ce = a.mean(1) - q.mean(0); fl = (fn * ce).sum(1) < 0; a[fl] = a[fl][:, ::-1]; fn[fl] *= -1; v.append(a.reshape(-1, 3)); n.append(np.repeat(fn, 3, 0)); f.append(np.arange(30).reshape(-1, 3) + o); o += 30; col.append(np.repeat(cc[None] * c.rng.uniform(.65, 1.25, (10, 1)), 3, 0))
        else: v.append(q); nn = q - q.mean(0); nn /= np.linalg.norm(nn, axis=1)[:, None]; n.append(nn); f.append(f0 + o); o += 7; col.append(np.ones((7, 3)) * cc * np.array([.8, 1, 1.1, .9, 1, .85, 1.1])[:, None])
    m = c.mesh(np.concatenate(v), np.concatenate(f), bone if isinstance(bone, str) else bone, mat, np.concatenate(col), n=np.concatenate(n)); fn = np.cross(m['v'][m['f'][:, 1]] - m['v'][m['f'][:, 0]], m['v'][m['f'][:, 2]] - m['v'][m['f'][:, 0]]); fl = (fn * m['n'][m['f']].sum(1)).sum(1) < 0; m['f'][fl] = m['f'][fl][:, ::-1]; m['own'] = np.full(len(m['v']), .6); m['part'] = 'glass'; return m
def chandelier_widow():
    c = Creature('rooms-chandelier-widow', 3.7, 10000, seed=46); c.kind = 'spider'; g = c.rng; c.J = {'step': 1.3, 'n': 4, 'H': 2.2}; c.lod = .42; br, old = np.array((.60, .50, .31)), np.array((.34, .30, .22)); gls = (.92, .88, .74); Z = 1.62
    C0 = V(0, -.30, Z); AB = V(0, .66, Z + .52); hd = V(0, -.80, Z + .02); c.bone('chest', C0, hd); c.bone('hips', C0 + V(0, .25, .05), AB, 'chest'); c.bone('head', C0 + V(0, -.22, 0), hd, 'chest')
    lathe(c, C0 + V(0, 0, .50), C0 + V(0, 0, -.44), [(0, .03), (.04, .08), (.10, .05), (.20, .05), (.28, .13), (.34, .15), (.40, .14), (.45, .24), (.49, .31), (.57, .32), (.64, .25), (.70, .12), (.78, .15), (.86, .10), (.93, .04), (1, .0)], 'chest', 'metal', br, 20)
    rope(c, [C0 + V(0, .15, .02), C0 + V(0, .42, .16), AB + V(0, -.30, -.10)], [.10, .065, .09], ['chest', 'hips'], 'metal', br * .8, 9, 9); rope(c, [C0 + V(0, -.18, .0), C0 + V(0, -.34, .05), hd + V(0, .08, 0)], [.10, .07, .08], ['chest', 'head'], 'metal', br * .8, 9, 7)
    # eight cast arms: a low swan curve, a high knee, then a long thin shin that ends in a drip pan and a point
    for s, x in (('L', 1), ('R', -1)):
        for i in range(4):
            a = math.radians((-58, -20, 22, 58)[i] + g.normal(0, 4)); dr = V(x * math.cos(a), math.sin(a), 0); L = (1.50, 1.42, 1.45, 1.66)[i] * g.uniform(.94, 1.06); H_ = (.86, 1.02, 1.12, .92)[i] + g.normal(0, .05); p0 = C0 + dr * .24; U = lambda f, z: p0 + dr * L * f + V(0, 0, z); k = U(.47, H_); e = U(1.0, 0); e[2] = 0; na, nb = f'leg{i}a.{s}', f'leg{i}b.{s}'; c.bone(na, p0, k, 'chest'); c.bone(nb, k, e, na); col = br * g.uniform(.72, 1.06)
            A = [p0, U(.10, -.20), U(.24, -.16), U(.30, .14), U(.29, .48), U(.36, H_ * .90), k]; rope(c, A, [.060, .050, .046, .050, .040, .034, .030], na, 'metal', col, 6, 22)
            sh = e[2] - p0[2]; Bp = [k, U(.60, H_ * .96), U(.74, H_ * .58), U(.78, H_ * .05), U(.83, sh * .42), U(.93, sh * .70), e + V(0, 0, .17)]; rope(c, Bp, [.030, .036, .040, .032, .026, .022, .024], nb, 'metal', col, 6, 20)
            for p, d, r_, b in ((A[3], A[4] - A[2], .050, na), (Bp[2], Bp[3] - Bp[1], .042, nb)): d = unit(d); lathe(c, p - d * .055, p + d * .055, [(0, r_), (.35, r_ * 1.6), (.65, r_ * 1.6), (1, r_)], b, 'metal', col * 1.08, 11, ao=False)   # cast collars
            sp = lambda o, sg, S, b: rope(c, [o + dr * sg * S * (q * math.cos(w)) + V(0, 0, S * (q * math.sin(w) + .25)) for w, q in zip(np.linspace(-1.2, 6.0, 11), np.linspace(1.0, .18, 11))], np.linspace(.022, .010, 5), b, 'metal', col * .92, 3, 22); sp(U(.17, .02), -1, .155, na)   # leaf scrolls
            lathe(c, k + V(0, 0, -.05), k + V(0, 0, .17), [(0, .03), (.25, .055), (.60, .018), (1, 0)], nb, 'metal', col, 9, ao=False)
            f0 = e + V(0, 0, .17); lathe(c, f0 + V(0, 0, .05), e, [(0, .024), (.12, .10), (.20, .120), (.28, .036), (.46, .046), (1, .003)], nb, 'metal', col, 14, ao=False)
            drops(c, [U(.62, H_ * .92), U(.73, H_ * .62)], [.095, .110], nb, gls, True); drops(c, [U(.15, -.25)], [.11], na, gls, True)
            T_ = np.linspace(.20, .80, 3); S_0 = C0 + dr * .30 + V(0, 0, .12); P = np.array([lerp(S_0, k, q) - V(0, 0, .46 * math.sin(q * PI) ** .85) for q in T_]); rope(c, [S_0, *P, k], .008, na, 'metal', col * .8, 3, 5); drops(c, P + V(0, 0, .008), .058, na, gls, long=1.15)   # bead chain from the hub to the knee
    # abdomen: a whole basket of cut glass round something dark
    up, R1, R2 = .74, .60, .40; ring = lambda r, z, w, n_=40: rope(c, [AB + V(math.cos(a) * r, math.sin(a) * r, z) for a in np.linspace(0, 6.283, 21)], w, 'hips', 'metal', br * .9, 4, n_); ring(R1, .06, .036); ring(R1 + .01, .13, .016); ring(R2, -.34, .026, 32); ring(.20, up - .10, .030, 24)
    for a in np.arange(8) * PI / 4: d = V(math.cos(a), math.sin(a), 0); rope(c, [AB + d * R1 + V(0, 0, .13), AB + d * (R1 + .05) + V(0, 0, .25), AB + d * (R1 - .02) + V(0, 0, .31)], [.022, .030, .006], 'hips', 'metal', br, 5, 5)   # palmettes on the rim
    tp = AB + V(0, .05, 1.24); lathe(c, tp, AB + V(0, 0, up - .12), [(0, .02), (.08, .065), (.16, .03), (.32, .035), (.46, .10), (.56, .11), (.64, .05), (.80, .07), (.9, .21), (1, .21)], 'hips', 'metal', br * .95, 16); lathe(c, AB + V(0, 0, up - .14), AB + V(0, 0, -.50), [(0, .16), (.15, .23), (.35, .38), (.50, .50), (.62, .50), (.82, .34), (.95, .16), (1, 0)], 'hips', 'ice', (.30, .25, .16), 18)
    N_ = 16
    for i in range(N_):
        a = 6.283 * i / N_ + .05; d = V(math.cos(a), math.sin(a), 0); miss = g.random() < .10
        if not miss: q_ = np.linspace(.07, .92, 6); drops(c, [AB + d * (.20 + .40 * w ** 1.8) + V(0, 0, up - .12 - (up - .22) * w ** .8) for w in q_], np.linspace(.060, .112, 6), 'hips', gls, long=1.35)
        drops(c, [AB + d * np.interp(w, [0, .35, 1], [.60, .57, .42]) + V(0, 0, .03 - .40 * w) for w in (.10, .40, .70)], [.118, .112, .098], 'hips', gls, long=1.35)
        if i % 2 == 0: drops(c, [AB + d * (R1 + .035) + V(0, 0, .04)], .125, 'hips', gls, True)
        elif g.random() > .15: drops(c, [AB + d * (R2 + .02) + V(0, 0, -.36)], .115, 'hips', gls, True)
        if i % 2: drops(c, [AB + d * .27 + V(0, 0, -.44)], .090, 'hips', gls, long=1.6)
        if i % 4 == 0: drops(c, [AB + d * .13 + V(0, 0, -.50)], .105, 'hips', gls, long=1.6)
    drops(c, [AB + V(0, 0, -.52)], .20, 'hips', gls, True, long=1.9)
    for i in range(3): p = tp + V(0, .03 + .03 * i, .02 + .062 * i); e = V(1, 0, 0) if i % 2 else V(0, 1, 0); rope(c, [p + e * math.cos(a) * .028 + V(0, 0, math.sin(a) * .045 + .03) for a in np.linspace(0, 6.283, 9)], .010, 'hips', 'metal', old, 4, 14)   # the chain that let go
    # head: a cluster of candle bulbs for eyes, two long glass fangs
    lathe(c, hd + V(0, .14, .02), hd + V(0, -.20, -.04), [(0, .07), (.12, .16), (.35, .205), (.60, .19), (.80, .13), (.92, .06), (1, 0)], 'head', 'metal', br * .95, 16); ey = [(.085, .09, .15, 1, 1.25), (-.090, .10, .16, 1, 1.35), (.20, .05, .11, 1, .95), (-.205, .04, .12, 0, .95), (.040, .21, .10, 0, .9), (-.050, .22, .12, 1, .85), (.15, .17, .09, 1, .75)]
    for x, z, ln, on, sc in ey:
        b = hd + V(x * .9, -.085, z * .62); d = unit(V(x * 2.0, -.85, .50 + z)); lathe(c, b - d * .03, b + d * .035, [(0, .02), (.3, .05 * sc), (.7, .060 * sc), (1, .042 * sc), (1, 0)], 'head', 'metal', br, 12, ao=False); c1 = b + d * (.03 + ln * .45); lathe(c, b + d * .03, c1, [(0, .028 * sc), (.8, .028 * sc), (1, .022 * sc), (1, 0)], 'head', 'porcelain', (.66, .60, .46), 11, own=.5, ao=False); lathe(c, c1, c1 + d * .135 * sc, [(0, .012 * sc), (.12, .022 * sc), (.38, .036 * sc), (.62, .028 * sc), (.85, .010 * sc), (1, 0)], 'head', 'glow' if on else 'ice', (.50, .19, .035) if on else (.20, .18, .15), 12, own=.7, ao=False)
    for x in (1, -1): F = [hd + V(x * .075, -.13, -.08), hd + V(x * .135, -.26, -.18), hd + V(x * .115, -.30, -.36), hd + V(x * .045, -.24, -.52)]; rope(c, F, [.036, .044, .032, .004], 'head', 'ice', gls, 7, 15); ball(c, F[0], .052, 'head', 'metal', br, (5, 8)); rope(c, [hd + V(x * .15, -.09, -.02), hd + V(x * .29, -.30, .0), hd + V(x * .32, -.44, -.16), hd + V(x * .26, -.42, -.32)], [.024, .023, .019, .008], 'head', 'metal', br * .9, 6, 13); drops(c, [hd + V(x * .315, -.44, -.17)], .085, 'head', gls, True)
    sw = lambda p, k=1: {'hips': (3 * k * S_(p, 2, .1), 2.5 * k * S_(p, 1, .2), 0)}
    c.anim('idle', 5, sw); c.anim('move', 1.5, lambda p: sw(p, 1.3)); c.anim('near', 4, lambda p: {'head': (-12 * hold(p), 0, 9 * S_(p, 2) * hold(p)), 'hips': (-7 * hold(p), 0, 0)}); c.dirt = .22; return fin(c)

# ---------- 24 Upside-Down Butler ----------
def upside_down_butler():
    c = Creature('rooms-upside-down-butler', 3.8, 10000, seed=47); J = biped(c, 3.0, arm=1.5, finger=1.6, asym=.03); u = J['u']; blk, wst, whi = (.25, .24, .25), (.42, .39, .32), (.74, .70, .61); sk = (.53, .52, .49)
    N0, CH, SP, HP = V(0, .05, 1.62), V(0, .03, 2.02), V(0, .05, 2.36), V(0, .09, 2.64); HB = V(.01, -.36, 1.00)
    new = {'hips': HP, 'spine': SP, 'chest': CH, 'neck': N0, 'head': HB, 'top': HB + V(0, -.02, .36)}
    for s, x in (('L', 1), ('R', -1)):
        a = V(x * .335, .06, 1.73 + .02 * x); e = V(x * .56, .15 - .03 * x, .98); w = V(x * .44, -.13 - .09 * x, .135); new.update({'clav.' + s: V(x * .10, .05, 1.68), 'arm.' + s: a, 'fore.' + s: e, 'hand.' + s: w, 'palm.' + s: w + V(x * .03, -.16, -.06)})
    # left leg folded across like an arm, right leg up like a waiter's arm
    new.update({'thigh.L': HP + V(.15, .0, .04), 'shin.L': V(.66, -.16, 2.98), 'foot.L': V(-.10, -.40, 2.86), 'toe.L': V(-.36, -.44, 2.80), 'thigh.R': HP + V(-.15, 0, .04), 'shin.R': V(-.56, -.05, 3.02), 'foot.R': V(-.44, -.28, 3.50), 'toe.R': V(-.44, -.55, 3.53)}); pose(c, J, new)
    for s in 'LR': c.order.remove('f0.' + s); del c.bones['f0.' + s]
    pose(c, J, {}); c.kind = 'thing'; c.J['n'] = 0
    c.lod = .49; q = c.part('flesh', 'skin', .0120, 1.25, k=.03); mh, B = head_at(c, HB, 'head', size=1.08, pitch=-4, tris=1500, tint=(.56, .55, .53), face='gaunt', jaw=.30, seed=3, eyetint=(.34, .31, .26)); K = lambda p: np.stack([(p - B['mouth'])[:, 0], (p - B['mouth']) @ B['fwd'], (p - B['mouth']) @ np.cross(B['fwd'], V(1, 0, 0))], 1) / B['es']
    z = K(mh['v']); fr = z[:, 1] > -.06; ey = sum(np.exp(-((z[:, 0] - x * .032) / .020) ** 2 - ((z[:, 2] - .066) / .016) ** 2) for x in (1, -1)) * fr; mh['col'] *= 1 - .6 * ey[:, None]; br = sum(np.exp(-((z[:, 0] - x * .034) / .016) ** 4 - ((z[:, 2] - .092) / .0035) ** 2) for x in (1, -1)) * fr; mh['col'] *= 1 - .6 * br[:, None]; hl = (z[:, 2] > .135 + .5 * np.abs(z[:, 0])) | ((z[:, 1] < -.085) & (z[:, 2] > .0)); mh['col'][hl] *= V(.28, .27, .27)   # hair combed flat
    c.fur('card_hair', ['head'], 90, (.05, .20), where=lambda p: ((K(p)[:, 2] > .14 + .4 * np.abs(K(p)[:, 0])) | (K(p)[:, 1] < -.09)) & (K(p)[:, 2] > .02), tint=(.24, .23, .23), droop=.5, lift=.05, flow=(.3, 1, -.3), part='human')
    # neck: down out of the collar, round, and up into the head
    q.chain([N0 + V(0, 0, .03), V(0, -.005, 1.42), V(0, -.045, 1.16), V(.005, -.10, .965), V(.01, -.20, .885), V(.01, -.305, .93), HB + V(0, .02, .07)], [.105, .088, .080, .078, .078, .080, .088], ['neck', 'neck', 'neck', 'neck', 'head', 'head'], tint=sk, d=('wrinkle', .008, 8)); [q.chain([V(x * .05, .0, 1.56), V(x * .050, -.065, 1.20), V(x * .045, -.14, .93)], [.020, .018, .014], 'neck', tint=sk, k=.03) for x in (1, -1)]
    # body, head down: waistcoat and shirt, tail coat, all hanging the wrong way
    bd = [(0, N0[1], N0[2] - .025, .115, .115), (0, N0[1], N0[2] + .03, .20, .145), (0, .05, 1.78, .325, .215), (0, CH[1], CH[2], .315, .220), (0, SP[1], SP[2], .262, .195), (0, HP[1], HP[2] - .02, .285, .215), (0, HP[1] + .01, HP[2] + .12, .255, .205)]; bn = ['hips', 'spine', 'chest', 'neck']
    ins = loft(c, [(*r[:3], r[3] * .95, r[4] * .95) for r in bd], ['hips', 'spine', 'chest'], 44, 18, lambda a, t, p: .007 * np.sin(p[..., 2] * 31 + a), worn(wst, 3, .3), ang=lambda t: (-PI / 2 + np.interp(t, [0, .35, .62, 1], [.60, .40, .0, .0]), 1.5 * PI - np.interp(t, [0, .35, .62, 1], [.60, .40, .0, .0])))
    sheet(c, lambda a, b: np.stack([ins(-PI / 2 + (i - .5) * 1.5 * (1 - .78 * j), .02 + .60 * j, -.014 + .005 * math.cos(i * 50)) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3), 15, 9, ['chest', 'spine'], tint=whi); [ball(c, ins(-PI / 2, .14 + .12 * i, .0), .017, 'chest', 'metal', (.55, .46, .30), (4, 6)) for i in range(4)]; [ball(c, ins(-PI / 2 + .02, .66 + .065 * i, .012), .020, 'spine', 'metal', (.55, .46, .30), (4, 7)) for i in range(4)]
    gp = lambda t: np.interp(t, [0, .25, .55, .80, 1], [.78, .58, .34, .44, .70]); at = loft(c, bd, ['hips', 'spine', 'chest'], 54, 26, lambda a, t, p: .012 * np.sin(t * 34 + 2 * np.sin(a * 2)) * np.exp(-((t - .72) / .2) ** 2) + .006 * np.sin(a * 11 + t * 5), worn(blk, 2.5, .35, dust=.45), ang=lambda t: (-PI / 2 + gp(t), 1.5 * PI - gp(t)), hem=.010)
    for x in (1, -1): fl = lambda i, j, x=x: -PI / 2 + x * (gp(.03 + .60 * j) + i * .60 * math.sin(min(1, .25 + j * .9) * PI) ** .7); sheet(c, lambda a, b, x=x, fl=fl: np.stack([at(fl(i, j), .03 + .60 * j, .014 + .020 * math.sin(i * PI)) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3), 7, 13, ['chest', 'spine'], tint=(.25, .24, .25), flip=x < 0); [ball(c, at(-PI / 2 + x * (gp(t) + .10), t, .010), .019, 'spine', 'metal', (.5, .42, .28), (4, 7)) for t in (.62, .69, .76)]
    lathe(c, N0 + V(0, 0, .03), N0 + V(0, -.006, -.095), [(0, .125), (.6, .118), (1, .116), (1, .100), (.2, .096)], 'neck', 'cloth', whi, 20, own=.6, ao=False); bw = N0 + V(0, -.128, -.055)
    for s in (1, -1): loft(c, [(*(bw + V(s * .012, 0, 0)), .016, .018), (*(bw + V(s * .06, -.01, -.008)), .020, .042), (*(bw + V(s * .125, .006, .004)), .016, .058), (*(bw + V(s * .134, .006, .004)), .004, .05)], 'neck', 12, 7, lambda a, t, p: .006 * np.sin(a * 5), (.60, .57, .50), tilt=True, xref=(0, 1, 0))
    ball(c, bw + V(0, -.014, 0), (.024, .020, .026), 'neck', 'cloth', (.50, .47, .41))
    for x in (1, -1):   # tails fall from the waist over the back, towards the floor
        def tl(a, b, x=x): y0 = .27 + .13 * np.sin(np.clip(b * 1.1, 0, 1) * PI) + .05 * b; w_ = np.interp(b, [0, .3, .8, 1], [.27, .29, .20, .05]); return np.stack([x * (.02 + .03 * b + a * w_ + .015 * np.sin(b * 8 + x)), y0 - .13 * a ** 2 * (1 - b * .5) + .028 * np.sin(a * 11 + b * 3) * b, HP[2] - .02 - 1.62 * b - .10 * a * (b < .1)], -1)
        c.bone('tail' + ('L' if x > 0 else 'R'), V(x * .15, .30, HP[2] - .1), V(x * .12, .36, 1.3), 'spine'); sheet(c, tl, 9, 15, ['spine', 'tail' + ('L' if x > 0 else 'R')], tint=lambda a, b, P: worn(blk, 2.5, .35, dust=.4)(a, b, P) * (.7 + .5 * np.abs(np.sin(a * 5.5 + b * 1.5)))[..., None], th=.014, flip=x < 0)
    for s, x in (('L', 1), ('R', -1)):
        a, f, w = J['arm.' + s], J['fore.' + s], J['hand.' + s]; k = lambda p, r: (*p, r, r); e = lerp(f, w, .74); loft(c, [k(V(x * .17, .05, 1.79), .125), k(a + V(-x * .01, 0, .0), .124), k(lerp(a, f, .35), .104), k(lerp(a, f, .75), .092), k(f + V(0, .01, 0), .092), k(lerp(f, e, .5), .082), k(e, .078)], ['clav.' + s, 'arm.' + s, 'fore.' + s], 20, 32, crumple(.017, (.62, .90), .11, 42), worn(blk, 2.5, .35, dust=.45), tilt=True, hem=.010); loft(c, [k(lerp(f, w, .72), .062), k(lerp(f, w, .84), .063), k(lerp(f, w, .87), .065)], 'fore.' + s, 16, 4, None, whi, tilt=True, hem=.007); ball(c, lerp(f, w, .80) + V(x * .062, -.02, 0), .014, 'fore.' + s, 'metal', (.6, .5, .3), (4, 6)); q.chain([lerp(f, w, .74), w], [.048, .043], 'fore.' + s, tint=sk)
        G = handy(q, w, V(x * .14, -1, -.10), V(-x, 0, 0), V(0, 0, -1), .40, 'hand.' + s, ['hand.' + s] + [f'f{i}.{s}' for i in range(1, 5)], sk, long=1.6, fat=.84, spread=11, nails=(.27, .24, .20), tcurl=6, bend=[(-16, 30, 14)] * 4); [c.bones[f'f{i}.{s}'].update(h=p, t=r) for i, (p, r) in enumerate(G) if i]
        t, kn, an = J['thigh.' + s], J['shin.' + s], J['foot.' + s]; loft(c, [k(t + V(-x * .05, 0, -.06), .150), k(lerp(t, kn, .30), .138), k(lerp(t, kn, .72), .112), k(kn, .102), k(lerp(kn, an, .25), .100), k(lerp(kn, an, .65), .090), k(lerp(kn, an, .88), .096)], ['hips', 'thigh.' + s, 'shin.' + s], 20, 30, crumple(.020, (.30, .52, .62), .10, 40), worn((.32, .31, .32), 2.5, .35, dust=.3), tilt=True, xref=(0, 1, 0), hem=.010)
    sh = c.part('shoes', 'leather', .0135, .75, k=.03); su = 1.78
    for s in 'LR':   # shoes, soles to the ceiling
        a, o = J['foot.' + s], J['toe.' + s]; d = unit(o - a); k_ = J['shin.' + s]; up = unit(a - k_); up = unit(up - d * (up @ d)); sd = np.cross(d, up); P = lambda f, z, b=0., a=a, d=d, up=up, sd=sd: a + (d * f + up * z + sd * b) * su; M = np.stack([sd, -d, up], 1); e = tuple(np.degrees(np.array(Matrix(M).to_euler()))); t = np.array((.15, .13, .13))
        sh.cap(lerp(a, k_, .22), a, .066, .070, 'shin.' + s, mat='cloth', tint=(.30, .28, .25), k=.006, d=('rib', .004, 9)); sh.cap(P(-.012, -.045), P(-.02, .015), .072, .072, 'foot.' + s, tint=t); sh.chain([P(-.045, .028), P(.02, .022), P(.09, .036), P(.15, .046)], np.array([.038, .040, .037, .032]) * su, 'foot.' + s, tint=t, k=.05, d=('wrinkle', .006, 9)); sh.ell(P(.158, .048), V(.041, .044, .028) * su, 'foot.' + s, e, tint=t * 1.25, k=.006); sh.box(P(.075, .079), V(.043, .125, .0085) * su, .008, 'foot.' + s, e, tint=(.20, .16, .13), k=.004); sh.box(P(-.030, .094), V(.036, .035, .013) * su, .008, 'foot.' + s, e, tint=(.13, .11, .10), k=.003)
    # silver tray with the tea things, balanced on the raised sole
    F = J['foot.R']; tb = F + V(0, -.12, .235); c.bone('tray', F + V(0, -.12, .18), tb + V(0, 0, .2), 'foot.R'); sil = (.62, .62, .60); n_ = 30; lathe(c, tb - V(0, 0, .012), tb + V(0, 0, .035), [(0, 0), (0, .31), (.5, .355), (.85, .375), (1, .372), (1, .350), (.55, .305), (.42, .30), (.42, 0)], 'tray', 'metal', sil, n_, own=.5)
    o = tb + V(-.08, .03, .008); lathe(c, o, o + V(0, 0, .25), [(0, .06), (.05, .062), (.10, .05), (.25, .098), (.45, .112), (.65, .092), (.78, .055), (.80, .062), (.84, .060), (.92, .030), (.95, .012), (1, .016), (1, 0)], 'tray', 'metal', np.array(sil) * .9, 16, own=.4); rope(c, [o + V(-.09, 0, .07), o + V(-.15, 0, .10), o + V(-.165, 0, .17), o + V(-.20, 0, .20)], [.022, .017, .013, .010], 'tray', 'metal', sil, 6, 7); rope(c, [o + V(.085, 0, .165), o + V(.155, 0, .17), o + V(.16, 0, .09), o + V(.10, 0, .065)], .010, 'tray', 'metal', sil, 5, 9)
    o = tb + V(.15, -.09, .008); lathe(c, o, o + V(0, 0, .016), [(0, .04), (.2, .07), (1, .088), (1, .082), (.3, .035), (.3, 0)], 'tray', 'porcelain', (.72, .69, .60), 16, own=.5, ao=False); lathe(c, o + V(0, 0, .008), o + V(0, 0, .088), [(0, .028), (.08, .030), (.3, .048), (1, .060), (1, .054), (.75, .050), (.75, 0)], 'tray', 'porcelain', (.72, .69, .60), 14, own=.5, ao=False)
    def sw(p, k=1.): return {'tailL': (3 * k * S_(p, 1, .1), 1.5 * S_(p), 0), 'tailR': (3 * k * S_(p, 1, .35), 1.5 * S_(p, 1, .2), 0)}
    def idle(p): return {'chest': (-.8 * S_(p, 2), .8 * S_(p), 0), 'hips': (1.2 * S_(p, 2), 1.6 * S_(p, 1, .1), 0), 'neck': (1.2 * S_(p), 0, 2 * S_(p, 1, .2)), 'head': (2 * S_(p, 2), 5 * twitch(p, .6, .04), 5 * S_(p, 1, .3)), 'thigh.R': (-1.2 * S_(p, 2), -1.6 * S_(p, 1, .1), 0), 'tray': (0, 2 * S_(p, 1, .3), 0), 'shin.L': (2 * S_(p, 1, .4), 0, 0), 'foot.L': (4 * S_(p, 2), 0, 0), **{f'f{i}.{s}': (-7 * twitch(p, .2 + .05 * i + .4 * (s == 'R'), .03), 0, 0) for i in range(1, 5) for s in 'LR'}, **sw(p)}
    def mv(p):
        o = {'hips': (2 * S_(p, 2), -3 * S_(p), 2 * S_(p)), 'chest': (2 * S_(p, 2, .1), 3 * S_(p), -4 * S_(p)), 'spine': (0, 2 * S_(p), 0), 'neck': (2 * S_(p, 2), -3 * S_(p), 2 * S_(p)), 'head': (-2 * S_(p, 2), 0, 2 * S_(p)), 'root': ((0, 0, 0), (0, 0, .015 * S_(p, 2, .1))), 'thigh.R': (-2 * S_(p, 2), 3 * S_(p), 0), 'thigh.L': (3 * S_(p, 1, .2), 0, 0), 'tray': (0, 2 * S_(p, 1, .25), 0), **sw(p, 2.5)}
        for s, a in (('L', 0), ('R', .5)): l = max(0, S_(p, 1, a + .25)); o['arm.' + s] = (-15 * S_(p, 1, a) - 6 * l, 0, 0); o['fore.' + s] = (-16 * l, 0, 0); o['hand.' + s] = (16 * l + 10 * S_(p, 1, a), 0, 0)
        return o
    c.anim('idle', 6, idle, add=False); c.anim('move', 1.9, mv, add=False); c.anim('near', 5, lambda p: {**idle(p), 'neck': ((9 * hold(p), 0, 0), (0, -.05 * hold(p), 0)), 'head': (-9 * hold(p), 20 * hold(p), 5 * hold(p)), 'chest': (-3 * hold(p), 0, 0), 'hips': (-4 * hold(p), 0, 0), 'thigh.R': (7 * hold(p), 0, 0), 'shin.R': (4 * hold(p), 0, 0), 'foot.R': (-4 * hold(p), 0, 0), 'thigh.L': (-4 * hold(p), 0, 0)}, add=False)
    c.dirt = .36; return fin(c, mats={'leather': 'cloth', 'porcelain': 'cloth'})
