"""The Rooms Below, 25-30. Paper, cloth and wood are direct meshes: stripes that end on an edge, wallpaper cut along real tear lines with lifted rims, panelling with bevels."""
from kit import *
import kit
from carnival_b import cr, wts, colour, grid, loft, drape, crumple, rope, sheet, bx, beam, lathe, fin, human, loc, wor, refine, smile, trunk, pose, reach, ball, hit, march, strap
PI = math.pi
GREEN, CREAM, ROSE, OX, BLUE = V(.40, .50, .43), V(.66, .62, .50), V(.58, .40, .36), V(.36, .15, .13), V(.38, .44, .50)
PANEL, PLASTER, LATH, BRASS = V(.32, .20, .13), V(.60, .57, .50), V(.40, .30, .21), V(.66, .52, .28)

# ---------- cutting along a line ----------
def cut(v, f, val, extra=()):
    """Splits triangles along val = 0. Returns v, f, side (+1/-1 per face), parent face, extra arrays."""
    v = np.asarray(v, 'f8'); val = np.where(np.abs(val) < 1e-7, 1e-7, val); N = len(v); pos = val > 0; A = [v, val[:, None], *extra]; new = [[] for _ in A]; key = {}; F = []; S = []; Q = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in key:
            t = val[a] / (val[a] - val[b]); key[k] = N + len(key)
            for n, x in zip(new, A): n.append(x[a] * (1 - t) + x[b] * t)
        return key[k]
    for q, (a, b, c_) in enumerate(f):
        s = int(pos[a]) + int(pos[b]) + int(pos[c_])
        if s in (0, 3): F.append((a, b, c_)); S.append(1 if s else -1); Q.append(q); continue
        lone = s == 1; t = (a, b, c_); k = next(i for i in range(3) if pos[t[i]] == lone); x, y, z = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; e, g = mid(x, y), mid(x, z); sg = 1 if lone else -1
        F += [(x, e, g), (e, y, z), (e, z, g)]; S += [sg, -sg, -sg]; Q += [q] * 3
    A = [np.concatenate([x, np.array(n).reshape(len(n), *x.shape[1:])]) if n else x for x, n in zip(A, new)]; return A[0], np.array(F, 'i4'), np.array(S), np.array(Q), A[1][:, 0], A[2:]
def surf(rows, nu, nv, ang=None, xref=(1, 0, 0), fold=None, tilt=True, tv=None, us=None, sq=None):
    """Tube through rows (x, y, z, rx, ry). Returns points, outward directions, angle, t (0..1) as grids; angle -PI/2 = front for vertical tubes."""
    K = np.array(rows, 'f8'); m = len(K); t = np.linspace(0, 1, nv) if tv is None else np.asarray(tv); nv = len(t); closed = ang is None; lo, hi = (-PI / 2, 1.5 * PI) if closed else ang; U = np.linspace(0, 1, nu, endpoint=not closed) if us is None else np.asarray(us); nu = len(U); A = np.broadcast_to((lo + (hi - lo) * U)[:, None], (nu, nv)).copy(); T = np.broadcast_to(t[None], A.shape).copy(); I = cr(K, t * (m - 1)); C = I[:, :3]
    if tilt: h = 1e-3; g = cr(K, np.clip(t * (m - 1) + h, 0, m - 1))[:, :3] - cr(K, np.clip(t * (m - 1) - h, 0, m - 1))[:, :3]; g /= np.linalg.norm(g, axis=1)[:, None] + 1e-12; xr = np.asarray(xref, 'f8'); X = xr - g * (g @ xr)[:, None]; X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(X, g); q_ = Y.sum(0); Y *= np.sign(q_[np.abs(q_).argmax()])
    else: X = np.broadcast_to(V(1, 0, 0), C.shape); Y = np.broadcast_to(V(0, 1, 0), C.shape)
    ca, sa = np.cos(A)[..., None], np.sin(A)[..., None]; e_ = None if sq is None else np.asarray(sq(t))[None, :, None]; k_ = 1 if sq is None else (np.abs(ca) ** e_ + np.abs(sa) ** e_) ** (-1 / e_); ca, sa = ca * k_, sa * k_; rx, ry = I[None, :, 3:4], I[None, :, 4:5]; O = X[None] * ca / rx + Y[None] * sa / ry; O /= np.linalg.norm(O, axis=-1)[..., None]; P = C[None] + X[None] * ca * rx + Y[None] * sa * ry
    if fold is not None: P = P + O * np.asarray(fold(A, T, P))[..., None]
    return P, O, A, T
def skin(c, S, bones, mat='paper', tint=CREAM, pat=None, mask=None, off=0., curl=0., wd=.3, shade=None, own=.35, closed=True, pw=5, rim=1.5, part='skin', W=None):
    """A layer on a surf(): pat(i) = colour of column i, mask(A, T, P) > 0 = the layer is there, cut exactly along 0; the rim lifts by curl and shows its pale core."""
    P, O, A, T = S; nu, nv = P.shape[:2]; I = np.arange(nu * nv).reshape(nu, nv); iu, jv = [x.ravel() for x in np.meshgrid(np.arange(nu if closed else nu - 1), np.arange(nv - 1), indexing='ij')]; i2 = (iu + 1) % nu; a, b, d, e = I[iu, jv], I[i2, jv], I[i2, jv + 1], I[iu, jv + 1]; f = np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)]); ci = np.concatenate([iu, iu]); cj = np.concatenate([jv, jv]); v, o = P.reshape(-1, 3), O.reshape(-1, 3); val = np.ones(len(v))
    w = wts(c, v, bones, pw) if W is None else W
    if mask is not None:
        val = np.asarray(mask(A, T, P)).ravel(); v, f, s, q, val, (o, w) = cut(v, f, val, (o, w)); k = s > 0; f, ci, cj = f[k], ci[q[k]], cj[q[k]]
        if not len(f): return
    e_ = np.clip(1 - val / wd, 0, 1) if mask is not None else 0 * val; v = v + o * (off + curl * e_ ** 2)[:, None]
    u, inv = np.unique(f, return_inverse=True); f = np.asarray(inv).reshape(-1, 3); v, o, w, val, e_ = v[u], o[u], w[u], val[u], e_[u]; n = vnorm(v, f)
    if (n * o).sum() < 0: f = f[:, ::-1]; n = -n
    col = colour(tint if pat is None else (1, 1, 1), len(v)) * (1 if shade is None else np.asarray(shade(v)).reshape(-1, 1))
    if mask is not None: col = col * (1 + (rim - 1) * (e_ > .88))[:, None]
    if pat is not None:
        fc = np.array([pat(i, j) for i, j in zip(ci, cj)]); un, k = np.unique(np.round(fc, 3), axis=0, return_inverse=True); k = np.asarray(k).ravel(); key = (f * len(un) + k[:, None]).ravel(); q, inv = np.unique(key, return_inverse=True); vi = q // len(un); f = np.asarray(inv).reshape(-1, 3); v, n, w, col = v[vi], n[vi], w[vi], col[vi] * un[q % len(un)]
    m = c.mesh(v, f, w, mat, col, n=n); m['part'] = part; m['own'] = np.full(len(v), own); return m
def striped(m, fn, mul):
    """Cuts a finished mesh along fn(points) = 0 and multiplies the colour on the negative side."""
    v, f, s, q, _, (n, col, w, own) = cut(m['v'], m['f'], fn(m['v']), (m['n'], m['col'], m['w'], m['own'])); key = (f * 2 + (s < 0)[:, None]).ravel(); k, inv = np.unique(key, return_inverse=True); i = k // 2; col = col[i] * np.where((k % 2 == 1)[:, None], np.asarray(mul), 1.); m.update(v=v[i], n=n[i], col=col, w=w[i], own=own[i], f=np.asarray(inv).reshape(-1, 3)); return m
def flap(c, at, down, out, w, L, bone, cols, roll=1., n=5, mat='paper', droop=0., lift=.012):
    """A tongue of paper that came off and curls away from the wall."""
    d, o = unit(down), unit(out); o = unit(o - d * (o @ d)); sd = np.cross(d, o); p = np.asarray(at, 'f8') + o * lift; P = []; k = len(cols)
    for j in range(n + 1):
        s = j / n; th = roll * 2.7 * s ** 1.4; x = d * math.cos(th) + o * math.sin(th); x = unit(x + V(0, 0, -droop * s)); ww = w * (1 - .35 * s ** 2); P.append([p + sd * ww * (2 * i / k - 1) + x * (.02 * math.sin(i * 2.2 + L * 9) if j == n else 0) for i in range(k + 1)]); p = p + x * L / n
    P = np.array(P).transpose(1, 0, 2); cc = np.array(cols); g = grid(c, P, wts(c, P, bone), mat, lambda *_: 0 if False else 0, None) if False else None
    col = np.ones(P.shape) * np.interp(np.linspace(0, 1, n + 1), [0, .5, 1], [1, 1.05, .8])[None, :, None]; return grid(c, P, wts(c, P, bone), mat, col, lambda i, j: cc[np.clip(np.floor(i).astype(int), 0, k - 1)], False, 'flap', .45)
def worn(P, s=0, k=.35, f=2.2): P = np.asarray(P); return 1 - k * np.clip(noise(P, f, s) + .15, 0, 1) - .5 * k * np.clip(noise(P * V(1, 1, .25), f * 3, s + 4), 0, 1)
def hands(c, J, new, bones, tint, tris, H, mat='skin', thin=.7, finger=1., flip=False, seed=1, setup=None, **kw):
    """Real hands for extra arms: new = {'L': (shoulder, elbow, wrist, direction, curl, spread, side)}; bones = {'L': (fore bone, hand bone)}."""
    t = Creature('tmp', H, seed=seed); j = biped(t, H, finger=finger, asym=0, **kw); t.J = j
    for s, (sh, el, wr, d, cu, sp, sd) in new.items(): pose(t, j, {'arm.' + s: V(*sh)}); reach(t, j, s, el, wr, d, cu, sp, sd)
    human(t, thin=thin, mat=mat, tint=tint, tris=tris, keep=('hand',), eyes=False); m = t.meshes[0]; th = np.isin(m['w'].argmax(1), [t.order.index('f0.' + s) for s in 'LR']); bk = np.zeros(len(th), bool)
    for s, x in (('L', 1), ('R', -1)): k_ = m['v'][:, 0] * x > 0; d_ = unit(new[s][3]); bk |= k_ & ((m['v'] - V(*new[s][2])) @ d_ < -.012 * j['u'])
    m['f'] = m['f'][~(th[m['f']].any(1) | bk[m['f']].any(1))]; W = np.zeros((len(m['v']), 32), 'f4')
    for i, b in enumerate(t.order):
        k, _, s = b.partition('.')
        if s in bones: W[:, c.order.index(bones[s][0 if k in ('fore', 'arm', 'clav') else 1])] += m['w'][:, i]
    W[W.sum(1) < 1e-4, c.order.index(list(bones.values())[0][1])] = 1; W /= W.sum(1)[:, None]; q = c.mesh(m['v'], m['f'], W, mat, m['col'], n=m['n']); q['part'] = 'human'; q['own'] = np.full(len(q['v']), .5); return q, j

def hard(m, deg=32):
    """Keeps edges sharper than deg as real edges (own normals on both sides)."""
    v, f = m['v'], m['f']; fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ar = np.linalg.norm(fn, axis=1)[:, None] + 1e-12; un = fn / ar; at = [[] for _ in v]; lim = math.cos(math.radians(deg))
    for i, q in enumerate(f):
        for a in q: at[a].append(i)
    key = {}; F = np.zeros_like(f); src = []; N = []
    for i, q in enumerate(f):
        for j, a in enumerate(q):
            l = [k for k in at[a] if un[k] @ un[i] > lim]; n = unit(fn[l].sum(0)); k = (a, *np.round(n, 2))
            if k not in key: key[k] = len(src); src.append(a); N.append(n)
            F[i, j] = key[k]
    for k in ('v', 'col', 'w', 'own'): m[k] = m[k][src]
    m['n'] = np.array(N); m['f'] = F; return m
def mouthline(m, J, half, lift, deep, w, low=0., it=1):
    """A thin closed mouth, wider than it should be."""
    zz = lambda q: q[:, 2] - low - lift * q[:, 0] ** 2; [refine(m, lambda p, b=b: (lambda q: (np.abs(q[:, 0]) < half + .006) & (np.abs(zz(q)) < b) & (q[:, 1] > -.06))(loc(J, p)), 1) for b in (.0075, .0035)[:it]]; q = loc(J, m['v']); e = np.clip((half - np.abs(q[:, 0])) / .012, 0, 1) * (q[:, 1] > -.065); m['v'] -= J['fwd'] * (np.exp(-(zz(q) / (w * 1.7)) ** 2) * e * deep * J['es'])[:, None]; m['col'] = m['col'] * (1 - .92 * np.exp(-(zz(q) / w) ** 4) * e)[:, None]; m['n'] = vnorm(m['v'], m['f']); return m
def curlf(c, J, m, s, deg, fs=(1, 2, 3, 4)):
    """Bends the fingers of one hand a second time in the middle, further towards the palm."""
    d = unit(J['palm.' + s] - J['hand.' + s]); W = m['w']; dom = W.argmax(1); v = m['v']; n = m['n']
    for i in fs:
        b = f'f{i}.{s}'; o, e = J[b], J[f't{i}.{s}']; L = np.linalg.norm(e - o); h = (e - o) / L; a = unit(np.cross(d, h)); k = np.nonzero(dom == c.order.index(b))[0]; q = v[k] - o; x = q @ h / L
        for at, part in ((.36, .58), (.68, .42)):
            g = np.radians(deg * part) * np.clip((x - at + .07) / .14, 0, 1); pv = o + h * L * at if at < .5 else pv2; q = v[k] - pv; cs, sn = np.cos(g)[:, None], np.sin(g)[:, None]; v[k] = pv + q * cs + np.cross(a, q) * sn + a * (q @ a)[:, None] * (1 - cs)
            if at < .5: g0 = math.radians(deg * part); z = h * L * .32; pv2 = pv + z * math.cos(g0) + np.cross(a, z) * math.sin(g0)
    m['n'] = vnorm(v, m['f']); return m
def hoop(c, o, ex, ez, R, r_, bone, mat, tint, nu=26, n=6):
    """A ring without a seam."""
    a = np.arange(nu) * 2 * PI / nu; D = np.cos(a)[:, None] * ex + np.sin(a)[:, None] * ez; ax = unit(np.cross(ex, ez)); q = np.arange(n + 1) * 2 * PI / n; O = D[:, None] * np.cos(q)[None, :, None] + ax * np.sin(q)[None, :, None]; P = o + D[:, None] * R + O * r_; grid(c, P, wts(c, P, bone), mat, tint, None, True, 'rope', .5, O)
def thumb(c, J, m, s, w=.68, l=.8):
    """Makes one thumb slimmer and shorter."""
    b = f'f0.{s}'; o = J[b].copy(); h = unit(J[f't0.{s}'] - o); k = np.nonzero(m['w'].argmax(1) == c.order.index(b))[0]; d = m['v'][k] - o; x = (d @ h)[:, None]; e = np.clip(x / np.linalg.norm(J[f't0.{s}'] - o) / .35, 0, 1); q = d - x * h; m['v'][k] = o + h * x * (1 - (1 - l) * e) + q * (1 - (1 - w) * e); m['n'] = vnorm(m['v'], m['f'])
