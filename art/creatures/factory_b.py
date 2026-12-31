from kit import *
import kit
ZONE = 'factory'
RUST, IRON, DARK, GREY = (.43, .335, .27), (.36, .33, .30), (.13, .12, .11), (.40, .40, .37)
SICK = (.45, .62, .18)

# ---------- two kinds of surface detail that the kit does not have: hard cloth creases and the rings of a pushed-up sleeve ----------
if not hasattr(kit, '_detail_b'):
    kit._detail_b = kit.detail
    def _det(kind, amp, f, p, along, s):
        if kind == 'crease': q = p * V(1, 1, .5); n = noise(q, f, s) + .45 * noise(q, f * 2.1, s + 5); return amp * ((1 - np.minimum(1, np.abs(n) * 2.3)) ** 2 * 1.3 - .3)
        if kind == 'sag': return amp * ((1 - np.abs(np.sin(along * f * 3.1416 + 2.4 * noise(p, f * .45, s)))) ** 2 * 1.3 - .3 + .35 * noise(p, f * .6, s + 3))
        if kind == 'wear': q = p * V(1, 1, .6); n = noise(q, f, s) + .4 * noise(q, f * 2.3, s + 5); m = np.sin(along * f * 2.1 + 3.6 * noise(p, f * .5, s + 2) + p[..., 0] * f * 1.3); return amp * ((1 - np.minimum(1, np.abs(n) * 2.6)) ** 2 + .8 * (1 - np.minimum(1, np.abs(m) * 1.6)) ** 2 - .35)
        return kit._detail_b(kind, amp, f, p, along, s)
    kit.detail = _det
CR = lambda a=.022, f=5: ('crease', a, f)
SG = lambda a=.022, f=6: ('sag', a, f)
WR = lambda a=.022, f=5: ('wear', a, f)

# ---------- hard things with sharp edges: real boxes, lathed rings, tubes, bricks (not SDF) ----------
def basis(d, up=(0, 0, 1)):
    d = unit(d); x = np.cross(up, d); x = unit(x) if np.linalg.norm(x) > .05 else unit(np.cross((0, 1, 0), d)); return np.stack([x, np.cross(d, x), d], 1)
class Raw:
    def __init__(s, c): s.c, s.M = c, {}
    def add(s, mat, v, n, f, tint, bone):
        v, n, f = np.asarray(v, 'f8'), np.asarray(n, 'f8'), np.asarray(f, 'i4'); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 1e-10; f, fn = f[ok], fn[ok]
        fl = (fn * n[f].mean(1)).sum(1) < 0; f[fl] = f[fl][:, ::-1]; W = np.zeros((len(v), 32), 'f4')
        if isinstance(bone, str): W[:, s.c.order.index(bone)] = 1
        else: W = bone
        t = np.ones((len(v), 3)) * np.asarray(tint) * (1 if mat == 'glow' else s.c.rng.uniform(.88, 1.1)); g = s.M.setdefault(mat, []); g.append((v, n, f, t, W)); return s
    def box(s, at, h, bone='root', mat='metal', tint=IRON, rot=None, b=.012, R=None):
        """Box with cut edges. h = half sizes, rot = degrees or R = 3x3."""
        R = R if R is not None else rotm(rot) if rot is not None else np.eye(3); h = np.asarray(h, 'f8'); b = min(b, h.min() * .6); v = []; n = []; f = []; ix = {}
        for ax in range(3):
            for sg in (-1, 1):
                k = len(v); o = [(ax + 1) % 3, (ax + 2) % 3]
                for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = np.zeros(3); p[ax] = sg * h[ax]; p[o[0]] = a * (h[o[0]] - b); p[o[1]] = e * (h[o[1]] - b); m = np.zeros(3); m[ax] = sg; S = [0, 0, 0]; S[ax], S[o[0]], S[o[1]] = sg, a, e; ix[(ax, *S)] = len(v); v.append(p); n.append(m)
                f += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        for ax in range(3):
            o = [(ax + 1) % 3, (ax + 2) % 3]
            for a in (-1, 1):
                for e in (-1, 1):
                    q = []
                    for t in (-1, 1):
                        S = [0, 0, 0]; S[ax], S[o[0]], S[o[1]] = t, a, e; q.append((ix[(o[0], *S)], ix[(o[1], *S)]))
                    f += [(q[0][0], q[0][1], q[1][1]), (q[0][0], q[1][1], q[1][0])]
        for a in (-1, 1):
            for e in (-1, 1):
                for g in (-1, 1): f.append((ix[(0, a, e, g)], ix[(1, a, e, g)], ix[(2, a, e, g)]))
        return s.add(mat, np.array(v) @ R.T + np.asarray(at, 'f8'), np.array(n) @ R.T, f, tint, bone)
    def beam(s, a, b, w, t=None, bone='root', mat='metal', tint=IRON, up=(0, 0, 1), bv=.008):
        a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); return s.box((a + b) / 2, (w, t or w, np.linalg.norm(b - a) / 2), bone, mat, tint, R=basis(b - a, up), b=bv)
    def lathe(s, prof, at, axis=(0, 0, 1), bone='root', mat='metal', tint=IRON, n=16, smooth=False, tints=None, wob=0.):
        """Turned shape: prof = [(radius, height along the axis), ...]; every step is a hard edge."""
        B = basis(axis); a = np.arange(n) * 6.28318 / n; C = np.stack([np.cos(a), np.sin(a)], 1); at = np.asarray(at, 'f8'); wb = 1 + wob * np.sin(a * 2 + s.c.rng.random() * 6) + wob * .6 * np.sin(a * 5 + 1)
        for i in range(len(prof) - 1):
            (r0, h0), (r1, h1) = prof[i], prof[i + 1]; nr, nh = h1 - h0, r0 - r1
            if i and False: pass
            v = np.concatenate([np.c_[C * (r * wb)[:, None], np.full(n, h)] for r, h in ((r0, h0), (r1, h1))]); l = math.hypot(nr, nh) + 1e-9; m = np.concatenate([np.c_[C * nr / l, np.full(n, nh / l)]] * 2); j = np.arange(n); k = (j + 1) % n
            s.add(mat, v @ B.T + at, m @ B.T, np.concatenate([np.stack([j, k, k + n], 1), np.stack([j, k + n, j + n], 1)]), tints[i] if tints else tint, bone)
        return s
    def tube(s, pts, r, bones='root', mat='rubber', tint=DARK, n=6, sub=3, soft=True):
        """Cable or pipe through the points, rounded. bones = one name or one per point."""
        P = np.asarray(pts, 'f8'); m = len(P); r = np.linspace(r[0], r[1], m) if np.ndim(r) and len(r) == 2 else np.ones(m) * r; E = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]); o = s.c.order; X = []; Rr = []; W = []
        for i in range(m - 1):
            for t in np.arange(sub) / sub if i < m - 2 else np.arange(sub + 1) / sub:
                p0, p1, p2, p3 = E[i:i + 4]; X.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)); Rr.append(r[i] * (1 - t) + r[i + 1] * t); w = np.zeros(32)
                if isinstance(bones, str): w[o.index(bones)] = 1
                else: w[o.index(bones[i])] += 1 - t; w[o.index(bones[i + 1])] += t
                W.append(w)
        X = np.array(X); K = len(X); T = np.gradient(X, axis=0); x = basis(T[0])[:, 0]; v = []; N = []
        for i in range(K):
            d = unit(T[i]); x = unit(x - d * (x @ d)); y = np.cross(d, x)
            for j in range(n): a = 6.28318 * j / n; q = x * math.cos(a) + y * math.sin(a); v.append(X[i] + q * Rr[i]); N.append(q)
        f = [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n) for i in range(K - 1) for j in range(n)] + [(i * n + j, i * n + n + (j + 1) % n, i * n + n + j) for i in range(K - 1) for j in range(n)]; f += [(0, j, j + 1) for j in range(1, n - 1)] + [((K - 1) * n, (K - 1) * n + j, (K - 1) * n + j + 1) for j in range(1, n - 1)]
        return s.add(mat, v, N, f, tint, np.repeat(np.array(W, 'f4'), n, 0))
    def bolts(s, pts, d, r=.02, bone='root', mat='metal', tint=RUST):
        B = basis(d); a = np.arange(6) * 1.0472; C = B[:, 0] * np.cos(a)[:, None] + B[:, 1] * np.sin(a)[:, None]
        for p in np.atleast_2d(pts): s.add(mat, np.concatenate([p + C * r * 1.6 - B[:, 2] * r * .2, [p + B[:, 2] * r * 1.1]]), np.concatenate([C * .9 + B[:, 2] * .45, [B[:, 2]]]), [(i, (i + 1) % 6, 6) for i in range(6)], tint, bone)
        return s
    def gear(s, at, axis, r, th, bone, teeth=14, mat='metal', tint=RUST, hole=.25):
        s.lathe([(r * hole, th), (r * .84, th), (r * .84, -th), (r * hole, -th), (r * hole, th)], at, axis, bone, mat, tint, n=20); s.lathe([(r * hole * 1.7, th), (r * hole * 1.7, th * 1.6), (r * hole, th * 1.6)], at, axis, bone, mat, tint, n=12); B = basis(axis)
        for i in range(teeth): a = 6.283 * i / teeth; d = B[:, 0] * math.cos(a) + B[:, 1] * math.sin(a); s.box(np.asarray(at) + d * r * .92, (r * .10, r * .12, th * .95), bone, mat, tint, R=np.stack([np.cross(d, B[:, 2]), d, B[:, 2]], 1), b=.02 * r)
        return s
    def bricks(s, a, b, ra, rb, bone, course=.15, wide=.30, tint=(.50, .29, .22), miss=.04, top=0., arc=None, mat='concrete', out=.028, skip=None, soot=0., core=(.24, .22, .19)):
        """Round brick wall from a to b, brick by brick, every brick with its own tone; top = height of the broken edge."""
        a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); B = basis(b - a, (0, 1, .01)); L = np.linalg.norm(b - a); g = s.c.rng; k = max(1, round(L / course)); ch = L / k; V_ = []; N_ = []; F_ = []; T_ = []; ph = g.random() * 9
        if core is not None: s.lathe([(ra - .012, 0), (rb - .012, L - top * 1.3)], a, b - a, bone, mat, core, n=12)
        for i in range(k):
            z0 = i * ch; r = ra + (rb - ra) * (z0 / L); m = max(5, round(6.283 * r / wide))
            for j in range(m):
                a0 = 6.283 * (j + .5 * (i % 2)) / m; e = L - top * (.5 + .5 * math.sin(a0 * 1.0 + ph) * .8 + .3 * math.sin(a0 * 3 + ph * 2)) if top else L + 1
                if z0 > e or g.random() < miss or (skip and skip(a + B @ V(math.cos(a0) * r, math.sin(a0) * r, z0 + ch / 2))): continue
                h = 6.283 / m / 2 * .94; o = r + out * g.uniform(.6, 1.25) + (.02 if g.random() < .06 else 0); q = len(V_); bv = .014; ro, ri = o, r - .03
                for rr, dz, da, sl in ((ro, bv, .014 / r, 0), (ri, 0, 0, 1)):
                    for sa, sz in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
                        t = a0 + sa * (h - da); V_.append((math.cos(t) * rr, math.sin(t) * rr, z0 + (dz if not sz else ch * .92 - dz))); d = V(math.cos(t), math.sin(t), 0); N_.append(d if not sl else unit(d * .5 + V(-math.sin(t) * sa, math.cos(t) * sa, sz * 2 - 1)))
                F_ += [(q, q + 1, q + 2), (q, q + 2, q + 3)] + [x for u in range(4) for x in ((q + u, q + (u + 1) % 4, q + 4 + (u + 1) % 4), (q + u, q + 4 + (u + 1) % 4, q + 4 + u))]
                tt = np.array(tint) * (1 - soot * min(1, z0 / L) ** 1.5) * g.uniform(.62, 1.25) * V(g.uniform(.9, 1.1), 1, g.uniform(.9, 1.1)); T_ += [tt] * 8
        return s.add(mat, np.array(V_) @ B.T + a, np.array(N_) @ B.T, F_, np.array(T_), bone)
    def done(s, own=.35):
        for mat, g in s.M.items():
            o = np.cumsum([0] + [len(x[0]) for x in g]); m = s.c.mesh(np.concatenate([x[0] for x in g]), np.concatenate([x[2] + k for x, k in zip(g, o)]), np.concatenate([x[4] for x in g]), mat, np.concatenate([x[3] for x in g]), n=np.concatenate([x[1] for x in g])); m['own'] = np.full(len(m['v']), own); m['part'] = 'raw'
        s.M = {}

# ---------- work clothes ----------
def pants(c, q, J, tint, r=1., mat=None, d=None, boot=(.17, .15, .13), bm='rubber', high=.55):
    """Work trousers with baggy knees, stacked over real boots with a sole and a heel."""
    u = J['u']; d = d or WR(.013 * u, 5)
    for s in 'LR':
        t, k, a, o = J['thigh.' + s], J['shin.' + s], J['foot.' + s], J['toe.' + s]; T, S, F = 'thigh.' + s, 'shin.' + s, 'foot.' + s
        q.chain([t + V(0, 0, .03 * u), lerp(t, k, .5), lerp(t, k, .9)], np.array([.096, .080, .072]) * u * r, T, mat=mat, tint=tint, d=WR(.011 * u, 4)); q.ell(k + V(0, -.010, -.01) * u, V(.068, .072, .085) * u * r, S, mat=mat, tint=np.array(tint) * .92, d=d); m = lerp(k, a, 1 - high * .6)
        q.chain([k, lerp(k, m, .7), m], np.array([.070, .064, .071]) * u * r, S, mat=mat, tint=tint, d=d)
        if boot is None: continue
        q.chain([lerp(k, a, 1 - high * .75), lerp(k, a, .85), a + V(0, .012, -.02) * u], np.array([.052, .049, .050]) * u, S, mat=bm, tint=boot, d=SG(.007 * u, 9), k=.006 * u); f = unit((o - a) * V(1, 1, 0)); y = math.degrees(math.atan2(f[0], -f[1])); b = V(a[0], a[1], 0)
        q.chain([b + V(0, 0, .052) * u - f * .018 * u, b + V(0, 0, .056) * u + f * .07 * u, b + V(0, 0, .044) * u + f * .150 * u], np.array([.047, .046, .043]) * u, F, mat=bm, tint=boot, d=('wrinkle', .005 * u, 8), k=.03 * u); q.ell(b + V(0, 0, .045) * u + f * .160 * u, V(.050, .055, .040) * u, F, mat=bm, tint=np.array(boot) * 1.15, rot=(0, 0, y), k=.006 * u)
        q.box(b + V(0, 0, .011) * u + f * .068 * u, V(.050, .135, .012) * u, .010 * u, F, (0, 0, y), mat=bm, tint=np.array(boot) * .6, k=.003 * u); q.box(b + V(0, 0, .016) * u - f * .035 * u, V(.046, .035, .017) * u, .006 * u, F, (0, 0, y), mat=bm, tint=np.array(boot) * .6, k=.003 * u)
def sleeves(c, q, J, tint, r=1., mat=None, d=None, to=.93, cuff=True, sides='LR', hole=False):
    u = J['u']; d = d or WR(.013 * u, 5)
    for s in sides:
        cl, a, f, h = J['clav.' + s], J['arm.' + s], J['fore.' + s], J['hand.' + s]; e = lerp(f, h, to); q.cap(lerp(cl, a, .45) + V(0, 0, -.022) * u, a + V(0, 0, -.022) * u, .070 * u * r, .062 * u * r, 'clav.' + s, mat=mat, tint=tint, d=CR(.012 * u, 4)); q.chain([a + V(0, 0, -.012) * u, lerp(a, f, .55), lerp(a, f, .92)], np.array([.066, .061, .058]) * u * r, 'arm.' + s, mat=mat, tint=tint, d=CR(.012 * u, 5)); q.chain([f, lerp(f, h, .4), e], np.array([.058, .055, .050]) * u * r, 'fore.' + s, mat=mat, tint=tint, d=d)
        if cuff: q.cap(lerp(f, h, to - .10), lerp(f, h, to + .02), .055 * u * r, .057 * u * r, 'fore.' + s, mat=mat, tint=np.array(tint) * .8, k=.004 * u); hole and q.cap(lerp(f, h, to - .05), lerp(f, h, to + .3), .043 * u * r, bone='fore.' + s, carve=True, mat='black', k=.004 * u)
def jacket(c, q, J, hem, tint, w=1., flare=1.15, folds=7, depth=.07, mat=None, d=None, ragged=.015, belt=None, deep=1.):
    """Body of a coat: shoulders, waist, skirt down to hem."""
    u = J['u']; n, ch, hp = J['neck'], J['chest'], J['hips']; m = lerp(n, ch, .45); rows = [(0, n[1] + .01, n[2] + .045 * u, .068 * u, .074 * u), (0, n[1] + .01 * u, n[2] - .03 * u, .165 * u * w, .115 * u * deep), (0, m[1], m[2], .20 * u * w, .138 * u * deep), (0, ch[1], ch[2], .182 * u * w, .140 * u * deep), (0, hp[1], hp[2] + .03 * u, .170 * u * w, .138 * u * deep), (0, .02, lerp(hp, V(0, 0, hem), .5)[2], .19 * u * w * (1 + flare) / 2, .16 * u * deep * (1 + flare) / 2), (0, .03, hem, .195 * u * w * flare, .17 * u * deep * flare)]
    if hem > hp[2] - .05 * u: rows = rows[:4] + [(0, hp[1], hem, .178 * u * w * flare, .145 * u * deep * flare)]
    q.robe(rows, ['chest', 'chest', 'chest', 'spine', 'hips', 'hips'], folds=folds, depth=depth, ragged=ragged, mat=mat, tint=tint, d=d or CR(.014 * u, 3.5))
    if belt: z = hp + V(0, 0, .06) * u; q.ell(z, V(.178 * w, .148 * deep, .022) * u, 'hips', mat='leather', tint=belt, k=.004 * u)
def lapels(q, J, tint, y=.0, w=1., bone='chest', L=.30):
    """Turned collar and lapels."""
    u = J['u']; n = J['neck']
    for x in (1, -1):
        q.cap(n + V(x * .055, .035, .040) * u, n + V(x * .060, -.050, .020) * u, .032 * u, .030 * u, bone, tint=tint, k=.006 * u); q.box(n + V(x * .070 * w, -.108 + y, -.10) * u, V(.040, .010, .115) * u, .008 * u, bone, (-22, x * 6, x * -16), tint=tint, k=.004 * u)
def glove(q, J, tint, mat='rubber', r=1., sides='LR', cuff=True, d=None):
    u = J['u']
    for s in sides:
        f, h, p = J['fore.' + s], J['hand.' + s], J['palm.' + s]; o = dict(mat=mat, tint=tint)
        if cuff: q.chain([lerp(f, h, .45), lerp(f, h, .75), h], np.array([.066, .058, .044]) * u * r, 'fore.' + s, d=d or SG(.010 * u, 8), k=.006 * u, **o); q.cap(lerp(f, h, .42), lerp(f, h, .47), .071 * u * r, .070 * u * r, 'fore.' + s, k=.004 * u, **o)
        q.cap(h, lerp(h, p, .5), .036 * u * r, .038 * u * r, 'hand.' + s, k=.02 * u, **o); q.ell(lerp(h, p, .75), V(.026, .052, .050) * u * r, 'hand.' + s, k=.015 * u, d=('wrinkle', .004 * u, 9), **o)
        for i in range(5): b, t = J[f'f{i}.{s}'], J[f't{i}.{s}']; q.chain([lerp(p, b, .5), b, lerp(b, t, .55), t], np.array([.022, .0195, .018, .0145]) * u * r, ['hand.' + s, f'f{i}.{s}', f'f{i}.{s}'], k=.005 * u, d=('rib', .0018 * u, 14), **o)

