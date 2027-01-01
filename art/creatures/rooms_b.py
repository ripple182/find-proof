"""The Rooms Below, 7-12: Party Line, Wall Hands, Filing Mouth, Pale Cleaner, Hall Clock, Wrong-Way Cat."""
from carnival_b import *
from factory_b import Raw, bigeye, basis
import kit, struct
PI = math.pi

# ---------- helpers ----------
def ax_(axis, deg):   # turn round any axis, as the kit's degrees
    return tuple(np.degrees(np.array(Matrix.Rotation(math.radians(deg), 3, Vector(axis)).to_euler())))
def eul(R): return tuple(np.degrees(np.array(Matrix(R).to_euler())))
def taper(q, rows, r, bone, **o):
    """Moulded body with square plan: rows (z, half x, half y, centre y), r = corner radius."""
    K = np.array(sorted(rows), 'f8'); z = K[:, 0]; zc, hz = (z[0] + z[-1]) / 2, (z[-1] - z[0]) / 2; rr = r * .6
    def f(p):
        g = lambda i: np.interp(p[..., 2], z, K[:, i]); a = np.abs(p[..., 0]) - g(1) + r; b = np.abs(p[..., 1] - g(3)) - g(2) + r; d = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r; e = np.abs(p[..., 2] - zc) - hz; u, v = d + rr, e + rr
        return (np.sqrt(np.maximum(u, 0) ** 2 + np.maximum(v, 0) ** 2) + np.minimum(np.maximum(u, v), 0) - rr) * .85, p[..., 2]
    m = K[:, 1].max(), K[:, 2].max(); return q._add([-m[0], (K[:, 3] - K[:, 2]).min(), z[0]], [m[0], (K[:, 3] + K[:, 2]).max(), z[-1]], f, bone, **{**dict(mat=None, tint=None, k=None, d=None, carve=False), **o})
def coil(c, pts, R, r, bones, pitch, tint, mat='cloth', per=6, n=3, part='cord'):
    """Curled telephone cord along a curve; R = radius of the curls (one number or one per point)."""
    pts = np.asarray(pts, 'f8'); s = np.linspace(0, len(pts) - 1, 400); K = cr(pts, s); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; L = l[-1]; m = max(8, int(L / pitch * per)); t = np.linspace(0, L, m); P = np.stack([np.interp(t, l, K[:, i]) for i in range(3)], 1); Rr = np.interp(t / L, np.linspace(0, 1, np.size(R)), np.atleast_1d(R)); g = np.gradient(P, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]
    X = np.zeros_like(P); x = basis(g[0])[:, 0]
    for i in range(m): x = unit(x - g[i] * (x @ g[i])); X[i] = x
    Y = np.cross(g, X); a = 2 * PI * np.arange(m) / per; Q = P + (X * np.cos(a)[:, None] + Y * np.sin(a)[:, None]) * Rr[:, None]; T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; O1 = Q - P; O1 = O1 - T * (O1 * T).sum(1)[:, None]; O1 /= np.linalg.norm(O1, axis=1)[:, None] + 1e-9; O2 = np.cross(T, O1); b = np.arange(n) * 2 * PI / n
    O = np.stack([O1 * math.cos(q) + O2 * math.sin(q) for q in b]); W = wts(c, P, bones); col = np.ones((n, m, 3)) * np.asarray(tint) * np.where(np.array([math.cos(q) for q in b]) < -.2, .45, 1.1)[:, None, None]; return grid(c, Q[None] + O * r, np.tile(W, (n, 1)), mat, col, None, True, part, .5, O)
def still(c, *clips):
    for n, t, f in clips: c.anim(n, t, f, False)
def seye(c, at, r, bone='head', tint=(1, 1, 1)):   # the same wet eye with fewer triangles
    v, f = sphere(5, 9); c.mesh(v * r + np.asarray(at), f, bone, 'eye', tint, n=v)
_hand = {}
def handcloud(n=50):
    """Open hand of the CC0 human base, palm to -Y, fingers up (+Z) and spread, wrist at 0, thumb to +X; dense points, hand length about .46."""
    if 'p' in _hand: return _hand['p']
    z = np.load(f'{SRC}/human/base.npz'); v = z['male_v'].astype('f8'); q = z['male_f']; v = v * 1.69 / v[:, 2].max(); f = np.concatenate([q[:, [0, 1, 2]], q[q[:, 2] != q[:, 3]][:, [0, 2, 3]]]); w = V(*BASE['hand.L']); d = unit(V(*BASE['t2.L']) - w); nr = unit(np.cross(d, V(0, 1, 0))); nr = nr * (-1 if nr[0] > 0 else 1); sd = np.cross(nr, d); sd = sd * (-1 if sd[1] > 0 else 1)
    l = np.stack([(v - w) @ sd, -((v - w) @ nr), (v - w) @ d], 1); ok = (v[:, 0] > .25) & (l[:, 2] > -.03) & (np.abs(l[:, 0]) < .11) & (np.abs(l[:, 1]) < .09); f = f[ok[f].all(1)]; t = l[f]; p = np.einsum('fnk,fkd->fnd', np.random.default_rng(3).dirichlet((1, 1, 1), (len(f), n)), t).reshape(-1, 3)
    k = np.clip((p[:, 2] - .085) / .10, 0, 1); p[:, 0] += k * (p[:, 0] - .004) * .75; p[:, 1] *= .75; _hand['p'] = p * 2.45; return _hand['p']