def headneck(c, J, lo=-.015, **k):
    """The head with its real neck: keep=('head', 'neck') alone loses the neck and a part of the chin to the chest bones."""
    m = human(c, keep=('head', 'neck', 'chest', 'clav', 'spine', 'arm'), **k); u, n, h = J['u'], J['neck'], J['head']; v, f = m['v'], m['f']; ok = ((v[:, 2] > n[2] + lo * u) & (np.abs(v[:, 0]) < .085 * u)) | (v[:, 2] > h[2] + max(.01, lo - .06) * u); f = f[ok[f].all(1)]; q, i = np.unique(f, return_inverse=True)
    for a in ('v', 'n', 'col', 'w', 'own'): m[a] = m[a][q]
    m['f'] = np.asarray(i).reshape(-1, 3); return m
def handonly(c, J, m):
    """The kit binds by distance, so a hand that hangs beside the hip follows the hip too: the thumb stays behind when the arm lifts. Here hands follow arm bones only; the open thumb tips are closed."""
    W = m['w']; nm = [b.partition('.') for b in c.order] + [('', '', '')] * (W.shape[1] - len(c.order)); arm = ('fore', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4', 'ff'); v = m['v']; dom = W.argmax(1); ish = np.array([k[0] in arm[1:] for k in nm])[dom]
    for s, sg in (('L', 1), ('R', -1)):
        ok = np.array([k[0] in arm and k[2] == s for k in nm]); q = ish & (v[:, 0] * sg > 0); X = W[q] * ok; W[q] = X / np.maximum(X.sum(1), 1e-6)[:, None]
    e = np.sort(np.concatenate([m['f'][:, [0, 1]], m['f'][:, [1, 2]], m['f'][:, [2, 0]]]), 1); g = np.asarray(np.unique(np.round(v, 5), axis=0, return_inverse=True)[1]).reshape(-1); u, n = np.unique(np.sort(g[e], 1), axis=0, return_counts=True); opn = np.isin(g, u[n == 1])
    for s in 'LR':
        o, h = J['f0.' + s], J['t0.' + s] - J['f0.' + s]; L = np.linalg.norm(h); near = opn & np.isin(dom, [c.order.index('f0.' + s), c.order.index('hand.' + s)]); a = near & (dom == c.order.index('f0.' + s))
        if not a.any(): continue
        C = v[a].mean(0); r = np.linalg.norm(v - C, axis=1); k = near & (r < .45 * L); d = unit(C - o); C = C + d * .10 * L; v[k] = C + (v[k] - C) * .12; W[k] = 0; W[k, c.order.index('f0.' + s)] = 1
    m['n'] = vnorm(v, m['f'])
def bighand(c, J, m, s, k):
    """Scales one hand about its wrist, bones too."""
    o = J['hand.' + s].copy(); q = (m['v'][:, 0] > 0) == (s == 'L'); m['v'][q] = o + (m['v'][q] - o) * k; pose(c, J, {b + '.' + s: o + (J[b + '.' + s] - o) * k for b in ['palm'] + [f'{x}{i}' for x in 'ft' for i in range(5)]})
def felt(c, at, u, rot, tint, band, bone='head', mat='leather', nu=24):
    """Bob's wide felt hat: curled brim, crease along the crown, two pinches."""
    pr = [(.100, .0), (.160, -.004), (.215, .004), (.222, .010), (.214, .015), (.160, .008), (.112, .012), (.106, .020), (.104, .060), (.098, .092), (.086, .112), (.062, .122), (.030, .120), (.002, .112)]; R = rotm(rot); a = np.arange(nu) * 2 * PI / nu; P = np.zeros((nu, len(pr), 3))
    for j, (q, z) in enumerate(pr):
        x, y = np.cos(a) * q * .95, np.sin(a) * q * 1.05; brim = max(0, (q - .112) / .11) if j < 7 else 0; zz = z + brim * (.030 * np.cos(a) ** 4 - .006 * np.sin(a) ** 2 + .006 * np.sin(a * 3 + 1))
        if j > 7: zz = zz - .030 * np.exp(-(x / .026) ** 2) * min(1, (j - 7) / 3) * (.75 + .25 * (y < 0)); pin = np.exp(-((a - 1.5 * PI + .62) / .26) ** 2) + np.exp(-((a - 1.5 * PI - .62) / .26) ** 2); x, y = x * (1 - .16 * pin * (j < 12)), y * (1 - .16 * pin * (j < 12))
        P[:, j] = np.stack([x, y, zz], -1)
    O = P.copy(); O[:, :3] = V(0, 0, -1); O[:, 4:7] = V(0, 0, 1); O[:, 7:, 2] -= .05; col = np.ones(P.shape) * tint * worn(P / .1, 5, .35, 1.2)[..., None]; col[:, 7] = band; col[:, 8] *= 1; Q = at + (P * u) @ R.T; grid(c, Q, wts(c, Q, bone), mat, col, None, True, 'hat', .4, O @ R.T); b = np.stack([np.stack([np.cos(a) * r_ * .95, np.sin(a) * r_ * 1.05, 0 * a + z], -1) for r_, z in ((.109, .012), (.1105, .020), (.1085, .034), (.104, .036))], 1); grid(c, at + (b * u) @ R.T, wts(c, at + (b * u) @ R.T, bone), mat, band, None, True, 'hat', .4, (b * V(1, 1, 0)) @ R.T)
# ---------- 25 The Settee ----------
def the_settee():
    c = Creature('rooms-the-settee', 2.5, 10000, seed=251); c.kind = 'thing'; c.J = {'n': 0}; g = c.rng; VEL = V(.42, .48, .33); B = c.bone
    B('body', (0, 0, .9), (0, 0, 1.4)); B('back', (0, .35, 1.05), (0, .5, 2.4), 'body'); B('lid', (0, .15, 1.1), (0, -.3, 1.2), 'body'); B('jaw', (0, .2, .75), (0, -.8, .8), 'body')
    for s, x in (('L', 1), ('R', -1)): B('arm.' + s, (x * 1.5, .3, 1.), (x * 1.55, -.7, 1.3), 'body'); B('ff.' + s, (x * 1.42, -.62, .55), (x * 1.46, -.8, .05), 'body'); B('hf.' + s, (x * 1.36, .62, .55), (x * 1.38, .7, .05), 'body')
    velvet = lambda P, d, s: np.clip(.62 + .55 * d, .35, 1.15) * worn(P, s, .40, 1.5)
    # back: deep buttons in a diamond pattern, humped crest like two shoulders
    nx, nz = 11, 4; hw = 1.52; prof = np.array([(.20, .96), (.24, 1.12), (.30, 1.45), (.37, 1.80), (.43, 2.08), (.50, 2.26), (.64, 2.34), (.79, 2.26), (.84, 2.05), (.82, 1.40), (.78, .55)])
    crest = lambda x: 1 + .10 * np.exp(-((np.abs(x) - .82) / .42) ** 2) - .20 * np.clip(np.abs(x) / hw, 0, 1) ** 5 + .05 * np.sin(x * 2.1 + .6) - .04 * np.exp(-(x / .25) ** 2)
    vv = np.r_[np.linspace(0, .62, 17), .68, .76, .86, 1.]; uu = np.linspace(0, 1, nx * 4 + 1)
    def tuft(u, v, n, m): p, q = (u * n + v * m) / 1., (u * n - v * m) / 1.; return np.abs(np.sin(PI * p / 2)) ** .62 * np.abs(np.sin(PI * q / 2)) ** .62
    u, v = np.meshgrid(uu, vv, indexing='ij'); K = cr(prof, v.ravel() * (len(prof) - 1)).reshape(*v.shape, 2); x = (u * 2 - 1) * hw; z = 1 + (K[..., 1] - 1) * crest(x); P = np.stack([x, K[..., 0] + .05 * np.sin(x * 1.3 + 1), z], -1); gu, gv = np.gradient(P, axis=0), np.gradient(P, axis=1); O = np.cross(gu, gv); O /= np.linalg.norm(O, axis=-1)[..., None]
    fr = np.clip((.62 - v) / .06, 0, 1) * np.clip(v / .03, 0, 1); h = tuft(u, v / .62, nx, nz); P = P + O * ((h - .25) * .135 * fr)[..., None]; col = np.ones(P.shape) * VEL * (velvet(P, (h - .5) * fr, 2))[..., None]; grid(c, P, wts(c, P, 'back'), 'cloth', col, None, False, 'cloth', .3, O)
    for i in range(nx * 2 + 1):
        for j in range(1, nz):
            if (i + j) % 2 == 0 and i % 2 == j % 2 and 0 < i < 2 * nx: pass
    for a in range(-nx, 2 * nx):
        for b in range(-nx, 2 * nx):
            uu_, v_ = (a + b) / nx, (a - b) / nz
            if .02 < uu_ < .98 and .05 < v_ < .93: k = np.argmin((u - uu_).ravel() ** 2 + (v / .62 - v_).ravel() ** 2); ball(c, P.reshape(-1, 3)[k] + O.reshape(-1, 3)[k] * .012, (.040, .030, .040), 'back', 'cloth', VEL * .6, (3, 5))
    # carved crest rail
    C = [V(x_, .60 + .05 * math.sin(x_ * 1.3 + 1), 1 + (2.37 - 1) * crest(np.float64(x_))) for x_ in np.linspace(-hw, hw, 17)]; rope(c, C, [.03, .045, .05, .05, .06, .08, .06, .05, .05, .045, .03], 'back', 'wood', PANEL * 1.0, 5, 19)
    for x_, r in ((0, .15), (-.13, .10), (.13, .10)): k = V(x_, .56, 1 + 1.40 * crest(np.float64(x_)) + (.05 if x_ == 0 else .0)); lathe(c, k + V(0, .06, 0), k + V(0, -.09, 0), [(0, r * .8), (.3, r), (.55, r * .8), (.6, r * .55), (.85, r * .5), (1, 0)], 'back', 'wood', PANEL * 1.15, 12)
    # rolled arms
    for s, x in (('L', 1), ('R', -1)):
        pr = np.array([(1.20, .95), (1.20, 1.18), (1.22, 1.38), (1.34, 1.53), (1.52, 1.57), (1.70, 1.50), (1.76, 1.36), (1.70, 1.24), (1.62, 1.16), (1.60, .80), (1.56, .50)]); vv = np.r_[np.linspace(0, .58, 12), .68, .78, .9, 1]; uu = np.linspace(0, 1, 10); u, v = np.meshgrid(uu, vv, indexing='ij'); K = cr(pr, v.ravel() * (len(pr) - 1)).reshape(*v.shape, 2); y = .40 - u * 1.16; fl = 1 + .05 * u; P = np.stack([x * K[..., 0] * fl, y, K[..., 1] + .06 * np.sin(u * 3) - .05 * u], -1); O = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); O /= np.linalg.norm(O, axis=-1)[..., None]; O *= np.sign((O[:, 5, 2]).sum()); h = tuft(u, v / .58, 3, 2); fr = np.clip((.58 - v) / .06, 0, 1); P = P + O * ((h - .25) * .08 * fr)[..., None]; grid(c, P, wts(c, P, 'arm.' + s), 'cloth', np.ones(P.shape) * VEL * velvet(P, (h - .5) * fr, 5)[..., None], None, False, 'cloth', .3, O)
        k = V(x * 1.545, -.76, 1.36); lathe(c, k, k + V(0, -.12, 0), [(0, .235), (.35, .245), (.6, .225), (.45, .165), (.45, .12), (.9, .10), (1.1, 0)], 'arm.' + s, 'wood', PANEL * 1.1, 16); q_ = [V(x * 1.34, -.80, 1.26), V(x * 1.36, -.81, 1.05), V(x * 1.48, -.82, .85), V(x * 1.42, -.84, .62)]; rope(c, q_, [.06, .07, .085, .10], 'arm.' + s, 'wood', PANEL, 7, 9); bx(c, (x * 1.50, -.72, .90), (.13, .05, .32), 'arm.' + s, None, 'cloth', VEL * .55)
    # the split seat: back half lifts like an upper lip, front half hangs like a lower one
    gp = lambda x_: np.clip(1 - (np.abs(x_) / 1.16) ** 2.2, 0, 1) ** .8; jg = lambda x_, s: .022 * np.sin(x_ * 17 + s) + .016 * np.sin(x_ * 41 + 2 * s) + .03 * noise(np.stack([x_ * 3, x_ * 0 + s, x_ * 0], -1), 1)
    uu = np.linspace(0, 1, 37); X = (uu * 2 - 1) * 1.35
    def lip(pts, bone, edge, sd):
        nv = 10; u, v = np.meshgrid(uu, np.linspace(0, 1, nv), indexing='ij'); x_ = (u * 2 - 1) * 1.35; Q = np.array([cr(np.array(pts(a)), np.linspace(0, len(pts(a)) - 1, nv)) for a in X]); puff = .05 * np.abs(np.cos(x_ * 2.55)) ** .5 * np.sin(np.clip(v, 0, 1) * PI); P = np.stack([x_, Q[..., 0], Q[..., 1] + puff], -1); e = np.clip(1 - v / .12, 0, 1); P[..., 1] += e * jg(x_, sd) * .9; P[..., 2] += e * jg(x_, sd + 2) * .9; O = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); O /= np.linalg.norm(O, axis=-1)[..., None] + 1e-9; O *= np.sign(O[:, nv // 2, 2].sum())
        cc = np.ones(P.shape) * VEL * (velvet(P, .15 * np.cos(x_ * 5.1) ** 2 + .12 * np.sin(v * 9), sd) * (1 - .25 * e))[..., None]; cc[:, 0] = V(.52, .44, .30); grid(c, P, wts(c, P, bone), 'cloth', cc, None, False, 'cloth', .25, O); return P
    U = lip(lambda a: [(-.18 - .16 * gp(a), 1.05 + .10 * gp(a)), (-.25 - .16 * gp(a), 1.10 + .13 * gp(a)), (-.20 - .14 * gp(a), 1.20 + .15 * gp(a)), (-.02, 1.24 + .12 * gp(a)), (.20, 1.18 + .05 * gp(a)), (.34, 1.08)], 'lid', 0, 1.); D = lip(lambda a: [(-.20 - .20 * gp(a), 1.03 - .22 * gp(a)), (-.27 - .22 * gp(a), 1.10 - .17 * gp(a)), (-.50 - .12 * gp(a), 1.12 - .14 * gp(a)), (-.80 - .05 * gp(a), 1.04 - .15 * gp(a)), (-.90 - .05 * gp(a), .88 - .11 * gp(a)), (-.84 - .03 * gp(a), .70 - .05 * gp(a)), (-.80, .60)], 'jaw', 0, 4.)
    dk = (.05, .035, .03); sheet(c, lambda a, b: np.stack([(a * 2 - 1) * 1.16, -.30 + .62 * np.sin(b * PI) ** .7 * gp((a * 2 - 1) * 1.16), .62 + .62 * b], -1), 13, 7, 'body', 'cloth', dk, own=0., flip=True); sheet(c, lambda a, b: np.stack([(a * 2 - 1) * 1.2, -.78 + 1.0 * b, .74 + 0 * b], -1), 7, 4, 'body', 'cloth', dk, own=0.)
    # springs, horsehair, tacks along the tear
    for i, x_ in enumerate((-.88, -.52, -.16, .2, .56, .90)):
        k = gp(np.float64(x_)); n = 30; t = np.linspace(0, 1, n); lean = V(g.normal(0, .10), -.16 - .12 * (i % 3), 0); H = .34 + .10 * ((i * 7) % 3) / 2; r = .085 - .035 * np.sin(t * PI); rope(c, V(x_, -.24 - .1 * k, .74) + np.stack([np.cos(t * 26) * r, np.sin(t * 26) * r, t * H * 1.0], -1) + t[:, None] ** 2 * lean, .0125, 'jaw', 'metal', (.50, .42, .34), 3, 27)
    for E, b, sg in ((U, 'lid', -1), (D, 'jaw', 1)):
        e = E[:, 0]; i = g.integers(3, 34, 62); c.cards('card_hair', e[i] + V(0, .03, sg * .0), np.stack([g.normal(0, .5, 62), -.6 - .3 * g.random(62), sg * (.25 + .5 * g.random(62))], -1), (.09, .19), b, (.30, .22, .15), 1.0, 2, .35)
        for i in range(3, 34, 3 if sg > 0 else 2): p = E[i, 2] + V(0, -.004, .006); lathe(c, p, p + unit(V(.1 * math.sin(i), -.7, sg * .75)) * (.085 + .035 * ((i * 3) % 4) / 3), [(0, .022), (.18, .020), (.2, .011), (1, 0)], b, 'metal', (.55, .47, .33), 4, own=.4, ao=False)
    for x_, r, z_ in ((-.27, .066, 1.0), (.25, .060, 1.015)): c.eye((x_, -.16, z_), r, 'lid', (.55, .42, .22)); rope(c, [V(x_ + math.cos(a) * r * 1.35, -.165, z_ + math.sin(a) * r * 1.0) for a in np.linspace(0, 6.283, 11)], .026, 'lid', 'cloth', VEL * .35, 5, 15)
    # frame and lion feet
    f_ = c.part('feet', 'wood', .020, .62, k=.05); T_ = dict(tint=PANEL)
    for z_, w_, y_ in ((.55, .075, 0), (.44, .03, .02)): rope(c, [V(x_, -.80 - .05 * math.cos(x_ * 2.2) - y_, z_ - .05 * math.cos(x_ * 4.4) * (abs(x_) < 1.1)) for x_ in np.linspace(-1.44, 1.44, 15)], w_, 'body', 'wood', PANEL * (1.1 if y_ else .9), 5, 19)
    for x in (1, -1): beam(c, (x * 1.46, -.78, .56), (x * 1.44, .76, .56), .07, .10, 'body', 'wood', PANEL * .9)
    beam(c, (-1.44, .76, .56), (1.44, .76, .56), .07, .10, 'body', 'wood', PANEL * .8)
    for b, y0, sz in (('ff.', -.70, 1.), ('hf.', .66, .85)):
        for s, x in (('L', 1), ('R', -1)):
            p = V(x * 1.42, y0, .58); q = p + V(x * .10, -.10 * sz, -.20); r = p + V(x * .07, .02, -.42); o = r + V(x * .03, -.10, -.05); f_.chain([p, q, r], [.135 * sz, .115 * sz, .072], b + s, d=('lump', .01, 9), **T_); f_.cap(r, o, .085 * sz, .10 * sz, b + s, **T_)
            for i, a in enumerate((-.75, -.25, .25, .75)):
                d = V(math.sin(a), -math.cos(a), 0); k0 = o + d * .07 * sz + V(0, 0, .015); k1 = o + d * .19 * sz + V(0, 0, .018); k2 = o + d * .27 * sz + V(0, 0, -.045); f_.chain([k0, k1, k2], [.052 * sz, .056 * sz, .040 * sz], b + s, k=.014, **T_); f_.chain([k2 + V(0, 0, .018), k2 + d * .05 * sz + V(0, 0, .0), k2 + d * .085 * sz + V(0, 0, -.05)], [.022, .018, .005], b + s, k=.006, tint=PANEL * .55)
    def an(p, h): br = S_(p); return {'back': (1.0 * br - 5 * h, .5 * S_(p, 1, .2), 0), 'lid': (-3.5 - 2.5 * br - 6 * h - 3 * twitch(p, .6, .04), 0, 0), 'jaw': (4.5 + 2.2 * br + 5 * h + 2 * twitch(p, .62, .04), 0, 0), 'arm.L': (-1.2 * br - 5 * h, 0, 1.5 * br - 5 * h), 'arm.R': (-1.2 * br - 5 * h, 0, -1.5 * br + 5 * h), 'body': ((2.0 * h, 0, 0), (0, -.05 * h, .012 * br))}
    c.anim('idle', 5, lambda p: {**an(p, 0), 'ff.L': (-7 * twitch(p, .35, .05), 0, 0), 'ff.R': (-6 * twitch(p, .8, .05), 0, 0)}, False); c.anim('near', 5, lambda p: {**an(p, hold(p)), 'ff.L': (-9 * hold(p, .15, .8) + 3 * S_(p, 3) * hold(p), 0, 0), 'ff.R': (-9 * hold(p, .3, .9), 0, 0)}, False); c.dirt = .4; return fin(c)

# ---------- 26 The Housekeeper ----------
def the_housekeeper():
    c = Creature('rooms-the-housekeeper', 5.6, 14000, seed=261, near='lean'); J = biped(c, 5.42, arm=1.22, leg=1.16, hunch=15, shoulder=.92, neck=1.35, head=.95, finger=1.5, spread=20, elbow=24, asym=.03, step=2.4); u = J['u']; n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; BLK, GRY, WHT = V(.27, .25, .28), V(.50, .50, .48), V(.74, .72, .66); SK = (.60, .57, .52)
    for s in 'LR':
        for b in ('thigh.', 'shin.', 'foot.'): del c.bones[b + s]; c.order.remove(b + s)
    for s, x in (('L', 1), ('R', -1)):
        a = J['arm.' + s]; reach(c, J, s, a + V(x * .215, .05, -.15) * u, a + V(x * .235, -.19, -.385 - .03 * x) * u, (x * .06, -.50, -1), .24, .09, (-1 * x, -.5, 0))
    sd = lerp(ch, n, .18); lo = {}
    for s, x in (('L', 1), ('R', -1)):
        a = sd + V(x * .13, .0, -.02) * u; e = a + V(x * .13, .02, -.20) * u; w = V(x * .165 * u, sd[1] - .235 * u, hp[2] + .035 * u); lo[s] = (a, e, w, (-x * .55, -.9, .05), .25, .03, None); c.bone('arm2.' + s, a, e, 'chest'); c.bone('fore2.' + s, e, w, 'arm2.' + s); c.bone('hand2.' + s, w, w + V(0, -.10, 0) * u, 'fore2.' + s)
    hm = human(c, thin=1.2, tint=SK, tris=2200, keep=('hand',), eyes=False); handonly(c, J, hm); [thumb(c, J, hm, s, .5, .8) for s in 'LR']; [bighand(c, J, hm, s, 1.32) for s in 'LR']; [rope(c, [lerp(J['fore.' + s], J['hand.' + s], .86), lerp(J['fore.' + s], J['hand.' + s], 1.10)], [.0365 * u, .0360 * u], 'fore.' + s, 'skin', SK, 8, 2) for s in 'LR']
    hands(c, J, {s: (*lo[s][:3], (-(1 if s == 'L' else -1) * .75, -.65, .05), .18, .03, 'flat') for s in 'LR'}, {s: ('fore2.' + s, 'hand2.' + s) for s in 'LR'}, SK, 1300, 5.42, thin=1.5, finger=1.5)
    # dress: narrow, heavy, dragging
    wool = lambda a, t, p: BLK * worn(p, 3, .4, 1.6)[..., None]; tr = trunk(J, .90, .02); body = loft(c, tr, ['hips', 'spine', 'chest', 'neck'], 36, 11, lambda a, t, p: .010 * np.sin(t * 40 + 2 * np.sin(a * 2)) * np.exp(-((t - .85) / .18) ** 2) + .006 * np.sin(a * 16) * (t < .8), wool)
    sk = loft(c, [(0, hp[1], hp[2] + .045 * u, .140 * u, .108 * u), (0, hp[1], hp[2] - .03 * u, .185 * u, .15 * u), (0, .01 * u, hp[2] - .22 * u, .225 * u, .20 * u), (0, .03 * u, hp[2] - .60 * u, .265 * u, .25 * u), (0, .05 * u, .10 * u, .30 * u, .30 * u), (0, .06 * u, .012 * u, .335 * u, .34 * u)], ['hips'], 64, 14, drape(13, .085, .02, 1., .7, .6), wool, jag=lambda a: .03 * np.sin(a * 9) + .02 * np.sin(a * 23), hem=.012)
    for s, x in (('L', 1), ('R', -1)):
        k = lambda p, r, r2=None: (*p, r * u, (r2 or r) * u); a, f, w = J['arm.' + s], J['fore.' + s], J['hand.' + s]; cl = J['clav.' + s]
        dd = unit(f - a); loft(c, [k(a - dd * .052 * u, .006), k(a - dd * .046 * u, .040), k(a - dd * .018 * u, .068), k(lerp(a, f, .12), .074), k(lerp(a, f, .30), .064), k(lerp(a, f, .50), .045), k(f, .038), k(lerp(f, w, .5), .034), k(lerp(f, w, .93), .029)], ['clav.' + s, 'arm.' + s, 'fore.' + s], 14, 17, crumple(.008 * u, (.15, .62, .9), .10), wool, tilt=True, hem=.004 * u)
        loft(c, [k(lerp(f, w, .76), .0385), k(lerp(f, w, .90), .0385), k(lerp(f, w, 1.0), .0385)], ['fore.' + s], 16, 4, None, WHT * .92, tilt=True, hem=.004 * u)
        a, f, w = lo[s][:3]; dd = unit(f - a); loft(c, [k(a - dd * .045 * u, .006), k(a - dd * .035 * u, .038), k(a, .056), k(lerp(a, f, .5), .048), k(f, .040), k(lerp(f, w, .5), .036), k(lerp(f, w, .92), .032)], ['chest', 'arm2.' + s, 'fore2.' + s], 14, 13, crumple(.009 * u, (.55, .9), .12), wool, tilt=True, hem=.004 * u); loft(c, [k(lerp(f, w, .74), .040), k(lerp(f, w, .97), .040)], ['fore2.' + s], 16, 3, None, WHT * .92, tilt=True, hem=.004 * u)
    loft(c, [(0, h[1] - .002 * u, h[2] + .02 * u, .050 * u, .056 * u), (0, lerp(n, h, .5)[1], lerp(n, h, .5)[2], .049 * u, .054 * u), (0, n[1], n[2] + .01 * u, .064 * u, .066 * u)], ['neck', 'chest'], 22, 9, lambda a, t, p: .005 * np.sin(t * 30), wool, hem=.005 * u)
    # apron, long and grey, with bib and crossed straps; the big bow is tied in front
    gry = lambda u_, v_, P: GRY * (worn(P, 7, .45, 1.8) * (1 - .25 * v_ ** 3))[..., None]
    sheet(c, lambda a, b: np.stack([sk(-PI / 2 + (i - .5) * 1.75, .06 + .84 * j, .050 + .012 * math.sin(i * 40)) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3) + V(0, -.02, 0) * b[..., None], 25, 11, ['hips'], tint=gry); rope(c, [sk(-PI / 2 + (i - .5) * 1.75, .90, .056) for i in np.linspace(0, 1, 13)], .022, 'hips', 'cloth', GRY * .8, 4, 25)
    sheet(c, lambda a, b: np.stack([body(-PI / 2 + (i - .5) * (1.15 + .5 * j), .46 + .50 * j, .020) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3), 11, 9, ['chest', 'spine', 'hips'], tint=gry); strap(c, [hp + V(math.cos(a) * .150, math.sin(a) * .118, .050) * u for a in np.linspace(-PI, PI, 15)], [V(math.cos(a), math.sin(a), 0) for a in np.linspace(-PI, PI, 15)], .026 * u, ['hips'], 'cloth', GRY * .86, .02)
    for x in (1, -1): strap(c, [body(-PI / 2 + x * a, t, .012) for a, t in ((.55, .48), (.75, .30), (1.0, .14), (1.57, .08), (2.3, .16))], [V(x * math.sin(a), -math.cos(a), .4) for a in (.55, .75, 1., 1.57, 2.3)], .022 * u, ['chest', 'neck'], 'cloth', GRY * .9, .012)
    # a folded bed sheet laid over her head: stiff creases of the linen cupboard, blue stripes along the hem; what is behind it only just shows
    C = h + V(0, -.02, .075) * u; hq = c.part('hair', 'cloth', .020, .16, k=.03); HR = (.10, .09, .09); hq.ell(C + V(0, .012, .0) * u, V(.072, .092, .108) * u, 'head', tint=HR, d=('fold', .008, 9)); hq.ell(C + V(0, .070, .030) * u, V(.042, .034, .042) * u, 'head', tint=HR, d=('twist', .010, 8)); hq.cap(n + V(0, 0, .01) * u, C + V(0, .01, -.07) * u, .046 * u, .050 * u, 'neck', tint=BLK)
    prof = np.array([(-.170, -.400), (-.158, -.30), (-.138, -.20), (-.122, -.12), (-.118, -.05), (-.118, .02), (-.108, .075), (-.070, .117), (0, .130), (.075, .118), (.120, .070), (.145, -.02), (.160, -.12), (.175, -.22)]); nu, nv = 25, 47; a, v_ = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing='ij'); K = cr(prof, v_.ravel() * (len(prof) - 1)).reshape(nu, nv, 2); G = lambda x0, z0, rx, rz: np.exp(-((X_ - x0) / rx) ** 2 - ((K[..., 1] - z0) / rz) ** 2); low = np.clip((-.08 - K[..., 1]) / .3, 0, 1); X_ = a * (.108 + .020 * low); fr = (v_ < .55); sgn = np.sign(.5 - v_)
    bulge = (.027 * G(0, -.018, .016, .040) + .016 * G(0, .048, .05, .020) - .021 * (G(.034, .012, .020, .018) + G(-.034, .012, .020, .018)) + .010 * G(0, -.100, .03, .02)) * fr; fall = .055 * np.abs(a) ** 3 * (1 - .35 * low) * np.where(K[..., 1] > .10, .2, 1); wave = .014 * low * np.sin(a * 5.5 + 1) + .006 * low * np.sin(a * 11); drop = -.030 * np.abs(a) ** 2.5 * np.clip((K[..., 1] - .03) / .09, 0, 1)
    P = np.stack([X_, K[..., 0] * 1. + sgn * (fall - bulge - wave), K[..., 1] + drop + .012 * a * low + .008 * np.sin(a * 7) * (v_ < .03)], -1) * u + C; O = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); O /= np.linalg.norm(O, axis=-1)[..., None]; O *= np.sign(-O[nu // 2, 12, 1]); cs = lambda q, w_: np.exp(-(q / w_) ** 2); L_ = np.cumsum(np.r_[0, np.linalg.norm(np.diff(prof, axis=0), axis=1)]); ln = np.interp(v_ * (len(prof) - 1), range(len(prof)), L_)
    P = P + O * (.006 * u * (cs(a, .07) + cs(np.abs(a) - .5, .07) + cs(ln % .13 - .065, .008)))[..., None]; sh_ = 1 - .46 * (G(.036, .004, .021, .017) + G(-.036, .004, .021, .017)) * fr - .22 * G(0, -.070, .026, .009) * fr - .16 * np.maximum(cs(a, .045), cs(np.abs(a) - .5, .045)) - .16 * cs(ln % .13 - .065, .005); hemj = lambda i, j: np.where((((j > 1.0) & (j < 2.0)) | ((j > 2.99) & (j < 5.0)) | (j > nv - 4))[:, None], V(.62, .74, .90), V(1, 1, 1))
    for k in (1, -1): grid(c, P + O * k * .006, wts(c, P, ['head', 'neck', 'chest'], 4), 'cloth', WHT * .92 * (sh_ * worn(P, 9, .22, 1.2) * (1 if k > 0 else .55))[..., None], hemj if k > 0 else None, False, 'cloth', .4, O * k) if k > 0 else None
    rim_ = np.concatenate([P[:, 0], P[-1, 1:], P[::-1, -1][1:], P[0, ::-1][1:]]); rope(c, rim_, .012, ['head', 'neck', 'chest'], 'cloth', WHT * .85, 3, 60)
    # linen in the lower hands
    st = c.part('linen', 'cloth', .022, .42, k=.004); z = hp[2] + .045 * u; b_ = 'hand2.L'; base = V(0, sd[1] - .33 * u, 0)
    for i, (t_, hh, w_) in enumerate(((WHT, .034, 1), (GRY * 1.15, .026, .95), (WHT * .94, .036, 1.02), (V(.58, .44, .40), .024, .93), (WHT, .034, .98), (WHT * .88, .028, .94))):
        hh *= u; y_ = g_ = 3.5 * math.sin(i * 2.4); st.box(base + V(.008 * math.sin(i * 3) * u, 0, z + hh / 2), V(.125 * w_ * u, .085 * u, hh * .46), hh * .40, 'chest', (0, 0, y_), tint=t_, d=('fold', .006, 2)); [st.box(base + V(.0, -.05 * u, z + hh / 2 + q * hh * .17), V(.14 * u, .05 * u, .004), .001, 'chest', (0, 0, y_), carve=True, tint=t_ * .5, k=.003) for q in (-1, 1)] if hh > .15 else None; z += hh * .98
    def hd(p, k): return {'arm.L': (-20 * k, -7 * k, 0), 'arm.R': (-26 * k, 7 * k, 0), 'fore.L': (-26 * k, 0, 0), 'fore.R': (-30 * k, 0, 0), 'neck': (5 * k, 0, 0), 'head': (6 * k, 0, 0)}
    c.anim('near', 6, lambda p: hd(p, hold(p))); c.anim('move', 2.4, lambda p: {'hips': ((0, 0, 0), (0, 0, .02 * S_(p, 2))), 'arm.L': (-9 * S_(p), 0, 0), 'arm.R': (9 * S_(p), 0, 0)}); c.dirt = .22; return fin(c)
# ---------- 27 The Moving House ----------
def the_moving_house():
    c = Creature('rooms-the-moving-house', 5.2, 12100, seed=271); H = 3.25; J = quadruped(c, H, length=.92, legs=.60, neck=.60, neckup=-26, headlen=.30, tail=.42, tailup=-62, girth=1.5, step=2.8, ribs=0); c.parts.clear(); g = c.rng; D = V(0, .75, 0)
    for b in c.bones.values(): b['h'] = b['h'] + D; b['t'] = b['t'] + D
    for s, x in (('L', 1), ('R', -1)):   # a wide stance
        for b in c.order:
            if 'leg' in b and b.endswith(s) or 'foot' in b and b.endswith(s):
                for e in 'ht': c.bones[b][e] = c.bones[b][e] + V(x * .28, 0, 0)
    hh = lambda b: c.bones[b]['h'].copy(); hips, mid, che, nk, nm, hd = [hh(b) for b in ('hips', 'spine', 'chest', 'neck', 'neck2', 'head')]; c.bone('jaw', hd + V(0, .05, -.18), hd + V(0, -.9, -.45), 'head'); SP = ['hips', 'spine', 'chest']; WD = PANEL * 1.15
    # hide in layers: dark hollow, laths, plaster, wallpaper
    rows = [(0, hips[1] + .62, hips[2] - .10, .30, .34), (0, hips[1] + .50, hips[2] - .08, .72, .74), (0, hips[1] + .05, hips[2] - .05, 1.00, .98), (.02, mid[1], mid[2] - .14, 1.02, 1.05), (0, che[1], che[2] - .02, 1.12, 1.12), (0, nk[1] + .05, nk[2] + .02, .86, .92), (0, nk[1] - .18, nk[2] - .02, .58, .62)]
    lump = lambda a, t, p: .07 * noise(p, 1.1, 3) + .05 * np.cos(a * 2) * 0 + .045 * np.abs(np.sin(t * 9.5)); S = surf(rows, 25, 14, xref=(1, 0, 0), fold=lump); wn = V(1.0, .62, 3.02)
    win = lambda P: np.minimum(1, np.maximum(np.abs(P[..., 1] - wn[1]) / .47, np.abs(P[..., 2] - wn[2]) / .60) - 1) * 3 + 9 * (P[..., 0] < .2)
    hole = lambda P: np.minimum.reduce([np.sqrt((((P - V(*q)) / V(*r)) ** 2).sum(-1)) for q, r in (((1.0, -.35, 3.5), (.8, .42, .55)), ((-1.0, .55, 3.1), (.8, .60, .55)), ((-.9, 1.7, 3.5), (.7, .45, .45)), ((.5, 1.9, 2.9), (.6, .5, .5)), ((-.6, -.4, 4.1), (.5, .40, .5)), ((0, .3, 2.0), (.8, .6, .4)))])
    pm = lambda a, t, P: np.minimum(win(P), (hole(P) - .80) + .30 * noise(P, 3.2, 5)); wm = lambda a, t, P: np.minimum(win(P), (hole(P) - 1.14) + .42 * noise(P, 2.6, 8) - .10 * np.clip(noise(P, 1.2, 2), 0, 1)); sh = lambda P: worn(P, 4, .35, 1.3)
    skin(c, surf([(*r_[:3], r_[3] - .10, r_[4] - .10) for r_ in rows] + [(0, nk[1] - .10, nk[2] - .02, .02, .02)], 14, 9, xref=(1, 0, 0)), SP, 'wood', (.06, .05, .045), own=0., part='core'); skin(c, S, SP, 'concrete', PLASTER, None, pm, -.005, 0, shade=sh, rim=1.25); skin(c, S, SP, 'paper', GREEN * 1.05, None, wm, .022, .085, .28, sh, rim=1.5)
    L_ = surf([(*r_[:3], r_[3] - .035, r_[4] - .035) for r_ in rows], 17, 8, xref=(1, 0, 0), fold=lump)
    for i in range(0, 17):
        keep = (hole(L_[0][i]) < 1.35).nonzero()[0]
        if len(keep): a, b = max(0, keep.min() - 0), min(7, keep.max() + 1); P_ = L_[0][i, a:b + 1]; len(P_) > 1 and strap(c, P_, L_[1][i, a:b + 1], .052, SP, 'wood', LATH * (.8 + .4 * g.random()), .022, nv=2)
    for (a, t, w, l, r_) in ((.9, .62, .11, .55, .9), (2.5, .5, .12, .62, .8), (.35, .70, .10, .45, 1.), (2.9, .30, .13, .6, .9), (3.4, .66, .1, .5, 1.)): k = int(a % (2 * PI) / (2 * PI) * 25 + 6) % 25; j = int(t * 13); flap(c, S[0][k, j], (0, .1, -1), S[1][k, j], w, l, 'spine', [GREEN * .95, CREAM * .8, GREEN * .95], r_, 4, droop=.4)
    # a lit window in the flank, somebody stands behind it
    X = wn[0] + .03; W_ = (.36, .50); bx(c, (X - .16, wn[1], wn[2]), (.02, .40, .54), 'spine', None, 'wood', (.05, .04, .035), own=0.)
    sheet(c, lambda a, b: np.stack([a * 0 + X - .10, wn[1] + (a - .5) * 2 * W_[0], wn[2] + (b - .5) * 2 * W_[1]], -1), 7, 7, 'spine', 'glow', lambda a, b, P: (V(.46, .25, .085) * (.35 + .65 * np.exp(-((a - .6) / .45) ** 2 - ((b - .75) / .5) ** 2))[..., None]), own=1.)
    sil = [(0, .13), (.25, .15), (.45, .14), (.52, .05), (.56, .05), (.62, .075), (.72, .08), (.80, .05), (.83, .005)]; sheet(c, lambda a, b: np.stack([a * 0 + X - .07, wn[1] - .05 + (a - .5) * 2 * np.interp(b, [q[0] / .83 for q in sil], [q[1] for q in sil]), wn[2] - W_[1] + b * .83], -1), 3, 12, 'spine', 'wood', (.03, .025, .02), own=0.)
    for z, h_, d_ in ((wn[2] + .55, .065, .10), (wn[2] - .55, .05, .15)): bx(c, (X + .01, wn[1], z), (d_, .50, h_), 'spine', None, 'wood', WD)
    for y in (-.42, .42): bx(c, (X, wn[1] + y, wn[2]), (.09, .065, .52), 'spine', None, 'wood', WD)
    bx(c, (X - .02, wn[1], wn[2]), (.03, .022, .50), 'spine', None, 'wood', WD * 1.1); bx(c, (X - .02, wn[1], wn[2] + .10), (.03, .36, .022), 'spine', None, 'wood', WD * 1.1)
    # door frames as shoulder blades, one still has its door
    for s, x in (('L', 1), ('R', -1)):
        R = rotm((0, x * -9, x * 52 - 90 * 0)); o = V(x * 1.10, che[1] - .22, 3.05 + .06 * x); T = lambda p: R @ V(*p) + o; e = tuple(np.degrees(np.array(Matrix(R).to_euler())))
        for p, h_ in (((-.50, 0, 0), (.085, .10, 1.02)), ((.50, 0, 0), (.085, .10, 1.02)), ((0, 0, 1.06), (.62, .11, .10)), ((0, -.03, 1.19), (.68, .15, .035)), ((-.50, -.02, -.93), (.11, .13, .12)), ((.50, -.02, -.93), (.11, .13, .12))): bx(c, T(p), h_, 'chest', e, 'wood', WD * (1.05 if h_[2] > 1 else 1.2))
        bx(c, T((0, .03, 0)), (.42, .03, .97), 'chest', e, 'wood', V(.07, .055, .05) if x < 0 else PANEL * 1.0)
        if x > 0: [bx(c, T((q, -.015, z)), (.14, .03, h_), 'chest', e, 'wood', PANEL * 1.25, .02) for q in (-.19, .19) for z, h_ in ((.55, .32), (-.35, .46))]; ball(c, T((.34, -.09, -.02)), .055, 'chest', 'wood', BRASS, (4, 7))
        else: q0 = T((-.40, .0, 0)); dr = rotm((0, 0, -58)); [bx(c, q0 + dr @ R @ V(.36, 0, 0) + dr @ R @ V(q, -.015 if q else 0, z), h_, 'chest', (e[0], e[1], e[2] - 58), 'wood', PANEL * k) for q, z, h_, k in ((0, 0, (.36, .03, .93), 1.), (-.0, .48, (.24, .04, .30), 1.2), (.0, -.35, (.24, .04, .42), 1.2))]
    # legs of studs, wallpaper still on the thighs, newel balls for knees, plinths for feet
    for f in 'fh':
        for s, x in (('L', 1), ('R', -1)):
            b = [f'{f}leg{i}.{s}' for i in range(3)]; p = [hh(k) for k in b] + [hh(f'{f}foot.{s}')]; p[3][2] = .30; p[0] = p[0] + V(x * .10, 0, -.15)
            for i in range(3):
                r0, r1 = [(.30, .20), (.165, .14), (.135, .12)][i]; ax = unit(p[i + 1] - p[i]); sx = unit(np.cross(ax, V(0, 1, 0))); sy = np.cross(ax, sx)
                for q in range([3, 2, 3][i]): a = q * 2 * PI / [3, 2, 3][i] + i; o = (sx * math.cos(a) + sy * math.sin(a)); beam(c, p[i] + o * r0 * .55 - ax * .05, p[i + 1] + o * r1 * .55 + ax * (.05 + .05 * g.random()), .075, .055, b[i], 'wood', LATH * g.uniform(.65, 1.05), g.uniform(0, 90), .004)
                if i < 2:
                    Q = surf([(*lerp(p[i], p[i + 1], k), r * q_, r * q_) for k, r, q_ in ((.0, r0, 1.02), (.3, r0, 1.08), (.7, r1, 1.15), (1., r1, 1.0))], 9, 5, fold=lambda a, t, P: .03 * noise(P, 3, 2)); ms = lambda a, t, P, i=i: .62 - t * 1.0 + .55 * noise(P, 2.6, 11 + i) if i == 0 else .28 - np.abs(t - .45) + .55 * noise(P, 3, 14); skin(c, Q, [b[i]], 'concrete', PLASTER * .95, None, lambda a, t, P: ms(a, t, P) + .12, .0, 0, shade=sh, rim=1.2); skin(c, Q, [b[i]], 'paper', GREEN, None, ms, .018, .05, .2, sh)
                lathe(c, p[i + 1] + V(0, 0, .17), p[i + 1] - V(0, 0, .17), [(0, .05), (.12, .12), (.5, .185), (.88, .12), (1, .05)], b[min(i + 1, 2)], 'wood', WD * 1.1, 9) if i < 2 else None
            fb = f'{f}foot.{s}'; o = V(p[3][0], p[3][1] - .06, 0); bx(c, o + V(0, 0, .26), (.20, .20, .08), fb, None, 'wood', WD * 1.1, .03); bx(c, o + V(0, 0, .12), (.27, .27, .12), fb, (0, 0, 4 * x), 'wood', WD, .03); [bx(c, o + V(q * .18, -.36 - .03 * abs(q), .05), (.08, .20 + .03 * (q == 0), .035), fb, (6, 0, q * 13), 'wood', LATH * .8, .004) for q in ((-1, 0, 1) if f == 'f' else (-.6, .6))]
    # neck: a staircase that comes down out of the chest, with its banisters
    n = 7; A0, A1 = nk + V(0, .10, .30), hd + V(0, -.06, .26); at = lambda t: lerp(A0, A1, t) + V(.10 * math.sin(t * 3), 0, .05 * math.sin(t * 6)); nb = lambda t: 'neck' if t < .5 else 'neck2'; wd = lambda t: .60 - .17 * t
    for i in range(n): t = (i + .5) / n; p = at(t); w = wd(t); ro = 3 * math.sin(i * 1.7); bx(c, p, (w, .145, .028), nb(t), (0, ro, 1.5 * ro), 'wood', WD * (1.25 if i % 4 else .95), .01)
    for x in (1, -1):
        for k in range(2): t0, t1 = k * .5, k * .5 + .5; beam(c, at(t0) + V(x * wd(t0), 0, -.12), at(t1) + V(x * wd(t1), 0, -.12), .035, .15, nb(t0 + .1), 'wood', PANEL)
        H_ = [at(t) + V(x * (wd(t) + .02), .02, .46 + .03 * math.sin(t * 9 + x)) for t in np.linspace(.03, .97, 8)]; rope(c, H_, .050, ['neck', 'neck2'], 'wood', WD * 1.15, 5, 11)
        for i in range(7):
            t = (i + .7) / 7.6
            if (i, x) in ((3, 1), (5, -1)): continue
            lathe(c, at(t) + V(x * wd(t), 0, .0), at(t) + V(x * (wd(t) + .02), .02, .45), [(0, .034), (.25, .020), (.5, .038), (1, .022)], nb(t), 'wood', WD * 1.1, 5, ao=False)
        for t, h_ in ((.99, .30),): p = at(t) + V(x * (wd(t) + .01), -.03, 0); bx(c, p + V(0, 0, .24), (.07, .07, .36), 'neck2', None, 'wood', WD); ball(c, p + V(0, 0, .67), .09, 'neck2', 'wood', WD * 1.2, (5, 8))
    Q = surf([(*(at(t) + V(0, .05, -.42 + .1 * t)), w, .30 - .05 * t) for t, w in ((-.1, .58), (.3, .50), (.7, .42), (1.05, .36))], 12, 6, fold=lambda a, t, P: .03 * noise(P, 2, 2)); skin(c, Q, ['neck', 'neck2'], 'concrete', PLASTER * .85, None, lambda a, t, P: .5 + noise(P, 2.5, 4), 0, 0, shade=sh); skin(c, surf([(*(at(t) + V(0, .05, -.42 + .1 * t)), w - .06, .24) for t, w in ((-.1, .58), (.5, .46), (1.05, .36))], 8, 4), ['neck', 'neck2'], 'wood', (.10, .08, .065))
    # head: a corner broken out of a room; laths of the broken edge are the teeth, floorboards the jaw
    q = c.part('head', 'concrete', .022, 1., k=.03); R = rotm((14, -4, 0)); Tt = lambda *p: hd + V(0, -.06, -.02) + R @ V(*p); PT = dict(tint=PLASTER, d=('lump', .035, 3))
    q.box(Tt(0, -.28, .10), (.46, .46, .30), .05, 'head', (14, -4, 0), **PT); q.box(Tt(0, -.80, .0), (.36, .26, .235), .05, 'head', (20, -4, 0), **PT); q.box(Tt(.28, -1.02, -.16), (.2, .16, .12), .02, 'head', (30, 20, 30), carve=True, tint=PLASTER * .8, k=.02); q.box(Tt(-.38, -.1, .42), (.2, .2, .14), .02, 'head', (10, 35, 20), carve=True, tint=PLASTER * .8, k=.02)
    for x in (1, -1): q.ell(Tt(x * .25, -.90, .10), (.115, .30, .085), 'head', rot=(14, x * 12, x * 18), carve=True, tint=(.05, .04, .035), k=.02); c.eye(Tt(x * .25, -.80, .10), .052, 'head', (.75, .55, .28)); q.cap(Tt(x * .25, -.66, .10), Tt(x * .25, -.60, .10), .10, .09, 'head', tint=(.03, .025, .02), k=.01)
    e = (14, -4, 0); bx(c, Tt(0, -.745, .285), (.44, .09, .05), 'head', e, 'wood', WD * 1.1); bx(c, Tt(0, -.775, .36), (.50, .13, .03), 'head', e, 'wood', WD * 1.25); bx(c, Tt(0, -.30, .46), (.50, .50, .035), 'head', (17, 2, 3), 'wood', LATH * .7)
    PF = lambda a, b: np.stack([Tt((i - .5) * .66, -1.075 + .03 * math.cos(i * 5) + .07 * (1 - j) ** 2 * (i > .5), -.20 + .40 * j) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3)
    nu, nv = 13, 9; a, b = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); P = PF(a, b); O = np.broadcast_to(R @ V(0, -1, 0), P.shape); skin(c, (P, O, a, b), 'head', 'paper', GREEN * 1.1, None, lambda a, t, P: np.minimum(.42 - np.maximum(np.abs(a - .5) * .85, np.abs(t - .55) * .7) + .20 * noise(P, 5, 3), np.sqrt(((np.abs(a - .5) - .38) / .24) ** 2 + ((t - .76) / .34) ** 2) - 1.0), .0, .05, .14, sh, closed=False)
    for x in (1, -1):
        a, b = np.meshgrid(np.linspace(0, 1, 10), np.linspace(0, 1, 8), indexing='ij'); P = np.stack([Tt(x * (.475 - .0 * i), -.70 + .85 * i, -.18 + .50 * j) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3); skin(c, (P, np.broadcast_to(R @ V(x, 0, 0), P.shape), a, b), 'head', 'paper', GREEN, None, lambda a, t, P: .45 - np.maximum(np.abs(a - .5), np.abs(t - .5)) + .25 * noise(P, 4, 6 + x), .0, .06, .16, sh, closed=False)
    for i, xx in enumerate(np.linspace(-.33, .33, 8)): L = .17 + .13 * ((i * 5) % 4) / 3; p = Tt(xx, -.93 + .05 * math.sin(i * 2.), -.20); beam(c, p, p + R @ V(.05 * math.sin(i * 3), -.05, -L), .030, .012, 'head', 'wood', LATH * g.uniform(.95, 1.4), 8 * math.sin(i), .004, own=.3)
    for x in (1, -1):
        for i in range(2): p = Tt(x * .42, -.66 + .26 * i, -.17); beam(c, p, p + R @ V(x * .02, -.03, -.13 - .06 * (i % 2)), .030, .012, 'head', 'wood', LATH * g.uniform(.9, 1.3), 90, .004, own=.3)
    for i, xx in enumerate((-.30, -.10, .10, .30)): beam(c, Tt(xx, .02, -.44), Tt(xx * .92, -.82 - .16 * ((i * 3) % 4) / 3, -.56 + .02 * i % .03), .092, .028, 'jaw', 'wood', LATH * g.uniform(.7, 1.), 0, .006)
    for y in (-.40,): bx(c, Tt(0, y, -.55), (.36, .05, .06), 'jaw', e, 'wood', PANEL * .9)
    for i in range(4): xx = -.24 + .16 * i; p = Tt(xx, -.80 - .05 * (i % 2), -.50); beam(c, p, p + R @ V(0, -.03, .10 + .05 * (i % 3)), .016, .010, 'jaw', 'wood', LATH * 1.2, 0, .003, own=.3)
    # chimney pots, gutter tail
    for x, y, z, h_, r_, k in ((.08, che[1] + .30, 4.10, .95, .20, 'chest'), (-.24, mid[1] + .35, 4.05, .74, .17, 'spine'), (.20, hips[1] - .15, 3.98, .58, .18, 'hips')):
        ti = V(.07 * math.sin(y * 5), .05, 1); CL = V(.50, .30, .22); bx(c, (x, y, z), (r_ * 1.45, r_ * 1.45, .20), k, (3, -4, 12), 'concrete', CL * .8, .02); a_ = V(x, y, z + .15); lathe(c, a_, a_ + ti * h_, [(0, r_ * .88), (.80, r_ * .72), (.82, r_ * .97), (.92, r_ * .97), (1, r_ * .74), (1, r_ * .55), (.7, r_ * .5)], k, 'concrete', CL, 7, tints=[CL] * 4 + [CL * .4] * 2)
    tp = [hh('tail0') - V(0, .1, 0), hh('tail1') + V(0, .1, .05), hh('tail2') + V(.1, .1, .05), hh('tail2') + V(.25, .30, -.45)]; rope(c, tp, [.10, .085, .08, .065], ['tail0', 'tail1', 'tail2'], 'wood', PANEL * .9, 7, 9)
    c.anim('idle', 5, lambda p: {'jaw': (2 + 2.5 * S_(p), 0, 0), 'chest': (0, 0, 0)}); c.anim('move', 2.8, lambda p: {'jaw': (2 * S_(p, 2), 0, 0)}); c.anim('near', 5, lambda p: {'jaw': (15 * hold(p) + 2 * S_(p, 5) * hold(p), 0, 0), 'neck': (-5 * hold(p), 0, 0)}); c.dirt = .45; return fin(c)

# ---------- 28 The Corridor ----------
def the_corridor():
    c = Creature('rooms-the-corridor', 4.6, 14000, seed=281); c.kind = 'thing'; c.J = {'n': 0}; g = c.rng; WD = PANEL * 1.25; SC = [1., .85, .715, .595, .49, .40, .32, .25]; YY = [-1.75, -1.15, -.60, -.10, .35, .75, 1.10, 1.40]; VP = V(.22, 2.15); RO = [0, 2, -3, 5, 9, 13, 18, 24]; HW, HH = 1.12, 3.55
    def T(i, x, z, dy=0.):   # i may be a fraction: a point of the hallway, ever smaller and a little twisted
        s, y, r = np.interp(i, range(8), SC), np.interp(i, range(8), YY), math.radians(np.interp(i, range(8), RO)); a, b = x * s, (z + .22 - VP[1]) * s; return V(VP[0] + (-VP[0]) * s ** 1. + a * math.cos(r) + b * math.sin(r), y + dy * s, VP[1] - a * math.sin(r) + b * math.cos(r))
    for i in range(8): c.bone(f'r{i}', T(i, 0, 1.8), T(min(7, i + .9), 0, 1.8) + (V(0, .1, 0) if i == 7 else 0), f'r{i - 1}' if i else 'root')
    TP = [V(0, .9, 2.15), V(.55, 1.75, 1.75), V(1.45, 2.05, 1.20), V(2.25, 1.55, .78), V(2.60, .75, .52), V(2.50, .05, .34), V(2.25, -.45, .22)]; TB = c.limb('t', TP[1:], 'root'); c.bone('door', T(0, HW + .05, 1.7), T(0, HW + .05, 1.7) + V(.5, -.8, 0), 'r0'); c.bone('tongue', (0, -1.7, .3), (0, -2.6, .1), 'r0'); RB = [f'r{i}' for i in range(8)]
    lit = lambda P, i: .16 + .84 * np.exp(-i / 2.4) + .75 * np.exp(-((i - 4.6) / 1.0) ** 2)
    # the hallway: frame after frame
    for i in range(8):
        s, r = SC[i], RO[i]; b = f'r{i}'; k = lit(0, i); w_ = .17 if i else .24; tn = WD * k * (1 + .12 * math.sin(i * 4)) * (.62 if i else 1); e = (0, r, 0); B = lambda x, z, hx, hz, d, dy=0., m=1.: bx(c, T(i, x, z, dy), (hx * s, d * s, hz * s), b, e, 'wood', tn * m, .014 * s + .004, own=.45)
        for x in (1, -1): B(x * (HW + w_), HH / 2, w_, HH / 2 + .05, .10); i < 2 and B(x * (HW + w_ * 1.75), HH / 2, w_ * .30, HH / 2 + .1, .15, 0, 1.12); i < 5 and B(x * (HW + w_), .17, w_ * 1.1, .2, .15, 0, .85)
        B(0, HH + w_, HW + w_ * 2, w_, .10); i < 2 and B(0, HH + w_ * 1.9, HW + w_ * 2.25, w_ * .30, .17, 0, 1.15)
        if i == 7: break
        n = 5; f = np.linspace(0, 1, n); V_ = lambda P: np.stack([np.stack(q) for q in P]); warm = lambda P: np.exp(-np.minimum(*[np.linalg.norm(P - T(4.55, x * (HW - .05), 2.35), axis=-1) for x in (1, -1)]) / .42)
        def wall(x, z0, z1, mat, tint, nz, bow=.10, tx=None):
            P = np.array([[T(i + a, x + np.sign(x) * bow * math.sin(a * PI), z0 + (z1 - z0) * j) for j in np.linspace(0, 1, nz)] for a in f]); kk = np.array([lit(0, i + a) for a in f])[:, None]; col = np.ones(P.shape) * tint * (kk * (1 - .35 * np.sin(f * PI)[:, None] * 0) * worn(P, 3, .3, 2))[..., None] * .95 + warm(P)[..., None] * V(.34, .17, .05); O = np.broadcast_to(V(-np.sign(x), 0, 0), P.shape); grid(c, P, wts(c, P, [f'r{i}', f'r{i + 1}'], 2), mat, col, None, False, 'in', .5, O)
        for x in (1, -1): wall(x * (HW + .02), 1.12, HH, 'paper', GREEN * 1.05, 5); wall(x * (HW + .03), 0, 1.10, 'wood', PANEL * 1.05, 3); beam(c, T(i, x * (HW - .0), 1.12), T(i + 1, x * (HW - .0), 1.12), .035 * s, .05 * s, b, 'wood', tn * 1.1, 0, .004, own=.5)
        for z, mat, tint, m in ((HH + .02, 'concrete', PLASTER * .8, -1), (0, 'carpet', OX * 1.1, 1)):
            P = np.array([[T(i + a, x * (HW + .05), z) for x in np.linspace(-1, 1, 7)] for a in f]); col = np.ones(P.shape) * tint * np.array([lit(0, i + a) for a in f])[:, None, None]; col[:, [0, -1]] *= .45; grid(c, P, wts(c, P, [f'r{i}', f'r{i + 1}'], 2), mat, col, None, False, 'in', .5, np.broadcast_to(V(0, 0, m), P.shape))
    P = np.array([[T(7, x * 1.3, z, .1) for z in (-.1, HH + .2)] for x in (-1, 1)]); grid(c, P, wts(c, P, 'r7'), 'carpet', (.012, .01, .01), None, False, 'in', 0, np.broadcast_to(V(0, -1, 0), P.shape))
    for x in (1, -1):   # two tired wall lamps, deep in the throat
        p = T(4.55, x * (HW + .04), 2.3); q = T(4.5, x * (HW - .22), 2.38); rope(c, [p, lerp(p, q, .6) - V(0, 0, .06), q - V(0, 0, .03)], .016, 'r4', 'wood', BRASS * .8, 5, 4); ball(c, q + V(0, 0, .035), (.062, .062, .078), 'r4', 'glow', V(.92, .55, .20) * (.92 if x > 0 else .66), (6, 9), own=1.); lathe(c, q - V(0, 0, .055), q - V(0, 0, .015), [(0, .02), (.5, .045), (1, .05)], 'r4', 'wood', BRASS * .8, 7, ao=False)
    # the body outside: rings of plaster and wallpaper that taper off into a tail
    R0 = [(0, -1.74, 2.16, 2.14, 1.74), (0, -1.45, 2.18, 2.22, 1.84), (.0, -.8, 2.10, 2.12, 1.80), (.05, .0, 1.98, 2.00, 1.68), (.16, .8, 1.78, 1.80, 1.50), (.62, 1.62, 1.50, 1.50, 1.26), (1.40, 2.05, 1.18, 1.16, 1.02), (2.15, 1.85, .88, .86, .78), (2.60, 1.22, .62, .60, .56), (2.68, .50, .42, .40, .38), (2.50, -.10, .27, .25, .23), (2.22, -.52, .17, .09, .08)]
    nr = 12; ring = lambda a, t, P: (.15 * np.abs(np.sin(t * PI * nr)) ** .6 - .07) * (1 - .6 * t) + .04 * noise(P, 1.3, 4); sq = lambda t: np.interp(t, [0, .25, .5], [5.5, 3.2, 2.1]); S = surf(R0, 30, nr * 3 - 3, fold=ring, xref=(0, 0, 1), sq=sq); S[0][..., 2] = np.maximum(S[0][..., 2], .03)
    BB = RB[:5] + TB; W = wts(c, S[0], BB, 4); pm = lambda a, t, P: .46 + 1.0 * noise(P, 1.5, 9) + .25 * noise(P, 4, 2); wm = lambda a, t, P: np.minimum(pm(a, t, P) - .16, .20 + .8 * noise(P, 1.3, 12) + .35 * np.sin(a * 5 + 2 * t) + .25 * noise(P, 4, 7)); sh = lambda P: worn(P, 4, .4, 1.3)
    co = surf([(*r_[:3], r_[3] - .07, r_[4] - .07) for r_ in R0], 16, 20, xref=(0, 0, 1), sq=sq); co[0][..., 2] = np.maximum(co[0][..., 2], .05); skin(c, co, BB, 'wood', LATH * .55, own=.1, part='core'); grid(c, co[0][:, :14], wts(c, co[0][:, :14], BB, 4), 'wood', (.05, .04, .035), None, True, 'in', .3, -co[1][:, :14]); skin(c, S, BB, 'concrete', PLASTER * .95, None, pm, 0, 0, shade=sh, W=W, rim=1.2); skin(c, S, BB, 'paper', GREEN * 1.05, None, wm, .02, .10, .30, sh, W=W)
    for i in range(0, 30, 2):   # laths round the body where the plaster has gone
        L = S[0][i, 3:22:3] - S[1][i, 3:22:3] * .058; strap(c, L, S[1][i, 3:22:3], .045, BB, 'wood', LATH * (.8 + .5 * g.random()), .016, nv=2)
    # the wallpaper stands out round the first frame like a torn collar; broken laths behind it
    fl = surf([(0, -1.70, 2.12, 2.06, 1.68), (0, -1.86, 2.12, 2.14, 1.78), (0, -2.02, 2.13, 2.24, 1.90), (0, -2.10, 2.13, 2.34, 2.03), (0, -2.13, 2.13, 2.42, 2.14)], 48, 6, xref=(0, 0, 1), sq=lambda t: 5. - 1.2 * t, fold=lambda a, t, P: .07 * t * np.sin(a * 9) + .05 * t * np.sin(a * 17 + 1)); fl[0][..., 2] = np.clip(fl[0][..., 2], .03, 4.62)
    cm = lambda a, t, P: .62 - t * .95 + .55 * np.abs(np.sin(a * 5.5 + 1.3 * np.sin(a * 3))) - .35 * np.abs(np.sin(a * 11)) ** 6 + .35 * noise(P, 3, 21) ; skin(c, fl, 'r0', 'paper', GREEN * 1.0, None, cm, 0, .05, .2, sh)
    for i in range(16): a = 2 * PI * (i + .4 * math.sin(i * 5)) / 16; dr = V(math.cos(a), 0, math.sin(a)); k = (abs(dr[0]) ** 5 + abs(dr[2]) ** 5) ** -.2; p = V(dr[0] * k * 1.72, -1.72, 2.12 + dr[2] * k * 2.06); p[2] > .5 and beam(c, p, p + dr * (.10 + .14 * g.random()) + V(.1 * math.sin(i), -.16 - .3 * g.random(), .1 * math.cos(i * 2)), .035, .012, 'r0', 'wood', LATH * g.uniform(.9, 1.3), math.degrees(a), .004)
    o = T(0, HW + .22, 0); e_ = 62; Rd = rotm((0, 0, -e_)); D = lambda x, y, z: o + V(0, -.12, 0) + Rd @ V(x, y, z); ee = (0, 0, -e_); bx(c, D(.50, 0, 1.78), (.50, .035, 1.72), 'door', ee, 'wood', PANEL * 1.15); [bx(c, D(.50 + q * .22, 0, z), (.155, .052, h_), 'door', ee, 'wood', PANEL * 1.45, .025) for q in (-1, 1) for z, h_ in ((2.68, .58), (1.02, .78))]; [ball(c, D(.90, y, 1.72), .06, 'door', 'wood', BRASS, (5, 8)) for y in (-.10, .10)]
    def tong(a, b): x = (a - .5) * 2; s_ = np.interp(b, [0, .25, .6, .9, 1], [1, 1.05, .92, .86, .84]); y = -1.55 - 1.75 * b; z = np.interp(b, [0, .12, .28, .45, .7, .86, 1.], [.24, .25, .10, .045, .05, .14, .30]) + .035 * np.sin(b * 11 + x) * (b < .8) + .02 * np.abs(x) ** 3; return np.stack([x * .86 * s_ + .10 * np.sin(b * 4), y + .20 * np.clip(b - .86, 0, 1) * 4, z], -1)
    sheet(c, tong, 15, 17, ['r0', 'tongue'], 'carpet', lambda a, b, P: OX * 1.15 * (worn(P, 2, .35, 1.6) * np.where(np.abs(a - .5) > .40, .62, 1))[..., None], th=.03, flip=True); [rope(c, [(e_ := tong(np.array(q), np.array(1.))) + V(0, .02, -.01), e_ + V(.03 * math.sin(q * 90), -.05, -.13 - .03 * math.sin(q * 50))], [.016, .010], 'tongue', 'carpet', CREAM * .85, 3, 2) for q in np.linspace(.04, .96, 20)]
    sw = lambda p, k: {f'r{i}': ((.7 * k * S_(p, 1, -.12 * i), (.9 + .5 * i * .5) * k * S_(p, 1, .25 - .10 * i), .8 * k * S_(p, 1, -.1 * i)), (0, (.025 if i else 0) * k * S_(p, 1, -.14 * i), 0)) for i in range(8)}; tl = lambda p, k: {b: (0, 0, k * S_(p, 1, -.15 * i) * (.6 + .4 * i)) for i, b in enumerate(TB)}
    c.anim('idle', 6, lambda p: {**sw(p, .8), **tl(p, 1.6), 'door': (0, 0, 5 * S_(p) + 4 * twitch(p, .6, .05)), 'tongue': (2 * S_(p), 0, 1.5 * S_(p, 1, .3))}, False); c.anim('near', 5, lambda p: {**{b: ((v[0][0] + (-1.2 * hold(p) if b == 'r0' else .8 * hold(p)), v[0][1] + 3.5 * hold(p) * (b != 'r0'), v[0][2]), (v[1][0], v[1][1] - .12 * hold(p) * (b != 'r0'), v[1][2])) for b, v in sw(p, .8).items()}, **tl(p, 3), 'door': (0, 0, -24 * hold(p) + 2 * S_(p, 4) * hold(p)), 'tongue': (-7 * hold(p) + 2 * S_(p, 3) * hold(p), 0, 0)}, False); c.dirt = .4; return fin(c)

# ---------- 29 The Other Ranger ----------
def smooth(m, mask, it=6, k=.5):
    f = m['f']; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); n = np.bincount(e[:, 0], minlength=len(m['v']))[:, None] + 1e-9
    for _ in range(it):
        for q in ('v', 'col'): s = np.zeros_like(m[q]); np.add.at(s, e[:, 0], m[q][e[:, 1]]); m[q] = m[q] + (s / n - m[q]) * (k * mask)[:, None]
    m['n'] = vnorm(m['v'], f)
def the_other_ranger():   # Ranger Bob, made by somebody who saw him once, from behind
    c = Creature('rooms-the-other-ranger', 3.25, 12000, seed=8, near='tilt'); H = 2.98; J = biped(c, H, arm=1.05, hunch=4, shoulder=1.04, spread=8, elbow=10, neck=1.2, asym=.02); u = J['u']; n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; coat, trs, lea, grey = V(.36, .37, .25), V(.30, .26, .20), V(.28, .19, .13), V(.74, .72, .67); SK = (.80, .68, .59)
    m = headneck(c, J, .030, thin=1.12, tint=SK, tris=2150, face='normal', eyetint=(.95, .92, .85)); q = loc(J, m['v']); es = J['es']; fw = J['fwd']; up = np.cross(fw, V(1, 0, 0)); on = np.clip((q[:, 1] + .11) / .05, 0, 1) * (q[:, 2] > -.075)
    smooth(m, on * np.clip(np.sqrt(((np.abs(q[:, 0]) - .032) / .024) ** 2 + ((q[:, 2] - .068) / .018) ** 2) - .7, 0, 1), 7, .6); q = loc(J, m['v']); low = np.clip(.052 - q[:, 2], 0, .11) * np.clip((q[:, 2] + .24) / .15, 0, 1) * np.clip((q[:, 1] + .17) / .09, 0, 1); m['v'] += -up * (low * .42 * es)[:, None]; m['v'][:, 0] *= 1 - .5 * low; m['n'] = vnorm(m['v'], m['f']); mz = -.022; q = loc(J, m['v'])
    mouthline(m, J, .036, 3.5, .004, .0028, mz)
    # hands on the wrong arms: the thumbs point back
    t = Creature('tmp', H, seed=8); jt = biped(t, H, asym=0); [reach(t, jt, s, jt['fore.' + s], jt['hand.' + s], (0, .03, -1), .16, .03) for s in 'LR']; human(t, thin=1.15, tint=SK, tris=1350, keep=('hand',), eyes=False); mm = t.meshes[0]; side = mm['v'][:, 0] > 0; RZ = np.diag([-1., -1., 1.]); W = np.zeros_like(mm['w']); vv = mm['v'].copy()
    for s, o in (('L', 'R'), ('R', 'L')):
        k = side if o == 'L' else ~side; M = lambda p: (np.asarray(p) - jt['hand.' + o]) @ RZ + J['hand.' + s]; vv[k] = M(mm['v'][k])
        for i, b in enumerate(t.order): kk, _, z = b.partition('.'); z == o and np.add.at(W, (np.nonzero(k)[0], np.full(k.sum(), c.order.index((kk if kk[0] == 'f' and kk[1].isdigit() else 'hand' if kk == 'hand' else 'fore') + '.' + s))), mm['w'][k, i])
        pose(c, J, {**{f'f{i}.{s}': M(jt[f'f{i}.{o}']) for i in range(5)}, **{f't{i}.{s}': M(jt[f't{i}.{o}']) for i in range(5)}, 'palm.' + s: M(jt['palm.' + o])})
    W[W.sum(1) < 1e-4, c.order.index('hand.L')] = 1; W /= W.sum(1)[:, None]; hm = c.mesh(vv, mm['f'], W, 'skin', mm['col'], n=mm['n'] @ RZ); hm['part'] = 'hands'; hm['own'] = np.full(len(vv), .5)
    # the coat, put on back to front: what you see is its back, with the seam and the vent
    wool = lambda col, k=.3: lambda a, t, p: np.asarray(col) * worn(p, 3, k, 2.)[..., None]; gap = lambda t: np.interp(t, [0, .70, .74, 1], [.046, .046, .06, .15]); bd = loft(c, [(0, n[1] + .01 * u, n[2] + .035 * u, .070 * u, .078 * u), (0, n[1] + .02 * u, n[2] - .015 * u, .135 * u, .100 * u), (0, n[1] + .015 * u, n[2] - .07 * u, .200 * u, .135 * u), (0, ch[1], ch[2] + .04 * u, .206 * u, .158 * u), (0, 0, hp[2] + .07 * u, .190 * u, .160 * u), (0, 0, hp[2] - .05 * u, .208 * u, .172 * u), (0, .01, hp[2] - .20 * u, .232 * u, .188 * u), (0, .02, .95, .250 * u, .205 * u)], ['neck', 'chest', 'spine', 'hips'], 38, 16, lambda a, t, p: drape(11, .045, .55, .6)(a, t, p) + .009 * np.sin(t * 40 + 3 * np.sin(a * 2)) * np.exp(-((t - .52) / .10) ** 2) + .004 * np.sin(a * 13 + t * 8), wool(coat), ang=lambda t: (-PI / 2 + gap(t), 1.5 * PI - gap(t)), hem=.012, jag=lambda a: .012 * np.sin(a * 8))
    F_ = lambda a, t, off=.004: bd(a if abs(a + PI / 2) > gap(t) + .01 else -PI / 2 + gap(t) + .01, t, off)
    seam = lambda t, o=.006: lerp(bd(-PI / 2 - gap(t) - .005, t, o), bd(-PI / 2 + gap(t) + .005, t, o), .5); strap(c, [seam(t, -.004) for t in np.linspace(.02, .71, 9)], [V(0, -1, 0)] * 9, .026 * u, ['neck', 'chest', 'spine', 'hips'], 'cloth', coat * .86, .008, nv=2); rope(c, [seam(t, .006) for t in np.linspace(.05, .71, 9)], .0065, ['neck', 'chest', 'spine', 'hips'], 'cloth', coat * .70, 3, 12); [rope(c, [bd(-PI / 2 + x * (gap(t) + .01), t, .004) for t in np.linspace(.71, .99, 5)], .010, ['hips'], 'cloth', coat * .55, 3, 8) for x in (1, -1)]
    rope(c, [bd(a if abs(a + PI / 2) > .06 else -PI / 2 + .06, .33 + .035 * math.cos(a + PI / 2) ** 6, .003) for a in np.linspace(-PI / 2 - 1.2, -PI / 2 + 1.2, 14)], .0065, ['chest', 'neck'], 'cloth', coat * .66, 3, 16)   # yoke seam
    strap(c, [bd(a, .655, .016) for a in np.linspace(-PI / 2 + .1, 1.5 * PI - .1, 21)], [V(math.cos(a), math.sin(a), 0) for a in np.linspace(-PI / 2 + .1, 1.5 * PI - .1, 21)], .024 * u, ['hips'], 'leather', lea, .022); strap(c, [bd(-PI / 2 + x * .12, .655, .020) for x in (-1, 1)], [V(0, -1, 0)] * 2, .024 * u, ['hips'], 'leather', lea, .022)
    for x in (1, -1): bx(c, bd(-PI / 2 + x * .95, .655, .03), (.016, .012, .030 * u), 'hips', (0, 0, x * 52), 'leather', lea * .7, .004)
    # its front is on his back: lapels, buttons, pockets, buckle, badge
    for x in (1, -1):
        L = lambda a, b, x=x: np.stack([bd(PI / 2 - x * (.03 + .20 * (1 - j) * .6 + i * .55 * math.sin(min(1, .25 + j) * PI) ** .8), .05 + .36 * j, .014 + .016 * math.sin(i * PI)) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3); sheet(c, L, 5, 8, ['neck', 'chest'], 'cloth', coat * .86, flip=x < 0); pc = lambda a, b, x=x: np.stack([bd(PI / 2 - x * (.55 + .5 * i), .43 + .055 * j, .016) for i, j in zip(a.ravel(), b.ravel())]).reshape(*a.shape, 3); sheet(c, pc, 5, 3, ['chest', 'spine'], 'cloth', coat * .8, flip=x < 0)
    rope(c, [bd(PI / 2 + .05, t, .006) for t in np.linspace(.40, .99, 9)], .010, ['chest', 'spine', 'hips'], 'cloth', coat * .5, 4, 14); [ball(c, bd(PI / 2 - .04, t, .014), (.024, .014, .024), 'spine', 'leather', (.55, .42, .25), (4, 7)) for t in (.42, .50, .58, .74, .82)]
    bp = bd(PI / 2 - .78, .345, .022); BR = (.88, .70, .36); st = [bp + V(math.sin(k * PI / 5) * (.085 if k % 2 == 0 else .040), 0, math.cos(k * PI / 5) * (.085 if k % 2 == 0 else .040)) + V(0, .0, 0) for k in range(10)]; c.mesh(np.array(st + [bp + V(0, .035, 0)]), [(k, (k + 1) % 10, 10) for k in range(10)], 'chest', 'leather', BR); bk = bd(PI / 2, .655, .035); [beam(c, bk + V(*a) * .09, bk + V(*b) * .09, .012, .010, 'hips', 'leather', BR, 0, .003) for a, b in (((-1, 0, -.7), (1, 0, -.7)), ((-1, 0, .7), (1, 0, .7)), ((-1, 0, -.7), (-1, 0, .7)), ((1, 0, -.7), (1, 0, .7)))]
    loft(c, [(0, n[1] + .002 * u, n[2] + .062 * u, .073 * u, .080 * u), (0, n[1] + .004 * u, n[2] + .070 * u, .082 * u, .089 * u), (0, n[1] + .006 * u, n[2] + .030 * u, .098 * u, .100 * u), (0, n[1] + .008 * u, n[2] - .020 * u, .128 * u, .120 * u)], ['neck', 'chest'], 30, 8, lambda a, t, p: .004 * np.sin(a * 7), wool(coat * .92), ang=(-PI * 1.5 + .35, PI / 2 - .35), hem=.008)
    b = c.part('boots', 'leather', .018, .5, k=.03)
    for s, x in (('L', 1), ('R', -1)):
        k = lambda p, r_: (*p, r_ * u, r_ * u); a, f, w = J['arm.' + s], J['fore.' + s], J['hand.' + s]; d = unit(f - a); loft(c, [k(a - d * .006 * u, .006), k(a - d * .001 * u, .032), k(a + d * .022 * u, .049), k(lerp(a, f, .30), .060), k(lerp(a, f, .65), .059), k(f, .060), k(lerp(f, w, .5), .056), k(lerp(f, w, .96), .051)], ['clav.' + s, 'arm.' + s, 'fore.' + s], 14, 16, crumple(.011 * u, (.60, .92), .10), wool(coat), tilt=True, hem=.006 * u); rope(c, [lerp(f, w, .80) + (V(1, 0, 0) * math.cos(q_) + V(0, 1, 0) * math.sin(q_)) * .0555 * u for q_ in np.linspace(0, 6.283, 13)], .009, 'fore.' + s, 'cloth', coat * .6, 4, 13); rope(c, [lerp(f, w, .88), lerp(f, w, 1.05)], [.034 * u, .030 * u], 'fore.' + s, 'skin', SK, 8, 2)
        T_, K_, A_ = J['thigh.' + s], J['shin.' + s], J['foot.' + s]; loft(c, [k(T_ + V(0, 0, .02) * u, .098), k(lerp(T_, K_, .5), .088), k(K_, .074), k(lerp(K_, A_, .5), .069), k(lerp(K_, A_, .92), .070)], ['hips', 'thigh.' + s, 'shin.' + s], 14, 13, crumple(.010 * u, (.5, .95), .11), wool(trs), tilt=True, hem=.005 * u)
        o = A_ + (J['toe.' + s] - A_) * V(1, -1.12, 1); pose(c, J, {'toe.' + s: o}); b.cap(lerp(A_, K_, .28), A_, .056 * u, .054 * u, 'shin.' + s, tint=(.30, .22, .16), d=('wrinkle', .01, 6)); b.chain([A_ + V(0, -.020, -.008) * u, lerp(A_, o, .6) + V(0, 0, .002) * u, o + V(0, .012, .024) * u], np.array([.055, .050, .042]) * u, 'foot.' + s, tint=(.30, .215, .155), d=('wrinkle', .008, 7)); h_ = A_ * V(1, 1, 0) + V(0, -.030, 0) * u; b.box(lerp(A_, o, .6) * V(1, 1, 0) + V(0, .006, .012) * u, V(.050, .100, .010) * u, .01, 'foot.' + s, tint=(.10, .08, .07), k=.004); b.box(h_ + V(0, -.004, .020) * u, V(.046, .040, .020) * u, .006, 'foot.' + s, tint=(.13, .10, .08), k=.002); b.box(h_ + V(0, -.046, .105) * u, V(.014, .006, .034) * u, .004, 'foot.' + s, tint=(.16, .11, .08), k=.006)
        strap(c, [h_ + V(math.sin(q_) * .0555, -math.cos(q_) * .056 + .030, .052) * u for q_ in np.linspace(-1.5, 1.5, 7)], [V(math.sin(q_), -math.cos(q_), 0) for q_ in np.linspace(-1.5, 1.5, 7)], .008 * u, 'foot.' + s, 'leather', (.16, .11, .08), .008, nv=2)
    # Bob's hat the wrong way round: brim up, the knot of the band and its tails in front
    hs = J['headsize']; e = np.asarray(J['eyes'], 'f8').reshape(-1, 3).mean(0); at = V(0, h[1] - .012 * u, e[2] + .33 * hs); ro = (4, -4, 180); R_ = rotm((-4, 4, 0)); T = lambda *p: at + R_ @ (V(*p) * u); felt(c, at, u, ro, V(.42, .325, .22), V(.17, .12, .085)); P = np.array([[at + R_ @ (V(math.cos(a_) * q * .95, math.sin(a_) * q * 1.05, .004 + (.10 - q) * .35) * u) for q in (.104, .05, .002)] for a_ in np.arange(16) * PI / 8]); grid(c, P, wts(c, P, 'head'), 'leather', (.07, .05, .04), None, True, 'hat', .2, np.broadcast_to(V(0, 0, -1), P.shape)); kn = T(.012, -.120, .026); ball(c, kn, (.032, .022, .028), 'head', 'leather', (.25, .17, .12), (4, 7)); [rope(c, [kn, T(x * .035 + .012, -.140, .024), T(x * .062 + .012, -.172, .016), T(x * .074 + .012, -.200, .015)], [.012, .014, .014, .010], 'head', 'leather', (.25, .17, .12), 4, 7) for x in (1, -1)]
    # the beard grows upwards, and the real one hangs at the back of his head
    Z = lambda p: loc(J, p); c.fur('card_hair', ['head', 'neck'], 170, (.055, .115), where=lambda p: (Z(p)[:, 2] < -.036 + 1.0 * np.clip(np.abs(Z(p)[:, 0]) - .030, 0, .045)) & (Z(p)[:, 1] > -.115) & (Z(p)[:, 2] > -.10), tint=grey, droop=-.5, lift=.30, flow=(0, -.1, 1), seg=1, part='human')
    c.fur('card_hair', ['head', 'neck'], 155, (.12, .36), where=lambda p: (Z(p)[:, 1] < -.115) & (Z(p)[:, 2] < .125) & (Z(p)[:, 2] > -.06), tint=grey, droop=1.0, lift=.35, flow=(0, .25, -1), seg=2, part='human')
    c.anim('near', 5, lambda p: {'arm.L': (-58 * hold(p), 0, 14 * hold(p)), 'fore.L': ((-88 + 3 * S_(p, 2)) * hold(p), 0, -9 * S_(p, 3) * hold(p)), 'hand.L': (-8 * hold(p), 0, -8 * S_(p, 3, .1) * hold(p)), 'head': (0, 9 * hold(p), 0)}); c.dirt = .3; return fin(c)

# ---------- 30 The Landlord ----------
def the_landlord():
    c = Creature('rooms-the-landlord', 6.0, 11000, seed=301, near='lean'); J = biped(c, 5.92, arm=1.36, leg=1.0, hunch=33, shoulder=1.16, neck=1.25, head=1.12, finger=1.65, spread=11, elbow=16, knee=7, asym=.05, step=2.6); u = J['u']; g = c.rng; n, h, ch, hp, sp = J['neck'], J['head'], J['chest'], J['hips'], J['spine']; PAP, STR = V(.76, .74, .61), V(.74, .81, .76); TR = V(.34, .245, .215); WD = V(.38, .24, .155)
    grip = V(J['arm.R'][0] - .08 * u, n[1] - .17 * u, hp[2] + .10 * u); reach(c, J, 'R', J['arm.R'] + V(-.17, .05, -.29) * u, grip, (.10, -.60, -.22), 1.0, .012, (1, 0, .0)); aL = J['arm.L']; reach(c, J, 'L', aL + V(.13, .03, -.36) * u, aL + V(.155, -.17, -.70) * u, (.06, -.42, -1), .20, .085, (-.30, -1, .1)); o_ = J['hand.R']; fk = [o_ + (J[f'f{i}.R'] - o_) * 1.22 for i in range(1, 5)]; fd = unit(sum(J[f't{i}.R'] - J[f'f{i}.R'] for i in range(1, 5))); rt = sum(fk) / 4 + fd * .030 * u - unit(J['palm.R'] - o_) * .016 * u; c.bone('ring', rt, rt - V(0, 0, .4) * u, 'hand.R')
    shp = lambda P: worn(P, 6, .34, 1.4)
    # head and hands: real anatomy, papered over; stripes run down over the brow, the cheeks and the knuckles
    m = headneck(c, J, thin=.95, mat='paper', tint=PAP, tris=1650, face='gaunt', eyes=False, headscale=1.0); Z = lambda p: loc(J, p); es = J['es']; q = Z(m['v']); fw = J['fwd']; low = np.clip(.030 - q[:, 2], 0, .085) * np.clip((q[:, 2] + .24) / .15, 0, 1) * np.clip((q[:, 1] + .17) / .09, 0, 1); m['v'] += np.cross(fw, V(1, 0, 0)) * (-low * .36 * es)[:, None]; m['v'][:, 0] *= 1 - .7 * low; q = Z(m['v'])
    ny = np.exp(-(q[:, 0] / .013) ** 2 - ((q[:, 2] - .036) / .013) ** 2) * (q[:, 1] > -.03); m['v'] += (fw * .010 - np.cross(fw, V(1, 0, 0)) * .006) * es * ny[:, None]; br = np.exp(-((q[:, 2] - .092) / .010) ** 2 - ((np.abs(q[:, 0]) - .028) / .026) ** 2) * (q[:, 1] > -.07); m['v'] += fw * (br * .013 * es)[:, None]
    for e in J['eyes']: d = np.linalg.norm((m['v'] - e) / V(.024, .05, .019) / es, axis=1); k = np.exp(-d ** 2); m['v'] -= fw * (k * .006 * es)[:, None]; m['col'] *= 1 - .30 * np.exp(-(d / .95) ** 4)[:, None]
    mouthline(m, J, .046, -4.5, .006, .0028, -.0130, 2); q = Z(m['v']); wr = noise(q * V(22, 10, 60), 1., 3) * np.clip(q[:, 2] / .05 - 1.9, 0, 1) + .6 * noise(q * V(50, 20, 20), 1., 5); m['col'] *= (shp(m['v']) * (1 - .18 * np.clip(wr, 0, 1)))[:, None]; m['n'] = vnorm(m['v'], m['f']); m['col'] *= (1 - .62 * np.clip((-.040 - q[:, 2]) / .014, 0, 1) * (q[:, 1] > -.12))[:, None]
    top = lambda p: .137 - .02 * np.clip(Z(p)[:, 1] + .06, -.1, .1) - Z(p)[:, 2] + .018 * noise(p, 5, 3) + .010 * noise(p, 13, 4)   # the crown is torn open down to the wood
    ang = lambda p: np.arctan2(Z(p)[:, 0], Z(p)[:, 1] + .105); sfn = lambda p: np.cos(ang(p) * 6 + PI) - .05; striped(m, sfn, STR)
    v0 = m['v'].copy(); striped(m, top, V(.34, .23, .17)); bare = top(m['v']) < 1e-6; m['v'] = m['v'] - m['n'] * (bare * .012 * es)[:, None]; m['matf'] = np.where(bare[m['f']].all(1), 'wood', 'paper')
    for e, k in zip(J['eyes'], (1, -1)): c.eye(e - fw * .0036 * es, .0124 * es, 'head', (.86, .62, .26))
    ctr = J['mouth'] - fw * .105 * es + np.cross(fw, V(1, 0, 0)) * .137 * es
    for i in range(9): a = 2 * PI * (i + .35 * math.sin(i * 3)) / 9; dr = V(math.sin(a), -math.cos(a), 0); p = hit(m, ctr - V(0, 0, .004 * es), dr, .05, -.002); flap(c, p + V(0, 0, .010) * es, V(.25 * math.sin(i * 7), 0, -1), dr, .017 * es * (1 + .35 * math.sin(i * 5)), (.030 + .030 * ((i * 3) % 4) / 3) * es * (.55 if abs(dr[0]) < .5 and dr[1] < 0 else 1), 'head', [PAP * .95, PAP * STR, PAP * .95], .55, 3, droop=.2)
    ck = hit(m, J['mouth'] + np.cross(fw, V(1, 0, 0)) * .045 * es - fw * .05 * es, (.72, -.7, 0), .03, .001); flap(c, ck, V(.05, -.02, -1), V(.72, -.7, 0), .0125 * es, .062 * es, 'head', [PAP * .95, PAP * STR], .62, 5); ball(c, ck + V(0, 0, -.018 * es) - V(.72, -.7, 0) * .002 * es, V(.0125, .010, .022) * es, 'head', 'wood', V(.20, .13, .09), (6, 8))
    hm = human(c, thin=.95, mat='paper', tint=PAP * 1.05, tris=780, keep=('hand',), eyes=False); handonly(c, J, hm); [thumb(c, J, hm, s, .5, .72) for s in 'LR']; [bighand(c, J, hm, s, k) for s, k in (('L', 1.30), ('R', 1.22))]; hm['col'] *= shp(hm['v'])[:, None]
    def hs_(p):
        o = np.full(len(p), 1.)
        for s in 'LR': k = (p[:, 0] > 0) == (s == 'L'); ax = unit(J['f4.' + s] - J['f1.' + s]); o[k] = np.cos((p[k] - J['f1.' + s]) @ ax / (.040 * u) * PI) - .1
        return o
    [curlf(c, J, hm, s, q_) for s, q_ in (('R', 105), ('L', 38))]; striped(hm, hs_, STR); tip = np.min([np.linalg.norm(hm['v'] - J[f't{i}.{s}'], axis=1) for i in range(5) for s in 'LR'], 0); hm['col'] *= (1 - .6 * np.exp(-(tip / (.020 * u)) ** 2))[:, None]
    # arms and legs: lath under striped paper that has come off at the joints
    stripe = lambda A, B, k=2: lambda i, j: (A if (i // k) % 2 == 0 else B); dk = STR
    for s, x in (('L', 1), ('R', -1)):
        a, f, w = J['arm.' + s], J['fore.' + s], J['hand.' + s]; k = lambda p, r_: (*p, r_ * u, r_ * u); d = unit(f - a); rw = [k(a - d * .016 * u, .006), k(a - d * .010 * u, .034), k(a + d * .016 * u, .051), k(lerp(a, f, .35), .052), k(lerp(a, f, .7), .044), k(f, .046), k(lerp(f, w, .22), .046), k(lerp(f, w, .6), .036), k(lerp(f, w, .96), .029)]; B = ['clav.' + s, 'arm.' + s, 'fore.' + s]; tj = 5 / 8
        S = surf(rw, 12, 14, fold=lambda a_, t, P: .006 * u * np.sin(t * 46 + 2 * np.sin(a_)) * (np.exp(-((t - tj) / .09) ** 2) + np.exp(-((t - .95) / .06) ** 2) + .25)); mk = lambda a_, t, P: np.minimum(np.minimum(np.abs(t - tj) * 7 - .62 + .40 * np.sin(a_ * 2 + x) + .55 * noise(P, 3.2, 5 + x), (.965 - t) * 9 - .15 + .3 * np.sin(a_ * 3) + .5 * noise(P, 4, 8)), .75 + 1.0 * noise(P, 1.9, 31 + x))
        skin(c, surf([(*r_[:3], r_[3] * .80, r_[4] * .80) for r_ in rw] + [(*lerp(w, J['palm.' + s], .35), .026 * u, .020 * u)], 8, 12), B + ['hand.' + s], 'wood', V(.24, .165, .115), own=.15); [strap(c, [lerp(a, f, .72) + o_ * .040 * u, f + o_ * .0425 * u, lerp(f, w, .26) + o_ * .041 * u], [o_] * 3, .011 * u, B, 'wood', LATH * (.8 + .35 * (i % 2)), .016, nv=2) for i in range(4) for o_ in [V(math.cos(i * 1.57 - .4), math.sin(i * 1.57 - .4), 0)]]
        skin(c, S, B, 'paper', None, stripe(PAP * 1.05, PAP * dk), mk, .0, .075, .26, shp, rim=1.45)
        for z_, aa, L, wd in ((.50, 0 if x > 0 else PI, .40, .075), (.72, -PI / 2, .34, .06), (.44, -PI / 2 + .5 * x, .30, .055), (.90, PI if x > 0 else 0, .22, .045)): i_ = int(((aa + PI / 2) % (2 * PI)) / (2 * PI) * 12) % 12; j_ = int(z_ * 13); pt = S[0][i_, j_]; flap(c, pt, V(0, 0, -1) if z_ < .6 else V(0, 0, 1) * 0 - d, S[1][i_, j_], wd, L, 'arm.' + s if z_ < tj else 'fore.' + s, [PAP * 1.02, PAP * dk, PAP * 1.02], .72, 4, droop=.1)
        T_, K_, A_ = J['thigh.' + s], J['shin.' + s], J['foot.' + s]; cl = lambda a_, t, p, x=x: (TR + np.exp(-((np.cos(a_) * x - 1) / .05) ** 2)[..., None] * V(.26, .22, .12)) * worn(p, 5, .4, 1.5)[..., None]; loft(c, [k(T_ + V(0, 0, .03) * u, .082), k(lerp(T_, K_, .5), .074), k(K_, .060), k(lerp(K_, A_, .5), .055), k(lerp(K_, A_, .9), .062)], ['hips', 'thigh.' + s, 'shin.' + s], 12, 9, crumple(.005 * u, (.5, .95), .12, 36), cl, 'carpet', tilt=True, hem=.006 * u, jag=lambda q_: .035 * np.sin(q_ * 9) + .02 * np.sin(q_ * 21))
    loft(c, [(0, hp[1] * .6 + sp[1] * .4, hp[2] + .075 * u, .150 * u, .125 * u), (0, .0, hp[2], .172 * u, .140 * u), (0, .0, hp[2] - .09 * u, .165 * u, .135 * u), (0, .0, hp[2] - .15 * u, .10 * u, .09 * u)], ['hips', 'thigh.L', 'thigh.R'], 20, 5, drape(7, .02), lambda a_, t, p: TR * worn(p, 5, .4, 1.5)[..., None], 'carpet')
    for s, x in (('L', 1), ('R', -1)):   # old pointed house shoes
        A_, o = J['foot.' + s], J['toe.' + s]; K_ = J['shin.' + s]; ST = V(.20, .135, .10); k = lambda p, q, w_: (*p, q * u, w_ * u); up_ = V(0, 0, 1); skin(c, surf([k(lerp(A_, K_, .20), .044, .046), k(lerp(A_, K_, .08), .045, .050), k(A_ * V(1, 1, 0) + up_ * .050 * u, .046, .060)], 11, 4), ['shin.' + s, 'foot.' + s], 'wood', ST, part='shoe')
        h_ = A_ * V(1, 1, 0); e_ = o * V(1, 1, 0) + V(x * .010, -.050, 0) * u; skin(c, surf([k(h_ + V(0, .066, .038) * u, .010, .012), k(h_ + V(0, .056, .040) * u, .036, .032), k(h_ + V(0, .020, .046) * u, .045, .042), k(lerp(h_, e_, .45) + up_ * .038 * u, .045, .036), k(lerp(h_, e_, .78) + up_ * .030 * u, .040, .026), k(lerp(h_, e_, .97) + up_ * .030 * u, .020, .016), k(e_ + V(0, -.008, .032) * u, .003, .004)], 11, 10), ['foot.' + s], 'wood', ST, shade=lambda P: worn(P, 4, .3, 2), part='shoe')
        an_ = math.degrees(math.atan2((e_ - h_)[0], -(e_ - h_)[1])); bx(c, lerp(h_, e_, .62) + up_ * .008 * u, (.040 * u, .088 * u, .008 * u), 'foot.' + s, (0, 0, an_), 'wood', (.10, .07, .05), .02); bx(c, h_ + V(0, .034, .014) * u, (.036 * u, .030 * u, .014 * u), 'foot.' + s, (0, 0, an_), 'wood', (.10, .07, .05), .02)
    # papered chest and shoulders
    md = lerp(n, ch, .45); yk = [(0, n[1] + .012 * u, n[2] + .040 * u, .052 * u, .060 * u), (0, n[1] + .016 * u, n[2] - .005 * u, .110 * u, .088 * u), (0, lerp(n, md, .5)[1] + .01 * u, lerp(n, md, .5)[2], .200 * u, .128 * u), (0, md[1] + .010 * u, md[2], .214 * u, .148 * u), (0, ch[1] + .010 * u, ch[2] + .02 * u, .176 * u, .138 * u), (0, sp[1] + .01 * u, sp[2] + .02 * u, .145 * u, .125 * u)]
    skin(c, surf(yk, 20, 6, tilt=False), ['neck', 'chest', 'spine', 'hips', 'clav.L', 'clav.R'], 'paper', None, stripe(PAP * 1.05, PAP * dk), None, 0, 0, shade=shp)
    # waistcoat: wall panelling, stiles and rails and raised fields, a dado rail for a hem
    wr_ = [(0, lerp(n, md, .62)[1] + .012 * u, lerp(n, md, .62)[2], .204 * u, .146 * u), (0, md[1] + .010 * u, md[2] - .01 * u, .222 * u, .164 * u), (0, ch[1] + .006 * u, ch[2], .206 * u, .170 * u), (0, sp[1] + .002 * u, sp[2] + .04 * u, .176 * u, .158 * u), (0, sp[1] * .6, sp[2] - .05 * u, .172 * u, .152 * u), (0, .0, hp[2] - .005 * u, .192 * u, .160 * u)]
    cell = np.array([0, .12, .145, .27, .73, .855, .88]); hgt = np.array([1, 1, .05, .8, .8, .05, 1.]); NP, NR = 5, 2; us = np.r_[(np.arange(NP)[:, None] + cell[None]).ravel() / NP, 1.]; rr_ = [0, .56, 1.]; tv = np.r_[np.concatenate([r0 + (r1 - r0) * cell for r0, r1 in zip(rr_[:-1], rr_[1:])]), 1.]; hu, ht_ = np.r_[np.tile(hgt, NP), 1.], np.r_[np.tile(hgt, NR), 1.]; op = lambda t: np.interp(t, [0, .36, 1], [.66, .03, .03]); BW = ['chest', 'spine', 'hips', 'clav.L', 'clav.R']
    P, O, A, T = surf(wr_, 0, 0, (0, 1), tilt=False, tv=tv, us=us); I = cr(np.array(wr_), tv * 5); o_ = op(tv)[None]; A = -PI / 2 + o_ + (2 * PI - 2 * o_) * us[:, None]; P = np.stack([I[None, :, 0] + np.cos(A) * I[None, :, 3], I[None, :, 1] + np.sin(A) * I[None, :, 4], np.broadcast_to(I[None, :, 2], A.shape)], -1); O = np.stack([np.cos(A) / I[None, :, 3], np.sin(A) / I[None, :, 4], 0 * A], -1); O /= np.linalg.norm(O, axis=-1)[..., None]; Hh = np.minimum(hu[:, None], ht_[None]); arm = np.exp(-((np.abs(np.cos(A)) - 1) / .10) ** 2) * (tv[None] < .2); P = P + O * (.013 * u * Hh + .004 * u)[..., None]
    col = np.ones(P.shape) * WD * ((.30 + .95 * Hh) * worn(P, 8, .32, 1.6))[..., None]; hard(grid(c, P, wts(c, P, BW, 4), 'wood', col, None, False, 'vest', .35, O), 48); ed = [P[0, j] + O[0, j] * .012 for j in range(len(tv))]; ee = [P[-1, j] + O[-1, j] * .012 for j in range(len(tv))]
    for E in (ed, ee): rope(c, E[::3], .024, BW, 'wood', WD * 1.2, 4, 8)
    for j, r_, k_ in ((0, .020, 1.15), (len(tv) - 1, .036, 1.2)): rope(c, [P[i, j] + O[i, j] * .010 for i in range(0, len(us), 3)], r_, BW, 'wood', WD * k_, 4, 18)
    for i, t in enumerate((.44, .58, .73, .88)):   # keyholes for buttons
        j = int(np.argmin(np.abs(tv - t))); p = lerp(P[0, j], P[-1, j], .5) + V(-.02, -.030, 0); lathe(c, p + V(0, .03, 0), p + V(0, -.018, 0), [(0, .070), (.8, .070), (1, .056), (1, 0)], 'chest' if t < .5 else 'spine' if t < .8 else 'hips', 'metal', BRASS * .95, 9, own=.5, ao=False); q_ = p + V(0, -.020, .014); ball(c, q_, (.019, .006, .019), 'chest' if t < .5 else 'spine' if t < .8 else 'hips', 'wood', (.02, .015, .01), (4, 6), own=0.); bx(c, q_ + V(0, 0, -.030), (.010, .005, .028), 'chest' if t < .5 else 'spine' if t < .8 else 'hips', None, 'wood', (.02, .015, .01), .003, ao=False)
    # collar: a piece of cornice round the neck
    cp = np.array([(.088, .060), (.110, .066), (.112, .052), (.098, .046), (.094, .030), (.104, .010), (.122, .004), (.124, -.010), (.110, -.016)]); aa = np.linspace(-PI / 2 + .20, 1.5 * PI - .20, 18); P = np.array([[n + V(math.cos(a_) * (r_ * .80), math.sin(a_) * (r_ * .96) + .004, z_ * .9 + .014 + .030 * math.sin(a_)) * u for r_, z_ in cp] for a_ in aa]); O = np.broadcast_to(np.stack([np.cos(aa), np.sin(aa), 0 * aa + .2], -1)[:, None], P.shape); grid(c, P, wts(c, P, ['chest', 'neck'], 4), 'wood', np.ones(P.shape) * WD * 1.15 * np.array([1, 1.1, .8, .55, .6, .9, 1.1, .8, .5])[None, :, None] * worn(P, 2, .25)[..., None], None, False, 'collar', .4, O)
    # the ring and its keys
    RR = .135 * u; rc = rt - V(0, 0, RR); ax = V(.12, -1, 0); ex = unit(np.cross(ax, V(0, 0, 1))); ez = V(0, 0, 1); pt = lambda a_: rc + (ex * math.cos(a_) + ez * math.sin(a_)) * RR; hoop(c, rc, ex, ez, RR, .030, 'ring', 'metal', V(.50, .42, .33), 22, 5); KT = [BRASS * .9, V(.46, .40, .35), V(.56, .44, .28), V(.38, .33, .30), BRASS * 1.1]
    NK = 14
    for i in range(NK):
        a_ = math.radians(-172 + 164 * (i + .5) / NK); o = pt(a_); L = (.52 + .36 * ((i * 7) % 5) / 4) * (1.15 if i % 6 == 2 else 1); d = unit(ex * ((a_ + PI / 2) * .36 + .06 * math.sin(i * 2.3)) + V(0, -.10 - .07 * math.cos(i * 4.1), -1)); d = unit(d + ax * .10 * math.sin(i * 1.9)); tn = KT[i % 5]; rb = .062 + .018 * ((i * 3) % 4) / 3; sdv = unit(np.cross(d, ax + ex * math.sin(i * 2.7) * .9)); ce = o + d * rb * .9; rope(c, [ce + d * math.cos(q_) * rb * -1. + sdv * math.sin(q_) * rb * (1. if i % 3 else .8) for q_ in np.linspace(0, 2 * PI, 8)], .0165, 'ring', 'metal', tn, 3, 8); s0 = ce + d * rb; rope(c, [s0, s0 + d * L], [.020, .017], 'ring', 'metal', tn, 4, 2); wb = .072 + .020 * (i % 3); M = np.stack([sdv, np.cross(d, sdv), d], 1); eu = np.degrees(np.array(Matrix(M).to_euler())); bx(c, s0 + d * (L - .055) + sdv * wb * .62, (wb * .6, .011, .050), 'ring', eu, 'metal', tn, .003, ao=False); i % 5 == 1 and bx(c, s0 + d * (L - .17) + sdv * wb * .45, (wb * .42, .011, .024), 'ring', eu, 'metal', tn, .003, ao=False)
    c.anim('idle', 5, lambda p: {'ring': (3 * S_(p, 2), 3.5 * S_(p, 1, .2), 0), 'head': (0, 2 * S_(p), 0)}); c.anim('move', 2.6, lambda p: {'arm.R': (9 * S_(p), 0, 0), 'fore.R': (6 - 5 * S_(p), 0, 0), 'ring': (9 * S_(p, 2, .1), 6 * S_(p, 1, .1), 0), 'arm.L': (-5 * S_(p), 0, 0)}); c.anim('near', 6, lambda p: {'arm.R': (-16 * hold(p), 0, 0), 'fore.R': (-10 * hold(p), 0, 0), 'ring': (20 * hold(p) + 6 * S_(p, 6) * hold(p), 9 * S_(p, 5) * hold(p), 0), 'arm.L': (-34 * hold(p), -6 * hold(p), 0), 'fore.L': (-22 * hold(p), 0, 0), 'hand.L': (-16 * hold(p), 0, 0), 'head': (4 * hold(p), 10 * hold(p), 0)}); c.dirt = .36; return fin(c)

LIST = [the_settee, the_housekeeper, the_moving_house, the_corridor, the_other_ranger, the_landlord]