# ---------- 16 Control Desk ----------
def bigeye(R, at, r, bone, look=(0, -1, 0), iris=(.42, .36, .14), n=20):
    """A real eye: veined white, ringed iris, black pupil under a wet cornea."""
    B = basis(look); g = np.concatenate([[0, .10, .2, .30, .42, .50, .53, .62], np.linspace(.8, 2.2, 6)]); v = []; col = []; f = []
    for i, a in enumerate(g):
        for j in range(n):
            t = 6.283 * j / n; bulge = 1 + .05 * max(0, 1 - (a / .55) ** 2); v.append(V(math.sin(a) * math.cos(t), math.sin(a) * math.sin(t), math.cos(a)) * bulge); w = R.c.rng.uniform(.6, 1.2)
            col.append(V(.01, .01, .01) if a < .21 else np.array(iris) * w * (.7 if a > .45 else 1.1) if a < .51 else V(.12, .10, .07) if a < .55 else V(.74, .66, .55) * (1 - .35 * max(0, a - .7)) * V(1, 1 - .25 * (w > 1.05), 1 - .3 * (w > 1.05)))
    m = len(g); f = [t for i in range(m - 1) for j in range(n) for t in ((i * n + j, i * n + n + j, i * n + n + (j + 1) % n), (i * n + j, i * n + n + (j + 1) % n, i * n + (j + 1) % n))]; v = np.array(v); R.add('porcelain', v @ B.T * r + np.asarray(at), v @ B.T, f, np.array(col), bone); R.c.eye(np.asarray(at) + B[:, 2] * r * .87, r * .212, bone)