# ---------- 7 Party Line ----------
def party_line():
    c = Creature('rooms-party-line', 1.0, 6900, seed=207); c.kind = 'spider'; c.dirt = .22; g = c.rng; BK, CO, NI, CR_ = (.25, .225, .215), (.335, .225, .175), (.60, .55, .44), (.52, .46, .34)
    c.bone('chest', (0, 0, .46), (0, 0, .70)); c.bone('head', (0, .02, .74), (0, .02, .95), 'chest'); no = unit(V(0, -.86, .50)); D = V(0, -.212, .575); c.bone('dial', D, D + no * .1, 'chest'); c.bone('lid', D, D + V(.1, 0, 0), 'chest'); c.bone('tail', (0, .2, .44), (0, .5, .05))
    q = c.part('body', 'porcelain', .0085, 1., k=.012); q._k = 0
    taper(q, [(.385, .305, .265, 0), (.425, .305, .265, 0), (.445, .272, .235, 0), (.52, .235, .205, .012), (.62, .185, .160, .030), (.70, .165, .120, .040), (.735, .165, .115, .040)], .05, 'chest', tint=BK, k=.006)
    q.ell(D - no * .022, (.192, .192, .030), 'chest', rot=eul(basis(no)), tint=BK, k=.02)          # the round boss under the dial
    for x in (1, -1): q.box((x * .13, .04, .745), (.030, .075, .030), .012, 'chest', (0, x * 10, 0), tint=BK, k=.012); q.cap((x * .125, .055, .745), (x * .150, .055, .825), .016, .013, 'chest', mat='paint', tint=NI, k=.004); q.cap((x * .145, .055, .82), (x * .150, -.02, .850), .013, .010, 'chest', mat='paint', tint=NI, k=.004)
    # receiver: sagging handle, two cups that listen like ears
    h = c.part('rec', 'porcelain', .0085, .62, k=.014); E = {x: V(x * .275, -.035, .905) for x in (1, -1)}; A = {x: unit(V(x * .42, -.72, .62)) for x in (1, -1)}
    h.chain([E[1] + V(-.01, .035, -.03), V(.17, .03, .855), V(.07, .035, .835), V(-.07, .035, .835), V(-.17, .03, .855), E[-1] + V(.01, .035, -.03)], [.040, .032, .029, .029, .032, .040], 'head', tint=BK)
    for x in (1, -1): h.cap(E[x] - A[x] * .03, E[x] + A[x] * .035, .052, .078, 'head', tint=BK, k=.02); h.cap(E[x] + A[x] * .13, E[x] + A[x] * .22, .067, .085, 'head', carve=True, tint=BK, k=.006)
    R = Raw(c)
    for x in (1, -1):
        R.lathe([(.083, .030), (.089, .038), (.089, .060), (.080, .070), (.066, .066), (.050, .050), (0, .046)], E[x], A[x], 'head', 'porcelain', BK, n=16); B = basis(A[x])
        for i in range(7): a = i * PI / 3; p = E[x] + A[x] * .052 + (B[:, 0] * math.cos(a) + B[:, 1] * math.sin(a)) * .030 * (i < 6); R.lathe([(.0085, .0), (0, .0005)], p, A[x], 'head', 'paint', (.02, .02, .02), n=6)
    # dial: cream ring with worn marks, finger wheel with real holes, a real eye in the middle
    R.lathe([(.172, -.006), (.172, .012), (.160, .018), (.152, .006), (.060, .006)], D, no, 'chest', 'porcelain', CR_, n=20); B = basis(no)
    R.lathe([(.153, .010), (.153, .024), (.149, .027), (.070, .027), (.066, .022), (.066, .010)], D, no, 'dial', 'paint', (.30, .285, .26), n=20)
    for i in range(10):
        a = math.radians(118 + 28 * i); d = B[:, 0] * math.cos(a) + B[:, 1] * math.sin(a); e = np.cross(no, d); p = D + d * .112; R.lathe([(.0245, .0274), (.0205, .0274), (0, .0274)], p, no, 'dial', 'paint', CR_, n=9, tints=[(.07, .065, .06), np.array(CR_) * .8])
        for u, v, w, l in ((-.006, .002, .0028, .010), (.006, -.002, .0028, .008))[:1 + i % 2]: R.box(p + no * .0278 + d * v + e * u, (w, l, .0004), 'dial', 'paint', (.13, .09, .07), R=np.stack([e, d, no], 1), b=0)
    a = math.radians(62); d = B[:, 0] * math.cos(a) + B[:, 1] * math.sin(a); R.beam(D + d * .165 + no * .03, D + d * .098 + no * .036, .010, .004, 'chest', 'paint', NI, no); R.beam(D + d * .165 + no * .0, D + d * .165 + no * .034, .010, .004, 'chest', 'paint', NI, d)
    Ey = D + no * .012; r = .056; bigeye(R, Ey, r, 'chest', unit(no + V(0, -.10, -.12)), (.50, .45, .30), n=14); R.done(.45)
    X = V(1, 0, 0); up = np.cross(no, X) * (1 if np.cross(no, X)[2] > 0 else -1); ld = (.36, .33, .31)
    def lid(f0, f1, rr):
        def fn(u, v): t = .02 + u * (PI - .04); f = np.radians(f0 + (f1 - f0) * v) ; k = rr * (1 + .05 * np.sin(v * 9) * np.sin(t)); cx = np.cos(t); sx = np.sin(t); return Ey + (X * cx[..., None] + (no * np.cos(f)[..., None] + up * np.sin(f)[..., None]) * sx[..., None]) * k[..., None]
        return fn
    sheet(c, lid(38, 120, r * 1.10), 13, 7, 'lid', 'wetskin', ld, own=.5); sheet(c, lid(-30, -115, r * 1.09), 13, 6, 'chest', 'wetskin', ld, own=.5, flip=True)
    for f, b, rr in ((38, 'lid', r * 1.10), (-30, 'chest', r * 1.09)): rope(c, [lid(f, f, rr)(np.array([u]), np.array([0.]))[0] for u in np.linspace(.03, .97, 7)], .0065, b, 'wetskin', np.array(ld) * .62, 5, 11)
    # legs of curled cord, plugs for feet
    for sd, x in (('L', 1), ('R', -1)):
        for i, a in enumerate((-50, 4, 54)):
            a = math.radians(a + g.normal(0, 5)); dr = V(x * math.cos(a), math.sin(a), 0); L = (.56, .60, .58)[i] * g.uniform(.94, 1.06); p0 = V(x * .20, (-.15, .0, .16)[i], .405); p1 = V(*(p0 + dr * L * .45)[:2], .60 + .04 * g.random()); p3 = V(*(p0 + dr * L)[:2], .085); na, nb = c.bone(f'leg{i}a.{sd}', p0, p1, 'chest'), c.bone(f'leg{i}b.{sd}', p1, V(p3[0], p3[1], 0), f'leg{i}a.{sd}')
            coil(c, [p0, lerp(p0, p1, .55) + V(0, 0, .055), p1, lerp(p1, p3, .45) + dr * .035, p3], [.032, .037, .043, .037, .030], .0158, ['chest', na, nb], .078, np.array(CO) * g.uniform(.85, 1.1)); f = V(p3[0], p3[1], 0); R.lathe([(.0, .0), (.012, .010), (.014, .026), (.008, .030), (.010, .044), (.024, .046), (.027, .060), (.027, .096), (.018, .108), (0, .109)], f, (0, 0, 1), nb, 'paint', NI, n=6, tints=[NI] * 5 + [BK] * 4)
    # the cord it tore out of the wall
    rope(c, [(.06, .10, .47), (.07, .32, .42), (.02, .48, .16), (-.06, .62, .022), (-.22, .78, .020), (-.08, .92, .020), (.10, .98, .022)], .016, ['tail', 'root'], 'cloth', CO, 4, 17); R.box((.15, 1.0, .035), (.065, .055, .030), 'root', 'porcelain', BK, (6, -8, 24)); R.lathe([(.036, .0), (.036, .012), (.028, .018), (0, .019)], (.155, 1.0, .062), (.1, -.1, 1), 'root', 'porcelain', BK, n=10); R.done(.4)
    tw = lambda p, k=0.: {'dial': ax_(no, -150 * (max(0, min(1, (p - .30) / .18)) ** 1.5 * (1 - max(0, min(1, (p - .50) / .34))))), 'lid': ax_(X, 62 * (twitch(p, .12, .018) + twitch(p, .17, .018) + twitch(p, .93, .02)) - 9 * k)}
    sh = lambda p, k: k * math.sin(p * 2 * PI * 22)
    c.anim('idle', 6, lambda p: {'head': (0, 3 * S_(p), 5 * S_(p, 1, .2)), **tw(p)}); c.anim('move', 1.1, lambda p: {'head': (4 * S_(p, 2), 3 * S_(p), 0), 'tail': (0, 0, 3 * S_(p))})
    c.anim('near', 4, lambda p: {'head': ((-16 * hold(p, .12, .8) + sh(p, 2.2) * hold(p, .1, .5), 9 * hold(p, .12, .8) + sh(p, 2.5) * hold(p, .1, .5), 0), (0, 0, .05 * hold(p, .12, .8))), **tw(p, hold(p))}); return c.finish()