def dial(R, at, ax, r, bone, needle, a0, mat='paint', rim=(.22, .21, .19), face=(.66, .62, .48), up=(0, 0, 1)):
    """Round instrument: bezel, cream face, ticks, needle on its own bone."""
    B = basis(ax, up); at = np.asarray(at, 'f8'); R.lathe([(r * 1.22, 0), (r * 1.22, r * .22), (r * 1.12, r * .32), (r, r * .32), (r * .96, r * .10)], at, ax, bone, mat, rim, n=14)
    if face is not None: R.lathe([(r, r * .09), (0, r * .10)], at, ax, bone, 'porcelain', face, n=14)
    for k in range(9): a = math.radians(210 - 30 * k); d = -B[:, 0] * math.cos(a) + B[:, 1] * math.sin(a); e = np.cross(d, B[:, 2]); o = at + d * r * .82 + B[:, 2] * r * .13; R.add('paint', [o + e * r * .03 * i + d * r * .11 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [B[:, 2]] * 4, [(0, 1, 2), (0, 2, 3)], (.07, .06, .05), bone)
    if needle: a = math.radians(a0); d = -B[:, 0] * math.cos(a) + B[:, 1] * math.sin(a); R.box(at + d * r * .30 + B[:, 2] * r * .2, (r * .035, r * .48, r * .02), needle, 'paint', (.34, .07, .04), R=np.stack([np.cross(d, B[:, 2]), d, B[:, 2]], 1), b=.001); R.lathe([(r * .1, r * .1), (r * .1, r * .26), (0, r * .27)], at, ax, needle, 'paint', (.06, .06, .05), n=8)
def control_desk():
    c = Creature('factory-control-desk', 2.4, 9000, seed=161); thing(c, 2.4); R = Raw(c); g = c.rng; G = (.36, .43, .37); G2 = (.27, .32, .28); ND = []
    eyeat = V(0, .30, 1.72); c.bone('eye', eyeat, eyeat + V(0, -.2, 0), 's1')
    for i in (-1, 0, 1):
        th = -30 * i; M = rotm((0, 0, th)); ce = V(i * .99, -.27 * abs(i), 0); P = lambda x, y, z: ce + M @ V(x, y, z); RR = lambda rx=0, ry=0, rz=0: M @ rotm((rx, ry, rz)); b0 = 's0'
        R.box(P(0, .22, .06), (.48, .30, .06), b0, 'paint', (.12, .11, .10), R=RR()); R.box(P(0, .24, .46), (.50, .30, .36), b0, 'paint', G2, R=RR()); [R.box(P(x, -.065, .48), (.225, .012, .29), b0, 'paint', G, R=RR(0, 0, 0 if (i, x) != (1, .245) else 0), b=.01) for x in (-.245, .245) if (i, x) != (-1, .245)]
        if i == -1: R.box(P(.40, -.20, .46), (.012, .20, .29), b0, 'paint', G, R=RR(0, 0, 14)); R.box(P(.245, -.06, .48), (.21, .006, .27), b0, 'paint', (.03, .03, .03), R=RR())
        R.box(P(0, .02, .93), (.505, .42, .035), b0, 'paint', G, R=RR(20)); R.box(P(0, -.385, .77), (.515, .03, .05), b0, 'metal', (.42, .38, .33), R=RR(20)); R.box(P(0, .40, 1.70), (.50, .12, .62), 's1', 'paint', G2, R=RR(-7)); U = RR(-7); PB = lambda x, z, y=-.125: P(0, .40, 1.70) + U @ V(x, y, z); ax = U @ V(0, -1, 0)
        R.box(PB(0, .63, -.03), (.53, .20, .03), 's1', 'paint', G, R=U); [R.box(PB(x, 0, 0), (.02, .15, .63), 's1', 'metal', (.36, .30, .25), R=U) for x in (-.50, .50)]; R.box(PB(0, -.005, -.0), (.47, .012, .58), 's1', 'paint', G, R=U)
        R.bolts([PB(x, z, -.13) for x in (-.43, .43) for z in (-.54, .55)], ax, .014, 's1')
        SL = RR(20); PS = lambda x, y, z=.036: P(0, .02, .93) + SL @ V(x, y, z); sx = SL @ V(0, 0, 1)
        if i == 0:
            dial(R, PB(0, .02, -.13), ax, .345, 's1', None, 0, face=None, rim=(.20, .19, .17)); [dial(R, PB(x, .45, -.13), ax, .10, 's1', ND.append(c.bone(f'n{len(ND)}', PB(x, .45), PB(x, .45) + ax * .1, 's1')) or f'n{len(ND) - 1}', a) for x, a in ((-.36, 150), (.36, 60))]
        else:
            for x, z, r, a in ((-.25, .30, .165, 200), (.20, .32, .13, 40), (.22, -.03, .165, 120), (-.22, -.08, .12, 80)): k = c.bone(f'n{len(ND)}', PB(x, z), PB(x, z) + ax * .1, 's1'); ND.append(k); dial(R, PB(x, z, -.13), ax, r, 's1', k, a)
            [R.box(PB(-.38 + .085 * k, -.32, -.135), (.034, .012, .055), 's1', 'porcelain', [(.30, .10, .07), (.36, .31, .20), (.16, .22, .13)][int(g.integers(3))], R=U, b=.006) for k in range(10)]
        [R.box(PB(-.36 + .18 * k, -.47, -.138), (.07, .014, .05), 's1', 'paint', (.56, .52, .40) if g.random() < .6 else (.1, .09, .08), R=U, b=.004) for k in range(5)]
        for a in range(6):
            for b in range(4):
                if g.random() < .18: continue
                p = PS(-.38 + .152 * a, -.27 + .125 * b); t = [(.44, .12, .07), (.50, .44, .30), (.12, .12, .11), (.20, .28, .17), (.46, .34, .12)][int(g.integers(5))]
                if b % 2: R.lathe([(.034, 0), (.026, .02), (.022, .05), (0, .055)], p, sx, b0, 'paint', t, n=7)
                else: R.box(p, (.034, .024, .014), b0, 'porcelain', t, R=SL, b=.006); (a % 3 == 0) and b % 2 == 0 and R.beam(p, p + sx * .07 + SL @ V(0, .035 * g.choice([-1, 1]), 0), .007, None, b0, 'metal', (.5, .46, .4))
    q = c.part('lids', 'skin', .011, .35, k=.05); T = (.42, .40, .34); E = eyeat; ax = unit(V(0, -1, .12))
    q.ell(E + V(0, .02, 0), (.34, .24, .34), 's1', tint=T, d=CR(.012, 9)); q.ell(E + V(0, -.12, -.01), (.235, .30, .125), 's1', rot=(0, 7, 0), carve=True, tint=(.45, .20, .16), k=.03)
    for z, sg in ((.115, 1), (-.13, -1)): q.chain([E + V(-.25, -.10, .0), E + V(-.12, -.215, z * .85), E + V(.03, -.235, z), E + V(.16, -.19, z * .7), E + V(.26, -.09, .015)], [.028, .038, .044, .036, .024], 's1', tint=(.40, .34, .28), d=('wrinkle', .01, 14), k=.03); q.chain([E + V(-.24, -.10, .10 * sg), E + V(0, -.20, .215 * sg), E + V(.24, -.09, .10 * sg)], [.02, .03, .02], 's1', tint=T, d=('wrinkle', .01, 12), k=.05)
    bigeye(R, E + V(0, -.02, -.01), .205, 'eye', (0, -1, .06))
    for x0, y0, x1, L in ((-1.25, .3, -1.7, .8), (-.6, .55, -.2, .7), (.7, .5, 1.1, .6), (1.3, .2, 1.75, .9)): R.tube([(x0, y0, .55), (lerp(x0, x1, .4), y0 + .12, .18), (lerp(x0, x1, .8), y0 - .1, .035), (x1, y0 - .45 * L, .03)], .028, 's0', 'paint', (.07, .07, .06))
    R.tube([(-.72, -.20, .60), (-.70, -.42, .42), (-.80, -.44, .16), (-.62, -.55, .03), (-.35, -.62, .03)], .018, 's0', 'paint', (.30, .10, .07)); R.tube([(-.80, -.20, .62), (-.84, -.38, .36), (-.74, -.42, .20)], .014, 's0', 'paint', (.42, .38, .20))
    R.lathe([(0, .012), (.045, .012), (.05, .10), (.056, .10), (.05, 0)], (.33, -.20, .88), (0, -.1, 1), 's0', 'porcelain', (.60, .56, .46), n=12); R.done(.55)
    aim = {k: g.uniform(-50, 50) for k in ND}
    def nd(p, h): return {k: (0, (3 * S_(p, 3 + i % 3, i * .2) + aim[k] * h), 0) for i, k in enumerate(ND)}
    c.anim('idle', 6, lambda p: {**nd(p, .0), 'eye': (3 * S_(p) - 4 * twitch(p, .3, .05), 0, 14 * S_(p, 1, .1) + 9 * twitch(p, .7, .03)), 's0': (0, 0, 0)}, False); c.anim('near', 4, lambda p: {**nd(p, hold(p)), 'eye': (-5 * hold(p) + 1.5 * S_(p, 7), 0, 2 * S_(p, 5)), 's1': (1.2 * hold(p), 0, 0)}, False); return c.finish()

# ---------- 17 The Welder ----------
def the_welder():
    c = Creature('factory-the-welder', 3.4, 8000, seed=171, near='lean'); J = biped(c, 3.2, arm=1.06, hunch=20, shoulder=1.22, neck=.8, spread=15, elbow=20, finger=1.0, asym=.05); u = J['u']; q = c.part('clothes', 'cloth', .015, 1., k=.03); blue = (.25, .28, .31); pants(c, q, J, blue, 1.18, boot=(.24, .18, .14), bm='leather'); jacket(c, q, J, J['hips'][2] - .10 * u, blue, 1.18, 1.1, deep=1.25); sleeves(c, q, J, blue, 1.18, to=.7)
    n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; a = c.part('apron', 'leather', .014, .75, k=.012); T = (.36, .29, .21); y0 = -.200 * u
    a.robe([(0, ch[1] - .02 * u, n[2] - .10 * u, .115 * u, .185 * u), (0, ch[1] - .015 * u, ch[2], .165 * u, .19 * u), (0, hp[1] - .01 * u, hp[2] + .02 * u, .205 * u, .185 * u), (0, -.01 * u, .62 * hp[2], .215 * u, .19 * u), (0, -.015 * u, .72, .225 * u, .20 * u)], ['chest', 'spine', 'hips', 'hips'], folds=4, depth=.045, ragged=.02, tint=T, d=('crack', .012, 7)); a.box((0, .62 * u + .02, 1.6), (2, .62 * u, 2.5), .01, carve=True, tint=T, k=.004)
    for i in range(7): z = lerp(ch[2], .75, i / 6) + c.rng.uniform(-.06, .06); x = c.rng.uniform(-.12, .12) * u; a.box((x, -.215 * u, z), (.03 * u, .1, .006), .004, 'hips' if z < hp[2] else 'spine', (0, c.rng.uniform(-60, 60), 0), carve=True, tint=(.1, .08, .06), k=.004)
    for x in (1, -1): a.chain([n + V(x * .10, -.155, -.125) * u, n + V(x * .105, -.06, .035) * u, n + V(x * .06, .10, .0) * u, ch + V(-x * .10, .165, .02) * u], [.017 * u] * 4, 'chest', tint=(.22, .16, .11), k=.004); a.box(hp + V(x * .10, -.200, -.12) * u, V(.055, .018, .065) * u, .012, 'hips', (4, 0, 0), tint=np.array(T) * .85, k=.004)
    a.chain([hp + V(-.20, .02, .06) * u, hp + V(-.12, -.19, .055) * u, hp + V(.12, -.19, .055) * u, hp + V(.20, .02, .06) * u], [.015 * u] * 4, 'hips', tint=(.22, .16, .11), k=.004); glove(a, J, (.42, .30, .19), 'leather', 1.18)
    m = c.part('mask', 'metal', .009, .45, k=.02); H = h + V(0, -.015, .085) * u; Mt = (.30, .28, .26); m.ell(H + V(0, .02, .01) * u, V(.098, .115, .115) * u, 'head', mat='leather', tint=(.24, .18, .13), d=CR(.008, 9)); m.cap(n, h + V(0, 0, .04) * u, .07 * u, .07 * u, 'neck', mat='leather', tint=(.22, .16, .12), d=SG(.01, 9))
    m.ell(H + V(0, -.045, -.015) * u, V(.105, .095, .150) * u, 'head', tint=Mt, d=('lump', .007, 6), k=.004); m.box(H + V(0, .10, 0) * u, V(.2, .115, .2) * u, .01, 'head', carve=True, k=.004); m.box(H + V(0, -.13, .030) * u, V(.066, .035, .036) * u, .008, 'head', tint=Mt, k=.004); m.box(H + V(0, -.165, .030) * u, V(.052, .02, .014) * u, .004, 'head', carve=True, k=.003)
    m.ell(H + V(0, .02, .01) * u, V(.097, .113, .113) * u, 'head', mat='leather', tint=(.24, .18, .13), d=CR(.008, 9), k=.004); m.ell(H + V(0, .02, .06) * u, V(.105, .125, .014) * u, 'head', mat='leather', tint=(.14, .11, .09), k=.004)
    R = Raw(c); R.box(H + V(0, -.148, .030) * u, V(.052, .004, .012) * u, 'head', 'glow', (.20, .046, .003), b=.002); R.bolts([H + V(x * .057, -.166, z) * u for x in (1, -1) for z in (.006, .054)], (0, -1, 0), .008, 'head', tint=(.45, .36, .28))
    for x in (1, -1): R.lathe([(.034 * u, 0), (.034 * u, .012 * u), (.022 * u, .02 * u), (0, .021 * u)], H + V(x * .098, .0, .055) * u, (x, 0, 0), 'head', tint=(.40, .33, .26), n=12)
    p = J['palm.R'] + V(-.0, -.05, -.06); d = unit(V(.05, -.75, -.55)); R.lathe([(0, -.22), (.030, -.22), (.034, .12), (.022, .13), (.022, .20), (.036, .21), (.036, .30), (0, .30)], p, d, 'hand.R', tint=(.30, .22, .16), n=10); R.tube([p + d * .28, p + d * .50, p + d * .86], .010, 'hand.R', 'metal', (.45, .42, .38), sub=1); R.tube([p - d * .2, p - d * .45 + V(-.02, .05, .02), J['fore.R'] + V(-.18, .15, -.25), hp + V(-.32, .30, .15), hp + V(-.2, .36, -.6), (-.15, .42, .06), (.25, .75, .03), (.7, .8, .03)], .024, ['hand.R', 'hand.R', 'fore.R', 'hips', 'hips', 'root', 'root', 'root'], 'leather', (.08, .07, .06)); R.done(.5); c.dirt = .45; return c.finish()

# ---------- 18 Tank Thing ----------
def the_tank(R, w, z0, z1, n=8): return
def tank_thing():
    c = Creature('factory-tank-thing', 3.2, 8000, seed=181); J = thing(c, 3.2); R = Raw(c); g = c.rng; r = .74; c.bone('body', (0, 0, 1.4), (0, 0, 2.0), 's0'); c.bone('face', (.05, -.35, 1.98), (.05, -.6, 1.98), 'body'); c.bone('hL', (.42, -.45, 1.45), (.42, -.7, 1.6), 'body'); c.bone('hR', (-.40, -.45, 1.75), (-.42, -.7, 1.9), 'body')
    fr = RUST
    R.lathe([(0, 0), (.98, 0), (.98, .12), (.90, .15), (.90, .42), (.96, .44), (.96, .56), (.80, .56), (.78, .50)], (0, 0, 0), bone='root', mat='metal', tint=fr, n=22, wob=.004); R.lathe([(.80, 2.70), (.96, 2.70), (.96, 2.82), (.88, 2.85), (.70, 3.02), (.30, 3.08), (.30, 3.16), (.16, 3.16), (.16, 3.26), (0, 3.26)], (0, 0, 0), mat='metal', tint=(.38, .31, .25), n=22, wob=.004); R.lathe([(.755, 1.60), (.83, 1.60), (.83, 1.68), (.755, 1.68)], (0, 0, 0), mat='metal', tint=fr, n=22)
    for k in range(6): a = math.radians(60 * k); d = V(math.cos(a), math.sin(a), 0); R.beam(d * .87 + V(0, 0, .5), d * .87 + V(0, 0, 2.75), .035, .055, 'root', tint=(.40, .28, .20), up=d); R.bolts([d * .925 + V(0, 0, z) for z in (.64, 1.64, 2.62)], d, .02, 'root'); a2 = a + .26; R.bolts([V(math.cos(a2) * .97, math.sin(a2) * .97, z) for z in (.50, 2.76)], V(math.cos(a2), math.sin(a2), 0), .024, 'root'); a2 = a - .26; R.bolts([V(math.cos(a2) * .97, math.sin(a2) * .97, z) for z in (.50, 2.76)], V(math.cos(a2), math.sin(a2), 0), .024, 'root')
    R.tube([(.25, .1, 3.15), (.45, .35, 3.30), (.95, .62, 3.05), (1.08, .70, 2.2), (1.10, .72, 1.0), (1.15, .55, .25), (1.35, .30, .06)], .07, 'root', 'metal', (.34, .30, .26), n=9); R.lathe([(.11, 0), (.11, .06), (.07, .06)], (1.09, .71, 1.6), mat='metal', tint=fr, n=10); R.tube([(-.2, .2, 3.1), (-.5, .5, 3.2), (-.98, .5, 2.7), (-1.05, .45, 1.2), (-1.02, .4, .3), (-1.4, .2, .04)], .035, 'root', 'metal', (.13, .12, .11)); R.box((-.60, -.80, .30), (.17, .05, .11), 'root', 'metal', (.45, .38, .25), rot=(0, 0, -37)); R.lathe([(.05, 0), (.05, .012), (0, .013)], (-.60 - .03, -.80 - .045, .33), (-.6, -.8, 0), mat='porcelain', tint=(.60, .55, .42), n=10)
    w = c.part('water', 'porcelain', .024, .35, k=.055); W = (.145, .20, .105)
    w.cap((0, 0, .9), (0, 0, 2.2), .74, .74, 's0', tint=W, d=('lump', .006, 3)); w.cap((0, 0, .45), (0, 0, .9), .74, .74, 's0', tint=(.09, .11, .06)); w.ell((0, 0, 2.62), (.755, .755, .13), 's0', tint=(.24, .27, .20), k=.01, d=('lump', .012, 6))
    b = c.part('thing', 'wetskin', .009, 1.6, k=.03); S = (.60, .62, .50); F = V(.05, -.62, 2.03)
    b.ell(F + V(.0, .02, .06), (.20, .19, .235), 'face', tint=S, d=('lump', .008, 8)); b.ell(F + V(.02, -.02, -.17), (.125, .15, .11), 'face', tint=S, k=.07)
    for x in (1, -1): b.ell(F + V(x * .082, -.135, .045), (.052, .05, .040), 'face', carve=True, tint=(.16, .17, .12), k=.04); b.ell(F + V(x * .082, -.085, .045), (.040, .040, .036), 'face', tint=(.70, .70, .58), k=.004); b.ell(F + V(x * .115, -.115, -.07), (.045, .04, .035), 'face', tint=S, k=.06)
    b.chain([F + V(0, -.165, .06), F + V(.005, -.185, -.02), F + V(.005, -.178, -.045)], [.015, .020, .026], 'face', tint=S, k=.03); b.ell(F + V(.01, -.17, -.145), (.055, .05, .017), 'face', carve=True, tint=(.13, .12, .09), k=.02); b.chain([F + V(-.06, -.125, -.125), F + V(.01, -.165, -.118), F + V(.075, -.12, -.13)], [.012, .017, .012], 'face', tint=(.54, .52, .43), k=.02); b.chain([F + V(-.05, -.12, -.17), F + V(.015, -.155, -.178), F + V(.065, -.115, -.17)], [.012, .018, .012], 'face', tint=(.54, .52, .43), k=.02)
    b.chain([(.04, -.45, 1.80), (.06, -.50, 1.55), (0, -.52, 1.25), (-.06, -.50, .95), (.02, -.45, .62)], [.10, .16, .17, .15, .08], 'body', tint=np.array(S) * .82, d=('rib', .016, 5), k=.08)
    for x, hb, pw, el, yaw in ((1, 'hL', V(.41, -.678, 1.42), V(.46, -.42, 1.12), 32), (-1, 'hR', V(-.40, -.683, 1.80), V(-.50, -.36, 1.45), -31)):
        b.chain([(x * .18, -.42, 1.62), el, pw + V(0, .03, -.10)], [.055, .045, .035], ['body', hb], tint=np.array(S) * .85, k=.05); M = rotm((0, 0, yaw)); b.ell(pw, (.075, .030, .085), hb, rot=(0, 0, yaw), tint=S, k=.03)
        for i in range(5): a = math.radians((-62, -20, -4, 12, 28)[i] * -x); L = (.15, .23, .26, .235, .18)[i]; s0 = pw + M @ V((i - 2.2) * -.030 * -x, 0, .06 if i else -.02); d = V(math.sin(a), 0, math.cos(a)); pts = [s0, s0 + M @ (d * L * .5 + V(0, -.004, 0)), s0 + M @ (d * L + V(0, .010, 0))]; b.chain(pts, [.020, .0165, .018], hb, tint=np.array(S) * 1.05, k=.012); b.ell(pts[-1], (.021, .016, .023), hb, tint=(.68, .66, .54), k=.01)
    g2 = g.uniform(0, 1, 14)
    for i, t in enumerate(g2): a = 6.283 * g.random(); R.lathe([(.0, .012), (.014, .008), (.016, 0)], V(math.cos(a) * .742, math.sin(a) * .742, .8 + 1.75 * t), V(math.cos(a), math.sin(a), 0), 's0', 'porcelain', (.34, .42, .28), n=7)
    R.done(.5); f = lambda p, k: {'body': ((0, 0, 7 * S_(p)), (0, .02 * S_(p), .03 * S_(p, 1, .2))), 'face': ((3 * S_(p, 1, .3), 0, 4 * S_(p, 1, .1)), (0, 0, 0)), 'hL': (2 * S_(p, 2), 5 * S_(p, 1, .4), 0), 'hR': (0, 5 * S_(p, 1, .1), 0)}
    c.anim('idle', 6, lambda p: f(p, 1), False); c.anim('near', 4, lambda p: {**f(p, 1), 'face': ((0, 16 * hold(p), 0), (0, -.02 * hold(p), 0)), 'hL': ((0, -10 * hold(p), 0), (0, -.015 * hold(p), .10 * hold(p)))}, False); return c.finish()

# ---------- 19 The Inspector ----------
def facebase(c, J, tint, R, bone='head', lens=True, nose=1., cell=.0085):
    """A gaunt face without a mouth: skull, brow, cheekbones, nose, ears; round clouded lenses."""
    f = c.part('face', 'skin', cell, .5, k=.03); u = J['u']; h = J['head']; S = J['headsize'] / .17; Q = lambda x, y, z: h + V(x, y, z) * S; o = dict(tint=tint)
    f.ell(Q(0, .012, .092), V(.074, .092, .088) * S, bone, **o); f.ell(Q(0, -.022, .035), V(.055, .062, .075) * S, bone, k=.05, **o); f.ell(Q(0, -.052, -.012), V(.030, .026, .022) * S, bone, k=.035, **o); f.cap(J['neck'] + V(0, .0, -.02) * u, h + V(0, .012, .02) * u, .044 * u, .042 * u, 'neck', d=('wrinkle', .006, 9), **o)
    for x in (1, -1):
        f.cap(Q(x * .012, -.082, .098), Q(x * .055, -.062, .100), .013 * S, .012 * S, bone, k=.02, **o); f.ell(Q(x * .030, -.090, .076), V(.021, .020, .016) * S, bone, carve=True, tint=np.array(tint) * .35, k=.02); f.ell(Q(x * .050, -.050, .048), V(.020, .022, .012) * S, bone, k=.03, **o); f.ell(Q(x * .050, -.050, .016), V(.012, .025, .026) * S, bone, carve=True, tint=np.array(tint) * .7, k=.04)
        f.ell(Q(x * .076, .012, .065), V(.009, .020, .032) * S, bone, rot=(-12, 0, x * 22), k=.012, **o); f.cap(J['neck'] + V(x * .034, -.03, -.03) * u, h + V(x * .030, -.005, .02) * u, .010 * u, .008 * u, 'neck', k=.02, **o)
    f.chain([Q(0, -.083, .088), Q(.001, -.098, .062), Q(.002, -.110, .044)], np.array([.009, .010, .0125]) * S * nose, bone, k=.014, **o); [f.ell(Q(x * .010, -.098, .040), V(.008, .010, .007) * S, bone, k=.010, **o) for x in (1, -1)]
    if lens:
        for x in (1, -1): p = Q(x * .034, -.092, .076); d = unit(V(x * .10, -1, -.02)); R.lathe([(.026 * S, -.012 * S), (.030 * S, 0), (.030 * S, .008 * S), (.0255 * S, .009 * S), (.025 * S, .003 * S)], p, d, bone, 'metal', (.34, .29, .22), n=18); R.lathe([(.0255 * S, .003 * S), (.016 * S, .0075 * S), (0, .009 * S)], p, d, bone, 'porcelain', (.52, .54, .47), n=18); R.tube([p + V(x * .028, .01, .005) * S, Q(x * .073, -.02, .080), Q(x * .080, .018, .078)], .0028 * S, bone, 'metal', (.34, .29, .22), n=4, sub=1)
        R.tube([Q(-.008, -.100, .080), Q(0, -.105, .085), Q(.008, -.100, .080)], .003 * S, bone, 'metal', (.34, .29, .22), n=4)
    return f, Q
def felthat(q, at, r, tint, tilt=(8, 3, 0), crown=.95, brim=1.62, bone='head'):
    R = rotm(tilt); p = lambda *a: np.asarray(at) + R @ (V(*a) * r); o = dict(tint=tint, bone=bone); q.ell(at, V(brim, brim * 1.08, .07) * r, rot=tilt, d=('lump', .05 * r, 1.4 / r), k=.02, **o); q.cap(p(0, 0, .12), p(0, .03, crown), .96 * r, .78 * r, flat=.9, k=.03, d=('lump', .03 * r, 2 / r), **o); q.cap(p(0, -.7, crown + .72), p(0, .55, crown + .62), .24 * r, bone=bone, carve=True, k=.12 * r, tint=tint); [q.ell(p(x * .62, -.72, crown + .28), V(.22, .35, .30) * r, bone, carve=True, k=.15 * r, tint=tint) for x in (1, -1)]; q.ell(p(0, 0, .24), V(.93, 1.0, .14) * r, rot=tilt, tint=np.array(tint) * .45, bone=bone, k=.004)
def the_inspector():
    c = Creature('factory-the-inspector', 3.4, 8000, seed=191, near='tilt'); J = biped(c, 3.2, arm=1.03, hunch=7, shoulder=.92, neck=1.25, spread=5, elbow=12, asym=.04, finger=1.25); u = J['u']; n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']
    fo, ha, el = J['fore.L'].copy(), J['hand.L'].copy(), None
    a = J['arm.L']; f2 = a + V(.09, .02, -.27) * u; w2 = ch + V(.02, -.245, .035) * u; d = unit(w2 - f2); p2 = w2 + d * .10 * u; nw = {'fore.L': f2, 'hand.L': w2, 'palm.L': p2}
    for i in range(5): b = p2 + V(-.0, -.012, (.045 if i == 0 else (2.5 - i) * .021)) * u - d * (.05 * u if i == 0 else 0); t = unit(d + V(-.2, .28 if i else -.05, .6 if i == 0 else 0)); nw[f'f{i}.L'] = b; nw[f't{i}.L'] = b + t * [.065, .085, .095, .088, .068][i] * 1.2 * u
    J.update(nw); NX = kit.NEXT
    for b in c.order:
        k, _, sd = b.partition('.'); e = ('.' + sd) if sd else ''
        if k in NX: c.bones[b]['h'], c.bones[b]['t'] = np.array(J[b], 'f8'), np.array(J[NX[k] + e], 'f8')
    human(c, thin=.62, tint=(.50, .48, .44), tris=1900, keep=('hand',), eyes=False); R = Raw(c); T = (.40, .40, .39); q = c.part('coat', 'cloth', .0145, 1.15, k=.03)
    pants(c, q, J, (.20, .20, .20), .95, boot=(.12, .10, .09), bm='leather', high=.35); jacket(c, q, J, .62, T, .95, 1.28, folds=6, depth=.09, d=CR(.016, 3)); sleeves(c, q, J, T, .95, to=.96, d=CR(.022, 4), hole=True); lapels(q, J, np.array(T) * .85, L=.4)
    q.box((.018 * u, -.30, 1.3), (.006, .20, .75), .003, 'hips', carve=True, tint=(.12, .12, .12), k=.004); q.cap(hp + V(0, 0, .045) * u - V(0, 0, .022) * u, hp + V(0, 0, .045) * u + V(0, 0, .022) * u, .01, bone='hips', tint=T)
    q.ell(hp + V(0, 0, .055) * u, V(.172, .146, .021) * u, 'hips', tint=np.array(T) * .75, k=.005); q.box(hp + V(-.02, -.146, .055) * u, V(.024, .008, .026) * u, .004, 'hips', mat='metal', tint=(.4, .34, .25), k=.003)
    for x in (1, -1): q.box(hp + V(x * .115, -.155, -.12) * u, V(.052, .010, .022) * u, .006, 'hips', (0, x * 12, x * 32), tint=np.array(T) * .82, k=.004)
    for z in (.36, .20, -.10, -.28, -.46): R.lathe([(.020, 0), (.020, .010), (.013, .014), (0, .010)], hp + V(.035, -.158 if z < .1 else -.150, z * .55) * u, (0, -1, 0), 'hips' if z < .1 else 'spine', 'metal', (.10, .09, .09), n=10)
    facebase(c, J, (.60, .56, .50), R); fh = c.part('hat', 'cloth', .012, .4, k=.02); felthat(fh, h + V(0, .004, .140) * u, .083 * u, (.27, .26, .25), tilt=(9, 4, 0)); c.eye(h + V(0, .05, .1) * u, .004, 'head')
    # clipboard held to the chest, face outward; pencil hand hangs
    cp = w2 + V(-.045, -.048, .02) * u; rt = (-7, 9, 4); M = rotm(rt); R.box(cp, V(.118, .008, .160) * u, 'hand.L', 'metal', (.36, .24, .15), rot=rt, b=.006)
    for k, (dx, dz, ry) in enumerate(((0, 0, 0), (.012, -.006, 3), (-.008, -.004, -2.5))): R.box(cp + M @ V(dx, -.0105 - .002 * k, dz - .008) * u, V(.105, .001, .143) * u, 'hand.L', 'porcelain', (.62, .58, .47), R=M @ rotm((0, ry, 0)), b=.001)
    for k in range(9): R.box(cp + M @ V(-.03 + .012 * (k % 3), -.0165, .095 - .022 * k) * u, V(.055 - .012 * (k % 3), .0006, .0025) * u, 'hand.L', 'porcelain', (.14, .13, .12), R=M, b=.0005)
    R.box(cp + M @ V(0, -.018, .150) * u, V(.045, .008, .014) * u, 'hand.L', 'metal', (.5, .46, .4), R=M); g_ = J['palm.R']; R.tube([g_ + V(.0, -.10, -.02), g_ + V(.02, -.02, -.20)], .010, 'hand.R', 'metal', (.45, .30, .10), n=6, sub=1); R.done(.55)
    c.anim('near', 4, lambda p: {'arm.R': (-34 * hold(p), 0, 0), 'fore.R': (-72 * hold(p), 0, 34 * hold(p)), 'hand.R': (6 * S_(p, 9) * hold(p), 0, 6 * S_(p, 7) * hold(p)), 'arm.L': (9 * hold(p), 4 * hold(p), 0), 'fore.L': (14 * hold(p), 0, 0), 'head': (9 * twitch(p, .5, .08), 0, 0)}); return c.finish()

# ---------- 20 Bald Boar ----------
def bald_boar():
    c = Creature('factory-bald-boar', 2.1, 8000, seed=201); T = (.47, .43, .40); J = quadruped(c, 1.62, length=1.25, legs=.50, neck=.32, neckup=8, headlen=.52, tail=.35, tailup=-35, girth=1.42, thin=1.1, foot='hoof', mat='skin', tint=T, ribs=.15); q = c.parts[0]; q.cell = .013; h, no = J['head'], J['nose']; beasthead(c, 'boar', h, no, q, mat='skin', tint=T, ears=1.1, eyes=(.8, .6, .35))
    FO = []; d = ('wrinkle', .018, 5); B = {k: c.bones[k]['h'] for k in ('hips', 'spine', 'chest', 'neck', 'neck2')}; ch, hp, nk = B['chest'], B['hips'], B['neck']
    for i, (p0, bn, a0, a1, rr) in enumerate(((lerp(ch, nk, .15), 'chest', -140, 150, .050), (lerp(ch, nk, .50), 'chest', -165, 130, .060), (lerp(ch, nk, .85), 'neck', -140, 170, .062), (lerp(nk, h, .30), 'neck', -170, 160, .052), (lerp(nk, h, .62), 'neck2', -150, 150, .042), (lerp(hp, ch, .42), 'spine', 35, 150, .045), (lerp(hp, ch, .30), 'spine', -150, -30, .045), (lerp(hp, ch, .10), 'hips', 40, 160, .050), (lerp(hp, ch, .02), 'hips', -160, -45, .050))):
        P = []
        for t in np.linspace(a0, a1, 13): r = math.radians(t); d_ = V(math.sin(r), 0, math.cos(r)); P.append(hit(q, p0 + d_ * 1.3 + V(0, .10 * math.sin(r * 1.5 + i) + .05 * math.sin(3 * r + 2 * i), 0), -d_, 1.3) + d_ * (-.012 + .025 * (math.cos(r) < -.3)))
        L_ = len(P); FO.append((P, [rr * (.35 + .65 * math.sin(math.pi * (.08 + .84 * j / (L_ - 1)))) for j in range(L_)], bn))
    for i, (P, rs, bn) in enumerate(FO): q.chain(P, rs, bn, tint=np.array(T) * (.86 + .06 * (i % 3)), d=('wrinkle', .010, 8), k=.060)
    q.chain([ch + V(0, .05, .44), lerp(ch, nk, .5) + V(0, 0, .48), nk + V(0, 0, .40)], [.12, .15, .10], 'chest', tint=np.array(T) * .9, k=.16, d=('lump', .02, 5))
    for s_, x in (('L', 1), ('R', -1)):
        for l, w0, foot in (('fleg', .19, 'ffoot.'), ('hleg', .23, 'hfoot.')):
            p0, p1, p2 = (c.bones[f'{l}{k}.{s_}']['h'] for k in range(3)); p3 = c.bones[f'{l}2.{s_}']['t']; q.ell(lerp(p0, p1, .35), (w0 * .78, w0 * 1.15, w0 * 1.35), f'{l}0.{s_}', tint=T, k=.10, d=CR(.014, 5)); q.chain([lerp(p0, p1, .4), p1, p2, lerp(p2, p3, .8)], [w0 * .62, .105, .070, .062], [f'{l}0.{s_}', f'{l}1.{s_}', f'{l}2.{s_}'], tint=np.array(T) * .92, k=.05, d=('wrinkle', .010, 7))
    F = unit(no - h); hl = np.linalg.norm(no - h); up = unit(np.cross(V(1, 0, 0), F)); up = up if up[2] > 0 else -up; Q = lambda x, y, z: h + V(x, 0, 0) + F * y * hl + up * z
    for i, (x, y, L, cu, r) in enumerate(((1, .80, .40, 1., .040), (-1, .78, .29, .75, .038), (1, .64, .24, .5, .030), (-1, .62, .34, 1.2, .032))): b = c.parts[0]; p0 = Q(x * .10, y, -.10); b.chain([p0, p0 + V(x * .10, -.03, .02), p0 + V(x * (.15 + .02 * cu), -.07, L * .5), p0 + V(x * (.11 - .03 * cu), -.05 + .05 * cu, L)], [r, r * .95, r * .7, r * .15], 'head', mat='bone', tint=(.60, .53, .38), k=.012, d=('crack', .004, 9)); b.ell(p0 + V(x * .01, 0, 0), .058, 'head', tint=(.40, .32, .29), k=.03)
    c.dirt = .5; return c.finish()

# ---------- more hard pieces ----------
def bar(R, a, b, w, bone, tint, mat='metal'): return R.tube([a, b], w, bone, mat, tint, n=4, sub=1)
def drum(R, at, ax, s, bone, tint, mat='metal', lid=True, open_=False):
    """Oil drum: rims, two rolled hoops, lid with bungs. s = height."""
    r = .33 * s; B = basis(ax); at = np.asarray(at, 'f8'); g = R.c.rng; pr = [(0, .02), (r * .95, .02), (r * .95, 0), (r * 1.03, 0), (r * 1.03, .035), (r, .045), (r, .32), (r * 1.045, .335), (r * 1.045, .355), (r, .37), (r, .64), (r * 1.045, .655), (r * 1.045, .675), (r, .69), (r, .955), (r * 1.03, .965), (r * 1.03, 1.), (r * .95, 1.), (r * .95, .975), (0, .975)]
    tt = [np.array(tint) * (RUST[0] / .55 * .8 if i in (4, 7, 11, 15) else 1) for i in range(len(pr) - 1)]; R.lathe([(q, h * s) for q, h in pr], at, ax, bone, mat, tint, n=18, tints=tt, wob=.012)
    if lid: R.lathe([(r * .16, 0), (r * .16, .02 * s), (0, .022 * s)], at + B @ V(r * .6, 0, .975 * s), ax, bone, 'metal', (.35, .30, .25), n=7)
def plate(R, a, b, ra, rb, t0, t1, bone, tint, th=.03, n=8, front=(0, -1, 0), mat='metal', bolts=0, flare=0.):
    """Bent steel plate around the axis a->b, from angle t0 to t1 (0 = front, + = its left), with thickness and bolts."""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); ax = unit(b - a); F = unit(np.asarray(front, 'f8') - ax * (ax @ np.asarray(front, 'f8'))); S = np.cross(ax, F); S = S if S @ V(1, 0, 0) >= -1e-6 else -S; t = np.radians(np.linspace(t0, t1, n)); D = F[None] * np.cos(t)[:, None] + S[None] * np.sin(t)[:, None]; g = R.c.rng; j = g.normal(0, .012, (n, 2)) * (ra + rb)
    O = [p + D * (r + j[:, :1] * .4) + ax * j[:, 1:] for p, r in ((a, ra), (b, rb))]; I = [o - D * th for o in O]; v = np.concatenate(O + I); nn = np.concatenate([np.tile(D, (2, 1)), -np.tile(D, (2, 1))]); m = 2 * n; f = []
    for q in range(n - 1): f += [(q, q + 1, q + n + 1), (q, q + n + 1, q + n), (m + q, m + q + n + 1, m + q + 1), (m + q, m + q + n, m + q + n + 1)]
    R.add(mat, v, nn, f, tint, bone)
    for (p, q, d) in ((O[0], I[0], -ax), (O[1], I[1], ax)): R.add(mat, np.concatenate([p, q]), np.tile(d, (2 * n, 1)), [t_ for i in range(n - 1) for t_ in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))], np.array(tint) * 1.2, bone)
    for i, sg in ((0, -1), (n - 1, 1)): e = np.array([O[0][i], O[1][i], I[0][i], I[1][i]]); R.add(mat, e, np.tile(unit(np.cross(ax, D[i])) * sg, (4, 1)), [(0, 1, 3), (0, 3, 2)], np.array(tint) * 1.2, bone)
    for i in range(bolts): k = int(round((i + .5) / bolts * (n - 1))); [R.bolts([lerp(O[w][k], O[1 - w][k], .10)], D[k], .016 * R.c.height / 4, bone) for w in (0, 1)]