# ---------- 8 Wall Hands ----------
def wall_hands():
    c = Creature('rooms-wall-hands', 3.0, 7000, seed=208); c.kind = 'rooted'; c.J['n'] = 0; c.dirt = .30; g = c.rng; PA = V(.64, .74, .64); W, H = 1.30, 3.0; ce = .0125; T0 = .15
    xs = np.arange(-W - .05, W + .06, ce); zs = np.arange(0, H + .06, ce); X_, Z_ = np.meshgrid(xs, zs, indexing='ij'); P0 = np.stack([X_, X_ * 0, Z_], -1)
    def outline(x, z):   # > 0 inside: broken on top and at the sides
        q = np.stack([np.asarray(x, 'f8'), np.zeros(np.shape(x)), np.asarray(z, 'f8')], -1); n = noise(q, 1.5, 2) * .30 + noise(q, 4.5, 3) * .10 + noise(q, 11, 4) * .045; top = H - .10 - .34 * np.clip((x + .2) / 1.4, 0, 1) ** 1.5 - .5 * np.clip((-x - .75) / .5, 0, 1) ** 1.3 + np.minimum(n, .09); side = W - .10 - .10 * np.abs(np.sin(z * 1.7 + 1)) + n * .6; return np.minimum(top - z, (side - np.abs(x)) * .9)
    O = np.zeros(X_.shape)
    def press(P):    # points (x, depth out of the wall, z)
        i = np.round((P[:, 0] - xs[0]) / ce).astype(int); j = np.round((P[:, 2] - zs[0]) / ce).astype(int); ok = (i >= 0) & (i < len(xs)) & (j >= 0) & (j < len(zs)); np.maximum.at(O, (i[ok], j[ok]), P[ok, 1])
    HN = [(-.72, 1.96, -12, 1, 1.32, .02), (.62, 1.90, 17, -1, 1.38, .03), (-.70, .98, -46, -1, 1.22, .01), (.80, .90, 38, 1, 1.28, .01), (.10, .96, 176, 1, 1.25, .02)]; B = []
    for k, (x, z, rot, mir, s, o) in enumerate(HN):
        p = handcloud() * V(mir, 1, 1) * s; a = math.radians(rot); cx, cz = p[:, 0] * math.cos(a) + p[:, 2] * math.sin(a), -p[:, 0] * math.sin(a) + p[:, 2] * math.cos(a); press(np.stack([x + cx, .075 + o - p[:, 1] * 1.25, z + cz], 1)); d = V(math.sin(a), 0, math.cos(a)); h = V(x, -T0, z); B.append((c.bone(f'h{k}', h, h + d * .5), h + d * .26))
        for t in np.linspace(0, 1, 26): q = V(x, 0, z) - d * t * (.30 if k == 4 else .55); th = np.linspace(0, 2 * PI, 60); rr = np.linspace(0, 1, 14); u = (th[:, None] * 0 + 1) * rr; r_ = (.072 + .030 * t) * s; press(np.stack([(q[0] + np.cos(th)[:, None] * u * r_).ravel(), (.0 - .12 * t + np.sqrt(np.maximum(0, 1 - u ** 2)) * r_).ravel(), (q[2] + np.sin(th)[:, None] * u * r_).ravel()], 1))
    t = Creature('tmp', 3., seed=4); j = biped(t, 3., asym=0); kit.human(t, 'male', thin=.8, tris=40000, keep=('head', 'neck'), face='gaunt', eyes=False, mouth=.35); m = t.meshes[0]; w = g.dirichlet((1, 1, 1), (len(m['f']), 8)); p = np.einsum('fnk,fkd->fnd', w, m['v'][m['f']]).reshape(-1, 3); ctr = lerp(j['eyes'].mean(0), j['mouth'], .5); p = (p - ctr) @ rotm((4, 15, 33)).T * 1.62; fc = V(-.03, 0, 1.80); dp = .06 - p[:, 1]; press(np.stack([fc[0] + p[:, 0], np.where(dp > .30, .30 + (dp - .30) * .6, dp), fc[2] + p[:, 2]], 1)); B.append((c.bone('face', (fc[0], -T0, fc[2] - .3), (fc[0], -T0, fc[2] + .2)), fc + V(0, -T0, 0)))
    # the paper: a tight skin over everything that pushes
    O = np.clip(O, 0, .46); h = O.copy()
    def av(a): b = np.pad(a, 1, mode='edge'); return (b[2:, 1:-1] + b[:-2, 1:-1] + b[1:-1, 2:] + b[1:-1, :-2]) / 4
    for _ in range(220): h = np.maximum(O, av(h) * .955)
    h = av(h)
    bl = h.copy()
    for _ in range(26): bl = av(bl)
    val = np.clip((bl - h) / .022, -1, 1); free = np.clip(1 - h / .05, 0, 1); wr = noise(P0 * V(1, 1, .45), 5, 7); h = h + .006 * (1 - np.minimum(1, np.abs(wr) * 5)) * free + .008 * noise(P0, 1.3, 8)
    ins = outline(X_, Z_); torn = noise(P0, 2.3, 11) + .35 * noise(P0, 8, 12); hole = ((torn > .52) & (h < .05) & (Z_ > .3)) | (ins < .035 + .05 * noise(P0, 6, 13)); P = np.stack([X_, -T0 - .012 - h, Z_], -1); I = np.arange(X_.size).reshape(X_.shape); a, b, d, e = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); ok = ~hole.ravel(); ok = ok[a] & ok[b] & ok[d] & ok[e]; F = np.concatenate([np.stack([a, b, d], 1)[ok], np.stack([a, d, e], 1)[ok]]); v = P.reshape(-1, 3)
    run = np.clip(noise(P0 * V(1, 1, .16), 4.5, 15) * 1.6 - .15, 0, 1) * np.clip((Z_ - .6) / 2, 0, 1); damp = np.clip(1 - Z_ / .8 + .5 * noise(P0, 2, 16), 0, 1); col = PA * (1 - .72 * np.clip(val, 0, 1) + .14 * np.clip(-val, 0, 1))[..., None]; col = col * (1 - run[..., None] * V(.22, .30, .42)) * (1 - damp[..., None] * V(.30, .34, .40)); edge = np.clip(1 - (ins - .03) / .10, 0, 1)[..., None]; col = col * (1 - edge * V(.15, .25, .38))
    ed = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); eu, cn = np.unique(ed, axis=0, return_counts=True); eb = eu[cn == 1]; eb = np.concatenate([eb, eb[:, ::-1]]); deg = np.bincount(eb[:, 0], minlength=len(v))[:, None]
    for _ in range(6): sm = np.zeros_like(v); np.add.at(sm, eb[:, 0], v[eb[:, 1]]); v = np.where(deg > 0, v * .4 + .6 * sm / np.maximum(deg, 1), v)     # torn edges, not stairs
    u_, inv = np.unique(F, return_inverse=True); v0, f0, c0 = v[u_], np.asarray(inv).reshape(-1, 3), col.reshape(-1, 3)[u_]; n0 = vnorm(v0, f0); v1, f1 = decimate(v0, f0, 5150); kd = KDTree(len(v0)); [kd.insert(q, i) for i, q in enumerate(v0)]; kd.balance(); ix = np.array([kd.find(q)[1] for q in v1]); n1 = n0[ix]
    Wt = np.zeros((len(v1), 32), 'f4')
    for b, q in B: dd = np.linalg.norm((v1 - q) * V(1, 0, 1), axis=1); Wt[:, c.order.index(b)] = np.exp(-(dd / (.34 if b != 'face' else .40)) ** 4)
    s = Wt.sum(1); Wt /= np.maximum(1, s)[:, None]; Wt[:, 0] = 1 - Wt.sum(1); fn = np.cross(v1[f1[:, 1]] - v1[f1[:, 0]], v1[f1[:, 2]] - v1[f1[:, 0]]); f1 = np.where((fn[:, 1] > 0)[:, None], f1[:, ::-1], f1); n1 = n1 * np.where(n1[:, 1:2] > 0, -1, 1); m = c.mesh(v1, f1, Wt, 'paper', c0[ix], n=n1); m['own'] = np.full(len(v1), .75); m['part'] = 'paper'
    # plaster with laths in it
    q = c.part('core', 'concrete', .026, 1., k=.004); pl = (.66, .62, .55); th = T0 - .012
    def slab(p): return np.maximum(np.abs(p[..., 1]) - th, -outline(p[..., 0], p[..., 2]) * .8), p[..., 2]
    q._add([-W - .1, -th, 0], [W + .1, th, H + .05], slab, 'root', None, pl, None, ('lump', .018, 5), False)
    for i in range(13):
        z = .34 + i * .205;
        for sgn in (1, -1):
            x = W
            while x > .3 and outline(x * sgn, z) < 0: x -= .02
            if outline(0, z) < .0 or g.random() < .38: continue
            L = g.uniform(.01, .26) ** 1.0; bx(c, (sgn * (x - .12 + L / 2), g.uniform(-.03, .03), z + g.normal(0, .01)), (.14 + L / 2, .016, .040), 'root', (0, g.normal(0, 3), g.normal(0, 4)), 'wood', np.array((.52, .42, .30)) * g.uniform(.7, 1.1), .003)
    for x in (-.95, -.55, -.1, .3, .7, 1.0):
        z = H
        while outline(x, z) < 0: z -= .02
        L = g.uniform(.06, .22); bx(c, (x, g.uniform(-.04, .04), z - .12 + L / 2), (.045, .020, .14 + L / 2), 'root', (g.normal(0, 4), g.normal(0, 4), 0), 'wood', np.array((.46, .36, .26)) * g.uniform(.7, 1.1), .003)
    wd = (.30, .20, .145); bx(c, (-.02, -T0 - .030, .14), (1.12, .030, .14), 'root', (0, .4, 0), 'wood', wd, .012); bx(c, (-.02, -T0 - .045, .030), (1.13, .045, .03), 'root', (0, .4, 0), 'wood', wd, .010); bx(c, (-.02, -T0 - .036, .285), (1.12, .036, .018), 'root', (0, .4, 0), 'wood', wd, .010)
    rb = c.part('rubble', 'concrete', .022, .30, k=.006)
    for i in range(22): a = g.uniform(0, 2 * PI); r = g.uniform(.0, .32); s_ = g.uniform(.03, .10); x = g.choice((-1, 1)) * g.uniform(.5, 1.38) if i % 3 else g.uniform(-1.3, 1.3); rb.box((x, math.copysign(.25 + r, math.cos(a)), s_ * .45), V(1, g.uniform(.5, 1), g.uniform(.35, .7)) * s_, .012, 'root', tuple(g.uniform(-25, 25, 2)) + (g.uniform(0, 180),), tint=np.array(pl) * g.uniform(.75, 1.05))
    # one strip has let go and hangs
    sheet(c, lambda u, v: np.stack([.10 + .27 * u + .05 * v * np.sin(v * 3), -T0 - .03 - .20 * np.sin(v * 2.4) ** 2 * (.5 + .5 * u) - .03 * np.sin(u * 5), 2.66 - .05 * u - .46 * v - .05 * np.sin(u * 7)], -1), 6, 10, 'root', 'paper', lambda u, v, P: np.ones(P.shape) * (PA * .9) * (1 - .35 * v)[..., None], own=.6, flip=True)
    ph = g.random(8) * 6; pu = lambda p, i, k: ((0, 0, 0), (0, -(.045 * math.sin(2 * PI * p + ph[i]) + .018 * math.sin(4 * PI * p + ph[i] * 2)) * (1 - k) - .135 * k, 0)); N = len(HN)
    still(c, ('idle', 7, lambda p: {**{f'h{i}': pu(p, i, 0) for i in range(N)}, 'face': ((0, 3 * S_(p), 0), (0, -.03 * S_(p, 1, .3), 0))}), ('near', 4, lambda p: {**{f'h{i}': ((0, 6 * math.sin(ph[i]) * hold(p), 0), pu(p, i, hold(p, .18 + .03 * i, .8))[1]) for i in range(N)}, 'face': ((0, -7 * hold(p), 0), (0, -.12 * hold(p, .4, .8), 0))})); return fin(c)