def truss(R, a, b, w0, w1, n, bone, tint, r=.03, up=(0, 0, 1)):
    """Lattice girder: three chords and zigzag bars."""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); B = basis(b - a, up); C = [[lerp(a, b, i / n) + (B[:, 0] * math.cos(t) + B[:, 1] * math.sin(t)) * lerp(w0, w1, i / n) for i in range(n + 1)] for t in (.52, 2.62, 4.71)]
    for k in range(3):
        bar(R, C[k][0], C[k][n], r, bone, tint); o = C[(k + 1) % 3]
        for i in range(n): bar(R, C[k][i] if i % 2 else o[i], o[i + 1] if i % 2 else C[k][i + 1], r * .55, bone, np.array(tint) * .85); (i or k >= 0) and bar(R, C[k][i], o[i], r * .5, bone, np.array(tint) * .8)
    return C
def hit(q, o, d, far=9.):
    """Where a ray meets the sculpted part q (so that things can be laid on its surface)."""
    o, d = np.asarray(o, 'f8'), unit(d); t = 0.
    for _ in range(90):
        p = (o + d * t).astype('f4')[None]; e = min(float(kit.dist(P, p, False)[0]) for P in q.P if not P['carve']); t += max(e * .8, .004)
        if e < .006 or t > far: break
    return o + d * t
def gasmask(c, q, R, H, s, bone, rot, tint, mask=(.12, .12, .11), lens=(.42, .43, .33), hood=True):
    """Suit hood with a rubber gas mask: two clouded lenses, breathing valve, side filter. H = middle of the head, s = body scale; front -Y turned by rot."""
    M = rotm(rot); P = lambda x, y, z: np.asarray(H) + M @ (V(x, y, z) * s); o = dict(bone=bone); D = lambda x, y, z: M @ unit(V(x, y, z))
    if hood: q.ell(P(0, .018, .012), V(.108, .120, .130) * s, rot=rot, mat='rubber', tint=tint, d=CR(.012 * s, 4.5), k=.03 * s, **o); q.ell(P(0, .06, -.075), V(.100, .095, .085) * s, rot=rot, mat='rubber', tint=tint, d=CR(.014 * s, 5), k=.05 * s, **o)
    m = dict(mat='rubber', tint=mask, k=.012 * s); q.ell(P(0, -.058, -.012), V(.080, .070, .100) * s, rot=rot, **m, **o); q.ell(P(0, -.108, -.062), V(.044, .040, .042) * s, rot=rot, mat='rubber', tint=mask, k=.02 * s, **o); q.cap(P(0, -.115, .045), P(0, -.122, -.03), .015 * s, .018 * s, mat='rubber', tint=mask, k=.02 * s, **o)
    ring = [P(math.sin(a) * .083, -.068 + .03 * abs(math.sin(a)), -.008 + math.cos(a) * .106) for a in np.linspace(0, 6.283, 13)]; q.chain(ring, [.010 * s] * 13, bone, mat='rubber', tint=np.array(mask) * 1.5, k=.004 * s)
    for x in (1, -1): p = P(x * .037, -.112, .022); d = D(x * .34, -1, .02); R.lathe([(.040 * s, -.02 * s), (.040 * s, .008 * s), (.036 * s, .013 * s), (.031 * s, .013 * s), (.030 * s, .004 * s)], p, d, bone, 'metal', (.36, .32, .27), n=16); R.lathe([(.031 * s, .004 * s), (.02 * s, .009 * s), (0, .011 * s)], p, d, bone, 'porcelain', np.array(lens) * (.8 if x > 0 else 1), n=16)
    R.lathe([(.034 * s, -.02 * s), (.034 * s, .018 * s), (.038 * s, .018 * s), (.038 * s, .062 * s), (.030 * s, .066 * s), (.030 * s, .060 * s), (0, .060 * s)], P(0, -.135, -.072), D(0, -1, -.42), bone, 'metal', (.36, .37, .30), n=14); R.lathe([(.022 * s, 0), (.022 * s, .014 * s), (0, .016 * s)], P(-.066, -.095, -.055), D(-1, -.6, -.1), bone, 'metal', (.30, .27, .23), n=10)
    return P, D
def strand(R, pts, w, bones, col, mat='glow', fade=(.0, 1., .0), n=3):
    """Thin thread of light: colour fades along it."""
    k = len(pts); f = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(fade)), fade); rr = w * (.25 + .75 * np.sin(np.linspace(.35, 2.95, k))); g = R.M.setdefault(mat, []); R.tube(pts, rr, bones, mat, (1, 1, 1), n=n, sub=1); v, nn, ff, t, W = g[-1]; g[-1] = (v, nn, ff, np.repeat(np.asarray(col)[None] * f[:, None], n, 0), W)

# ---------- 21 The Foreman ----------
def the_foreman():
    c = Creature('factory-the-foreman', 4.6, 10000, seed=211, near='lean'); J = biped(c, 4.3, arm=1.10, hunch=17, shoulder=1.14, neck=.95, spread=10, elbow=14, finger=1.1, asym=.05, head=.95); u = J['u']; n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; R = Raw(c); g = c.rng
    T = (.37, .35, .27); q = c.part('coat', 'cloth', .018, 1.2, k=.04); pants(c, q, J, (.25, .25, .24), 1.12, boot=(.22, .17, .13), bm='leather', high=.5); jacket(c, q, J, 1.55, T, 1.16, 1.2, folds=7, depth=.09, ragged=.13, deep=1.15); sleeves(c, q, J, T, 1.16, to=.95); lapels(q, J, (.24, .20, .15), -.02, 1.1)
    q.box((-.01 * u, -.45, 1.9), (.010, .32, 1.1), .003, 'hips', carve=True, tint=(.08, .07, .06), k=.004); [q.cap(V(x, -.6, 1.45), V(x + g.uniform(-.05, .05), -.3, 1.45 + L), .06, .008, 'hips', carve=True, tint=T, k=.01) for x, L in ((.28, .55), (-.33, .38), (.10, .2))]
    for x in (1, -1): q.box(hp + V(x * .105, -.185, -.09) * u, V(.060, .02, .065) * u, .012, 'hips', (4, x * 3, x * 24), tint=np.array(T) * .9, k=.005); q.box(hp + V(x * .105, -.202, -.035) * u, V(.064, .014, .020) * u, .008, 'hips', (0, x * 3, x * 24), tint=np.array(T) * .75, k=.003); q.box(ch + V(x * .095, -.158, .08) * u, V(.050, .014, .05) * u, .01, 'chest', (-12, 0, x * 14), tint=np.array(T) * .9, k=.005)
    for x in (1, -1): q.box(J['arm.' + 'RL'[x > 0]] + V(0, 0, .055) * u, V(.05, .085, .028) * u, .02 * u, 'clav.' + 'RL'[x > 0], (0, x * 18, 0), tint=np.array(T) * .72, k=.01)
    q.ell(hp + V(0, 0, .07) * u, V(.200, .172, .022) * u, 'hips', mat='leather', tint=(.20, .15, .11), k=.004); glove(q, J, (.33, .25, .17), 'leather', 1.08, cuff=False)
    # hard hat and caged lamp
    H = h + V(0, -.03, .055) * u; k = c.part('hat', 'paint', .012, .4, k=.012); Y = (.52, .42, .17); A = H + V(0, .012, .075) * u; tr = (6, -5, 0); k.ell(A, V(.112, .130, .100) * u, 'head', rot=tr, tint=Y, d=('lump', .006, 5)); k.box(A + V(0, 0, -.12) * u, V(.3, .3, .115) * u, .004, 'head', tr, carve=True, tint=Y, k=.003); k.ell(A + V(0, -.018, .000) * u, V(.116, .150, .011) * u, 'head', rot=tr, tint=Y, k=.006); [k.cap(A + rotm(tr) @ (V(x, -.105, .055) * u), A + rotm(tr) @ (V(x, .11, .060) * u), .010 * u, bone='head', tint=Y, k=.012) for x in (-.03, 0, .03)]
    B = H + V(0, -.012, -.012) * u; Gd = (.19, .14, .035); R.lathe([(0, -.085), (.036, -.082), (.056, -.062), (.066, -.030), (.068, .01), (.062, .05), (.05, .065)] and [(a * u, b * u) for a, b in ((0, -.085), (.036, -.080), (.056, -.060), (.066, -.028), (.068, .012), (.062, .05), (.05, .07))], B, (0, 0, 1), 'head', 'glow', Gd, n=14, tints=[V(*Gd) * f for f in (.25, .5, .95, 1.1, .5, .15)])
    R.lathe([(.05 * u, .045 * u), (.085 * u, .05 * u), (.085 * u, .075 * u), (.05 * u, .08 * u)], B, (0, 0, 1), 'head', tint=IRON, n=16)
    for i in range(8): a = 6.283 * (i + .5) / 8; e = V(math.sin(a), -math.cos(a), 0); R.tube([B + (e * .080 + V(0, 0, .055)) * u, B + (e * .087 + V(0, 0, -.01)) * u, B + (e * .074 + V(0, 0, -.066)) * u, B + (e * .034 + V(0, 0, -.099)) * u, B + V(0, 0, -.104) * u], .0048 * u, 'head', 'metal', (.36, .30, .25), n=5, sub=2)
    for z, r in ((.018, .087), (-.045, .081)): R.tube([B + V(math.sin(a) * r, -math.cos(a) * r, z) * u for a in np.linspace(0, 6.283, 13)], .0045 * u, 'head', 'metal', (.36, .30, .25), n=5, sub=1)
    R.tube([B + V(0, .075, .02) * u, h + V(0, .085, -.02) * u, lerp(n, h, .3) + V(0, .03, 0) * u, n + V(0, .01, -.05) * u], .034 * u, ['head', 'head', 'neck', 'chest'], 'metal', (.24, .22, .20), n=9, sub=3); [R.lathe([(.040 * u, -.008 * u), (.042 * u, 0), (.040 * u, .008 * u)], lerp(n, h, t) + V(0, .03 + .035 * t, 0) * u, h - n, 'neck', tint=IRON, n=10) for t in (.1, .4, .7)]; R.tube([B + V(.03, .08, .03) * u, h + V(.09, .09, -.03) * u, n + V(.10, .08, .02) * u, ch + V(.13, .15, .05) * u, hp + V(.12, .19, .05) * u], .010 * u, ['head', 'neck', 'chest', 'chest', 'hips'], 'metal', (.11, .10, .10), n=5)
    p = hp + V(-.175, -.10, .03) * u; R.box(p, V(.030, .022, .055) * u, 'hips', 'metal', (.30, .28, .24), rot=(0, 0, -30)); R.tube([p + V(0, 0, .05) * u, p + V(-.01, -.01, .13) * u], .004 * u, 'hips', 'metal', (.4, .37, .33), n=4, sub=1); r = hp + V(.15, -.15, .03) * u; R.tube([r + V(math.cos(a) * .03, -.004, math.sin(a) * .03 - .03) * u for a in np.linspace(0, 6.283, 9)], .0035 * u, 'hips', 'metal', (.45, .38, .28), n=4, sub=1)
    for i in range(5): R.box(r + V(-.02 + .011 * i, -.006, -.085 - .008 * (i % 2)) * u, V(.004, .002, .030) * u, 'hips', 'metal', (.46, .38, .28), rot=(0, (i - 2) * 9, 20 * i), b=.002)
    for z in (.33, .20, .07, -.08): R.lathe([(.024, 0), (.024, .012), (.015, .016), (0, .012)], hp + V(.030, -.170, z) * u, (0, -1, 0), 'spine' if z > 0 else 'hips', tint=(.30, .24, .17), n=9)
    R.done(.5); c.dirt = .45; c.anim('near', 4, lambda p: {'head': (10 * hold(p), 0, 9 * S_(p, 2) * hold(p))}); return c.finish()

# ---------- 22 Cable Mother ----------
def cable_mother():
    c = Creature('factory-cable-mother', 4.3, 10000, seed=221, near='reach'); J = biped(c, 4.2, arm=1.18, hunch=13, shoulder=.92, neck=1.25, spread=9, elbow=20, finger=1.5, asym=.05); u = J['u']; n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; R = Raw(c); g = c.rng; K = [(.11, .11, .11), (.14, .13, .12), (.09, .10, .11), (.24, .09, .07), (.16, .15, .10), (.12, .15, .13)]; col = lambda: K[int(g.choice(6, p=[.3, .26, .22, .08, .07, .07]))]
    q = c.part('core', 'rubber', .018, .8, k=.05); D = ('twist', .012, 8)
    q.chain([hp + V(0, 0, -.05) * u, hp + V(0, 0, .06) * u, J['spine'] + V(0, .0, .02) * u, ch + V(0, 0, .03) * u, lerp(ch, n, .7)], np.array([.125, .115, .085, .105, .100]) * u, ['hips', 'spine', 'chest', 'chest'], tint=(.10, .10, .10), d=D); q.cap(n + V(-.13, 0, -.055) * u, n + V(.13, 0, -.055) * u, .055 * u, bone='chest', tint=(.1, .1, .1), d=D); q.cap(n, h + V(0, 0, .03) * u, .045 * u, .042 * u, 'neck', tint=(.1, .1, .1), d=D)
    [q.ell(ch + V(x * .062, -.082, .035) * u, V(.055, .05, .06) * u, 'chest', tint=(.1, .1, .1), d=D, k=.09) for x in (1, -1)]; m = h + V(0, -.01, .085) * u; q.ell(m, V(.078, .095, .110) * u, 'head', tint=(.10, .10, .10)); q.ell(m + V(0, -.05, -.05) * u, V(.050, .05, .065) * u, 'head', tint=(.10, .10, .10))
    q.robe([(0, hp[1], hp[2] + .02 * u, .115 * u, .105 * u), (0, .02, hp[2] - .22 * u, .17 * u, .16 * u), (0, .05, hp[2] * .4, .22 * u, .21 * u), (0, .12, .05, .30 * u, .30 * u)], ['hips'] * 3, folds=13, depth=.14, ragged=.0, tint=(.075, .075, .08), d=None)
    for s, x in (('L', 1), ('R', -1)):
        P = [J['clav.' + s], J['arm.' + s], lerp(J['arm.' + s], J['fore.' + s], .5), J['fore.' + s], lerp(J['fore.' + s], J['hand.' + s], .5), J['hand.' + s], J['palm.' + s]]; bs = ['clav.' + s, 'arm.' + s, 'arm.' + s, 'fore.' + s, 'fore.' + s, 'hand.' + s, 'hand.' + s]; q.chain(P, np.array([.04, .034, .028, .026, .022, .018, .020]) * u, bs[:-1], tint=(.09, .09, .09), k=.02)
        for i in range(7): a0 = i * .9 + g.uniform(-.2, .2); tw = 1.0 if i < 4 else -.8; R.tube([p + V(math.cos(a0 + tw * j), math.sin(a0 + tw * j), .15) * u * [.045, .046, .040, .038, .032, .026, .022][j] for j, p in enumerate(P)], .0125 * u * g.uniform(.7, 1.2), bs, 'rubber', col(), n=5, sub=2)
        for i in range(5):
            b, t = J[f'f{i}.{s}'], J[f't{i}.{s}']; fb = f'f{i}.{s}'; pm = lerp(J['hand.' + s], J['palm.' + s], .4); R.tube([pm, lerp(pm, b, .8), b, lerp(b, t, .6)], .0125 * u, ['hand.' + s, 'hand.' + s, fb, fb], 'rubber', col(), n=6, sub=2); e = lerp(b, t, .58); [R.tube([e, e + (t - b) * .30 + g.normal(0, .006, 3), e + (t - b) * .62 + g.normal(0, .018, 3)], (.0048 * u, .0022 * u), fb, 'metal', (.58, .33, .18), n=3, sub=1) for _ in range(3)]
    for i in range(24):   # cables over chest, waist and down into the skirt and the train
        a = 6.283 * i / 24 + g.uniform(-.1, .1); e = V(math.sin(a), -math.cos(a), 0); f = lambda r, z, y=0.: V(e[0] * r * u, e[1] * r * u * .92 + y, z); back = max(0, -e[1]) if False else max(0, e[1]); L = 1.1 + 2.0 * back * g.uniform(.7, 1.2) + g.uniform(0, .5); far = unit(e + V(g.uniform(-.3, .3), .55, 0)); gz = f(.33 + .04 * g.random(), .05, .12)
        pts = [f(.115, n[2] - .06 * u, n[1]), f(.125, ch[2], ch[1]), f(.105, J['spine'][2], J['spine'][1]), f(.145, hp[2] - .04 * u, hp[1]), f(.205 + .02 * g.random(), hp[2] * .62, .02), f(.27, hp[2] * .22, .07), gz, gz + far * L * .5 + V(0, 0, -.01), gz + far * L + V(g.uniform(-.3, .3), g.uniform(-.2, .2), -.015)]; R.tube(pts, [.012 * u, .013 * u, .013 * u] + [.017 * u * g.uniform(.7, 1.35)] * 6, ['chest', 'chest', 'spine', 'hips', 'hips', 'hips', 'root', 'root', 'root'], 'rubber', col(), n=5, sub=2)
        if i % 3 == 0: p, d = pts[-1], unit(pts[-1] - pts[-2]); [R.tube([p, p + d * .10 + g.normal(0, .02, 3), p + d * .2 + g.normal(0, .05, 3)], .008, 'root', 'metal', (.58, .33, .18), n=3, sub=1) for _ in range(3)]
    for i in range(78):   # hair of wires over the face
        a = g.uniform(-2.7, 2.7); top = m + V(math.sin(a) * .045, -math.cos(a) * .05, .100) * u; r1 = g.uniform(.088, .105); e = V(math.sin(a), -math.cos(a), 0); L = g.uniform(.35, .95) * (1.15 if abs(a) > 1 else .85); p1 = m + (e * V(.9, 1.12, 0) * r1 + V(0, 0, .03)) * u; p2 = m + (e * V(1.0, 1.15, 0) * (r1 + .012) + V(g.uniform(-.01, .01), 0, -.10)) * u; p3 = V(p2[0] * 1.35 + g.uniform(-.05, .05), min(p2[1], p2[1]) - .06 * (e[1] < 0) + .10 * (e[1] > .2), p2[2] - .30 * L * u); p4 = p3 + V(g.uniform(-.05, .05), g.uniform(-.04, .06), -.34 * L * u)
        R.tube([top, p1, p2, p3, p4], [.0045 * u, .0048 * u, .0045 * u, .004 * u, .003 * u], ['head', 'head', 'head', 'neck' if L < .6 else 'chest', 'chest'], 'rubber', K[int(g.choice([0, 1, 2, 2, 0, 3, 5]))], n=3, sub=2)
        if i % 4 == 0: R.tube([p4, p4 + V(g.uniform(-.02, .02), -.01, -.09)], .004 * u, 'chest', 'metal', (.58, .33, .18), n=3, sub=1)
    c.eye(m + V(.026, -.097, -.012) * u, .010 * u, 'head', (.8, .75, .6)); R.done(.6); return c.finish()