# ---------- 9 Filing Mouth ----------
def filing_mouth():
    c = Creature('rooms-filing-mouth', 2.7, 6900, seed=209); c.kind = 'rooted'; c.J['n'] = 0; c.dirt = .42; g = c.rng; G, PG = V(.34, .42, .35), V(.74, .64, .42); HX, HY, Ht = .46, .52, 2.62
    zz = np.linspace(0, 3, 301); th = np.radians(17 * np.clip(zz / 2.6, 0, 1) ** 1.5); Yc = -np.r_[0, np.cumsum(np.sin(th[:-1]) * .01)] + .20; Zc = np.r_[0, np.cumsum(np.cos(th[:-1]) * .01)]
    def T(p):
        p = np.asarray(p, 'f8'); z = p[..., 2]; a = np.interp(z, zz, th); y = p[..., 1]; low = np.clip(z / .25, 0, 1); return np.stack([p[..., 0], np.interp(z, zz, Yc) + y * np.cos(a), np.interp(z, zz, Zc) + y * np.sin(a) * low + np.minimum(z, 0)], -1)
    an = lambda z: float(np.degrees(np.interp(z, zz, th))); c.bone('lean', T((0, -.3, .1)), T((0, 0, 2))); J0 = T((0, -HY + .06, 1.98)); c.bone('jaw', J0, J0 + V(0, -.5, -.1), 'lean'); BXo = lambda p, h, bn='lean', r=(0, 0, 0), **k: bx(c, T(p), h, bn, eul(rotm((an(p[2]), 0, 0)) @ rotm(r)), **k)
    dents = [(V(g.choice((-1, 1)) * HX, g.uniform(-.4, .4), g.uniform(.3, 2.4)), g.uniform(.16, .30), g.uniform(.03, .065)) for _ in range(7)]
    def dent(P, n): return P - np.asarray(n) * sum(d * np.exp(-(((P - q) / r) ** 2).sum(-1)) for q, r, d in dents)[..., None]
    flake = lambda P, s=0: np.clip((noise(P, 3.5, s) + .6 * noise(P, 9, s + 1) - .60) * 5, 0, 1)[..., None]
    paintc = lambda P, s=0: (G * (1 - .25 * np.clip(noise(P, 1.6, 3) + .2, 0, 1))[..., None]) * (1 - flake(P, s)) + V(.30, .25, .19) * flake(P, s)
    for x in (1, -1):      # sides, bellied out like breath held
        def fn(u, v, x=x): P = np.stack([np.full(u.shape, x * HX) + x * .035 * np.sin(v * PI) * np.sin(u * PI), -HY + .02 + u * (2 * HY - .02), v * Ht], -1); return T(dent(P, (x, 0, 0)))
        sheet(c, fn, 12, 26, 'lean', 'paint', lambda u, v, P: paintc(P), own=.3, flip=x < 0)
    sheet(c, lambda u, v: T(np.stack([(u - .5) * 2 * HX, np.full(u.shape, HY), v * Ht], -1)), 5, 9, 'lean', 'paint', lambda u, v, P: paintc(P) * .8, own=.3, flip=True)
    sheet(c, lambda u, v: T(np.stack([(u - .5) * 2 * (HX + .004), -HY - .03 + v * (2 * HY + .03), Ht + .02 - .05 * np.exp(-((u - .62) ** 2 + (v - .5) ** 2) / .05) + .035 * np.exp(-(v / .12) ** 2) * (1 + .6 * np.sin(u * 9 + 1))], -1)), 11, 8, 'lean', 'paint', lambda u, v, P: paintc(P), own=.3)
    lipz = lambda u: Ht + .02 + .035 * (1 + .6 * math.sin(u * 9 + 1))
    sheet(c, lambda u, v: T(np.stack([(u - .5) * 2 * (HX + .004), np.full(u.shape, -HY - .03), np.array([lipz(k) for k in u.ravel()]).reshape(u.shape) - v * (.10 + .02 * np.sin(u * 6))], -1)), 11, 3, 'lean', 'paint', lambda u, v, P: paintc(P) * .95, own=.3, flip=True)
    for x in (1, -1): BXo((x * (HX - .025), -HY + .0, Ht / 2), (.025, .03, .01), tint=G * .9, mat='paint'); [BXo((x * (HX - .024), -HY - .005, z), (.026, .022, .33), tint=G * .9, mat='paint', b=.006) for z in (.33, .98, 1.63, 2.26)]
    for z in (.06, .70, 1.32, 1.94): BXo((0, -HY + .0, z), (HX - .03, .025, .022 if z > .1 else .06), tint=G * .8, mat='paint', b=.005)
    for x in (1, -1): sheet(c, lambda u, v, x=x: T(np.stack([np.full(u.shape, x * (HX - .012)), -HY + .0 + u * .6, 1.93 + v * (Ht - 1.93)], -1)), 3, 4, 'lean', 'black', (.03, .03, .03), own=1)
    sheet(c, lambda u, v: T(np.stack([(u - .5) * 2 * (HX - .01), -HY - .0 + v * .6, np.full(u.shape, Ht - .045)], -1)), 3, 4, 'lean', 'black', (.03, .03, .03), own=1)
    sheet(c, lambda u, v: T(np.stack([(u - .5) * 2 * (HX - .01), np.full(u.shape, -HY + .045), .02 + v * 1.92], -1)), 2, 9, 'lean', 'black', (.03, .03, .03), own=1)
    sheet(c, lambda u, v: T(np.stack([(u - .5) * 2 * HX, -HY - .028 + v * .6, Ht - .030 - .05 * np.exp(-((u - .62) ** 2 + (v - .5) ** 2) / .05) + .035 * np.exp(-(v / .12) ** 2) * (1 + .6 * np.sin(u * 9 + 1))], -1)), 9, 6, 'lean', 'black', (.03, .03, .03), own=1)
    # throat: dark box behind the mouth, two wet eyes far in
    sheet(c, lambda u, v: T(np.stack([(u - .5) * 2 * (HX - .03), -HY + .05 + .50 * np.sin(np.clip(v, 0, 1) * PI) ** .7, 1.95 + v * (Ht - 1.95)], -1)), 7, 9, 'lean', 'black', (.03, .03, .03), own=1)
    ey = [T((x * .150 + .02, -HY + .235, 2.37 + .02 * x)) for x in (1, -1)]; [seye(c, e, .030, 'lean', (.80, .72, .50)) for e in ey]
    for e, x in zip(ey, (1, -1)): pass
    # three shut drawers, pressed steel, each a little different
    def face(M, w, h, bone, s, tab=True, bow=0.):
        def fn(u, v): a = np.clip(u * 1.24 - .12, 0, 1); b = np.clip(v * 1.24 - .12, 0, 1); back = ((u * 1.24 - .12 < -.01) | (u * 1.24 - .12 > 1.01) | (v * 1.24 - .12 < -.01) | (v * 1.24 - .12 > 1.01)); x, z = (a - .5) * 2 * w, (b - .5) * 2 * h; r = np.maximum(np.abs(a - .5), np.abs(b - .5)) * 2; d = -.030 + .010 * np.clip((.86 - r) / .06, 0, 1) + back * .05; Q = np.stack([x, 0 * x, z], -1); d = d + .03 * noise(Q + s * 3.1, 2.2, 5) - bow * (1 - (2 * a - 1) ** 2); return M(np.stack([x, d, z], -1))
        sheet(c, fn, 13, 9, bone, 'paint', lambda u, v, P: paintc(P, s), own=.3); ht = (.50, .46, .38); rope(c, [M(V(x * .085, y, h * .05 + z)) for x, y, z in ((-1, -.01, 0), (-1, -.065, -.005), (-.6, -.085, -.02), (.6, -.085, -.02), (1, -.065, -.005), (1, -.01, 0))], .013, bone, 'metal', ht, 5, 11)
        if tab:
            o = M(V(0, 0, 0)); ex, ey_, ez = (unit(M(k) - o) for k in (V(.1, 0, 0), V(0, .1, 0), V(0, 0, .1))); E = eul(np.stack([ex, ey_, ez], 1)); bx(c, M(V(0, -.026, h * .52)), (.105, .010, .058), bone, E, 'metal', ht, .004); bx(c, M(V(0, -.037, h * .52)), (.088, .003, .042), bone, E, 'cloth', PG * 1.05, 0); [bx(c, M(V(g.normal(-.01, .008), -.041, h * .52 + dz)), (w_, .001, .0035), bone, E, 'cloth', (.10, .08, .09), 0) for dz, w_ in ((.014, .055), (-.006, .062), (-.022, .030))]
    for i, z in enumerate((.385, 1.01, 1.63)):
        a = an(z); M = lambda q, z=z, a=a, tw=(1.2, -2.6, 1.4)[i], o=(0, -.02, -.01)[i]: T((0, -HY - .005, z)) + (np.asarray(q) @ rotm((0, tw, 0)).T + V(0, o, 0)) @ rotm((a, 0, 0)).T; face(M, HX - .035, .285, 'lean', i)
    for x, z in ((-.20, .70), (.12, 1.325), (.28, 1.32)): sheet(c, lambda u, v, x=x, z=z: T(np.stack([x + (u - .5) * .22 + .03 * v, -HY - .03 - .07 * np.sin(v * 2.2), z + .02 - .14 * v ** 1.5 + .02 * np.sin(u * 6)], -1)), 4, 5, 'lean', 'cloth', PG * g.uniform(.75, 1.), own=.5)
    # the jaw: top drawer pulled out and dropped
    RJ = rotm((an(1.98) + 21, 0, 0)); Mj = lambda q: J0 + np.asarray(q, 'f8') @ RJ.T; L = .56; BJ = lambda p, h, r=(0, 0, 0), **k: bx(c, Mj(p), h, 'jaw', eul(RJ @ rotm(r)), **k)
    for x in (1, -1): BJ((x * (HX - .055), -L / 2 + .04, .13), (.008, L / 2 + .04, .13), mat='paint', tint=G * .75, b=.004); BJ((x * (HX - .046), -L / 2 + .04, .262), (.014, L / 2 + .04, .010), mat='paint', tint=G * .9, b=.004)
    BJ((0, -L / 2 + .04, .0), (HX - .06, L / 2 + .04, .010), mat='paint', tint=G * .5, b=.004); face(lambda q: Mj(np.asarray(q) + V(0, -L, .175)), HX - .020, .215, 'jaw', 5, bow=.03)
    for i in range(9):     # folders that stand in it, bent apart where the tongue comes out
        y = -L + .09 + i * .062; h = .135 + g.uniform(0, .05); t = np.array(PG) * g.uniform(.62, .95); lean = g.uniform(-14, 10)
        for x0, w_ in ((-.29, .115), (.29, .115)): BJ((x0, y, h), (w_, .004, h), (lean, 0, g.normal(0, 4)), mat='cloth', tint=t, b=0)
    # teeth: bent tabs of old file cards
    def tooth(p, d, n, w, l, bone, t): d, n = unit(d), unit(n); s = np.cross(d, n); P = [p - s * w, p + s * w, p + s * w * .78 + d * l * .55 + n * l * .10, p - s * w * .84 + d * l * .5 + n * l * .10, p + s * w * .30 + d * l + n * l * .34, p - s * w * .18 + d * l * .97 + n * l * .32]; P = np.array(P); k = n * .006; v = np.concatenate([P + k, P - k]); F = [(0, 1, 2), (0, 2, 3), (3, 2, 4), (3, 4, 5)]; F = F + [(a + 6, c_ + 6, b + 6) for a, b, c_ in F] + [q for a, b in ((1, 2), (2, 4), (4, 5), (5, 3), (3, 0)) for q in ((a, b, b + 6), (a, b + 6, a + 6))]; fl = np.array(F); vv = v[fl].reshape(-1, 3); nn = np.cross(vv[1::3] - vv[::3], vv[2::3] - vv[::3]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; sg = np.sign((nn * (vv.reshape(-1, 3, 3).mean(1) - v.mean(0))).sum(1)); fl = np.arange(len(vv)).reshape(-1, 3); fl[sg < 0] = fl[sg < 0][:, ::-1]; nn = nn * np.where(sg < 0, -1, 1)[:, None]; tt = np.ones((len(vv), 3)) * t; tt[np.isin(np.array(F).ravel() % 6, (4, 5))] *= V(.55, .45, .35); m = c.mesh(vv, fl, bone, 'cloth', tt, n=np.repeat(nn, 3, 0)); m['own'] = np.full(len(vv), .5)
    for i in range(11): u = (i + .5) / 11; x = (u - .5) * 2 * (HX - .05); a = math.radians(an(2.5)); tooth(T((x, -HY - .012, Ht - .055)), V(g.normal(0, .12), -.10 + g.normal(0, .12), -1), V(0, -1, 0), .034 * g.uniform(.8, 1.15), g.uniform(.13, .25) * (1.15 if i in (2, 8) else 1), 'lean', PG * V(1.08, 1.08, 1.05) * g.uniform(.8, 1.1))
    for i in range(10):
        u = (i + .5) / 10; x = (u - .5) * 2 * (HX - .06)
        if abs(x) < .20: continue
        tooth(Mj((x, -L + .018, .37)), RJ @ V(g.normal(0, .12), .10, 1), RJ @ V(0, -1, 0), .036 * g.uniform(.8, 1.15), g.uniform(.12, .22), 'jaw', PG * V(1.08, 1.08, 1.05) * g.uniform(.8, 1.1))
    # tongue of papers
    C = np.array([Mj((0, -.06, .20)), Mj((0, -.30, .34)), Mj((0, -L + .03, .43)), Mj((.01, -L - .11, .36)), Mj((.02, -L - .15, .16)), Mj((.0, -L - .13, -.10)) + V(0, 0, 0), Mj((-.02, -L - .17, -.34)), Mj((-.03, -L - .30, -.52))]); tb = c.limb('t', [C[1], C[3], C[5], C[7]], 'jaw'); K = lambda s: cr(C, np.clip(np.atleast_1d(s), 0, 1) * (len(C) - 1))
    for i in range(13):
        s0 = .02 + .80 * (i / 12); ln = .25; off = .010 * ((12 - i) % 4) + .006; wd_ = .165 - .03 * (i / 12) ** 2; jx, jr = g.normal(0, .022), g.normal(0, .16); ragged = g.uniform(.0, .03); col = PG * g.uniform(.82, 1.12); lines = i % 3 != 2
        vv_ = np.r_[0, np.cumsum(np.where(np.arange(13) % 2 == 0, 1., .42))]; vv_ /= vv_[-1]
        def fn(u, v, s0=s0, off=off, jx=jx, jr=jr, w_=wd_): v = np.interp(v, np.linspace(0, 1, 14), vv_); s = s0 + ln * v; P = K(s.ravel()).reshape(*s.shape, 3); tg = (K((s + .004).ravel()) - K((s - .004).ravel())).reshape(P.shape); tg /= np.linalg.norm(tg, axis=-1)[..., None] + 1e-9; nr = np.cross(tg, V(1, 0, 0)); nr = nr * np.where(nr[..., 1:2] > .0, -1, 1) if False else nr; cu = (2 * u - 1); return P + V(1, 0, 0) * ((u - .5) * 2 * w_ + jx + jr * (v - .5) * .2)[..., None] - nr * (off - .045 * cu ** 2 + .012 * np.sin(v * 7 + u * 4))[..., None]
        cut = g.integers(3, 6, 20); sheet(c, fn, 7, 14, ['jaw', *tb], 'cloth', col, (lambda a, b, cut=cut: np.where(((np.floor(b) % 2 == 1) & (a > 1) & (a < cut[np.floor(b).astype(int)]))[:, None], V(.66, .62, .62), V(1, 1, 1))) if lines else None, own=.55)
    for i, (x, y, r) in enumerate(((-.42, -.72, 20), (.30, -.92, -35), (.62, -.50, 70), (-.05, -1.05, 5), (-.70, -.30, -50))): R_ = rotm((0, 0, r)); sheet(c, lambda u, v, x=x, y=y, R_=R_: np.stack([(u - .5) * .26, (v - .5) * .36, .012 + .035 * (2 * v - 1) ** 2 * u + .02 * u ** 3], -1) @ R_.T + V(x, y, 0), 5, 5, 'root', 'cloth', PG * g.uniform(.7, 1.0), own=.6)
    still(c, ('idle', 6, lambda p: {'lean': (1.0 * S_(p), .5 * S_(p, 1, .2), 0), 'jaw': (-7 * rise(p) + 2.5 * twitch(p, .7, .03), 0, 0), 't0': (2 * S_(p), 0, 2 * S_(p)), 't1': (4 * S_(p, 1, .15), 0, 4 * S_(p, 1, .1)), 't2': (7 * S_(p, 1, .3), 0, 6 * S_(p, 1, .3))}), ('near', 4, lambda p: {'lean': (7 * hold(p), 0, 2 * S_(p, 2)), 'jaw': (11 * hold(p) + 1.5 * S_(p, 8) * hold(p), 0, 0), 't0': (-6 * hold(p), 0, 4 * S_(p, 2)), 't1': (-10 * hold(p), 0, 6 * S_(p, 2, .1)), 't2': (-26 * hold(p), 0, 9 * S_(p, 2, .2))})); return fin(c)

# ---------- 10 Pale Cleaner ----------
def pale_cleaner():
    c = Creature('rooms-pale-cleaner', 2.7, 7000, seed=210, near='tilt'); c.dirt = .30; J = biped(c, 2.78, arm=1.16, leg=1.14, hunch=38, neck=1.1, shoulder=.86, finger=1.35, spread=7, elbow=14, knee=-27, asym=.06); u = J['u']; g = c.rng; SM, SK_ = V(.47, .485, .48), (.60, .575, .52)
    for s, x in (('L', 1), ('R', -1)): k = J['shin.' + s]; h_ = J['thigh.' + s]; f = J['foot.' + s]; pose(c, J, {'shin.' + s: V(x * .17, h_[1] + .60, lerp(f, h_, .52)[2]), 'foot.' + s: V(x * .19, -.10 + .12 * (x > 0), f[2]), 'toe.' + s: V(x * .24, -.10 + .12 * (x > 0) - .15 * u, .02 * u)})
    pose(c, J, {'fore.R': J['fore.R'] + V(-.05, .06, 0)}); m = human(c, 'female', thin=.60, tint=SK_, tris=1650, keep=('head', 'neck', 'hand', 'fore', 'thigh', 'shin'), face='gaunt', eyes=False, mouth=.15); [seye(c, e - J['fwd'] * .004 * J['es'], .0125 * J['es'], 'head', (.85, .85, .78)) for e in J['eyes']]; c.lod = .38; m['f'] = m['f'][m['v'][m['f']][:, :, 2].min(1) > .24]; n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']
    # work smock: buttoned, belted, torn hem, wet up to the waist
    wet = lambda a, t, p: SM * (1 - .50 * np.clip((1.45 - p[..., 2]) / .5 + .6 * noise(p, 4, 3), 0, 1))[..., None] * (1 - .25 * np.clip(noise(p, 2.2, 5), 0, 1))[..., None] * V(1, .985, .95); tr = trunk(J, 1.02, .02); mid = lerp(J['thigh.L'], J['thigh.R'], .5)
    hemz = lerp(J['thigh.L'], J['shin.L'], .62)[2]; at = loft(c, tr[1:4] + [(0, tr[4][1], tr[4][2], .128 * u, .104 * u), (0, hp[1] + .03, hp[2] - .05 * u, .175 * u, .150 * u), (0, hp[1] + .12, lerp(hp[2], hemz, .55), .215 * u, .205 * u), (0, hp[1] + .17, hemz, .245 * u, .24 * u)], ['hips', 'spine', 'chest', 'neck', 'thigh.L', 'thigh.R'], 54, 30, drape(13, .060, .46), wet, hem=.010, jag=lambda a: .05 * np.sin(a * 5) + .035 * np.sin(a * 11 + 1))
    for s in 'LR':
        sleeve(c, J, s, 1.10, 1.25, .62, SM * .95, 16, 22, .016); e = lerp(J['fore.' + s], J['hand.' + s], .60); d = unit(J['hand.' + s] - J['fore.' + s]); loft(c, [(*(e - d * .06), .062 * u, .062 * u), (*(e - d * .02), .068 * u, .068 * u), (*(e + d * .035), .064 * u, .064 * u)], 'fore.' + s, 16, 5, crumple(.006, (.5,)), SM * .82, tilt=True, hem=.006)
        k, f = J['shin.' + s], J['foot.' + s]; loft(c, [(*lerp(k, f, x), r * u, r * u) for x, r in ((.57, .046), (.67, .056), (.78, .054), (.88, .054), (1.0, .050))], 'shin.' + s, 14, 12, crumple(.010, (.3, .7), .2, 60), V(.44, .405, .35), tilt=True)
    sh = c.part('shoes', 'leather', .036, .45, k=.02); [shoe(sh, J, s, (.20, .17, .15), .88, 1.05, up=.03) for s in 'LR']
    for x in (1, -1): sheet(c, lambda a, b, x=x: np.stack([x * (.02 + .13 * a + .035 * b), n[1] - .035 * u - .145 * b - .05 * (1 - a) * u + .05 * a, n[2] + .055 * u - .05 * a - .115 * b + .03 * np.sin(a * 3)], -1), 5, 6, ['chest', 'neck'], 'cloth', SM * 1.12, th=.014, own=.5, flip=x < 0)
    for t in (.14, .25, .36, .47, .62, .74): ball(c, at(-PI / 2 + .02, t, .012), (.022, .012, .022), ['chest', 'chest', 'chest', 'spine', 'hips', 'hips'][int(t * 7)], 'paint', (.62, .60, .52), (4, 7))
    wz = tr[4]; A = np.linspace(-PI / 2, 1.5 * PI, 25); rope(c, [at(a, .50, .010) for a in A], .020, ['spine', 'hips'], 'cloth', SM * .62, 5, 25); kn = at(-PI / 2 + .35, .50, .035); ball(c, kn, .038, 'spine', 'cloth', SM * .6, (4, 6)); [rope(c, [kn, kn + V(x * .05, -.03, -.16), kn + V(x * .04, .0, -.40)], [.018, .016, .012], ['spine', 'hips'], 'cloth', SM * .62, 4, 6) for x in (.3, 1.3)]
    for x in (1, -1): a = -PI / 2 + x * .62; sheet(c, lambda q, b, a=a: np.stack([at(a + (i - .5) * .62, .575 + .15 * j, .014 + .016 * math.sin(j * PI)) for i, j in zip(q.ravel(), b.ravel())]).reshape(*q.shape, 3), 4, 4, ['hips', 'thigh.L' if x > 0 else 'thigh.R'], 'cloth', lambda q, b, P: wet(0, 0, P) * (.72 + .36 * (b < .2))[..., None], own=.6, flip=False)
    # hair: wet mop strings tied on a parting, they hide the face
    es = J['es']; T_ = lambda x, f, z: wor(J, x, f, z); top = T_(0, -.085, .190); c.bone('mop', T_(0, -.02, .15), T_(0, .06, -.2), 'head'); MO = V(.70, .67, .57); cen = T_(0, -.088, .10)
    ball(c, T_(0, -.088, .112), np.array([.080, .100, .082]) * es, 'head', 'cloth', MO * .35, (7, 12), own=.5)
    for i in range(52):
        a = 2 * PI * (i + g.uniform(-.3, .3)) / 52; fr = math.sin(a) > .25; gap = abs(a - 1.12) < .17      # a gap over one eye
        L_ = g.uniform(.36, .72) * (1.15 if fr else 1); f = V(math.cos(a) * .088, -.088 + math.sin(a) * .108, 0); p0 = T_(.010 * math.cos(a), -.088 + .065 * math.sin(a), .196 + g.uniform(-.006, .006)); p2 = T_(f[0] * 1.02, -.088 + (f[1] + .088) * 1.02, .125); q0 = p2 + V(g.normal(0, .012) + (.07 if gap else 0), (-.035 if fr else .02), -.16); q1 = q0 + V(g.normal(0, .035) + .02 * math.cos(a), (-.02 if fr else .015) + g.normal(0, .02), -L_ * .5); q2 = q1 + V(g.normal(0, .04), g.normal(0, .02) + (.02 if fr else 0), -L_ * .5)
        t = MO * g.uniform(.60, 1.10); r = g.uniform(.0145, .0215); col = np.ones((3, 6, 3)) * t * np.linspace(1.05, .36, 6)[None, :, None]; rope(c, [p0, p2, q0, q1, q2], [r * .8, r, r, r * .95, r * .75], ['head', 'mop', 'mop'], 'cloth', col, 3, 6 / .38 ** .7, own=.55)
    # bucket with black water
    hd = J['palm.R'] + V(.040, -.015, .030); c.bone('bucket', hd, hd + V(0, 0, -.4), 'hand.R'); zt, zb = hd[2] - .26, hd[2] - .26 - .36; ZN = (.60, .62, .60); b0 = V(hd[0], hd[1], zb); R = Raw(c); R.lathe([(0, .012), (.125, .012), (.130, 0), (.138, .0), (.139, .02), (.160, .17), (.166, .172), (.166, .186), (.161, .188), (.184, .345), (.194, .35), (.194, .368), (.180, .368), (.172, .30)], b0, (0, 0, 1), 'bucket', 'paint', ZN, n=11, wob=.02); R.lathe([(.176, .305), (0, .306)], b0, (0, 0, 1), 'bucket', 'paint', (.07, .075, .07), n=11)
    R.tube([hd + V(0, math.cos(a) * .188, -.23 + math.sin(a) * .235) for a in np.linspace(0, PI, 9)], .0075, 'bucket', 'paint', (.42, .40, .36), n=5, sub=1); R.tube([hd + V(0, -.05, .004), hd + V(0, .05, .004)], .017, 'bucket', 'paint', (.34, .22, .14), n=7, sub=1); [R.box(hd + V(0, y * .190, -.235), (.024, .008, .030), 'bucket', 'paint', ZN) for y in (1, -1)]; R.done(.5)
    rope(c, [b0 + V(-.06, -.10, .30), b0 + V(-.10, -.165, .385), b0 + V(-.125, -.205, .30), b0 + V(-.12, -.20, .12), b0 + V(-.10, -.18, .06)], [.045, .042, .046, .050, .012], 'bucket', 'cloth', V(.40, .37, .33), 6, 9)
    def kneefix(p):        # knees that bend backwards: the shin swings forward
        o = {}
        for sd, a in (('L', 0), ('R', .5)): l = max(0, S_(p, 1, a + .22)); o['shin.' + sd] = (-12 - 54 * l, 0, 0); o['thigh.' + sd] = (3 + 14 * l, 0, 0); o['foot.' + sd] = (9 + 20 * l, 0, 0)
        return {**o, 'arm.R': (-9 * S_(p, 1, .5), 0, 0), 'bucket': (-4 * S_(p, 1, .4), 5 * S_(p), 0), 'mop': (5 * S_(p, 2), 3 * S_(p), 0)}
    fist = {**{f'f{i}.R': (0, -78, 0) for i in range(1, 5)}, 'f0.R': (0, -40, 0)}; c.anim('idle', 5, lambda p: {**fist, 'mop': (2 * S_(p, 1, .2), 2 * S_(p), 0), 'bucket': (1.5 * S_(p), 2 * S_(p, 1, .3), 0)}); c.anim('move', 1.9, lambda p: {**fist, **kneefix(p)}); c.anim('near', 5, lambda p: {**fist, 'head': (-20 * hold(p), 6 * hold(p), 0), 'mop': (9 * hold(p), -12 * hold(p), 0), 'arm.R': (7 * hold(p), 0, 0), 'bucket': (0, 5 * S_(p, 2), 0)}); return fin(c)

# ---------- 11 Hall Clock ----------
def hall_clock():
    c = Creature('rooms-hall-clock', 3.4, 7000, seed=211, near='tilt'); c.dirt = .28; J = biped(c, 3.0, arm=1.42, leg=.86, shoulder=1.34, hunch=0, neck=1., finger=1.5, spread=9, elbow=16, knee=9, asym=.05); u = J['u']; g = c.rng; WD = V(.385, .255, .175); BR = V(.72, .55, .27); SKN = (.60, .58, .53)
    zb = J['hips'][2] - .02; zt = 3.38; HB = J['neck'][2] + .02
    for s, x in (('L', 1), ('R', -1)): pose(c, J, {'arm.' + s: V(x * .36, .02, HB - .22 - .05 * x), 'clav.' + s: V(x * .32, .02, HB - .2)}); d = V(x * .10, .03, -1.); pose(c, J, {'fore.' + s: J['arm.' + s] + unit(d) * .60, 'hand.' + s: J['arm.' + s] + unit(d) * .60 + unit(V(x * .02, -.34, -1)) * (.60 + .05 * (x > 0))}); reach(c, J, s, J['fore.' + s], J['hand.' + s], (0, -.25, -1), .18)
    human(c, thin=.62, tint=SKN, tris=1050, keep=('hand', 'fore'), eyes=False); c.lod = .48
    for s in 'LR': sleeve(c, J, s, .88, .95, .90, V(.20, .19, .20), 16, 26, .013); d = unit(J['hand.' + s] - J['fore.' + s]); e = lerp(J['fore.' + s], J['hand.' + s], .93); loft(c, [(*(e - d * .05), .040 * u, .040 * u), (*(e + d * .05), .043 * u, .043 * u)], 'fore.' + s, 14, 4, None, V(.58, .55, .47), tilt=True, hem=.005); legging(c, J, s, (.070, .056, .049, .044, .052), V(.27, .25, .24), 18, 28, .014, .93)
    sh = c.part('shoes', 'skin', .018, .30, k=.02); [shoe(sh, J, s, (.20, .14, .11), 1.0, 1.25, mat='skin', up=.10) for s in 'LR']
    B = lambda at, h, b='chest', r=None, t=1., m='wood', bv=.012, col=None, **k: bx(c, at, h, b, r, m, (WD if col is None else np.asarray(col)) * t * g.uniform(.93, 1.06), bv, **k); W, D = .285, .20; z0, z1 = zb + .50, HB + .02
    # plinth on the hips, trunk, hood that turns like a head
    B((0, 0, zb + .03), (.385, .285, .05), 'hips', t=.85); B((0, 0, zb + .24), (.345, .25, .19), 'hips'); B((0, -.255, zb + .24), (.25, .012, .125), 'hips', t=1.18); [B((x * .285, -.258, zb + .24), (.022, .018, .17), 'hips', t=.8) for x in (1, -1)]; B((0, 0, zb + .445), (.375, .28, .022), 'hips', t=.85); B((0, 0, zb + .485), (.335, .245, .022), 'hips')
    zm = (z0 + z1) / 2; hh = (z1 - z0) / 2
    for x in (1, -1): B((x * (W + .01), 0, zm), (.020, D, hh), t=.95); B((x * (W - .035), -D + .0, zm), (.040, .020, hh), t=1.05); lathe(c, (x * (W - .008), -D - .012, z0 + .02), (x * (W - .008), -D - .012, z1 - .02), [(0, .026), (.04, .030), (.06, .019), (.5, .022), (.94, .019), (.96, .030), (1, .026)], 'chest', 'wood', WD * 1.15, 9, ao=False)
    B((0, D - .01, zm), (W, .012, hh), t=.16); B((0, -D, z0 + .03), (W - .06, .022, .035)); B((0, -D, z1 - .04), (W - .06, .022, .045)); [B((x * (W - .012), -.02, zm), (.004, D - .03, hh), t=.22, ao=False) for x in (1, -1)]; B((0, 0, z1 + .015), (W + .075, D + .06, .020), t=.85); B((0, 0, z1 + .05), (W + .035, D + .035, .018))
    c.bones['head']['h'] = V(0, 0, z1 + .06); z2 = z1 + .07; Hh = .60; zc = z2 + .33; HW = .355; F = -.255
    B((0, .0, z2 + .02), (HW + .03, .275, .022), 'head', t=.85); [B((x * HW, .0, z2 + .33), (.020, .24, .30), 'head', t=.95) for x in (1, -1)]; B((0, .22, z2 + .33), (HW, .014, .30), 'head', t=.6)
    Zr = lambda a: zc + .295 * np.sin(a); AR = .285
    # front board with a round hole: ring of wood from the circle to the square
    def board(q, v): a = q * 2 * PI; cx, sz = np.cos(a), np.sin(a); k = 1 / np.maximum(np.abs(cx) / HW, np.abs(sz) / .315); r = AR + (k - AR) * v; return np.stack([cx * r, np.full(a.shape, F), zc + sz * r], -1)
    sheet(c, board, 33, 3, 'head', 'wood', WD * 1.02, own=.5, flip=True); Rw = Raw(c); Rw.lathe([(.318, .0), (.318, .022), (.304, .034), (.288, .030), (.280, -.02)], (0, F, zc), (0, -1, 0), 'head', 'paint', BR, n=22)
    for x in (1, -1): lathe(c, (x * (HW - .005), F - .03, z2 + .05), (x * (HW - .005), F - .03, z2 + .62), [(0, .034), (.05, .038), (.08, .024), (.5, .028), (.92, .024), (.95, .038), (1, .034)], 'head', 'wood', WD * 1.1, 10, ao=False)
    B((0, .0, z2 + .655), (HW + .05, .29, .020), 'head', t=.85); B((0, .0, z2 + .685), (HW + .02, .265, .014), 'head')
    for x in (1, -1):     # broken swan neck on top
        P = [V(x * (HW + .02), F - .005, z2 + .70), V(x * .27, F - .005, z2 + .735), V(x * .17, F - .005, z2 + .83), V(x * .09, F - .005, z2 + .865), V(x * .055, F - .005, z2 + .83)]; rope(c, P if x > 0 else P[:4], [.030, .034, .032, .028, .020], 'head', 'wood', WD * 1.1, 6, 12); Rw.lathe([(.0, .03), (.03, .026), (.036, .0), (.036, -.03)], P[-1] if x > 0 else P[3], (0, -1, 0), 'head', 'paint', BR, n=10)
    sheet(c, lambda q, v: np.stack([(q - .5) * 2 * (HW + .0), np.full(q.shape, F + .02), z2 + .70 + v * (.16 * np.exp(-((np.abs(q - .5) * 2 - .25) / .3) ** 2) + .005)], -1), 15, 3, 'head', 'wood', WD * .9, own=.5)
    # dial: no numbers, pale rings where they have been; the winding holes are not empty
    fy = F + .035; d0 = V(0, fy, zc); DI = V(.66, .60, .46)
    def dc(q, v, P): a = q * 2 * PI; r = v * .29; n_ = noise(P, 7, 2) + .5 * noise(P, 17, 3); cl = DI * (1 - .22 * np.clip(n_, 0, 1) - .30 * np.clip((r - .22) / .07, 0, 1))[..., None]; return cl * (1 - .30 * np.exp(-(r / .07) ** 2))[..., None]
    sheet(c, lambda q, v: d0 + np.stack([np.cos(q * 2 * PI) * v * .29, -.012 * (1 - v ** 2), np.sin(q * 2 * PI) * v * .29], -1), 29, 7, 'head', 'paint', dc, own=.75, flip=True)
    for i in range(12): a = PI / 2 - i * PI / 6; p = d0 + V(math.cos(a) * .225, -.008, math.sin(a) * .225); Rw.lathe([(.026, .0), (0, .0006)], p, (0, -1, 0), 'head', 'paint', DI * 1.02 * g.uniform(.95, 1.04), n=9)
    for r_ in (.268, .180): Rw.lathe([(r_, .012), (r_ - .0035, .0125)], d0 + V(0, .004, 0), (0, -1, 0), 'head', 'paint', (.13, .10, .08), n=24)
    for x in (1, -1): p = d0 + V(x * .098, -.0165, -.030 - .004 * x); Rw.lathe([(.030, .0), (.030, .004), (.024, .005), (.006, -.010), (0, -.010)], p, (0, -1, 0), 'head', 'paint', BR, n=10, tints=[BR * .45, BR * .45, (.012, .012, .012), (.012, .012, .012)]); seye(c, p + V(0, .009, 0), .0165, 'head', (.80, .76, .62))    # the two winding holes
    c.bone('minute', d0, d0 + V(0, 0, .2), 'head'); IR = V(.10, .085, .08); o = d0 + V(0, -.030, 0)
    def pointer(a, L, y, bone): d = V(math.sin(a), 0, math.cos(a)); e = V(d[2], 0, -d[0]); pts = [(-.16, .018), (.0, .012), (.45, .008), (.58, .034), (.70, .010), (.76, .022), (1, .002)]; P = np.array([[o + V(0, y, 0) + d * L * t + e * w * s for s in (-1, 1)] for t, w in pts]); grid(c, P.transpose(1, 0, 2), wts(c, P.transpose(1, 0, 2), bone), 'paint', IR, None, False, 'hand', .8, np.broadcast_to(V(0, -1, 0), (2, 7, 3)))
    pointer(math.radians(31), .155, 0, 'head'); pointer(math.radians(3), .235, -.010, 'minute'); Rw.lathe([(.022, .0), (.022, .012), (0, .016)], o + V(0, -.01, 0), (0, -1, 0), 'minute', 'paint', BR, n=10)
    # pendulum and weights in the open case, door hanging from one hinge
    py = -.06; top = V(0, py, z1 - .03); bob = V(0, py, z0 + .24); c.bone('pend', top, bob, 'chest'); beam(c, top, bob, .009, .005, 'pend', 'paint', BR * .9, bev=.002, ao=False); Rw.lathe([(0, .030), (.06, .026), (.108, .010), (.115, 0), (.108, -.010), (0, -.02)], bob, (0, -1, 0), 'pend', 'paint', BR * 1.1, n=20, smooth=True)
    for x, z in ((.155, .50), (-.155, .72)): Rw.tube([(x, .05, z1), (x, .05, z0 + z)], .005, 'chest', 'paint', BR * .6, n=4, sub=1); Rw.lathe([(0, 0), (.034, 0), (.040, .01), (.040, .20), (.034, .21), (0, .215)], (x, .05, z0 + z - .21), (0, 0, 1), 'chest', 'paint', BR * .85, n=10)
    hx = W - .0; Rd = rotm((0, 2.5, 104)); q0 = V(hx + .012, -D - .035, zm - .01); DD = lambda p: q0 + Rd @ V(*p); e_ = eul(Rd); dw = .46; dh = hh - .06
    for x_, z_, a_, b_ in ((-.03, 0, .030, dh), (-dw + .03, 0, .030, dh)): bx(c, DD((x_, 0, z_)), (a_, .014, b_), 'chest', e_, 'wood', WD * 1.08, .008)
    for z_ in (dh - .035, -dh + .035): bx(c, DD((-dw / 2, 0, z_)), (dw / 2 - .05, .013, .035), 'chest', e_, 'wood', WD * 1.05, .008)
    ball(c, DD((-dw + .03, -.028, .02)), .016, 'chest', 'paint', BR, (4, 7)); Rw.done(.55)
    for x in (1, -1): loft(c, [(x * (W + .005), .02, J['arm.L' if x > 0 else 'arm.R'][2] + .01, .085, .085), (x * (W + .05), .02, J['arm.L' if x > 0 else 'arm.R'][2] + .012, .078, .078), (x * (W + .085), .02, J['arm.L' if x > 0 else 'arm.R'][2] + .005, .064, .064)], 'chest', 14, 4, drape(7, .012), V(.17, .16, .17), tilt=True)
    sw = lambda p, n_: {'pend': (0, 11 * S_(p, n_), 0)}; c.anim('idle', 6, lambda p: {**sw(p, 3), 'minute': (0, 4 * math.floor(p * 6 + 1e-6) if p < .999 else 0, 0), 'hips': (0, -.6 * S_(p), 0), 'head': (1, 5 + 2 * (math.floor(p * 6 + 1e-6) % 2 if p < .999 else 0), 0), 'chest': (0, -2, 0)}); c.anim('move', 2.0, lambda p: {**sw(p, 1), 'spine': (-2, 0, 0), 'hips': (1, 1.5 * S_(p), 0), 'head': (4, 5 * S_(p, 1, .1), 0)})
    c.anim('near', 5, lambda p: {**sw(p, 2), 'minute': (0, -360 * p, 0), 'head': (9 * hold(p), 5 - 14 * hold(p), 0), 'chest': (3 * hold(p), 0, 0)}); return fin(c)

# ---------- 12 Wrong-Way Cat ----------
def wrong_way_cat():
    c = Creature('rooms-wrong-way-cat', 1.2, 6900, seed=212); c.kind = 'quad'; c.J['step'] = 1.15; c.dirt = .22; g = c.rng; t = V(.50, .49, .485); dk = t * .8; o = dict(tint=t)
    hips, mid, che, nk = V(0, .40, .83), V(0, .08, .93), V(0, -.26, .86), V(0, -.40, .84); n2 = V(.01, -.545, .75); hd = V(.015, -.585, .585); c.bone('hips', hips, mid); c.bone('spine', mid, che, 'hips'); c.bone('chest', che, nk, 'spine'); c.bone('neck', nk, n2, 'chest'); c.bone('neck2', n2, hd, 'neck'); c.bone('head', hd, hd + V(0, -.03, -.25), 'neck2'); c.J['H'] = .95
    tl = [hips + V(0, .09, .05), V(.02, .60, .98), V(.05, .66, 1.14), V(.0, .60, 1.235), V(-.06, .51, 1.20)]; c.limb('tail', tl[:1] + tl[1:3] + tl[4:], 'hips'); q = c.part('body', 'fur', .0105, 1., k=.045)
    q.cap(che + V(0, .03, -.05), mid + V(0, .02, -.02), .150, .112, 'spine', flat=.66, d=('rib', .0042, 11), **o); q.cap(mid + V(0, .0, .0), hips + V(0, -.02, .0), .098, .105, 'hips', flat=.78, **o); q.cap(che + V(0, -.02, -.05), nk + V(0, .03, -.03), .130, .088, 'chest', flat=.74, **o); q.ell(hips + V(0, .05, -.01), (.085, .11, .10), 'hips', **o)
    sp = [hips + V(0, .07, .085), hips + V(0, -.10, .115), mid + V(0, .0, .105), mid + V(0, -.16, .095), che + V(0, -.02, .105), nk + V(0, .0, .055)]
    for i, s in enumerate(np.linspace(0, 1, 15)): p = cr(sp, np.array([s * 5]))[0] - V(0, 0, .016); q.ell(p, (.014, .019, .013), 'hips' if s < .35 else 'spine' if s < .75 else 'chest', k=.05, tint=t * .95)
    q.chain([nk + V(0, .05, -.01), lerp(nk, n2, .55) + V(0, -.01, .025), n2 + V(0, -.012, .0), hd + V(0, .01, .02)], [.084, .066, .056, .050], ['neck', 'neck', 'neck2'], d=('wrinkle', .006, 14), **o); q.chain(tl, [.034, .025, .021, .019, .016], ['tail0', 'tail1', 'tail2', 'tail2'], k=.02, **o)
    # legs: elbows point forward, hocks point forward
    for sd, x in (('L', 1), ('R', -1)):
        y = .035 * x
        F_ = [che + V(x * .075, -.02, .035), V(x * .135, che[1] - .185 + y * .5, .545), V(x * .150, che[1] + .035 + y, .285), V(x * .165, che[1] - .015 + y, .060)]; F_.append(F_[3] + V(x * .008, -.085, -.035)); H_ = [hips + V(x * .070, .01, .0), V(x * .145, hips[1] + .205 - y, .585), V(x * .135, hips[1] - .165 - y, .320), V(x * .150, hips[1] + .030 - y, .060)]; H_.append(H_[3] + V(x * .008, -.085, -.035))
        for b, P in (('f', F_), ('h', H_)):
            pa = 'chest' if b == 'f' else 'hips'
            for i, nme in enumerate((f'{b}leg0.', f'{b}leg1.', f'{b}leg2.', f'{b}foot.')): pa = c.bone(nme + sd, P[i], P[i + 1], pa)
            f = b == 'f'; q.cap(P[0], lerp(P[0], P[1], .85), .070 if f else .092, .038 if f else .044, f'{b}leg0.{sd}', flat=.62, **o); q.cap(lerp(P[0], P[1], .7), P[1], .036, .029, f'{b}leg0.{sd}', k=.02, **o); q.cap(P[1], P[2], .031, .021, f'{b}leg1.{sd}', k=.012, **o); q.cap(P[1] + V(0, -.012 if f else .014, .01), P[1] + V(0, -.018 if f else .022, .028), .020, .014, f'{b}leg0.{sd}', k=.018, tint=dk); q.cap(P[2], P[3], .023, .0195, f'{b}leg2.{sd}', k=.010, **o); q.cap(P[1], lerp(P[1], P[2], .6) + V(0, .022 if f else -.022, .0), .020, .012, f'{b}leg1.{sd}', k=.02, **o)
            p = P[3]; q.cap(p, p + V(0, -.045, -.030), .024, .027, f'{b}foot.{sd}', k=.012, **o)
            for i in range(4): a = (i - 1.5) * .30; e = p + V(math.sin(a) * .058, -.040 - .050 * math.cos(a), -.040); q.cap(p + V((i - 1.5) * .012, -.035, -.030), e, .0150, .0135, f'{b}foot.{sd}', k=.005, **o); q.cap(e + V(0, -.006, .004), e + V(math.sin(a) * .010, -.027, -.008), .0042, .0010, f'{b}foot.{sd}', mat='porcelain', k=.001, tint=(.30, .27, .22))
        q.ell(che + V(x * .062, .0, .075), (.020, .050, .050), 'chest', k=.03, **o)     # shoulder blades stand out
    # head, hanging upside down, looking at you
    S = .42; Rh = rotm((-10, 0, 0)) @ rotm((0, 184, 0)); C = hd + V(.0, -.045, -.150); T_ = lambda a, b, d: C + Rh @ (V(a, -b, d) * S); eh = eul(Rh); f = c.part('head', 'fur', .0058, 1.05, k=.03); ho = dict(bone='head', tint=t)   # local: x side, b forward, d up
    f.ell(T_(0, .0, .02), V(.205, .235, .195) * S, rot=eh, **ho); f.ell(T_(0, .17, -.045), V(.130, .140, .105) * S, rot=eh, k=.045, **ho); f.cap(T_(0, .12, .13), T_(0, .285, .005), .055 * S, .042 * S, k=.035, **ho); f.ell(T_(0, .205, -.120), V(.085, .100, .050) * S, rot=eh, k=.02, **ho); f.cap(n2 + V(0, .0, -.05), T_(0, -.10, -.06), .052, .062, 'neck2', tint=t, k=.04)
    for x in (1, -1):
        f.ell(T_(x * .058, .285, -.048), V(.062, .052, .046) * S, rot=eh, bone='head', k=.012, tint=t * 1.22); f.ell(T_(x * .145, .09, -.055), V(.075, .11, .085) * S, rot=eh, k=.03, **ho); f.cap(T_(x * .050, .215, .120), T_(x * .150, .150, .125), .030 * S, .030 * S, k=.02, **ho)
        f.ell(T_(x * .105, .215, .050), V(.054, .060, .040) * S, rot=eul(Rh @ rotm((0, -x * 14, 0))), bone='head', carve=True, k=.010, tint=(.10, .09, .09)); seye(c, T_(x * .100, .172, .050), .052 * S, 'head', (.88, .92, .82))
        e0, e1 = T_(x * .125, -.02, .150), T_(x * .215, -.03, .430); f.cap(e0, lerp(e0, e1, .5), .085 * S, .058 * S, flat=.75, k=.02, **ho); f.cap(lerp(e0, e1, .45), e1, .060 * S, .010 * S, flat=.75, k=.01, **ho); f.chain([T_(x * .135, .065, .17), T_(x * .175, .050, .29), T_(x * .208, .010, .39)], [.058 * S, .038 * S, .008 * S], 'head', carve=True, k=.010, tint=(.36, .26, .25))
        f.cap(T_(x * .016, .345, .004), T_(x * .030, .338, -.004), .009 * S, .007 * S, 'head', carve=True, mat='wetskin', tint=(.08, .06, .06), k=.003)
        f.chain([T_(0, .330, -.070), T_(x * .045, .318, -.094), T_(x * .105, .255, -.086), T_(x * .140, .180, -.060)], [.007 * S, .008 * S, .007 * S, .004 * S], 'head', carve=True, mat='wetskin', tint=(.07, .05, .05), k=.004)
    f.ell(T_(0, .335, .010), V(.034, .022, .022) * S, 'head', rot=eh, mat='wetskin', tint=(.42, .30, .29), k=.006); f.cap(T_(0, .345, -.012), T_(0, .332, -.066), .006 * S, None, 'head', carve=True, mat='wetskin', tint=(.07, .05, .05), k=.003)
    for x in (1, -1):
        for i in range(4): a = T_(x * (.085 + .01 * (i % 2)), .30, -.035 - .016 * i); d = Rh @ unit(V(x, -.18, .10 - .16 * i)); rope(c, [a, a + d * .11, a + d * .21 + V(0, 0, -.02)], [.0022, .0017, .0008], 'head', 'porcelain', (.82, .82, .80), 3, 4)
    def mv(p):   # undo the kit's knees and bend them the other way
        r = {}
        for b, a in (('f', .25), ('h', 0)):
            for sd, x in (('L', 0), ('R', .5)): l = max(0, S_(p, 1, a + x + .25)); r[f'{b}leg1.{sd}'] = ((-34 - 30) * l if b == 'f' else (-16 + 40) * l, 0, 0); r[f'{b}leg2.{sd}'] = ((-26 + 30) * l if b == 'f' else (20 - 34) * l, 0, 0); r[f'{b}leg0.{sd}'] = (16 * l if b == 'f' else -8 * l, 0, 0)
        r['neck'] = (0, 0, 4 * S_(p)); r['head'] = (0, 0, 5 * S_(p, 1, .2)); return r
    c.anim('idle', 6, lambda p: {'head': (0, 4 * S_(p), 16 * twitch(p, .55, .05)), 'tail1': (0, 9 * S_(p, 2), 0), 'tail2': (0, 16 * S_(p, 2, -.15), 0)}); c.anim('move', 1.15, mv); c.anim('near', 5, lambda p: {'neck': (4 * hold(p), 0, 0), 'neck2': (5 * hold(p), 0, 0), 'head': (-14 * hold(p), 46 * hold(p, .35, .8), 0), 'tail1': (0, 10 * S_(p, 3), 0), 'tail2': (0, 18 * S_(p, 3, -.1), 0)}); return fin(c)

LIST = [party_line, wall_hands, filing_mouth, pale_cleaner, hall_clock, wrong_way_cat]