# ---------- 23 Waste Slug ----------
def waste_slug():
    c = Creature('factory-waste-slug', 3.2, 10000, seed=231); g = c.rng; R = Raw(c); Y = np.array([3.6, 2.7, 1.9, 1.0, .1, -.8, -1.7, -2.5]); Z = [.12, .42, .72, .95, 1.02, .98, .86, .80]; W = [.10, .52, .86, 1.08, 1.16, 1.08, .86, .60]; Ht = [.10, .44, .78, 1.06, 1.16, 1.08, .84, .58]; bn = []; par = 'root'; T = np.array((.40, .39, .35))
    for i in (4, 3, 2, 1): par = c.bone(f't{i}', (0, Y[i], .6), (0, Y[i - 1], .5), par); bn.append(par)
    par = 'root'
    for i in (4, 5, 6): par = c.bone(f'f{i}', (0, Y[i], .8), (0, Y[i + 1], .8), par)
    c.bone('head', (0, -2.2, .85), (0, -2.9, .85), par); b = ['t1', 't1', 't2', 't3', 't4', 'f5', 'f6', 'head']; q = c.part('body', 'wetskin', .024, 1., k=.22); D = CR(.045, 2.4)
    for i in range(7): q.ell((0, (Y[i] + Y[i + 1]) / 2, (Z[i] + Z[i + 1]) / 2), ((W[i] + W[i + 1]) / 2, .82, (Ht[i] + Ht[i + 1]) / 2), b[i + 1] if i < 3 else b[i], tint=T * (.9 + .1 * (i % 2)), d=D)
    q.ell((0, -1.05, 1.36), (.98, 1.15, .74), 'f5', tint=T * .82, d=('wrinkle', .035, 3.2), k=.06); q.cap((0, -2.2, .72), (0, -2.85, .66), .52, .34, 'head', tint=T, d=CR(.03, 4)); q.ell((0, -3.10, .50), (.22, .16, .15), 'head', tint=T * .9, k=.1, d=('wrinkle', .015, 9)); q.ell((0, -3.24, .44), (.12, .12, .05), 'head', carve=True, tint=(.10, .09, .08), k=.05)
    for x in (1, -1):   # frill of the foot, tentacles
        P = [V(x * w * 1.04, y, .11 + .05 * math.sin(j * 2.1)) for j, (y, w) in enumerate(zip(np.linspace(3.5, -2.9, 26), np.interp(np.linspace(3.5, -2.9, 26), Y[::-1], W[::-1])))]
        for j in range(25): q.cap(P[j], P[j + 1], .10, .10, b[min(7, int(np.argmin(abs(Y - P[j][1]))))], tint=(.30, .27, .21), k=.07, d=('wrinkle', .015, 8))
        e = V(x * .52, -3.35, 1.62 - .12 * (x < 0)); q.chain([V(x * .18, -2.75, .92), V(x * .30, -3.05, 1.25), V(x * .42, -3.25, 1.48), e], [.12, .085, .065, .075], 'head', tint=T * 1.05, k=.05, d=('rib', .007, 9)); q.ell(e + V(0, -.02, .03), .10, 'head', tint=(.50, .47, .38), k=.03); c.eye(e + V(x * .02, -.082, .05), .030, 'head', (.6, .6, .45)); q.chain([V(x * .16, -3.05, .60), V(x * .28, -3.38, .50), V(x * .30, -3.55, .36)], [.07, .05, .055], 'head', tint=T, k=.04, d=('rib', .006, 10))
    q.ell((.60, -1.25, 1.62), (.12, .16, .10), 'f5', carve=True, tint=(.14, .13, .11), k=.10)
    Dr = [(-.10, .95, 1.55, (-.25, .22, 1), 1.30, (.46, .36, .17), 't4'), (.62, .25, 1.35, (.62, -.12, 1), 1.22, RUST, 't4'), (-.66, -.20, 1.32, (-.75, -.1, .9), 1.15, (.38, .30, .22), 'f5'), (.42, 1.72, 1.10, (.5, .35, 1), 1.10, (.27, .33, .28), 't3'), (-.52, 1.95, .98, (-.55, .4, .9), 1.05, (.48, .30, .19), 't3'), (.05, 2.70, .55, (.15, .75, .8), .95, (.42, .33, .16), 't2'), (.10, -.28, 1.72, (.12, -.42, 1), 1.12, (.33, .30, .26), 'f5')]
    for (x, y, z, ax, s, t, bone) in Dr:
        p, ax = V(x, y, z), unit(V(*ax)); s0 = p - ax * .25; B = basis(ax); drum(R, s0 + ax * .12, ax, s, bone, t, mat='paint' if t[1] / t[0] > .72 else 'metal')
        ph = g.random() * 6; o = hit(q, p + ax * 1.6, -ax); base = o; pts = [hit(q, base + (B[:, 0] * math.cos(a) + B[:, 1] * math.sin(a)) * .33 * s * 1.10 + ax * .8, -ax, 2.2) for a in np.linspace(0, 6.283, 17)[:-1]]
        for i in range(16):
            a, b_ = pts[i], pts[(i + 1) % 16]
            if np.linalg.norm(a - b_) > .5: continue
            q.cap(a, b_, .085, .085, bone, tint=T * .72, k=.10, d=('wrinkle', .015, 8))
            if (i * 7 + int(ph * 9)) % 16 < 9: ia, ib = (lerp(v, base, .20) + ax * .062 for v in (a, b_)); R.tube([ia, ib], .032 * g.uniform(.6, 1.1), bone, 'glow', np.array(SICK) * .22 * g.uniform(.5, 1.1), n=4, sub=1)
    R.done(.5); A = lambda p, k: {**{n_: ((k * 2.0 * S_(p, 1, -.14 * i), 0, k * 1.6 * S_(p, 1, -.1 * i)), (0, 0, k * .035 * S_(p, 1, -.16 * i))) for i, n_ in enumerate(('t1', 't2', 't3', 't4'))}, **{f'f{i}': ((k * 1.4 * S_(p, 1, .13 * i), 0, k * 1.5 * S_(p, 1, .1 * i)), (0, 0, k * .03 * S_(p, 1, .15 * i))) for i in (4, 5, 6)}, 'head': (2.5 * S_(p, 1, .4), 0, 5 * S_(p, 1, .2))}
    c.anim('idle', 6, lambda p: A(p, .8), False); c.anim('move', 3.2, lambda p: A(p, 1.8), False); c.anim('near', 5, lambda p: {**A(p, .8), 'f5': (-5 * hold(p), 0, 0), 'f6': (-9 * hold(p), 0, 0), 'head': (-7 * hold(p) + 2 * S_(p, 2), 0, 8 * S_(p) * hold(p))}, False); return c.finish()

# ---------- 24 Yard Crane ----------
def yard_crane():
    c = Creature('factory-yard-crane', 5.4, 10000, seed=241); g = c.rng; R = Raw(c); PY, RU = (.44, .33, .13), (.36, .25, .18); c.kind = 'quad'; c.J = {'step': 2.6}
    c.bone('hips', (0, .5, 2.7), (0, 0, 2.7)); c.bone('chest', (0, -.3, 2.9), (0, -.7, 3.2), 'hips'); c.bone('neck', (0, -.55, 3.25), (0, -1.0, 4.5), 'chest'); c.bone('neck2', (0, -1.15, 4.9), (0, -2.0, 5.2), 'neck'); c.bone('head', (0, -2.15, 5.05), (0, -2.15, 4.0), 'neck2')
    for s, x in (('L', 1), ('R', -1)):
        for f, y, dy in (('f', -.62, -.75), ('h', .95, .70)):
            a = V(x * .55, y, 2.62); k = V(x * 1.35, y + dy * .55, 3.20 if f == 'f' else 3.02); m = V(x * 1.62, y + dy * 1.25, 1.45); e = V(x * 1.50, y + dy * 1.05, .22); par = 'chest' if f == 'f' else 'hips'
            for i, (p0, p1) in enumerate(((a, k), (k, m), (m, e))): par = c.bone(f'{f}leg{i}.{s}', p0, p1, par)
            c.bone(f'{f}foot.{s}', e, e + V(0, -.3, -.15), par); B = lambda i: f'{f}leg{i}.{s}'
            truss(R, a, k, .20, .17, 3, B(0), PY, .036, (1, 0, 0) if 0 else (0, 1, 0)); truss(R, k, m, .19, .14, 5, B(1), PY if (x > 0) == (f == 'f') else RU, .034, (0, 1, 0)); truss(R, m, e, .13, .09, 3, B(2), RU, .032, (0, 1, 0))
            for p, i, r in ((k, 1, .22), (m, 2, .17)): R.lathe([(0, -.20), (r * .5, -.20), (r * .5, -.15), (r, -.15), (r, .15), (r * .5, .15), (r * .5, .20), (0, .20)], p, (0, 1, 0), B(i), 'metal', (.30, .25, .21), n=12); R.bolts([p + V(math.cos(t) * r * .74, -.15, math.sin(t) * r * .74) for t in np.arange(5) * 1.257], (0, -1, 0), .02, B(i))
            F = f'{f}foot.{s}'; R.lathe([(.10, .26), (.12, .16), (.30, .10), (.34, .08), (.34, 0), (0, 0)], (e[0], e[1], 0), bone=F, mat='metal', tint=(.32, .25, .20), n=10, wob=.03); [R.beam(e + V(0, 0, .02), V(e[0] + math.cos(t) * .42, e[1] + math.sin(t) * .42, .05), .045, .03, F, tint=RU, bv=.004) for t in (-1.57, -.4, .9 if x > 0 else 2.2, 3.5)]
            R.tube([a + V(x * .1, 0, .2), lerp(a, k, .6) + V(0, 0, .42), k + V(x * .05, 0, .25), lerp(k, m, .4) + V(x * .25, 0, 0)], .022, [B(0), B(0), B(1), B(1)], 'metal', DARK, n=5)
    # chassis, cab, engine, winch
    for x in (.42, -.42): R.beam((x, -1.0, 2.62), (x, 1.45, 2.62), .07, .11, 'hips', 'metal', RU)
    [R.beam((-.5, y, 2.60), (.5, y, 2.60), .05, .09, 'hips', 'metal', RU) for y in (-.95, -.2, .6, 1.4)]; R.lathe([(0, -.05), (.52, -.05), (.52, .06), (.40, .06), (.40, .16), (0, .16)], (0, .15, 2.72), bone='hips', mat='metal', tint=(.27, .24, .21), n=20); R.box((0, .25, 2.93), (.62, 1.05, .05), 'hips', 'metal', RU)
    ca = V(.33, -.38, 3.45); R.box(ca + V(0, 0, -.32), (.30, .40, .16), 'hips', 'paint', PY); R.box(ca + V(0, 0, .47), (.33, .45, .035), 'hips', 'paint', (.36, .26, .12)); [R.beam(ca + V(x, y, -.18), ca + V(x * .97, y * .97, .45), .028, .028, 'hips', 'paint', PY) for x in (-.27, .27) for y in (-.37, 0, .37)]; R.box(ca + V(0, .10, .12), (.22, .22, .28), 'hips', 'black', (.02, .02, .02)); R.box(ca + V(0, -.372, .27), (.25, .010, .15), 'hips', 'ice', (.22, .26, .22), b=.004); R.box(ca + V(.275, -.19, .13), (.010, .16, .28), 'hips', 'ice', (.20, .24, .20), b=.004)
    R.box((-.22, .72, 3.28), (.36, .50, .30), 'hips', 'paint', PY); R.box((-.22, .72, 3.60), (.39, .53, .03), 'hips', 'paint', (.33, .24, .12)); [R.box((-.59, .72, 3.12 + .07 * i), (.012, .38, .015), 'hips', 'metal', (.2, .17, .15), rot=(0, 30, 0), b=.004) for i in range(6)]; R.lathe([(.06, 0), (.06, .55), (.075, .56), (.075, .62), (.05, .62)], (-.40, .95, 3.6), (0, .1, 1), 'hips', 'metal', RUST, n=9); R.box((0, 1.42, 3.15), (.62, .20, .36), 'hips', 'concrete', (.42, .40, .36), b=.04); R.bolts([(x, 1.63, z) for x in (-.45, .45) for z in (2.95, 3.35)], (0, 1, 0), .035, 'hips')
    R.lathe([(0, -.30), (.24, -.30), (.24, -.26), (.13, -.26), (.13, .26), (.24, .26), (.24, .30), (0, .30)], (-.28, -.12, 3.18), (1, 0, 0), 'hips', 'metal', (.30, .25, .20), n=14); [R.lathe([(.13, -.03), (.165, -.0), (.13, .03)], (-.28 + .062 * i, -.12, 3.18), (1, 0, 0), 'hips', 'metal', (.16, .15, .14), n=12) for i in range(-3, 4)]; R.gear((-.62, -.12, 3.18), (1, 0, 0), .27, .035, 'hips', 13, tint=(.38, .27, .20))
    a, m, t = V(-.05, -.62, 3.05), V(0, -1.15, 4.92), V(0, -2.15, 5.30); C = truss(R, a, m, .25, .19, 5, 'neck', PY, .036, (1, 0, 0)); truss(R, m, t, .18, .08, 4, 'neck2', PY, .032, (1, 0, 0)); R.lathe([(0, -.16), (.18, -.16), (.18, .16), (0, .16)], m, (1, 0, 0), 'neck2', 'metal', (.3, .25, .2), n=12); R.lathe([(0, -.05), (.17, -.05), (.17, -.03), (.13, -.02), (.13, .02), (.17, .03), (.17, .05), (0, .05)], t, (1, 0, 0), 'neck2', 'metal', (.34, .29, .24), n=14)
    R.tube([(-.28, -.12, 3.31), (-.12, -.6, 4.4), m + V(-.05, .22, .1)], .012, ['hips', 'neck', 'neck'], 'metal', (.2, .19, .18), n=4, sub=1); R.tube([m + V(-.05, .22, .1), t + V(0, .05, .17)], .012, 'neck2', 'metal', (.2, .19, .18), n=4, sub=1); [R.tube([t + V(x, -.15, 0), t + V(x * .7, -.10, -.85)], .012, 'head', 'metal', (.2, .19, .18), n=4, sub=1) for x in (-.045, .045)]; R.tube([(.1, 1.3, 3.5), (.12, .2, 4.35), m + V(.05, .15, .12)], .014, ['hips', 'hips', 'neck'], 'metal', (.2, .19, .18), n=4, sub=1)
    hb = t + V(0, -.10, -1.02); [R.box(hb + V(x, 0, 0), (.022, .15, .21), 'head', 'paint', PY, b=.015) for x in (-.085, .085)]; R.lathe([(0, -.05), (.15, -.05), (.15, -.03), (.11, 0), (.15, .03), (.15, .05), (0, .05)], hb + V(0, 0, .04), (1, 0, 0), 'head', 'metal', (.28, .24, .2), n=14); R.bolts([hb + V(x * .107, 0, .04) for x in (1,)], (1, 0, 0), .035, 'head'); R.lathe([(.05, 0), (.06, .02), (.06, .10), (.04, .12)], hb + V(0, 0, -.33), bone='head', mat='metal', tint=(.36, .3, .25), n=9)
    R.tube([hb + V(0, 0, -.28), hb + V(0, .0, -.42), hb + V(0, .13, -.55), hb + V(0, .14, -.74), hb + V(0, -.02, -.86), hb + V(0, -.19, -.78), hb + V(0, -.24, -.62), hb + V(0, -.27, -.54)], [.042, .045, .056, .066, .070, .056, .034, .010], 'head', 'metal', (.34, .26, .21), n=9, sub=3)
    for (x, y, z, L) in ((-.45, -.4, 2.55, .9), (.35, 1.2, 2.5, .7), (.1, .4, 2.5, 1.1)): R.tube([(x, y, z), (x + .05, y + .02, z - L * .5), (x - .03, y, z - L)], .018, 'hips', 'metal', DARK, n=4)
    R.done(.75); c.dirt = .4; c.anim('idle', 6, lambda p: {'head': (4 * S_(p, 2), 3 * S_(p, 1, .2), 6 * S_(p)), 'neck': (1.0 * S_(p), 0, 3 * S_(p, 1, .1)), 'neck2': (1.0 * S_(p, 1, .2), 0, 0)}); c.anim('near', 5, lambda p: {'neck': (12 * hold(p), 0, 0), 'neck2': (10 * hold(p), 0, 0), 'head': (-33 * hold(p) + 4 * S_(p, 2), 0, -8 * hold(p))}); c.anim('move', 2.6, lambda p: {'head': (7 * S_(p, 2), 4 * S_(p), 0)}); return c.finish()

# ---------- 25 The Night Crew ----------
def the_night_crew():
    c = Creature('factory-the-night-crew', 3.4, 10000, seed=251, near='tilt'); J = biped(c, 3.25, arm=1.05, hunch=14, shoulder=1.62, neck=1.05, spread=15, elbow=18, knee=8, asym=.05); u = J['u']; g = c.rng
    for b in [b for b in c.order if b[0] == 'f' and b[1].isdigit()]: c.order.remove(b); del c.bones[b]
    for s, x in (('L', 1), ('R', -1)): J['thigh.' + s] += V(x * .10, 0, 0) * u; J['shin.' + s] += V(x * .12, 0, 0) * u; J['foot.' + s] += V(x * .12, 0, 0) * u; J['toe.' + s] += V(x * .13, 0, 0) * u
    for b in c.order:
        k, _, sd = b.partition('.')
        if k in ('thigh', 'shin', 'foot'): c.bones[b]['h'], c.bones[b]['t'] = J[b], J[kit.NEXT[k] + '.' + sd]
    n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; Ya, Gr, Wh = np.array((.60, .52, .29)), np.array((.44, .48, .40)), np.array((.64, .60, .51)); q = c.part('suit', 'rubber', .0145, 1.1, k=.05); R = Raw(c)
    pants(c, q, J, Gr, 1.12, mat='rubber', d=SG(.022 * u, 6), boot=(.13, .13, .12), high=.45)
    # three bodies, side by side, grown together
    HA = ch + V(.235, -.035, .335) * u; HB = ch + V(-.225, -.095, .255) * u; H0 = h + V(0, .0, .09) * u; c.bone('headA', HA + V(-.02, .03, -.11) * u, HA, 'chest'); c.bone('headB', HB + V(.02, .03, -.10) * u, HB, 'chest')
    F = CR(.020 * u, 3.4)
    q.chain([hp + V(0, 0, -.10) * u, hp + V(0, 0, .05) * u, ch + V(0, 0, 0) * u, n + V(0, .0, -.07) * u], np.array([.150, .150, .158, .115]) * u, ['hips', 'spine', 'chest'], tint=Ya, d=F, k=.03 * u); q.chain([hp + V(.13, 0, -.06) * u, ch + V(.16, .0, -.03) * u, ch + V(.20, 0, .13) * u], np.array([.125, .135, .105]) * u, ['hips', 'chest'], tint=Gr, d=F, k=.022 * u); q.chain([hp + V(-.13, 0, -.06) * u, ch + V(-.15, -.02, -.05) * u, ch + V(-.19, -.04, .09) * u], np.array([.125, .135, .105]) * u, ['hips', 'chest'], tint=Wh, d=F, k=.022 * u)
    for (x, t, b) in ((.075, Ya, 'hips'), (-.05, Wh, 'hips')): q.chain([hp + V(x, -.03, -.12) * u, hp + V(x * 1.3, -.04, -.30) * u, hp + V(x * 1.6, -.02, -.43) * u], np.array([.10, .085, .055]) * u, b, tint=t, d=SG(.02 * u, 6), k=.05 * u)
    q.ell(hp + V(.115, -.035, -.50) * u, V(.050, .075, .035) * u, 'hips', tint=(.13, .13, .12), k=.01, rot=(30, 0, 12))
    for x, y in ((.085, -.13), (-.080, -.14)): q.chain([ch + V(x * .8, y - .015, .14) * u, ch + V(x, y - .015, 0) * u, hp + V(x * .9, y + .005, .02) * u, hp + V(x * .8, y + .02, -.14) * u], [.012 * u] * 4, ['chest', 'spine', 'hips'], carve=True, tint=(.13, .12, .08), k=.03 * u)
    sleeves(c, q, J, Gr, 1.10, mat='rubber', d=SG(.017 * u, 7), to=.93, sides='L'); sleeves(c, q, J, Wh, 1.10, mat='rubber', d=SG(.017 * u, 7), to=.93, sides='R')
    def hand(b, w, pd, t, s=1., up=V(0, 0, 1), curl=.35):
        pd = unit(pd); B = basis(pd, up); q.cap(w, w + pd * .06 * u * s, .034 * u * s, .036 * u * s, b, tint=t, k=.012); p = w + pd * .085 * u * s; q.ell(p, .040 * u * s, b, tint=t, k=.02)
        for i in range(5):
            o = (i - 2.5) * .021 if i else -.040; a = p + B[:, 0] * o * u * s + pd * (.018 if i else -.02) * u * s; d1 = unit(pd + B[:, 0] * o * (6 if i else 16)); d2 = unit(d1 - B[:, 1] * curl * 1.6 - up * 0); L = [.05, .055, .062, .057, .045][i] * u * s; q.chain([a, a + d1 * L, a + d1 * L + d2 * L * .9], np.array([.0185, .0170, .0135]) * u * s, b, tint=t, k=.006)
        R.tube([w + (B[:, 0] * math.cos(a) + B[:, 1] * math.sin(a)) * .047 * u * s - pd * .02 * u for a in np.linspace(0, 6.283, 11)], .010 * u * s, b, 'metal', (.40, .38, .33), n=5, sub=1)
    Bk = (.15, .15, .14); [hand('hand.' + s, J['hand.' + s], J['palm.' + s] - J['hand.' + s], Bk, 1.05, V(1, 0, 0) if s == 'L' else V(-1, 0, 0)) for s in 'LR']
    def arm(k, a, e, w, t, hd, up, curl=.35):
        a, e, w = (np.asarray(v, 'f8') for v in (a, e, w)); c.bone('x' + k, a, e, 'chest'); c.bone('y' + k, e, w, 'x' + k); c.bone('z' + k, w, w + unit(hd) * .1, 'y' + k); q.chain([a, lerp(a, e, .5), e], np.array([.082, .068, .062]) * u, 'x' + k, tint=t, d=CR(.014 * u, 5), k=.04 * u); q.chain([e, lerp(e, w, .5), lerp(e, w, .95)], np.array([.064, .058, .052]) * u, 'y' + k, tint=t, d=SG(.016 * u, 7), k=.02 * u); q.cap(lerp(e, w, .86), lerp(e, w, .97), .056 * u, .058 * u, 'y' + k, tint=np.array(t) * .85, k=.004); hand('z' + k, w, hd, Bk, 1.05, up, curl)
    arm('1', ch + V(.02, -.06, .10) * u, ch + V(.10, -.24, -.10) * u, ch + V(-.03, -.38, .03) * u, Ya, V(-.25, -.8, .45), V(0, .4, 1), .1); arm('2', ch + V(-.20, -.02, -.02) * u, ch + V(-.31, -.14, -.21) * u, ch + V(-.17, -.33, -.26) * u, Wh * .95, V(.35, -.8, -.25), V(0, 0, 1), .6); arm('3', ch + V(.17, .07, .14) * u, ch + V(.36, .05, .30) * u, ch + V(.30, -.06, .46) * u, Ya * .85, V(-.55, -.55, .15), V(.3, -.2, 1), .55)
    k = c.part('heads', 'rubber', .0115, .8, k=.03); rots = ((4, 0, 0), (6, 20, 24), (30, -24, -20)); out = []
    for Hh, b, rt, t, nb in ((H0, 'head', rots[0], Ya, 'neck'), (HA, 'headA', rots[1], Gr, 'chest'), (HB, 'headB', rots[2], Wh, 'chest')): M = rotm(rt); k.cap(Hh + M @ V(0, .03, -.09) * u, Hh + V(0, .04, -.22) * u, .085 * u, .115 * u, nb, tint=t, d=CR(.014 * u, 5), k=.05 * u); out.append(gasmask(c, k, R, Hh, u * .98, b, rt, t))
    for (P, D), tb, e in ((out[0], 'head', ch + V(.0, -.17, .02) * u), (out[1], 'headA', ch + V(.11, -.165, -.06) * u), (out[2], 'headB', ch + V(-.10, -.18, -.10) * u)): a = P(0, -.185, -.100); R.tube([a, a + D(0, -.5, -1) * .06 * u, lerp(a, e, .55) + V(0, -.06, -.02) * u, e + V(0, -.02, .03) * u, e], .019 * u, [tb, tb, 'chest', 'chest', 'chest'], 'rubber', (.13, .13, .12), n=8, sub=5)
    bx = ch + V(0, -.165, -.075) * u; R.box(bx, V(.115, .028, .062) * u, 'chest', 'metal', (.36, .37, .29), rot=(4, 0, 3), b=.02); [R.lathe([(.024 * u, 0), (.024 * u, .012 * u), (0, .014 * u)], bx + V(x, -.028, .01) * u, (0, -1, 0), 'chest', 'metal', (.27, .24, .2), n=10) for x in (-.07, 0, .07)]
    w = ch + V(-.17, -.33, -.26) * u + unit(V(.35, -.8, -.25)) * .13 * u; R.tube([w + V(0, .03, .0), w + V(0, 0, .03), w + V(0, -.08, .02)], .012, 'z2', 'metal', (.3, .28, .25), n=5); R.box(w + V(0, -.02, -.10), (.075, .13, .075), 'z2', 'metal', (.42, .36, .18), b=.015); R.lathe([(.045, 0), (.045, .015), (.038, .015), (.036, .006)], w + V(0, -.05, -.025), (0, 0, 1), 'z2', 'metal', (.25, .22, .2), n=12); R.lathe([(.036, .006), (0, .007)], w + V(0, -.05, -.025), (0, 0, 1), 'z2', 'glow', (.05, .068, .022), n=12)
    for (x, z) in ((.15, .10), (-.14, .02)): R.box(ch + V(x, -.140, z) * u, V(.018, .006, .026) * u, 'chest', 'porcelain', (.62, .58, .48), rot=(8, 0, 12 * (x > 0)), b=.003)
    R.done(.55); c.dirt = .55
    c.anim('idle', 6, lambda p: {'headA': (3 * S_(p, 1, .2), 6 * S_(p, 1, .5), 8 * S_(p, 1, .1)), 'headB': (5 * S_(p, 1, .6), 2 * S_(p), 5 * twitch(p, .4, .05)), 'x1': (3 * S_(p, 1, .3), 0, 3 * S_(p)), 'y1': (4 * S_(p, 1, .1), 0, 0), 'x2': (2 * S_(p, 1, .7), 0, 0), 'x3': (0, 3 * S_(p, 1, .2), 0), 'z3': (6 * S_(p, 2), 0, 0)})
    c.anim('near', 4, lambda p: {'headA': (-6 * hold(p, .3), -24 * hold(p, .3), -22 * hold(p, .3)), 'headB': (-30 * hold(p, .45), 22 * hold(p, .45), 18 * hold(p, .45)), 'x1': (-12 * hold(p, .3), 0, 0), 'y1': (-16 * hold(p, .3), 0, 8 * S_(p, 2)), 'x2': (-10 * hold(p, .4), 0, 0)}); return c.finish()

# ---------- 26 The Core ----------
def the_core():
    c = Creature('factory-the-core', 4.8, 14000, seed=261); g = c.rng; R = Raw(c); c.bone('mass', (0, .3, 1.2), (0, .3, 3)); E = V(0, -.95, 2.35); H_ = E + V(0, .55, 0); TL = 66; RY = rotm((0, TL, 0)); X_ = lambda x, y, z: H_ + RY @ V(x, y, z); c.bone('lidU', H_, H_ + V(0, -1, .5), 'mass'); c.bone('lidD', H_, H_ + V(0, -1, -.5), 'mass'); c.bone('iris', E + V(0, .3, 0), E, 'mass')
    T = np.array((.25, .235, .22)); q = c.part('heap', 'stone', .030, 1., k=.20); D = CR(.06, 1.7)
    for p, r in (((0, .55, 1.5), (2.0, 1.65, 1.9)), ((-1.25, .35, .9), (1.2, 1.2, 1.1)), ((1.35, .45, .8), (1.15, 1.2, 1.0)), ((.35, .8, 3.1), (1.15, 1.0, 1.15)), ((-.75, .75, 2.9), (.85, .85, .9)), ((.2, .9, 4.1), (.62, .58, .62)), ((0, -.9, .55), (1.5, .95, .62))): q.ell(p, r, 'mass', tint=T * g.uniform(.85, 1.15), d=D)
    for i in range(17):   # flows that ran down and set
        a = -3.1 + 6.2 * i / 17 + g.uniform(-.12, .12); e = V(math.sin(a), -math.cos(a), 0); r0 = g.uniform(1.0, 1.5); z0 = g.uniform(1.2, 2.2) if abs(a) > .8 else g.uniform(.7, 1.0); s = g.uniform(1.9, 2.6); P = [V(0, .35, 0) + e * r0 + V(0, 0, z0), V(0, .3, 0) + e * (r0 + .45) + V(0, 0, z0 * .55), V(0, .25, 0) + e * s * .92 + V(0, 0, .2), V(0, .2, 0) + e * s * 1.12 + V(0, 0, .06)]; w = g.uniform(.17, .30)
        q.chain(P, [w, w * 1.15, w * 1.3, w * .9], 'mass', tint=T * g.uniform(.7, 1.1), d=('rib', .022, 2.6), k=.16)
    q.ell(E + V(0, .15, 0), (1.42, 1.25, 1.06), 'mass', rot=(0, TL, 0), carve=True, tint=(.06, .06, .055), k=.16)
    for sg, b, n_, kk in ((1, 'lidU', 'lidu', 1.2), (-1, 'lidD', 'lidd', .8)):
        l = c.part(n_, 'stone', .022, .36, k=.05); ro = (0, TL, 0); l.ell(H_ + V(0, .10, 0), (1.66, 1.50, 1.36), b, rot=ro, tint=T * kk * V(1.05, 1, .95), d=CR(.075, 1.9)); XS = np.linspace(-1.36, 1.36, 13); jag = g.uniform(-.09, .09, 13); rim = [X_(x, .10 - 1.50 * math.sqrt(max(0, 1 - (x / 1.66) ** 2)) * .985, sg * (.05 + .15 * (1 - (x / 1.36) ** 2) + jag[i])) for i, x in enumerate(XS)]
        l.chain(rim, g.uniform(.055, .115, 13), b, tint=T * 1.15 * kk, d=('crack', .05, 3.5), k=.03); l.ell(H_ + V(0, .10, 0), (1.46, 1.34, 1.18), b, rot=ro, carve=True, tint=(.10, .13, .05), k=.03); l.box(H_ + V(0, 1.12, 0), (3, .85, 3), .02, b, carve=True, tint=T, k=.02)
        for i in range(12): m_ = (rim[i] + rim[i + 1]) / 2; l.box(m_ - RY @ V(0, 0, sg * .50), (abs(XS[1] - XS[0]) * .60, .9, .49), .01, b, ro, carve=True, tint=(.08, .09, .05), k=.03)
        for i in range(5): x = -1.0 + .5 * i + g.uniform(-.1, .1); z = sg * g.uniform(.55, .95); y = .10 - 1.50 * math.sqrt(max(.02, 1 - (x / 1.66) ** 2 - (z / 1.36) ** 2)); R.tube([X_(x, y + .2, z), X_(x * 1.1, y - .10, z * 1.1), X_(x * 1.15 + g.uniform(-.2, .2), y - .30, z * 1.1 + sg * g.uniform(-.1, .25))], .026, b, 'metal', RUST, n=5)
        for i in range(3): x = (-.80, .10, .85)[i] * sg; z = sg * (.70, .95, .62)[i]; y = .10 - 1.50 * math.sqrt(max(.02, 1 - (x / 1.66) ** 2 - (z / 1.36) ** 2)); R.box(X_(x, y, z), (g.uniform(.18, .32), .08, g.uniform(.12, .24)), b, 'concrete', (.42, .40, .36), R=RY @ rotm((-sg * 34 + g.uniform(-9, 9), g.uniform(-20, 20), x * 40)), b=.03)
    # the well of fuel channels: an iris of tubes with light between them
    c0 = E + V(0, .42, 0)
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, z = (i + .5 * (j % 2)) * .185, j * .160; r = math.hypot(x, z)
            if r > 1.02 or r < .20: continue
            y = .24 * r * r - .30 * r; at = c0 + V(x, y - .10, z); k = max(0, 1 - abs(r - .42) / .62) * g.uniform(.45, 1.15); w = g.uniform(-.03, .05); R.lathe([(.055, .30 + w), (.080, .30 + w), (.084, .0)], at + V(0, .30, 0), (0, -1, 0), 'iris', 'metal', (.23, .22, .19), n=6); R.lathe([(.056, .24), (0, .24)], at + V(0, .30, 0), (0, -1, 0), 'iris', 'glow', np.array(SICK) * V(.85, 1, .8) * .36 * k ** 1.3, n=6)
    n = 28; [R.lathe([(a, 0), (b, 0)], c0 + V(0, .34, 0), (0, -1, 0), 'iris', 'glow', np.array(SICK) * f, n=n) for a, b, f in ((.20, .34, .30), (.34, .55, .22), (.55, .8, .10), (.8, 1.1, .03))]; R.lathe([(.225, .52), (.225, .40), (.185, .40), (.165, .10), (0, .05)], c0 + V(0, .25, 0), (0, -1, 0), 'iris', 'metal', (.05, .05, .045), n=18); R.lathe([(1.32, .10), (1.30, .30), (1.12, .30), (1.08, .16), (1.10, -.3)], c0 + V(0, .16, 0), (0, -1, 0), 'mass', 'metal', (.20, .16, .13), n=26); R.bolts([c0 + V(math.cos(a) * 1.21, -.14, math.sin(a) * 1.21) for a in np.arange(14) * 6.283 / 14], (0, -1, 0), .035, 'mass')
    # glowing seams in the crust
    for i, (a, z) in enumerate(((-.95, 3.35), (.85, 3.55), (-1.35, 1.35), (1.25, 1.55), (-.35, .85), (.55, .75), (2.2, 2.4), (-2.3, 2.1), (.1, 4.2))):
        p = V(math.sin(a) * 1.2, .5 - math.cos(a) * 1.0, z); pts = []; di = g.uniform(-1, 1)
        for k in range(7): o = V(p[0], p[1] - .3, p[2]); e = unit(V(p[0], p[1] - .6, .15)); s = hit(q, V(0, .6, p[2] * .85) + unit(p - V(0, .6, p[2] * .85)) * 3.6, -unit(p - V(0, .6, p[2] * .85))); pts.append(s); di += g.uniform(-.9, .9); t = unit(np.cross(e, V(0, 0, 1))); p = s + (t * math.sin(di) + V(0, 0, -math.cos(di))) * g.uniform(.13, .24)
        w = np.array([.02, .04, .055, .06, .05, .035, .015]); q.chain(pts, w * 1.3, 'mass', carve=True, tint=(.05, .055, .035), k=.03); ce = V(0, .5, 1.6); I = [s - unit(s - V(0, .6, s[2] * .9)) * .035 for s in pts]; strand(R, I, .026, 'mass', np.array(SICK) * V(.85, 1, .8) * g.uniform(.10, .20), fade=(.1, .8, 1, .7, .05), n=4)
    # what is stuck in it: slabs, bars, pipes, a flange
    for (a, r, z, h, rt) in ((-1.1, 1.75, 1.75, (.42, .10, .34), (20, 25, -50)), (1.15, 1.75, 1.9, (.36, .11, .44), (-15, -30, 60)), (-.5, 1.95, .42, (.40, .12, .22), (35, 10, -20)), (.75, 2.15, .32, (.34, .13, .26), (50, -20, 30)), (.4, .55, 4.42, (.34, .10, .28), (30, 40, 20)), (-1.5, 1.05, 3.45, (.26, .10, .40), (0, 30, -70)), (2.5, 1.4, 2.6, (.5, .12, .4), (20, 0, 20))):
        e = V(math.sin(a), -math.cos(a), 0); at = V(0, .4, z) + e * r; R.box(at, h, 'mass', 'concrete', (.44, .42, .38), rot=rt, b=.05); M = rotm(rt)
        for k in (-.6, 0, .6): s = at + M @ V(h[0] * k, 0, h[2] * .8); d = M @ V(g.uniform(-.2, .2), g.uniform(-.3, .3), 1); R.tube([s, s + d * .25, s + d * .45 + g.normal(0, .07, 3)], .020, 'mass', 'metal', RUST, n=5, sub=2)
    for (a, r, z, d, w, L) in ((-1.0, 1.0, 3.7, (-.6, -.4, .8), .11, 1.0), (.95, .9, 3.9, (.75, -.25, .7), .085, 1.1), (1.75, 1.7, 1.2, (.9, -.5, .35), .14, .9), (-1.65, 1.8, 1.0, (-.9, -.4, .25), .10, 1.0), (.15, .4, 4.6, (.1, -.2, 1), .07, .6)):
        e = V(math.sin(a), -math.cos(a), 0); s = V(0, .4, z) + e * r; d = unit(V(*d)); R.lathe([(w, -.4), (w, L * .45), (w * 1.45, L * .46), (w * 1.45, L * .54), (w * .8, L * .54), (w * .78, L * .1)], s, d, 'mass', 'metal', (.38, .28, .21), n=12); B = basis(d); R.bolts([s + d * L * .54 + (B[:, 0] * math.cos(t) + B[:, 1] * math.sin(t)) * w * 1.2 for t in np.arange(6) * 1.047], d, .016, 'mass')
    R.done(.4); c.dirt = .3
    AX = RY @ V(1, 0, 0); op = lambda p, k: {'lidU': tuple(-k * .8 * AX), 'lidD': tuple(k * .8 * AX), 'iris': ((0, 0, 0), (.05 * S_(p, 1, .1), 0, .02 * S_(p, 2))), 'mass': ((0, 0, 0), (0, 0, .012 * S_(p)))}
    c.anim('idle', 6, lambda p: op(p, 3 + 5 * rise(p) - 13 * twitch(p, .55, .03)), False); c.anim('near', 5, lambda p: op(p, 4 + 24 * hold(p, .35, .8)), False); return c.finish()

# ---------- 27 Smokestack Man ----------
def smokestack_man():
    c = Creature('factory-smokestack-man', 6.4, 14000, seed=271, near='lean'); J = biped(c, 5.55, arm=1.22, leg=.93, hunch=19, shoulder=1.22, neck=.6, head=.8, spread=10, elbow=20, knee=9, finger=1.7, asym=.09, step=2.6); u = J['u']; g = c.rng; R = Raw(c); n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; Br = (.43, .285, .22); Co = np.array((.41, .40, .37)); q = c.part('core', 'concrete', .026, 1., k=.12); D = CR(.045, 1.6); D2 = ('crack', .045, 1.5); ck = lambda p, r_, b: q.ell(p, r_, b, carve=True, tint=(.24, .22, .19), k=.05, d=('lump', .03, 6)); BK = dict(course=.125, wide=.34)
    for s, x in (('L', 1), ('R', -1)):
        t, k, a, o = J['thigh.' + s], J['shin.' + s], J['foot.' + s], J['toe.' + s]; R.bricks(lerp(t, k, .02), lerp(t, k, .90), .098 * u, .078 * u, 'thigh.' + s, tint=Br, miss=.07, **BK); q.ell(k + V(0, -.01, 0) * u, V(.090, .092, .075) * u, 'shin.' + s, tint=Co * .95, d=D); q.chain([k, lerp(k, a, .5) + V(0, .012, 0) * u, a + V(0, 0, .02) * u], np.array([.082, .068, .074]) * u, 'shin.' + s, tint=Co, d=D2, k=.10); f = unit((o - a) * V(1, 1, 0)); y = math.degrees(math.atan2(f[0], -f[1]))
        q.box(V(a[0], a[1], .050 * u) + f * .055 * u, V(.076, .130, .050) * u, .09, 'foot.' + s, (0, 0, y), tint=Co * .82, d=D2, k=.10); ck(V(a[0], a[1], .07 * u) + f * .18 * u + V(x * .05 * u, 0, 0), V(.05, .05, .05) * u, 'foot.' + s)
        for i in range(3): e = lerp(k, a, .28 + .22 * i) + V((-1) ** i * .040 * u, -.066 * u, 0); ck(e, V(.036, .022, .042) * u, 'shin.' + s); R.tube([e + V(0, .0, .17), e + V(.01, -.012, 0), e + V(0, .0, -.17)], .017, 'shin.' + s, 'metal', RUST, n=5, sub=2)
        R.lathe([(.090 * u, -.04), (.100 * u, -.04), (.100 * u, .04), (.090 * u, .04)], lerp(t, k, .52), t - k, 'thigh.' + s, 'metal', (.30, .24, .20), n=16)
    # body: one leaning stack, cracked open slabs of concrete round the hips and shoulders
    q.ell(hp + V(0, 0, .015) * u, V(.185, .130, .085) * u, 'hips', tint=Co * .88, d=D); up = unit(n - ch); tl = rotm((22, 0, 0)); wd = ch + V(0, -.165, .045) * u; WI = np.linalg.inv(tl); sk = lambda p: abs((WI @ (p - wd))[0]) < .095 * u and abs((WI @ (p - wd))[2]) < .090 * u and p[1] < ch[1]
    R.bricks(hp + V(0, 0, .055) * u, ch + V(0, .0, .0) * u, .132 * u, .168 * u, 'spine', tint=Br, miss=.05, **BK); R.bricks(ch, n - up * .02 * u, .170 * u, .150 * u, 'chest', tint=Br, miss=.05, skip=sk, **BK)
    sL, sR = J['arm.L'], J['arm.R']; q.chain([sR + V(-.02, 0, .02) * u, lerp(sR, n, .6) + V(0, .02, .015) * u, lerp(sL, n, .6) + V(0, .02, .015) * u, sL + V(.02, 0, .02) * u], np.array([.078, .096, .100, .086]) * u, ['clav.R', 'chest', 'clav.L'], tint=Co, d=D, k=.16); q.ell(ch + V(0, .10, .08) * u, V(.17, .10, .14) * u, 'chest', tint=Co * .8, d=D); ck(sR + V(-.02, -.05, .085) * u, V(.075, .07, .06) * u, 'clav.R'); ck(n + V(.13, -.115, -.02) * u, V(.05, .04, .04) * u, 'chest')
    for b0, bn in ((sR + V(-.02, -.02, .045) * u, 'clav.R'), (n + V(.13, -.075, -.02) * u, 'chest'), (lerp(sR, n, .5) + V(0, -.085, .0) * u, 'chest'), (sL + V(.06, -.03, .06) * u, 'clav.L')):
        for i in range(3): d = unit(V(g.uniform(-.5, .5), g.uniform(-1, .1), g.uniform(.2, 1))); e = b0 + g.normal(0, .05, 3); R.tube([e - d * .1, e + d * .16, e + d * .30 + g.normal(0, .06, 3), e + d * .36 + g.normal(0, .10, 3)], .018, bn, 'metal', RUST, n=5, sub=2)
    hole = c.part('dark', 'black', .022, .07); hole.box(wd + V(0, .055, 0) * u, V(.080, .030, .085) * u, .01, 'chest', (22, 0, 0), tint=(.02, .02, .02)); fr = (.27, .23, .20)
    for x in (-.072, -.024, .024, .072): z = 0 if x != .024 else .045; R.box(wd + tl @ V(x, 0, z) * u, V(.0045, .009, .088 if not z else .042) * u, 'chest', 'metal', fr, R=tl)
    [R.box(wd + tl @ V(0, 0, z) * u, V(.076, .009, .0045) * u, 'chest', 'metal', fr, R=tl) for z in (-.086, -.03, .028, .086)]; R.box(wd + tl @ V(0, -.012, -.102) * u, V(.098, .030, .013) * u, 'chest', 'concrete', Co, R=tl, b=.03); R.box(wd + tl @ V(0, -.006, .106) * u, V(.098, .022, .018) * u, 'chest', 'concrete', Co * .9, R=tl, b=.03)
    for s, x in (('L', 1), ('R', -1)):
        a, f, w, p = J['arm.' + s], J['fore.' + s], J['hand.' + s], J['palm.' + s]; R.bricks(lerp(a, f, .10), lerp(a, f, .93), .066 * u, .054 * u, 'arm.' + s, tint=Br, miss=.07, **BK); q.ell(f, V(.068, .070, .066) * u, 'fore.' + s, tint=Co * .85, d=D); q.chain([f, lerp(f, w, .45) + V(0, .01, 0) * u, lerp(f, w, .98)], np.array([.060, .052, .044]) * u, 'fore.' + s, tint=Co, d=D2, k=.08); q.chain([w, lerp(w, p, .9)], [.040 * u, .052 * u], 'hand.' + s, tint=Co * .85, d=D, k=.06); q.ell(lerp(w, p, .8), V(.034, .070, .052) * u, 'hand.' + s, tint=Co * .85, d=('crack', .02, 4), k=.05)
        for i in range(5):
            b, t = J[f'f{i}.{s}'], J[f't{i}.{s}']; pm = lerp(w, p, .75); fb = f'f{i}.{s}'; d = unit(t - b); sd = V(0, (i - 2) * .012, 0) * u; P = [lerp(pm, b, .6), b + sd, lerp(b, t, .5) + sd * 1.5 + V(x * .05, .02, 0), t + sd + V(-x * .02, -.02, 0), t + d * .03 * u + V(-x * .13, -.07, .02)]; R.tube(P, np.array([.012, .012, .0115, .011, .0095]) * u, ['hand.' + s, fb, fb, fb, fb], 'metal', (.40, .29, .22), n=6, sub=3)
            for v in (.2, .45, .7, .92): e = lerp(P[1], P[2], v * 2) if v < .5 else lerp(P[2], P[3], v * 2 - 1); R.lathe([(.010 * u, -.004 * u), (.0148 * u, 0), (.010 * u, .004 * u)], e, d, fb, 'metal', (.36, .26, .2), n=6)
        for i in range(2): e = lerp(f, w, .3 + .3 * i) + V(x * .045, -.03, 0) * u; ck(e, V(.03, .03, .04) * u, 'fore.' + s); R.tube([e + V(0, 0, .16), e + V(x * .03, -.02, 0), e + V(0, 0, -.16)], .016, 'fore.' + s, 'metal', RUST, n=5, sub=2)
    # head: the broken chimney, soot towards the top
    B0, ax = n + V(0, -.02, .015) * u, unit(V(.06, -.20, 1)); L = 1.72; r0, r1 = .112 * u, .080 * u; B1 = B0 + ax * L; FR = lambda a, z, r: B0 + ax * z + V(math.sin(a), -math.cos(a), 0) * r; EY = [(-.40, .74), (.42, .70)]; ep = [FR(a, z, lerp(r0, r1, z / L)) for a, z in EY]; mo = FR(.02, .32, r0)
    R.bricks(B0, B1, r0, r1, 'head', tint=Br, course=.115, wide=.29, miss=.012, top=.46, soot=.80, core=(.10, .09, .08), skip=lambda p: any(np.linalg.norm((p - e) * V(1, 1, 1.15)) < .105 for e in ep) or (abs(p[2] - mo[2]) < .062 and abs(p[0] - mo[0]) < .27 and p[1] < B0[1])); R.lathe([(r1 - .03, L - .62), (0, L - .60)], B0, ax, 'head', 'black', (.02, .02, .02), n=12)
    for e in ep: c.eye(e + V(0, .045, -.01), .021, 'head', (.5, .5, .42))
    [R.lathe([(r + .022, -.04), (r + .045, -.04), (r + .045, .04), (r + .022, .04)], B0 + ax * z, ax, 'head', 'metal', (.30, .24, .20), n=16) for z, r in ((.10, r0 - .003), (.98, lerp(r0, r1, .57)))]
    for i in range(6): z = .14 + .19 * i; r = lerp(r0, r1, z / L) + .02; R.tube([FR(1.25, z, r), FR(1.28, z, r + .12), FR(1.60, z, r + .12), FR(1.63, z, r)], .013, 'head', 'metal', (.36, .28, .22), n=4, sub=1)
    R.tube([FR(2.6, .0, r0 + .06), FR(2.6, 1.0, r1 + .08), FR(2.55, 2.0, r1 + .05)], .013, 'head', 'metal', (.35, .3, .26), n=4, sub=1); q.ell(B0 + V(0, .01, .02), V(.145, .140, .055) * u, 'chest', tint=Co * .92, d=D)
    R.tube([hp + V(.10, .16, -.02) * u, ch + V(.10, .20, .0) * u, n + V(.10, .16, .06) * u, n + V(.08, .10, .14) * u], .055, ['hips', 'chest', 'chest', 'chest'], 'metal', (.36, .29, .24), n=8); R.tube([hp + V(-.17, -.08, .05) * u, ch + V(-.185, -.05, -.05) * u, ch + V(-.17, -.08, .10) * u, sR + V(.03, -.05, -.04) * u], .033, ['hips', 'spine', 'chest', 'chest'], 'metal', (.33, .27, .22), n=7)
    top = B1 - ax * .35; k = 230; t = g.random(k) ** 1.25; at = np.stack([top[0] + .10 * np.sin(5 * t) + .55 * t ** 2 + g.normal(0, 1, k) * (.05 + .13 * t), top[1] + .9 * t ** 1.5 + g.normal(0, 1, k) * (.05 + .13 * t), top[2] + 1.55 * t], 1); c.cards('card_hair', at, V(.20, .45, 1), (.05, .42), 'head', (.20, .20, .198), -.15, 1, .28)
    R.done(.45); c.dirt = .4; c.anim('near', 5, lambda p: {'head': (12 * hold(p), 0, 0), 'spine': (5 * hold(p), 0, 0)}); return c.finish()
def R_(d):   # degrees that turn the z axis into direction d
    d = unit(d); d = d if d[2] > 0 else -d; return (math.degrees(math.asin(-d[1])), math.degrees(math.atan2(d[0], d[2])), 0)

# ---------- 28 The Rust King ----------
def the_rust_king():
    c = Creature('factory-the-rust-king', 5.4, 14000, seed=281, near='rise'); J = biped(c, 4.95, arm=1.08, hunch=11, shoulder=1.30, neck=.9, head=.95, spread=13, elbow=18, finger=1.3, asym=.05, step=2.1); u = J['u']; g = c.rng; R = Raw(c); n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; q = c.part('body', 'metal', .024, .75, k=.05); Dk = (.17, .14, .12); D = ('twist', .012, 6)
    TN = [(.46, .29, .19), (.38, .25, .18), (.52, .33, .20), (.33, .26, .22), (.42, .33, .25)]; tn = lambda: TN[int(g.integers(5))]
    q.chain([hp, J['spine'], ch, lerp(ch, n, .8)], np.array([.13, .115, .145, .13]) * u, ['hips', 'spine', 'chest'], tint=Dk, d=D); q.cap(n, h + V(0, 0, .05) * u, .055 * u, .055 * u, 'neck', tint=Dk, d=('rib', .02, 7))
    for s, x in (('L', 1), ('R', -1)):
        a, f, w, p = J['arm.' + s], J['fore.' + s], J['hand.' + s], J['palm.' + s]; t, k, an, o = J['thigh.' + s], J['shin.' + s], J['foot.' + s], J['toe.' + s]; q.chain([J['clav.' + s], a, f, w], np.array([.07, .055, .045, .036]) * u, ['clav.' + s, 'arm.' + s, 'fore.' + s], tint=Dk, d=D); q.chain([t, k, an], np.array([.075, .055, .045]) * u, ['thigh.' + s, 'shin.' + s], tint=Dk, d=D)
        out = V(x, -.25, 0)
        for i in range(4): cc = a + V(x * (.012 + .016 * i), 0, .050 - .052 * i) * u; dr = unit(V(x * .80, 0, -.62 - .1 * i)); plate(R, cc - dr * .05 * u, cc + dr * .055 * u, (.088 - .003 * i) * u, (.098 - .003 * i) * u, -100, 100, 'clav.' + s if i < 2 else 'arm.' + s, tn(), .022, 9, (0, 0, 1) if i < 9 else out, bolts=4)
        for i in range(3): plate(R, lerp(a, f, .40 + .2 * i), lerp(a, f, .64 + .2 * i), .068 * u, .063 * u, -115, 115, 'arm.' + s, tn(), .018, 8, out, bolts=3)
        R.gear(f + V(x * .062, 0, 0) * u, (x, 0, 0), .066 * u, .020, 'fore.' + s, 12, tint=(.42, .29, .2)); plate(R, lerp(f, w, .10), lerp(f, w, .92), .066 * u, .054 * u, -150, 150, 'fore.' + s, tn(), .022, 11, out, bolts=5); R.lathe([(.058 * u, -.02), (.066 * u, -.02), (.066 * u, .03), (.058 * u, .03)], lerp(f, w, .90), w - f, 'fore.' + s, tint=(.30, .22, .17), n=14)
        q.cap(w, p, .032 * u, .036 * u, 'hand.' + s, tint=(.27, .21, .17)); q.ell(lerp(w, p, .85), V(.026, .052, .045) * u, 'hand.' + s, tint=(.27, .21, .17)); plate(R, lerp(w, p, .0), lerp(w, p, 1.15), .040 * u, .050 * u, -55, 55, 'hand.' + s, tn(), .014, 5, (x, 0, 0), bolts=2)
        for i in range(5):
            b, e = J[f'f{i}.{s}'], J[f't{i}.{s}']; fb = f'f{i}.{s}'; d = e - b
            for v0, v1, r in ((-.1, .36, .0165), (.36, .70, .0145), (.70, 1.08, .0125)): R.lathe([(0, 0), (r * u, .0), (r * u * 1.12, .02), (r * u * .82, np.linalg.norm(d) * (v1 - v0)), (0, np.linalg.norm(d) * (v1 - v0))], b + d * v0, d, fb, 'metal', (.36, .27, .21), n=7)
        for i in range(2): plate(R, lerp(t, k, .10 + .42 * i), lerp(t, k, .56 + .42 * i), .098 * u, .086 * u, -120, 120, 'thigh.' + s, tn(), .024, 9, (x * .3, -1, 0), bolts=4)
        R.gear(k + V(0, -.085, .005) * u, (0, -1, .12), .060 * u, .022, 'shin.' + s, 11, tint=(.42, .30, .2)); plate(R, lerp(k, an, .10), lerp(k, an, .98), .078 * u, .070 * u, -150, 150, 'shin.' + s, tn(), .024, 11, (x * .15, -1, 0), bolts=5); fd = unit((o - an) * V(1, 1, 0)); y = math.degrees(math.atan2(fd[0], -fd[1])); b0 = V(an[0], an[1], 0)
        R.box(b0 + fd * .055 * u + V(0, 0, .014) * u, V(.060, .135, .014) * u, 'foot.' + s, 'metal', (.26, .2, .16), rot=(0, 0, y)); [R.box(b0 + fd * (.005 + .055 * i) * u + V(0, 0, .062 - .013 * i) * u, V(.058 - .002 * i, .036, .034 - .010 * i * .8) * u, 'foot.' + s, 'metal', tn(), rot=(14, 0, y), b=.03) for i in range(3)]
    # breast: old tank panels, gears behind a gap, gorget, skirt of hanging plates
    axu = unit(n - ch)
    for t0, t1, z0, z1, r0, r1 in ((-88, -14, -.06, .17, .185, .195), (16, 90, -.06, .17, .185, .195), (-100, 100, -.13, -.04, .172, .182), (-95, 95, -.20, -.115, .160, .170), (100, 180, -.12, .17, .180, .190), (-180, -100, -.12, .17, .180, .190)): plate(R, ch + axu * z0 * u, ch + axu * z1 * u, r0 * u, r1 * u, t0, t1, 'chest' if z0 > -.1 else 'spine', tn(), .030, 9, bolts=5)
    q.cap(ch + V(0, -.06, .05) * u, ch + V(0, -.12, .06) * u, .085 * u, .07 * u, 'chest', tint=(.08, .07, .06)); R.gear(ch + V(-.02, -.185, .085) * u, (0, -1, -.1), .062 * u, .022, 'chest', 14, tint=(.46, .32, .21)); R.gear(ch + V(.035, -.180, -.002) * u, (0, -1, -.1), .040 * u, .02, 'chest', 10, tint=(.34, .26, .2))
    for i, (r0, r1, z0) in enumerate(((.150, .118, -.075), (.118, .098, -.02))): plate(R, n + V(0, 0, z0) * u, n + V(0, -.01, z0 + .075) * u, r0 * u, r1 * u, -178, 178, 'chest', tn(), .024, 17, bolts=8)
    R.lathe([(.145 * u, -.03 * u), (.180 * u, -.03 * u), (.180 * u, .03 * u), (.145 * u, .03 * u)], hp + V(0, 0, .055) * u, bone='hips', tint=(.28, .2, .16), n=22); R.gear(hp + V(0, -.182, .05) * u, (0, -1, 0), .058 * u, .025, 'hips', 12, tint=(.48, .35, .22))
    for i in range(11):
        a = math.degrees(6.283 * i / 11); L = g.uniform(.20, .34) if abs(a - 180) > 60 else .40; e = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); s = hp + V(0, 0, .02) * u; side = 'thigh.' + 'RL'[e[0] > 0] if False else 'hips'; plate(R, s + e * .01 * u, s + e * .05 * u + V(0, 0, -L) * u, .172 * u, .200 * u, -17, 17, side, tn(), .022, 5, e, bolts=2); R.tube([s + e * .178 * u + V(0, 0, .03) * u, s + e * .188 * u + V(0, 0, -.03) * u], .014, 'hips', 'metal', IRON, n=5, sub=1)
    # head: plate mask, two dark slots, crown of bent rebar on a flange
    M = h + V(0, -.015, .075) * u; q2 = c.part('mask', 'metal', .012, .42, k=.012); Mt = (.40, .28, .20); q2.ell(M + V(0, .015, .01) * u, V(.080, .098, .112) * u, 'head', tint=(.20, .16, .14)); q2.ell(M + V(0, -.012, -.004) * u, V(.088, .102, .125) * u, 'head', tint=Mt, d=('lump', .008, 5), k=.004); q2.box(M + V(0, .10, 0) * u, V(.2, .09, .2) * u, .01, 'head', carve=True, tint=Mt, k=.004); q2.box(M + V(0, -.10, .075) * u, V(.075, .016, .012) * u, .01, 'head', (-20, 0, 0), tint=np.array(Mt) * .9, k=.01)
    q2.box(M + V(0, -.113, .02) * u, V(.010, .018, .055) * u, .008, 'head', (-8, 0, 0), tint=np.array(Mt) * 1.1, k=.02); [q2.box(M + V(x * .038, -.105, .036) * u, V(.026, .05, .0085) * u, .003, 'head', (0, x * 9, 0), carve=True, mat='black', tint=(.02, .02, .02), k=.003) for x in (1, -1)]; [q2.box(M + V(x, -.10, -.070) * u, V(.0036, .05, .026) * u, .002, 'head', carve=True, mat='black', tint=(.02, .02, .02), k=.003) for x in np.linspace(-.036, .036, 6) * 1.]
    q2.ell(M + V(0, .015, .01) * u, V(.077, .083, .108) * u, 'head', mat='black', tint=(.03, .03, .03), k=.003); [c.eye(M + V(x * .036, -.076, .036) * u, .0085 * u, 'head', (.8, .55, .3)) for x in (1, -1)]; R.bolts([M + V(math.sin(a) * .082, -.052 - .012 * abs(math.cos(a)), -.005 + math.cos(a) * .115) * u for a in np.arange(10) * .628 + .3], (0, -1, 0), .013, 'head')
    cr = M + V(0, .012, .085) * u; R.lathe([(.088 * u, -.012 * u), (.112 * u, -.012 * u), (.112 * u, .014 * u), (.088 * u, .014 * u)], cr, (0, -.1, 1), 'head', tint=(.36, .26, .19), n=20)
    for i in range(13):
        a = 6.283 * i / 13 + g.uniform(-.08, .08); e = V(math.sin(a), -math.cos(a), 0); L = (g.uniform(.15, .27) + (.09 if i % 3 == 0 else 0)) * (1 - .25 * (e[1] < -.6)); be = V(g.uniform(-.06, .06), g.uniform(-.05, .05), 0); P = [cr + (e * .100 + V(0, 0, -.02)) * u, cr + (e * .112 + V(0, 0, L * .4)) * u, cr + (e * .135 + be * .6 + V(0, 0, L * .75)) * u, cr + (e * (.16 if i % 2 else .11) + be * 1.6 + V(0, 0, L)) * u]; R.tube(P, .0095 * u, 'head', 'metal', (.44, .28, .19), n=6, sub=3); [R.lathe([(.0095 * u, 0), (.0118 * u, .003 * u), (.0095 * u, .006 * u)], lerp(P[0], P[1], v), P[1] - P[0], 'head', tint=(.38, .25, .18), n=6) for v in (.4, .65, .9)]
    # chains on the breast, staff made of a pipe with a valve wheel, tarpaulin on the back
    for z, y, w in ((.02, -.195, .17), (-.05, -.200, .20)):
        P = [ch + V(x * w, y - .02 * (1 - abs(x)), .09 + z - .14 * (1 - x * x)) * u for x in np.linspace(-1, 1, 15)]; [R.tube([P[i] + unit(P[i + 1] - P[i]) * .0 + (basis(P[i + 1] - P[i])[:, i % 2] * math.cos(t) * .014 * u + unit(P[i + 1] - P[i]) * math.sin(t) * .019 * u) for t in np.linspace(0, 6.283, 7)], .0045 * u, 'chest', 'metal', (.34, .27, .22), n=3, sub=1) for i in range(14)]
    w = J['palm.R'] + V(-.02, -.10, -.05); sa = unit(V(-.06, -.03, 1)); g0 = w - sa * (w[2] / sa[2]); R.tube([g0, w, g0 + sa * 4.25], .050, 'hand.R', 'metal', (.36, .26, .2), n=9, sub=1); tp = g0 + sa * 4.25; WB = basis((.15, -1, .05)); wr = [tp + (WB[:, 0] * math.cos(a) + WB[:, 1] * math.sin(a)) * .34 for a in np.linspace(0, 6.283, 17)]; R.tube(wr, .040, 'hand.R', 'metal', (.44, .20, .14), n=7, sub=1); [R.beam(tp, wr[i], .028, .018, 'hand.R', tint=(.40, .20, .14), bv=.004) for i in (0, 3, 6, 10, 13)]; R.lathe([(0, -.08), (.075, -.08), (.075, .08), (0, .08)], tp, WB[:, 2], 'hand.R', tint=(.3, .22, .17), n=10); [R.lathe([(.05, -.04), (.075, -.04), (.075, .04), (.05, .04)], g0 + sa * z, sa, 'hand.R', tint=(.31, .22, .17), n=10) for z in (.25, 1.3, 2.9)]
    t = c.part('tarp', 'cloth', .026, .55, k=.03); t.robe([(0, n[1] + .06 * u, n[2] + .03 * u, .13 * u, .09 * u), (0, n[1] + .06 * u, n[2] - .06 * u, .25 * u, .155 * u), (0, ch[1] + .05 * u, ch[2], .25 * u, .20 * u), (0, hp[1] + .06 * u, hp[2], .26 * u, .22 * u), (0, .10 * u, .35, .33 * u, .30 * u)], ['chest', 'chest', 'spine', 'hips'], folds=11, depth=.15, ragged=.16, tint=(.20, .19, .17), d=CR(.025, 3)); t.box((0, -.60 * u, 2), (3, .605 * u, 4), .01, carve=True, tint=(.2, .19, .17), k=.02)
    R.done(.42); c.dirt = .4; return c.finish()

# ---------- 29 The Last Technician ----------
def the_last_technician():
    c = Creature('factory-the-last-technician', 3.1, 14000, seed=291, near='tilt'); J = biped(c, 3.08, arm=1.02, hunch=5, shoulder=.95, neck=1.18, spread=5, elbow=9, asym=.02, finger=1.18); u = J['u']; n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; g = c.rng; R = Raw(c)
    a = J['arm.L']; f2 = a + V(.055, -.035, -.275) * u; w2 = f2 + V(-.205, -.165, .085) * u; d = unit(w2 - f2); p2 = w2 + d * .10 * u; nw = {'fore.L': f2, 'hand.L': w2, 'palm.L': p2}
    for i in range(5): b = p2 + V(0, -.01, (2.5 - i) * .021 if i else .03) * u - d * (.055 * u if i == 0 else 0) + (V(0, -.02, .0) * u if i == 0 else 0); t = unit(d + (V(-.1, .55, -.12) if i else V(.1, -.2, .5))); nw[f'f{i}.L'] = b; nw[f't{i}.L'] = b + t * [.060, .078, .088, .080, .062][i] * 1.18 * u
    J.update(nw)
    for b in c.order:
        k, _, sd = b.partition('.'); e = ('.' + sd) if sd else ''
        if k in kit.NEXT: c.bones[b]['h'], c.bones[b]['t'] = np.array(J[b], 'f8'), np.array(J[kit.NEXT[k] + e], 'f8')
    S = (.70, .66, .58); m = human(c, thin=.72, tint=S, tris=5200, keep=('head', 'neck', 'hand'), face='blank', eyes=False); m['own'][:] = .7
    # faint light under the skin: fine veins laid on the surface
    v, nn = m['v'], m['n']; kd = KDTree(len(v)); [kd.insert(p, i) for i, p in enumerate(v)]; kd.balance(); W = m['w']; o = c.order
    def vein(p, d, L, w, dep=0):
        P = []; Wd = []; p = np.asarray(p, 'f8'); d = unit(d); st = .022
        for i in range(int(L / st)):
            hits = kd.find_n(p, 5); ii = [x[1] for x in hits]; q_ = np.mean(v[ii], 0); no = unit(nn[ii].mean(0)); P.append(q_ + no * .0012); Wd.append(o[int(W[ii[0]].argmax())]); d = unit(d - no * (d @ no) + g.normal(0, .28, 3)); p = q_ + d * st
            if dep < 2 and i > 2 and g.random() < .20: vein(p, d + np.cross(no, d) * g.choice([-1, 1]) * .9, L * .5, w * .7, dep + 1)
        if len(P) > 3: R.tube(P, np.linspace(w, w * .35, len(P)), Wd, 'glow', np.array((.36, .42, .20)) * g.uniform(.5, .85), n=3, sub=1)
    HS = J['headsize'] / .17
    for x in (1, -1): vein(h + V(x * .06, -.05, .02) * HS, (x * .1, .05, 1), .30, .0042); vein(h + V(x * .045, -.03, -.04) * HS, (x * .2, .2, 1), .22, .0036); vein(h + V(x * .03, -.095, .155) * HS, (x * .5, .4, .5), .22, .0032)
    vein(J['hand.R'], J['palm.R'] - J['hand.R'], .3, .0036); vein(J['hand.L'] + V(0, -.03, .03), p2 - w2, .3, .0036); vein(J['hand.L'] + V(0, -.03, 0), p2 - w2, .25, .003)
    # the coat
    C = np.array((.80, .79, .74)); q = c.part('coat', 'cloth', .0125, 1.2, k=.025); pants(c, q, J, (.17, .18, .20), .92, boot=None, high=.2); jacket(c, q, J, .98, C, .96, 1.14, folds=6, depth=.06, ragged=.004, d=CR(.013, 3.6)); sleeves(c, q, J, C, .92, to=.93, d=WR(.022, 5), hole=True); lapels(q, J, C * .96, L=.4)
    q.box(V(.0, n[1] - .175 * u, n[2] - .10 * u), V(.030, .06, .13) * u, .004, 'chest', (-12, 0, 0), carve=True, tint=(.42, .44, .44), k=.01); q.box((0, -.42, 1.35), (.0055, .22, .60), .002, 'hips', carve=True, tint=(.35, .34, .31), k=.003)
    q.box(V(0, n[1] - .090 * u, n[2] - .09 * u), V(.045, .018, .13) * u, .01, 'chest', (-14, 0, 0), tint=(.50, .52, .50), k=.004); q.cap(V(0, n[1] - .062 * u, n[2] + .012 * u), V(0, n[1] - .125 * u, n[2] - .20 * u), .011 * u, .017 * u, 'chest', tint=(.13, .14, .16), k=.003); q.cap(n + V(0, .01, .0) * u, n + V(0, .004, .035) * u, .060 * u, .054 * u, 'neck', tint=(.52, .54, .52), k=.004)
    for x in (1, -1): q.box(hp + V(x * .100, -.143, -.08) * u, V(.050, .012, .058) * u, .008, 'hips', (3, 0, x * 22), tint=C * .95, k=.004); q.box(hp + V(x * .100, -.150, -.026) * u, V(.051, .010, .007) * u, .003, 'hips', (3, 0, x * 22), tint=C * .86, k=.002)
    q.box(ch + V(.085, -.137, .095) * u, V(.037, .010, .042) * u, .006, 'chest', (-10, 0, 14), tint=C * .95, k=.004)
    s = c.part('shoes', 'leather', .012, .22, k=.02); 
    for sd in 'LR': k, a_, o_ = J['shin.' + sd], J['foot.' + sd], J['toe.' + sd]; f = unit((o_ - a_) * V(1, 1, 0)); y = math.degrees(math.atan2(f[0], -f[1])); b = V(a_[0], a_[1], 0); s.chain([b + V(0, 0, .046) * u - f * .02 * u, b + V(0, 0, .046) * u + f * .07 * u, b + V(0, 0, .032) * u + f * .165 * u], np.array([.036, .038, .030]) * u, 'foot.' + sd, tint=(.10, .09, .085)); s.box(b + V(0, 0, .008) * u + f * .07 * u, V(.036, .125, .008) * u, .006, 'foot.' + sd, (0, 0, y), tint=(.07, .06, .055), k=.003); s.cap(b + V(0, 0, .05) * u, a_ + V(0, 0, .03) * u, .036 * u, .038 * u, 'foot.' + sd, tint=(.10, .1, .11))
    for i, z in enumerate((.20, .09, -.03, -.15)): R.lathe([(.015, 0), (.015, .006), (.010, .009), (0, .007)], hp + V(.018, -.146 - .004 * i, z) * u, (0, -1, 0), 'spine' if z > .05 else 'hips', 'porcelain', (.46, .44, .38), n=10)
    for i, t in enumerate(((.12, .16, .30), (.36, .08, .06), (.10, .10, .10))): pp = ch + V(.072 + .012 * i, -.147, .125) * u; R.tube([pp, pp + V(.002, .004, .035 + .006 * (i % 2)) * u], .0045 * u, 'chest', 'porcelain', t, n=6, sub=1)
    R.box(ch + V(-.080, -.143, .09) * u, V(.026, .003, .036) * u, 'chest', 'porcelain', (.60, .58, .50), rot=(-10, 0, -14), b=.004); R.box(ch + V(-.088, -.147, .098) * u, V(.012, .002, .016) * u, 'chest', 'porcelain', (.22, .22, .21), rot=(-10, 0, -14), b=.002)
    # the wrist watch, on the back of the wrist, facing his head
    wc = lerp(f2, w2, .985); up = unit(V(-.10, -.35, 1) - d * (V(-.10, -.35, 1) @ d)); B = basis(d, up); rg = [wc + (up * math.cos(t) * .034 + np.cross(d, up) * math.sin(t) * .034) * u for t in np.linspace(0, 6.283, 15)]; R.tube(rg, .010 * u, 'hand.L', 'leather', (.20, .13, .09), n=5, sub=1); wt = wc + up * .036 * u; R.lathe([(.024 * u, -.006 * u), (.025 * u, .006 * u), (.021 * u, .009 * u), (.020 * u, .006 * u)], wt, up, 'hand.L', 'metal', (.60, .55, .44), n=16); R.lathe([(.020 * u, .006 * u), (0, .0065 * u)], wt, up, 'hand.L', 'glow', (.16, .18, .10), n=16)
    for an, L in ((.6, .015), (2.6, .010)): e = B[:, 0] * math.cos(an) + unit(np.cross(up, B[:, 0])) * math.sin(an); R.box(wt + up * .0085 * u + e * L * .5 * u, V(.0013, L * .5, .0008) * u, 'hand.L', 'metal', (.05, .05, .05), R=np.stack([np.cross(e, up), e, up], 1), b=.0004)
    R.done(.65); c.dirt = .16
    look = {'neck': (10, 0, 6), 'head': (22, 0, 12)}
    c.anim('idle', 6, lambda p: {**look, 'fore.L': (2 * S_(p), 0, 0), 'f1.R': (-16 * max(0, S_(p, 6)), 0, 0), 'f2.R': (-10 * max(0, S_(p, 6, -.1)), 0, 0)}); c.anim('move', 1.6, lambda p: {'neck': (6, 0, 4), 'head': (12, 0, 8), 'arm.L': (-6 * S_(p), 0, 0)}); c.anim('near', 5, lambda p: {k: tuple(np.array(v) * (1 - hold(p, .3, .8))) for k, v in look.items()} | {'fore.L': (10 * hold(p, .3, .8), 0, 0)}); return c.finish()

# ---------- 30 The Glow ----------
def the_glow():
    c = Creature('factory-the-glow', 5.2, 14000, seed=301, near='reach'); J = biped(c, 4.9, arm=1.42, leg=1.0, hunch=10, shoulder=.92, neck=1.35, head=1.0, spread=13, elbow=20, finger=1.9, asym=.06); c.kind = 'float'; u = J['u']; g = c.rng; R = Raw(c); n, h, ch, hp, sp = J['neck'], J['head'], J['chest'], J['hips'], J['spine']; G = np.array((.34, .50, .20)); PAL = np.array((.46, .58, .34))
    lift = V(0, 0, 0); m = h + V(0, -.02, .085) * u; bone = lambda f: G * f
    sm = lambda P, k=3: P
    # dim bones inside: spine, ribs, collar, long arm bones, fingers
    sl = [hp + V(0, .03, -.10) * u, hp + V(0, .03, 0) * u, sp + V(0, .035, 0) * u, ch + V(0, .045, 0) * u, n + V(0, .02, -.03) * u, lerp(n, h, .6)]; Bn = ['hips', 'hips', 'spine', 'chest', 'neck', 'head']; PG = np.array((.40, .56, .27))
    for i in range(17): t = i / 16 * 5; k = min(4, int(t)); p = lerp(sl[k], sl[k + 1], t - k); d = unit(sl[k + 1] - sl[k]); R.lathe([(0, -.018 * u), (.019 * u, -.012 * u), (.022 * u, .004 * u), (.013 * u, .014 * u), (0, .016 * u)], p, d, Bn[k], 'glow', PAL * .17, n=7)
    for i in range(9):
        z = lerp(n, sp, .08 + .098 * i) if i < 9 else 0; w = (.075, .105, .125, .137, .143, .143, .136, .122, .100)[i]; dp = (.055, .080, .098, .108, .112, .110, .100, .085, .062)[i]; dr = .045 + .006 * i; bb = 'chest' if i < 6 else 'spine'
        for x in (1, -1):
            e = 1.0 if i < 6 else (.86, .70, .52)[i - 6]; P = [z + V(x * w * math.sin(a), .035 - dp * (1 - math.cos(a)) * .92, -dr * (1 - math.cos(a)) * .75) * u for a in np.linspace(.12, 2.75 * e, 8)]; R.tube(P, [.0075 * u] * 7 + [.004 * u], bb, 'glow', PAL * (.34 - .018 * i) * g.uniform(.8, 1.1), n=5, sub=1)
    R.tube([n + V(0, -.115, -.07) * u, ch + V(0, -.150, .03) * u, ch + V(0, -.145, -.05) * u], [.013 * u, .015 * u, .006 * u], 'chest', 'glow', PAL * .24, n=5)
    for s, x in (('L', 1), ('R', -1)):
        a, f, w, p = J['arm.' + s], J['fore.' + s], J['hand.' + s], J['palm.' + s]; R.tube([n + V(x * .02, -.085, -.05) * u, lerp(n, a, .6) + V(0, -.05, .0) * u, a], .010 * u, ['chest', 'clav.' + s, 'clav.' + s], 'glow', PAL * .22, n=5, sub=2); R.tube([a, lerp(a, f, .1), lerp(a, f, .9), f], np.array([.020, .012, .011, .018]) * u, 'arm.' + s, 'glow', PAL * .22, n=6, sub=2)
        for o in (-.012, .012): R.tube([f + V(0, o, 0) * u, lerp(f, w, .5) + V(0, o * 1.6, 0) * u, w + V(0, o, 0) * u], .0075 * u, 'fore.' + s, 'glow', PAL * .24, n=5, sub=2)
        for i in range(5):
            b, t = J[f'f{i}.{s}'], J[f't{i}.{s}']; fb = f'f{i}.{s}'; R.tube([w, lerp(w, b, .9)], .0055 * u, 'hand.' + s, 'glow', PAL * .28, n=4, sub=1)
            for v0, v1 in ((0, .42), (.45, .74), (.77, 1.1)): R.tube([lerp(b, t, v0), lerp(b, t, (v0 + v1) / 2), lerp(b, t, v1)], [.0070 * u, .0042 * u, .0060 * u], fb, 'glow', PAL * .34, n=5, sub=1)
        # threads of light along the arm, falling off it
        for i in range(64):
            t = g.random() ** .8 * 1.9; k = min(1, int(t)); A = (a, f, w); p0 = lerp(A[k], A[k + 1], t - k); ph = g.random() * 6.283; r = (.035 - .008 * t) * u; e = V(math.cos(ph), math.sin(ph), 0); dn = unit(A[k + 1] - A[k]); L = g.uniform(.25, .75) * u * .28; fall = V(x * .02, .10, -1) * g.uniform(.05, .35); b0 = ('arm.', 'fore.')[k] + s
            P = [p0 + e * r, p0 + e * r * 1.15 + dn * L * .35, p0 + e * r * 1.1 + dn * L * .7 + fall * L * .5, p0 + e * r * .9 + dn * L + fall * L * 1.5]; strand(R, P, .0021 * u * g.uniform(.6, 1.3), b0, PG * g.uniform(.16, .5), fade=(.3, 1, .7, .15))
    # skull shape of light around nothing
    for i in range(120):
        a = g.uniform(-3.14, 3.14); front = abs(a) < .75; e = V(math.sin(a), -math.cos(a), 0); r = V(.070, .085, 0); z0 = g.uniform(.03, .115); k0 = math.sqrt(max(0, 1 - (z0 / .118) ** 2)); L = g.uniform(.5, 1.0); P = []
        for t in np.linspace(0, 1, 5): z = z0 - t * L * .26; k = math.sqrt(max(.10, 1 - (max(z, -.06) / .118) ** 2)) if z > -.06 else .86 * (1 - (-.06 - z) * 2.2); P.append(m + (e * r * k + V(0, .03 * t * t, z)) * u)
        if front and z0 < .098: continue
        strand(R, P, .0021 * u * g.uniform(.6, 1.3), 'head' if L < .75 else ['head', 'head', 'head', 'neck', 'neck'], PG * g.uniform(.2, .6), fade=(.3, 1, .7, .15))
    [strand(R, [m + V(math.sin(a) * .066, -.072 - .010 * math.cos(a), .012 + math.cos(a) * .098) * u for a in np.linspace(a0, a0 + g.uniform(.6, 1.4), 6)], .0019 * u, 'head', PG * g.uniform(.3, .6), fade=(.1, 1, .1)) for a0 in g.uniform(0, 6.28, 22)]
    # body: curtains of thread from shoulders and ribs, long torn train
    for v_ in range(20):   # veils: neighbouring threads that move as one sheet
        kd_ = v_ % 3; a0 = 6.283 * (v_ * .382 % 1); st, w0, d0 = ((n + V(0, 0, -.05) * u, .165, .085), (lerp(ch, sp, .5), .150, .115), (hp + V(0, 0, .02) * u, .115, .10))[kd_]; w1, w2, sw = g.random() * 6, g.random() * 6, g.uniform(.12, .30); arc = g.uniform(.5, 1.1); L0 = g.uniform(.45, .85) * u; br = g.uniform(.5, 1.25); fr_ = math.cos(a0) > .45 and kd_ < 2
        for j in range(16):
            s_ = j / 15; a = a0 + arc * (s_ - .5); e = V(math.sin(a), -math.cos(a), 0); L = L0 * (.75 + .25 * math.sin(3 * s_ + w2) + g.uniform(-.08, .08)) * (.40 if fr_ else 1); P = [st + V(e[0] * w0, e[1] * d0, g.uniform(-.02, .02)) * u]
            for q_ in range(5): t = (q_ + 1) / 5; P.append(P[-1] + V(e[0] * .14 + sw * math.sin(3.4 * t + w1 + 1.6 * s_), e[1] * .08 + .10 + sw * .8 * math.cos(2.8 * t + w2 + 1.3 * s_) + .30 * t * t, -1) * L / 5)
            zb = [('chest' if y_[2] > sp[2] else 'spine' if y_[2] > hp[2] else 'hips' if y_[2] > hp[2] - .22 * u else ('thigh.' + 'RL'[int(y_[0] > 0)]) if y_[2] > J['shin.L'][2] else ('shin.' + 'RL'[int(y_[0] > 0)])) for y_ in P]; strand(R, P, .0024 * u * g.uniform(.6, 1.3), zb, PG * br * (.12 + .30 * math.sin(math.pi * (.1 + .8 * s_)) ** 2) * g.uniform(.6, 1.3), fade=(.35, 1, .8, .45, .15))
    for i in range(170): p = V(g.normal(0, .55), g.normal(.1, .45), g.uniform(.3, 5.2)); b = min(('hips', 'chest', 'head', 'shin.L', 'shin.R', 'fore.L', 'fore.R'), key=lambda k: np.linalg.norm(c.bones[k]['h'] - p)); r = g.uniform(.006, .017); R.lathe([(0, -r), (r, 0), (0, r)], p, (0, 0, 1), b, 'glow', PAL * g.uniform(.3, 1.0), n=4)
    R.done(1.); fl = lambda p: {f'{k}.{s}': (6 * S_(p, 1, .1 * i + (.3 if s == 'L' else 0)), 0, 0) for i, k in enumerate(('thigh', 'shin')) for s in 'LR'}
    c.anim('idle', 6, lambda p: {**kit._bi(c, p), 'root': ((0, 0, 0), (0, 0, .06 * S_(p, 1) + .10)), **fl(p)}, False); c.anim('move', 4, lambda p: {**kit._bi(c, p), 'root': ((6, 0, 0), (0, 0, .07 * S_(p, 1) + .10)), 'arm.L': (14 + 4 * S_(p), 0, 0), 'arm.R': (12 + 4 * S_(p, 1, .4), 0, 0), **fl(p)}, False); c.anim('near', 5, lambda p: {**kit._bn(c, p), 'root': ((0, 0, 0), (0, -.1 * hold(p), .12 + .15 * hold(p))), **fl(p)}, False); return c.finish()
