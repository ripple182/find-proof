from kit import *
import kit
from mathutils.bvhtree import BVHTree
CREAM, OX, SLATE, RUSTY = (.66, .60, .48), (.40, .13, .11), (.26, .31, .34), (.46, .27, .15)

# ---------- helpers: painted regions with sharp edges, ray occlusion, sewn cloth tubes ----------
def cut(m, fn, mul, mat=None):
    """Cut the triangles of a finished mesh along fn(P) = 0 and tint the side fn > 0: paint, stripes, chips with a hard edge."""
    v, f = m['v'], m['f']; d = np.asarray(fn(v), 'f8'); d = np.where(np.abs(d) < 1e-7, 1e-7, d); g = d > 0; k = g[f].sum(1); mx = (k == 1) | (k == 2)
    if not g.any(): return
    mf = np.array([m['mat']] * len(f), object) if m['matf'] is None else np.asarray(m['matf'], object); F = f[mx]; r = np.arange(len(F)); li = (g[F] == (k[mx] == 1)[:, None]).argmax(1); a, b, e = F[r, li], F[r, (li + 1) % 3], F[r, (li + 2) % 3]
    ed = np.sort(np.concatenate([np.stack([a, b], 1), np.stack([a, e], 1)]), 1); U, inv = np.unique(ed, axis=0, return_inverse=True); inv = inv.ravel(); nU, nV = len(U), len(v)
    if nU:
        A, B = v[U[:, 0]], v[U[:, 1]]; lo, hi = np.zeros(nU), np.ones(nU); s0 = g[U[:, 0]]
        for _ in range(7): t = (lo + hi) / 2; q = fn(A + (B - A) * t[:, None]) > 0; lo = np.where(q == s0, t, lo); hi = np.where(q == s0, hi, t)
        t = ((lo + hi) / 2)[:, None]
        for key in ('v', 'n', 'w', 'col', 'uv', 'own', 'cav', 'shade'):
            x = m.get(key)
            if x is None or np.ndim(x) == 0: continue
            tt = t if np.ndim(x) > 1 else t[:, 0]; y = x[U[:, 0]] * (1 - tt) + x[U[:, 1]] * tt; m[key] = np.concatenate([x, y, y])
        ls = g[a]; ab, ae = inv[:len(F)], inv[len(F):]; L = np.where(ls, 0, nU) + nV; O = np.where(ls, nU, 0) + nV
        new = np.concatenate([np.stack([a, ab + L, ae + L], 1), np.stack([ab + O, b, e], 1), np.stack([ab + O, e, ae + O], 1)]); sd = np.concatenate([ls, ~ls, ~ls]); m['f'] = np.concatenate([f[~mx], new]); fs = np.concatenate([k[~mx] == 3, sd]); mf = np.concatenate([mf[~mx], np.tile(mf[mx], 3)])
        on = np.concatenate([g, np.ones(nU, bool), np.zeros(nU, bool)])
    else: fs = k == 3; on = g
    m['col'] = m['col'].copy(); m['col'][on] = np.clip(np.asarray(mul(m['v'][on]) if callable(mul) else mul) ** 1.7 * m['shade'][on][:, None], 0, 1)
    if mat == 'hole': keep = ~fs; m['f'], mf = m['f'][keep], mf[keep]
    elif mat: mf[fs] = mat
    m['matf'] = mf
def refine(m, fn, res):
    """Split the long triangles that fn = 0 crosses, so that a painted edge on a flat board keeps its shape."""
    for _ in range(4):
        v, f = m['v'], m['f']; L = lambda i, j: np.linalg.norm(v[f[:, i]] - v[f[:, j]], axis=1); el = np.stack([L(0, 1), L(1, 2), L(2, 0)], 1); mids = [(v[f[:, i]] + v[f[:, j]]) / 2 for i, j in ((0, 1), (1, 2), (2, 0))]; g = np.stack([fn(v)[f[:, 0]], fn(v)[f[:, 1]], fn(v)[f[:, 2]], fn(v[f].mean(1)), *[fn(x) for x in mids]], 1) > 0; hot = g.any(1) & ~g.all(1) & (el.max(1) > res)
        if not hot.any(): return
        E = np.sort(np.stack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1), 2); key = E[..., 0] * len(v) + E[..., 1]; mk = np.unique(key[hot][el[hot] > res * .6]); sp = np.isin(key, mk); idx = np.searchsorted(mk, key); U = np.stack([mk // len(v), mk % len(v)], 1); nv = len(v)
        for k in ('v', 'n', 'w', 'col', 'uv', 'own', 'cav', 'shade'):
            x = m.get(k)
            if x is not None and np.ndim(x): m[k] = np.concatenate([x, (x[U[:, 0]] + x[U[:, 1]]) / 2])
        out = [f[~sp.any(1)]]; src = [np.nonzero(~sp.any(1))[0]]
        for r in range(3):
            a, b, e = f[:, r], f[:, (r + 1) % 3], f[:, (r + 2) % 3]; s0, s1, s2 = sp[:, r], sp[:, (r + 1) % 3], sp[:, (r + 2) % 3]; m0, m1, m2 = nv + idx[:, r], nv + idx[:, (r + 1) % 3], nv + idx[:, (r + 2) % 3]
            q = np.nonzero(s0 & ~s1 & ~s2)[0]; out += [np.stack([a, m0, e], 1)[q], np.stack([m0, b, e], 1)[q]]; src += [q, q]; q = np.nonzero(s0 & s1 & ~s2)[0]; out += [np.stack([m0, b, m1], 1)[q], np.stack([a, m0, m1], 1)[q], np.stack([a, m1, e], 1)[q]]; src += [q] * 3
            if r == 0: q = np.nonzero(s0 & s1 & s2)[0]; out += [np.stack(x, 1)[q] for x in ((a, m0, m2), (m0, b, m1), (m2, m1, e), (m0, m1, m2))]; src += [q] * 4
        src = np.concatenate(src); m['f'] = np.concatenate(out)
        if m['matf'] is not None: m['matf'] = np.asarray(m['matf'], object)[src]
class Over(Exception): pass
ADJ = [0, 0]
def fit(fn):
    """Build again with fewer triangles for the sculpted parts until the budget holds (painted edges add some)."""
    def g():
        ADJ[:] = [0, 0]
        for _ in range(4):
            try: return fn()
            except Over as e: ADJ[0] += e.args[0]; ADJ[1] += 1
    g.__name__ = fn.__name__; return g
class K(Creature):
    """Creature with paint(part, fn, colour, base colour, material) and occlusion by rays, so that raw cloth meshes get it too."""
    def __init__(s, *a, **k): super().__init__(*a, **k); s.cuts = []; s.ao = 0; s.dirt = .45; s.reach = .13; s.goal = s.tris; s.tris = max(1500, s.tris - ADJ[0]); s.soil = {}
    def mesh(s, v, f, w, mat, col, *a, **k): m = super().mesh(v, f, w, mat, col, *a, **k); m['t0'] = np.clip(m['col'], .004, 1) ** 1.7; return m
    def paint(s, part, fn, col, base=None, mat=None, res=None): s.cuts.append((part, fn, col if callable(col) else np.asarray(col, 'f8'), mat, res))
    def hole(s, part, fn, res=None): s.cuts.append((part, fn, np.ones(3) * .1, 'hole', res))
    def write(s):
        n = sum(len(m['f']) for m in s.meshes)
        if n > s.goal * 1.01 and ADJ[1] < 3 and s.tris > 1500: raise Over(int((n - s.goal) * 1.05))
        return super().write()
    def _docards(s):
        for m in s.meshes: m['shade'] = (m['col'] / m['t0']).mean(1)
        if getattr(s, 'turn', 0):                                # show a thing at an angle
            Q = rotm((0, 0, s.turn))
            for m in s.meshes: m['v'] = m['v'] @ Q.T; m['n'] = m['n'] @ Q.T
            for b in s.bones.values(): b['h'] = Q @ b['h']; b['t'] = Q @ b['t']
        for part, fn, mul, mat, res in s.cuts:
            for m in s.meshes:
                if m.get('part') == part:
                    if res: refine(m, fn, res)
                    cut(m, fn, mul, mat)
        for m in s.meshes:                                       # soft water stains, moth-grey and mud from below on all cloth
            if m['mat'] == 'cloth' and m.get('part') not in ('wire',): P = m['v']; h = s.height; a = np.clip(fbm(P, 3.2 / h ** .5, s.seed + 3, 3) * 1.5, 0, 1)[:, None]; b = np.clip(1 - P[:, 2] / (.20 * h) + .5 * noise(P, 5 / h ** .5, 9), 0, 1)[:, None]; m['col'] = m['col'] * (1 - .55 * a * V(.75, .9, 1.1)) * (1 - .6 * b)
        ms = [m for m in s.meshes if m['mat'] not in ('eye', 'glow')]; o = 0; vs = []; fs = []
        for m in ms: vs.append(m['v']); fs.append(m['f'] + o); o += len(m['v'])
        T = BVHTree.FromPolygons(np.concatenate(vs).tolist(), np.concatenate(fs).tolist()); R = s.reach * s.height; N = 14; i = np.arange(N) + .5; r = np.sqrt(i / N); ph = i * 2.39996; D = np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - i / N)], 1)
        for m in ms:
            n = m['n']; t = np.cross(n, V(.3, .2, .9)); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; b = np.cross(n, t); a = np.zeros(len(n)); O = m['v'] + n * R * .02
            for q in range(N):
                di = t * D[q, 0] + b * D[q, 1] + n * D[q, 2]
                for j in range(len(n)):
                    h = T.ray_cast(O[j], di[j], R)[3]
                    if h is not None: a[j] += 1 - h / R
            m['col'] = m['col'] * np.clip(1 - 1.15 * a / N, .10, 1)[:, None]
        super()._docards()

def human(c, *a, **k):
    """kit.human with the whole face (chin and lips too) held by the head bone."""
    old = dict(kit.RAD); kit.RAD.update(head=.17, chest=.07, clav=.04, neck=.075)
    try: return kit.human(c, *a, **k)
    finally: kit.RAD.clear(); kit.RAD.update(old)
def board(c, ce, h, bone='root', tint=CREAM, mat='paint', rot=(0, 0, 0), part='boards', wob=.004, bev=0):
    """Sawn board or panel with flat sides, slightly uneven corners (bev > 0 adds bevels): really straight edges for few triangles."""
    h = np.asarray(h, 'f8'); b = min(h) * 2 * bev; R = rotm(rot); g = c.rng; v = []; f = []; n = []
    jit = g.normal(0, wob, (2, 2, 2, 3)) * np.minimum(1, h * 4)
    P = lambda s, ax: V(*[s[i] * (h[i] - (0 if i == ax else b)) for i in range(3)]) + jit[tuple(int(q > 0) for q in s)]
    def face(pts, nn):
        k = len(v); v.extend(pts); n.extend([nn] * len(pts)); q = [(k, k + i, k + i + 1) for i in range(1, len(pts) - 1)]
        for a, b_, d in q: f.append((a, b_, d) if np.cross(v[b_] - v[a], v[d] - v[a]) @ nn > 0 else (a, d, b_))
    I = np.eye(3)
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        for s in (1, -1): face([P(I[ax] * s + I[u] * a + I[w] * d, ax) for a, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))], I[ax] * s)
        for a in (1, -1) if b else ():
            for d in (1, -1): face([P(I[u] * a + I[w] * d + I[ax] * e, q) for e, q in ((-1, u), (1, u), (1, w), (-1, w))], unit(I[u] * a + I[w] * d))
    for s in np.ndindex(2, 2, 2) if b else (): s = np.array(s) * 2. - 1; face([P(s, q) for q in range(3)], unit(s))
    m = c.mesh(np.array(v) @ R.T + np.asarray(ce), np.array(f), bone, mat, tint, n=np.array(n) @ R.T); m['part'] = part; m['own'] = np.ones(len(v)); return m
def ball(c, at, r, bone, tint, mat, rot=(0, 0, 0), n=(6, 10), part='ball'):
    """Smooth small ellipsoid as raw triangles: bulbs, painted eyes."""
    v, f = sphere(*n); r = np.ones(3) * r; Q = rotm(rot); k = v / r; m = c.mesh((v * r) @ Q.T + np.asarray(at), f, bone, mat, tint, n=(k / np.linalg.norm(k, axis=1)[:, None]) @ Q.T); m['part'] = part; m['own'] = np.ones(len(v)); return m
def spline(P, n):
    """Smooth curve through the points, n samples; also the position in control segments."""
    P = np.asarray(P, 'f8'); m = len(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1) + 1e-6)]; T = np.gradient(P, L, axis=0) if m > 2 else np.tile((P[1] - P[0]) / L[-1], (2, 1)); s = np.linspace(0, L[-1], n); k = np.clip(np.searchsorted(L, s, 'right') - 1, 0, m - 2); h = (L[k + 1] - L[k])[:, None]; t = ((s - L[k]) / h[:, 0])[:, None]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * P[k] + (t ** 3 - 2 * t ** 2 + t) * h * T[k] + (3 * t ** 2 - 2 * t ** 3) * P[k + 1] + (t ** 3 - t ** 2) * h * T[k + 1], k + t[:, 0]
def grid(c, P, bones, mat, pal, pat=None, part='cloth', closed=True, own=1., flip=False, keep=None, W=None):
    """Welded grid P (nv, nu, 3) -> mesh; pat(i column, j row) = index of the palette, sharp at the cell edges."""
    nv, nu = P.shape[:2]; i = np.arange(nu * nv).reshape(nv, nu); nx = np.roll(i, -1, 1) if closed else i[:, 1:]; a = i if closed else i[:, :-1]; A, B, C_, D = a[:-1].ravel(), nx[:-1].ravel(), nx[1:].ravel(), a[1:].ravel(); f = np.concatenate([np.stack([A, D, B], 1), np.stack([B, D, C_], 1)]); mu = nu if closed else nu - 1; jj, ii = np.meshgrid(np.arange(nv - 1), np.arange(mu), indexing='ij')
    if flip: f = f[:, ::-1]
    v = P.reshape(-1, 3); n = vnorm(v, f); pal = np.atleast_2d(np.asarray(pal, 'f8')); g = np.zeros(jj.size, int) if pat is None else np.asarray(pat(ii.ravel(), jj.ravel())) % len(pal); g = np.concatenate([g, g])
    if keep is not None: ok = keep(ii.ravel(), jj.ravel()); ok = np.concatenate([ok, ok]); f, g = f[ok], g[ok]
    q = f + g[:, None] * len(v); u, inv = np.unique(q, return_inverse=True); f = inv.reshape(-1, 3); o = u % len(v)
    w = bones if isinstance(bones, str) else W.reshape(len(v), 32)[o]; m = c.mesh(v[o], f, w, mat, pal[u // len(v)], n=n[o]); m['part'] = part; m['own'] = np.full(len(o), own); return m
def tube(c, pts, rad, bones, mat='cloth', pal=CREAM, pat=None, nu=26, nv=18, folds=6, depth=.09, creases=(), crease=.10, th=.03, inner=True, rag=0., part='cloth', ref=(1, 0, 0), close=(0, 0), grow=.7, disp=None, blend=.3, freq=9., wall=None):
    """Sewn cloth around a path: long hard folds that grow downward, creases at the joints, a real hem with thickness and a dark inside.
    rad = radius or (rx, ry) per point; creases = positions 0..1 with compression folds; bones = one per segment."""
    m = len(pts); R = np.array([(r, r) if np.ndim(r) == 0 else r for r in rad], 'f8'); S, sg = spline(np.c_[np.asarray(pts, 'f8'), R], nv); C, r = S[:, :3], np.maximum(S[:, 3:], .002); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; X = np.asarray(ref, 'f8') - (T @ np.asarray(ref, 'f8'))[:, None] * T; X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(X, T)
    a = np.arange(nu) * 2 * np.pi / nu; t = np.linspace(0, 1, nv); A, TT = np.meshgrid(a, t); sd = c.rng.random() * 9; Q = np.stack([np.cos(A) * 1.4, np.sin(A) * 1.4, TT * 2.2], -1); w1 = noise(Q, 1.3, sd); w2 = noise(Q, 3.1, sd + 3)
    rd = lambda x: 1 - 2 * np.abs(np.sin(x * .5)) ** .75
    D = depth * (1 - grow + grow * TT) * (rd(A * folds + sd + w1 * 5 + TT * 1.5) * .7 + w2 * .7)
    for cr in creases: e = np.exp(-((TT - cr) / .13) ** 2); D = D + crease * e * rd(TT * nv * .5 * math.pi * freq / 9 + 2.2 * np.sin(A + sd) + w1 * 4)
    if disp is not None: D = D + disp(A, TT)
    rr = np.ones_like(A) + D; P = C[:, None] + rr[..., None] * (np.cos(A)[..., None] * r[:, None, :1] * X[:, None] + np.sin(A)[..., None] * r[:, None, 1:] * Y[:, None])
    if rag: P = P + T[-1] * (rag * noise(np.stack([np.cos(A) * 2, np.sin(A) * 2, A * 0], -1), 2.3, sd) * TT ** 5)[..., None]
    rows = [P]; ks = [sg]; sh = [1 + np.clip(D * 2.2, -.45, .12)]
    if inner and not close[1]:
        for q, (z, s) in enumerate(((-.0, 1 - th / 2), (-1.2, 1 - th), (-3.5, .55))): j = max(0, nv - 1 + int(round(z))); ctr = C[j]; rows.append((ctr + (P[-1] - C[-1]) * s + (P[j] - P[-1] - ctr + C[-1]) * .5)[None]); ks.append(sg[-1:]); sh.append(np.full((1, nu), (.8, .25, .06)[q]))
    if close[1]: rows.append(np.repeat((C[-1] + T[-1] * r[-1].mean() * .25)[None, None], nu, 1)); ks.append(sg[-1:]); sh.append(np.ones((1, nu)))
    if close[0]: rows.insert(0, np.repeat((C[0] - T[0] * r[0].mean() * .25)[None, None], nu, 1)); ks.insert(0, sg[:1]); sh.insert(0, np.ones((1, nu)))
    P = np.concatenate(rows); k = np.concatenate(ks); sh = np.concatenate(sh); W = np.zeros((len(P), nu, 32), 'f4')
    if isinstance(bones, str): W[:, :, c.order.index(bones)] = 1
    else:
        for j, x in enumerate(k):
            i = min(int(x), m - 2); fr = x - i; b = c.order.index(bones[min(i, len(bones) - 1)]); q = 0; o = b
            if fr < blend and i > 0: o = c.order.index(bones[i - 1]); q = .5 - .5 * fr / blend
            elif fr > 1 - blend and i < m - 2: o = c.order.index(bones[min(i + 1, len(bones) - 1)]); q = .5 - .5 * (1 - fr) / blend
            W[j, :, b] += 1 - q; W[j, :, o] += q
    if wall: W = wall(P, W)
    me = grid(c, P, None, mat, pal, pat, part, W=W); z = sh.reshape(-1); vv = P.reshape(-1, 3); kd = {tuple(np.round(p, 5)): s for p, s in zip(vv, z)}; me['col'] = me['col'] * np.array([kd[tuple(np.round(p, 5))] for p in me['v']])[:, None]; return me
def wire(c, pts, r, bone, mat='metal', tint=(.4, .34, .28), n=None, nu=4): return tube(c, pts, [r] * len(pts), bone, mat, tint, nu=nu, nv=n or len(pts), depth=0, inner=False, part='wire')
def legW(c, J, z0, z1):
    """Weights of a skirt or jacket hem that follows the thighs a little."""
    def f(P, W):
        t = np.clip((z0 - P[..., 2]) / (z0 - z1), 0, 1)[..., None] * .55; L = np.clip(.5 + P[..., :1] / (.16 * J['u']), 0, 1); q = W * (1 - t); i, j = c.order.index('thigh.L'), c.order.index('thigh.R'); q[..., i] += (t * L)[..., 0]; q[..., j] += (t * (1 - L))[..., 0]; return q
    return f
def ruff(c, at, r0, r1, n, amp, bone, tint, up=(0, 0, 1), rows=6, sag=.12, part='ruff', mat='cloth', pal2=None, seed=0):
    """Pleated ruff: figure-eight folds round the neck, thin, with a torn edge."""
    nu = n * 5; a = np.arange(nu) * 2 * np.pi / nu; t = np.linspace(0, 1, rows); A, T = np.meshgrid(a, t); up = unit(up); X = unit(np.cross(V(0, 1, 0), up)); Y = np.cross(up, X); ph = A * n + noise(np.stack([np.cos(A), np.sin(A), A * 0], -1), 1.7, seed) * 1.2; am = 1 + .5 * noise(np.stack([np.cos(A), np.sin(A), A * 0 + 3], -1), 1.6, seed)
    r = r0 + (r1 - r0) * T * (1 + .12 * noise(np.stack([np.cos(A) * 4, np.sin(A) * 4, T * 0], -1), 2.4, seed) * T); B = A + .32 / n * np.sin(2 * ph) * T ** .6 * 2; z = amp * np.sin(ph) * T ** .55 * am - sag * r1 * T ** 2 * (1 + .6 * noise(np.stack([np.cos(A), np.sin(A), T * 0], -1), 1.2, seed + 2))
    P = np.asarray(at) + (np.cos(B) * r)[..., None] * X + (np.sin(B) * r)[..., None] * Y + z[..., None] * up; pal = [tint, np.array(tint) * .55 if pal2 is None else pal2]; m = grid(c, P, bone, mat, pal, lambda i, j: (j == rows - 2).astype(int), part); q = np.linalg.norm(m['v'] - at, axis=1) / r1; m['col'] = m['col'] * np.clip(.35 + .75 * q, 0, 1)[:, None]; return m
def face(c):
    """Local face coordinates in metres of a normal head: x left, y up from the eyes, z forward."""
    J = c.J; m = J['eyes'].mean(0); f = unit(J['fwd']); x = unit(J['eyes'][0] - J['eyes'][1]); x = x * np.sign(x[0]); u = unit(np.cross(f, x)); u = u * np.sign(u[2]); B = np.stack([x, u, f], 1)
    fn = lambda P: (P - m) @ B / J['es']; fn.inv = lambda *a: m + B @ (V(*a) * J['es']); fn.m = fn(J['mouth'][None])[0]; return fn
_FM = {}
def facemap(sex='male', sm=0):
    """Depth of a real human face (metres, 0 = eye plane) on a grid: relief for masks, balloons, carved heads. Returns z(x, y)."""
    if (sex, sm) not in _FM:
        z = np.load(f'{SRC}/human/base.npz'); v = z[sex + '_v'].astype('f8'); q = z[sex + '_f']; f = np.concatenate([q[:, [0, 1, 2]], q[q[:, 2] != q[:, 3]][:, [0, 2, 3]]]); e = z[sex + '_eyes'].mean(0); T = BVHTree.FromPolygons(v.tolist(), f.tolist()); X = np.linspace(-.09, .09, 61); Y = np.linspace(-.13, .12, 84); G = np.full((84, 61), -.12)
        for i, y in enumerate(Y):
            for j, x in enumerate(X):
                h = T.ray_cast((x, -.6, e[2] + y), (0, 1, 0), .6)[0]
                if h is not None: G[i, j] = max(-.12, e[1] - h[1])
        for ex in (-.033, .033): k = np.hypot(X[None] - ex, (Y[:, None]) * 1.5) < .013; G[k] = np.minimum(G[k], .008)
        for _ in range(sm): p = np.pad(G, 1, 'edge'); G = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * G) / 6
        _FM[sex, sm] = (X, Y, G)
    X, Y, G = _FM[sex, sm]
    def fn(x, y):
        a = np.clip((x - X[0]) / (X[1] - X[0]), 0, 59.999); b = np.clip((y - Y[0]) / (Y[1] - Y[0]), 0, 82.999); i, j = b.astype(int), a.astype(int); s, t = b - i, a - j; return (G[i, j] * (1 - t) + G[i, j + 1] * t) * (1 - s) + (G[i + 1, j] * (1 - t) + G[i + 1, j + 1] * t) * s
    return fn
def shoe(c, q, J, s, tint, L=1., w=1., mat='leather', sole=(.10, .09, .08)):
    u = J['u']; a, o = J['foot.' + s], J['toe.' + s]; di = unit((o - a) * V(1, 1, 0)); g = lambda y, z, x=0: V(a[0], a[1], 0) + di * y * u + V(-di[1], di[0], 0) * x * u + V(0, 0, z * u); b = 'foot.' + s; o_ = dict(mat=mat, tint=tint)
    q.cap(a + V(0, 0, .02 * u), g(.0, .045), .042 * u * w, .046 * u * w, b, k=.02 * u, **o_); q.chain([g(-.02, .042), g(.09 * L, .042), g(.17 * L, .036), g(.215 * L, .036)], np.array([.042, .042, .044 * w, .036 * w]) * u, b, k=.02 * u, d=('wrinkle', .006, 12), **o_); q.chain([g(-.035, .012), g(.08 * L, .010), g(.17 * L, .012), g(.23 * L, .016)], np.array([.042, .036, .046 * w, .036 * w]) * u * V(1, 1, 1, 1), b, mat=mat, tint=sole, k=.004)
    for i in range(3): p = g(.05 + .03 * i, .085 - .008 * i); q.cap(p + V(-.018, 0, 0) * u, p + V(.018, 0, .004) * u, .005 * u, bone=b, mat=mat, tint=sole, k=.002)
def button(q, at, r, bone, tint, mat, n=(0, -1, 0)): n = unit(n); q.cap(np.asarray(at) - n * r * .3, np.asarray(at) + n * r * .12, r, r * .8, bone, mat=mat, tint=tint, k=.002)
def chips(f, th, s=0, warp=None): return lambda P: fbm(P, f, s, 3) - th     # flaked spots: > 0 inside

# ---------- 1-5 ----------
@fit
def cracked_clown():
    c = K('carnival-cracked-clown', 3.1, 7000, seed=31, near='tilt'); J = biped(c, 3.02, arm=1.12, hunch=9, finger=1.25, spread=5, elbow=6, knee=2, head=1.12, neck=1.15, shoulder=.90, asym=.07); u = J['u']; suit = np.array((.58, .54, .45)); W = (.74, .71, .62); dk = np.array((.20, .24, .28))
    human(c, thin=.62, mat='porcelain', tint=W, tris=1450, keep=('head', 'neck', 'hand'), mouth=0, jaw=.35, eyetint=(.55, .45, .3)); F = face(c); my = -.070; nz = J['neck'][2]
    on = lambda g, lo=-.02: (lambda P: (lambda q: np.where((P[:, 2] > nz) & (q[:, 2] > lo), g(q, P), -1))(F(P)))
    c.paint('human', lambda P: nz - .3 - P[:, 2], (.60, .57, .49), None, 'cloth'); c.paint('human', on(lambda q, P: .030 - np.abs(q[:, 1] + .108 + .020) - .02 * noise(P, 12) - (q[:, 1] > -.09) * .05, -.2), (.60, .56, .47))
    c.paint('human', on(lambda q, P: .0150 - np.hypot((np.abs(q[:, 0]) - .033), (q[:, 1] - .001) * .85) + .003 * noise(P, 26)), (.22, .19, .20)); c.paint('human', on(lambda q, P: .0050 - np.abs(np.abs(q[:, 0]) - .0335) - .0050 * np.clip((np.abs(q[:, 1] - .004) - .012) / .032, 0, 9) + .001 * noise(P, 30)), (.10, .11, .14))
    c.paint('human', on(lambda q, P: .0085 + .003 * noise(P, 22) - np.abs(q[:, 1] - my - 9 * q[:, 0] ** 2 + .004) - .10 * np.clip(np.abs(q[:, 0]) - .040, 0, 1), 0), (.36, .10, .09)); c.paint('human', on(lambda q, P: .0014 - np.abs(q[:, 1] - my - 1.5 * q[:, 0] ** 2) - .1 * np.clip(np.abs(q[:, 0]) - .026, 0, 1), 0), (.09, .05, .05))
    c.paint('human', on(lambda q, P: .0165 + .003 * noise(P, 25) - np.sqrt(q[:, 0] ** 2 + (q[:, 1] + .040) ** 2 + ((q[:, 2] - .034) * .8) ** 2)), (.40, .13, .10)); c.paint('human', on(lambda q, P: np.where(q[:, 1] < .10, fbm(P, 6.5, 4, 3) - .50, -1)), (.47, .37, .30))
    n, ch, sp, hp = J['neck'], J['chest'], J['spine'], J['hips']; pal = [suit, dk]
    tube(c, [n + V(0, .01, .02), n + V(0, .01, -.05) * u, lerp(n, ch, .55), ch, sp, hp, hp - V(0, 0, .12) * u, hp - V(0, 0, .24) * u], [(.06 * u, .06 * u), (.15 * u, .10 * u), (.195 * u, .135 * u), (.20 * u, .145 * u), (.205 * u, .155 * u), (.225 * u, .17 * u), (.25 * u, .195 * u), (.265 * u, .215 * u)], ['chest', 'chest', 'chest', 'spine', 'hips', 'hips', 'hips'], pal=pal, pat=lambda i, j: (j == 14) * 1, nu=20, nv=16, folds=5, depth=.13, wall=legW(c, J, hp[2] - .02, hp[2] - .42), rag=.03)
    for s, x in (('L', 1), ('R', -1)):
        a, f, h, pm = J['arm.' + s], J['fore.' + s], J['hand.' + s], J['palm.' + s]; e = lerp(h, pm, .35 if x > 0 else .0)
        tube(c, [J['clav.' + s] + V(x * .05, .01, -.085) * u, a + V(0, 0, -.004) * u, lerp(a, f, .6), f, lerp(f, h, .55), e], np.array([.035, .078, .082, .080, .088, .108]) * u, ['clav.' + s, 'arm.' + s, 'arm.' + s, 'fore.' + s, 'fore.' + s], pal=pal, pat=lambda i, j: (j >= 12) * 1, nu=13, nv=15, folds=4, depth=.15, creases=(.32, .55, .85), crease=.13, rag=.03)
        t, k, o = J['thigh.' + s], J['shin.' + s], J['foot.' + s]
        tube(c, [t + V(x * .01, .0, .0) * u, lerp(t, k, .4), k, lerp(k, o, .5), o + V(0, -.01, .03) * u], [(.115 * u, .14 * u), .125 * u, .118 * u, .118 * u, .135 * u], ['thigh.' + s, 'thigh.' + s, 'shin.' + s, 'shin.' + s], pal=pal, pat=lambda i, j: (j >= 12) * 1, nu=15, nv=14, folds=5, depth=.17, creases=(.48, .88), crease=.10, rag=.05)
    q = c.part('bits', 'leather', .014, .55, k=.02)
    for s in 'LR': shoe(c, q, J, s, (.24, .15, .12), L=1.75, w=1.4)
    for z, y in ((.55, -.150), (.92, -.160), (1.32, -.186)): p = lerp(n, hp, z * .7); q.ell(p + V(0, y * u, 0), V(.031, .026, .031) * u, 'chest' if z < .9 else 'spine', mat='cloth', tint=dk * .7, k=.004, d=('lump', .012, 14))
    for k_, r1 in ((0, .205), (1, .16)): ruff(c, n + V(0, .005, .030 + .022 * k_) * u, .055 * u, r1 * u, 11, .036 * u, 'neck', (.62, .58, .49), up=(0, -.16, 1), pal2=dk, seed=2 + k_, rows=5)
    H = F.inv; at = []; di = []
    for x in (1, -1):
        for i in range(20): a = c.rng.uniform(-.045, .050); b = c.rng.uniform(-.085, -.045); at.append(H(x * (.066 + .006 * c.rng.random()), .025 + a, b - .015)); di.append(V(x * c.rng.uniform(.4, 1.1), c.rng.uniform(-.3, .9), c.rng.uniform(-.9, .5)))
    c.cards('card_hair', np.array(at), np.array(di), (.10, .19), 'head', (.33, .19, .11), 1.3, 2, .45); return c.finish()

def horse_head(c, w, q, T, L, o):
    """Carved lips, nostrils and long worn real teeth."""
    for x in (1, -1):
        q.ell(T(x * .055, .93, .02), V(.020, .030, .022) * L, 'head', carve=True, mat='black', k=.02 * L)
        for i in range(4): t = dict(bone='head', mat='bone', tint=(.74, .64, .44), k=.002); w.cap(T(x * (.012 + .021 * i), 1.0 - .018 * i * i, -.045), T(x * (.012 + .020 * i), 1.012 - .018 * i * i, -.105 - .006 * (i % 2)), .0125 * L, .010 * L, **t); w.cap(T(x * (.012 + .019 * i), .955 - .018 * i * i, -.225), T(x * (.012 + .019 * i), .975 - .018 * i * i, -.165), .0115 * L, .010 * L, **{**t, 'bone': 'jaw'})
@fit
def carousel_horse():
    c = K('carnival-carousel-horse', 2.8, 7000, seed=32); c.turn = 38; c.kind = 'thing'; c.J = {'n': 0}; c.bone('horse', (0, 0, 1.4), (0, 0, 1.9)); c.bone('neck', (0, -.52, 1.52), (0, -.72, 1.95), 'horse'); hd = V(0, -.80, 2.06); no = V(0, -1.30, 1.72); c.bone('head', hd, no, 'neck'); c.bone('jaw', hd + V(0, -.1, -.1), no, 'head'); pc = (.66, .61, .50); q = c.part('body', 'paint', .0125, 1., k=.07); o = dict(tint=pc)
    q.cap((0, -.40, 1.42), (0, .10, 1.38), .27, .225, 'horse', flat=.78, **o); q.cap((0, .10, 1.38), (0, .46, 1.45), .215, .245, 'horse', flat=.85, **o); q.cap((0, -.46, 1.50), (0, -.60, 1.66), .23, .17, 'neck', flat=.72, **o); q.chain([V(0, -.52, 1.62), V(0, -.66, 1.84), V(0, -.78, 2.04)], [.185, .135, .105], 'neck', flat=.62, **o); q.ell((0, -.63, 1.44), (.17, .13, .17), 'horse', **o)
    T = beasthead(c, 'horse', hd, no, q, mat='paint', tint=pc, ears=.75, eyes=None, gape=11); L = c.J['skL']; q.cap(T(0, .25, -.10), T(0, .88, -.235), .075 * L, .055 * L, 'jaw', k=.02 * L, **o); q.cap(T(0, .55, -.10), T(0, 1.0, -.135), .03 * L, .042 * L, 'head', carve=True, mat='black', k=.01); horse_head(c, c.part('teeth', 'bone', .006, .10, k=.004), q, T, L, o)
    for x in (1, -1): ball(c, T(x * .088, .33, .062), V(.024, .034, .030) * L, 'head', (.62, .57, .45), 'paint'); ball(c, T(x * .103, .335, .060), V(.012, .022, .021) * L, 'head', (.04, .03, .03), 'paint'); q.chain([T(x * .070, .26, .10), T(x * .102, .32, .112), T(x * .080, .41, .085)], [.012 * L, .016 * L, .010 * L], 'head', k=.012, **o)
    leg = lambda P, r, b='horse': q.chain([V(*p) for p in P], r, b, k=.03, **o); hoof = lambda p, d: q.cap(V(*p), V(*p) + unit(V(*d)) * .10, .046, .062, 'horse', tint=(.16, .13, .11), k=.006)
    leg([(.14, -.46, 1.34), (.16, -.80, 1.22), (.16, -.86, .92), (.16, -.74, .74)], [.125, .062, .048, .038]); hoof((.16, -.73, .73), (0, .5, -1)); leg([(-.14, -.44, 1.34), (-.16, -.70, 1.06), (-.16, -.56, .82), (-.16, -.38, .76)], [.125, .062, .045, .036]); hoof((-.16, -.37, .755), (0, 1, -.35))
    leg([(.14, .42, 1.40), (.16, .40, 1.06), (.16, .72, .88), (.16, .84, .64)], [.17, .085, .048, .036]); hoof((.16, .845, .63), (0, .45, -1)); leg([(-.14, .44, 1.40), (-.16, .52, 1.06), (-.16, .88, .96), (-.16, 1.06, .78)], [.17, .085, .048, .036]); hoof((-.16, 1.065, .775), (0, .75, -1))
    m = dict(tint=(.30, .16, .10), k=.012)
    for i in range(9):
        t = i / 8; a = lerp((0, -.80, 2.17), (0, -.50, 1.72), t) + V(0, .06 * math.sin(t * 3), 0)
        for x in ((1, -1) if i % 2 == 0 else (1,)): sw = .10 + .03 * (i % 3); q.chain([a + V(0, .02, .02), a + V(x * .075, .07, .0), a + V(x * .125, .11, -.09), a + V(x * .115, .06, -.10 - sw), a + V(x * .125, .10, -.17 - sw)], [.036, .042, .036, .026, .006], 'neck' if t > .15 else 'head', **m)
    q.chain([T(0, .05, .14), T(.03, .22, .15), T(-.01, .36, .11)], [.05, .04, .008], 'head', **m)
    for x in (-.05, .0, .05): q.chain([(0, .66, 1.54), (x, .84, 1.50), (x * 1.6, .90, 1.24), (x * .8, .98, .98 - x), (x * 2, .92, .86)], [.04, .056, .058, .040, .006], 'horse', **m)
    red, gd = (.38, .12, .10), (.50, .38, .16); q.ell((0, .02, 1.625), (.20, .27, .055), 'horse', tint=red, k=.01); q.ell((0, .27, 1.70), (.155, .05, .10), 'horse', tint=red, k=.03); q.ell((0, -.21, 1.69), (.075, .045, .08), 'horse', tint=gd, k=.02)
    c.paint('body', lambda P: np.where((np.abs(P[:, 1] - .04) < .40) & (P[:, 2] < 1.70), .012 - np.abs(np.hypot((P[:, 1] - .04) / .9, (P[:, 2] - 1.70)) - .36), -1), gd, pc); c.paint('body', lambda P: np.where((P[:, 2] < 1.60), .346 - np.hypot((P[:, 1] - .04) / .9, (P[:, 2] - 1.70)), -1), (.18, .27, .29), pc)
    for x in (1, -1):
        q.chain([T(x * .10, .16, .10), T(x * .122, .25, -.02), T(x * .092, .72, -.05), T(0, .74, .09)], [.013] * 4, 'head', tint=gd, k=.003); q.ell(T(x * .097, .73, -.06), .024, 'head', tint=gd, k=.003); q.chain([(x * .20, -.36, 1.62), (x * .23, -.55, 1.52), (0, -.80, 1.42)], [.020, .022, .022], 'horse', tint=red, k=.004)
        for i in range(3): p = lerp((x * .225, -.46, 1.55), (x * .10, -.74, 1.43), i / 2); q.ell(p, .034, 'horse', tint=gd, k=.004)
    c.paint('body', lambda P: np.where(P[:, 1] > -1.18, fbm(P, 3.4, 7, 4) - .40 - .10 * (P[:, 2] > 1.9), -1), (.46, .37, .28), pc, 'wood')
    a = lambda A, T_: .20 * np.sin(A * 2 - T_ * 60); tube(c, [(0, .0, -.05), (0, .0, 1.4), (0, 0, 2.85)], [.042] * 3, 'root', 'metal', (.60, .47, .24), nu=9, nv=58, depth=0, disp=a, inner=False, part='pole', close=(0, 1)); b = c.part('base', 'wood', .02, .10, k=.004); b.box((0, 0, .03), (.42, .42, .035), .01, tint=(.40, .34, .27)); b.box((0, 0, .09), (.13, .13, .03), .01, tint=(.3, .25, .2))
    an = lambda k: lambda p: {'horse': ((1.2 * S_(p), 0, 0), (0, 0, .05 * S_(p) + .06 * k * hold(p))), 'neck': (0, 0, 9 * k * hold(p)), 'head': (0, 0, 26 * k * hold(p) + 1.5 * twitch(p, .6)), 'jaw': (3 * rise(p) + 9 * k * hold(p), 0, 0)}
    c.anim('idle', 6, an(0), False); c.anim('near', 5, an(1), False); return c.finish()

@fit
def slack_puppet():
    c = K('carnival-slack-puppet', 2.7, 7000, seed=33, near='rise'); J = biped(c, 2.62, arm=1.10, hunch=24, spread=16, elbow=22, knee=16, head=1.30, neck=.9, shoulder=.92, finger=1.1, asym=.12); u = J['u']; w = (.58, .47, .35); q = c.part('wood', 'wood', .0105, 1.25, k=.012); o = dict(tint=w); jt = dict(tint=(.36, .28, .21), k=.004)
    n, ch, sp, hp = J['neck'], J['chest'], J['spine'], J['hips']; h = lerp(J['head'], J['top'], .52); S = u * 1.30
    PW = (.66, .56, .44); human(c, thin=.8, mat='porcelain', tint=PW, tris=1500, keep=('head',), face='normal', headscale=1.0, jaw=.1, eyetint=(.5, .45, .35)); F = face(c); my = -.069; X = lambda x, y, z: F.inv(x, z - .02, -.07 - y); on = lambda g, lo=-.02: (lambda P: (lambda q: np.where(q[:, 2] > lo, g(q, P), -1))(F(P)))
    c.paint('human', lambda P: (lambda q: np.maximum(q[:, 1] - .062 + 1.2 * np.abs(np.abs(q[:, 0]) - .03) * .4 + .003 * noise(P, 18), np.where(q[:, 2] < -.075, q[:, 1] + .035, -1)))(F(P)), (.15, .11, .09)); c.paint('human', on(lambda q, P: .0055 - np.abs(q[:, 1] - my) - .10 * np.clip(np.abs(q[:, 0]) - .018, 0, 1), 0), (.38, .13, .11)); c.paint('human', on(lambda q, P: .0014 - np.abs(q[:, 1] - my) - .1 * np.clip(np.abs(q[:, 0]) - .026, 0, 1), 0), (.05, .03, .03))
    c.paint('human', on(lambda q, P: np.where(q[:, 1] < my + .001, .0014 - np.abs(np.abs(q[:, 0]) - .027), -1)), (.05, .03, .03)); c.paint('human', on(lambda q, P: .013 - np.hypot(np.abs(q[:, 0]) - .046, q[:, 1] + .036)), (.50, .27, .21)); c.paint('human', on(lambda q, P: .0026 - np.abs(q[:, 1] - .024 + 10 * (np.abs(q[:, 0]) - .036) ** 2) - (np.abs(np.abs(q[:, 0]) - .034) > .018)), (.12, .09, .08)); c.paint('human', on(lambda q, P: fbm(P, 7, 5, 3) - .52, -.2), (.38, .29, .21))
    q.cap(n - V(0, 0, .02), J['head'] + V(0, -.01, .02), .034 * u, .032 * u, 'neck', **jt)
    for s, x in (('L', 1), ('R', -1)):
        a, f, ha, pm = J['arm.' + s], J['fore.' + s], J['hand.' + s], J['palm.' + s]; t, k, fo = J['thigh.' + s], J['shin.' + s], J['foot.' + s]
        for p, r, b in ((f, .036, 'fore.'), (ha, .025, 'hand.'), (k, .046, 'shin.'), (fo + V(0, 0, .02), .034, 'foot.')): q.ell(p, r * u, b + s, **jt); q.cap(p - V(.062 * u, 0, 0), p + V(.062 * u, 0, 0), .009 * u, bone=b + s, mat='metal', tint=(.35, .3, .25), k=.002)
        q.cap(lerp(f, ha, .17), lerp(f, ha, .86), .040 * u, .027 * u, 'fore.' + s, **o); q.cap(lerp(k, fo, .13), lerp(k, fo, .85), .052 * u, .034 * u, 'shin.' + s, **o); q.ell(lerp(k, fo, .3) + V(0, .02 * u, 0), V(.045, .05, .09) * u, 'shin.' + s, **o)
        q.ell(lerp(ha, pm, .7), V(.022, .040, .045) * u, 'hand.' + s, **o)
        for i in range(5): b, tt = J[f'f{i}.{s}'], J[f't{i}.{s}']; q.cap(lerp(pm, b, .5), b, .013 * u, .012 * u, 'hand.' + s, **o); q.cap(lerp(b, tt, .12), tt, .0125 * u, .008 * u, f'f{i}.{s}', tint=w, k=.002)
        shoe(c, q, J, s, (.14, .10, .09), L=1.0, w=.95, mat='wood')
    vest, sh_, br = (.30, .13, .12), (.55, .50, .41), (.20, .21, .20)
    tube(c, [n + V(0, 0, .015) * u, n - V(0, 0, .05) * u, lerp(n, ch, .6), ch, sp, hp + V(0, 0, .02) * u], [.05 * u, (.155 * u, .085 * u), (.165 * u, .105 * u), (.145 * u, .10 * u), (.135 * u, .10 * u), (.15 * u, .115 * u)], ['chest', 'chest', 'chest', 'spine', 'hips'], pal=[vest, sh_, (.40, .31, .15)], pat=lambda i, j: np.where(np.isin(i, (20, 21, 22)), 1, np.where((i == 19) | (i == 23), 2, 0)), nu=28, nv=16, folds=7, depth=.06, creases=(.7,), crease=.05, rag=.06)
    for s, x in (('L', 1), ('R', -1)):
        a, f, ha = J['arm.' + s], J['fore.' + s], J['hand.' + s]; t, k = J['thigh.' + s], J['shin.' + s]
        tube(c, [J['clav.' + s] + V(x * .05, 0, -.07) * u, a, lerp(a, f, .55), lerp(a, f, .93)], np.array([.035, .066, .064, .070]) * u, ['clav.' + s, 'arm.' + s, 'arm.' + s], pal=sh_, nu=18, nv=11, folds=5, depth=.12, creases=(.3,), crease=.10, rag=.05); tube(c, [t + V(0, 0, .07) * u, lerp(t, k, .5), lerp(t, k, .96)], [(.085 * u, .11 * u), .085 * u, .082 * u], 'thigh.' + s, pal=br, nu=18, nv=11, folds=5, depth=.12, creases=(.25, .8), crease=.07, rag=.07)
    for i in range(4): button(q, lerp(n, hp, .28 + .2 * i) + V(.035 * u, -.112 * u, 0), .010 * u, 'chest' if i < 2 else 'spine', (.5, .4, .2), 'metal')
    top = 3.75
    for p, b, dx in ((J['hand.L'], 'hand.L', .10), (J['hand.R'], 'hand.R', -.06), (J['shin.L'] + V(0, -.05, .05), 'shin.L', .06), (J['shin.R'] + V(0, -.05, .05), 'shin.R', -.10), (X(.068, 0, .05), 'head', .05), (X(-.068, 0, .05), 'head', -.05), (J['arm.L'], 'clav.L', .02), (J['arm.R'], 'clav.R', -.02)): wire(c, [p, lerp(p, (dx, 0, top), .5) + V(0, .015, 0), (dx, 0, top)], .0055, b, 'cloth', (.52, .48, .40), n=3, nu=3)
    q.cap((-.24, 0, top), (.24, .02, top + .02), .022, bone='root', tint=(.22, .17, .13), k=.003); q.cap((0, -.2, top + .01), (.01, .22, top), .022, bone='root', tint=(.22, .17, .13), k=.003)
    dang = lambda p: {'arm.L': (-14 + 5 * S_(p), 0, 0), 'fore.L': (-10 + 9 * S_(p, 1, .2), 0, 5 * S_(p)), 'fore.R': (6 * S_(p, 1, .5), 0, 0), 'hand.L': (14 + 12 * S_(p, 1, .35), 0, 0), 'hand.R': (18 + 9 * S_(p, 1, .7), 0, 0), 'head': (4 * S_(p, 1, .1), 0, 0), 'hips': ((0, 0, 3 * S_(p)), (0, 0, .02 * S_(p, 2))), 'thigh.L': (-7 + 4 * S_(p, 1, .3), 0, 0), 'shin.L': (12 + 5 * S_(p, 1, .5), 0, 0)}
    for a, sec in (('idle', 6), ('move', 1.9), ('near', 5)): c.anim(a, sec, dang)
    return c.finish()

def balloon(c, at, r, bone, tint, sd, press=.0, dirn=(0, -1, 0), nu=30, nv=26, mat='rubber', sex='male', dense=.0):
    """Half empty balloon: wrinkles run to the knot; a face presses against the skin from inside."""
    th = np.linspace(.02, np.pi - .02, nv); ph = np.arange(nu) * 2 * np.pi / nu; ph = math.atan2(dirn[1], dirn[0]) + ph - dense * np.sin(ph); TH, PH = np.meshgrid(th, ph, indexing='ij'); d = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], -1); low = np.clip((TH - 1.5) / 1.6, 0, 1); q = noise(d, 1.6, sd); R = 1 + .07 * q + .055 * low * (1 - 2 * np.abs(np.sin(PH * 5.5 + 3 * noise(d, 2, sd)))) ** 1 + .03 * noise(d * V(1, 1, .4), 5, sd) ; P = d * R[..., None] * V(r, r, r * 1.12); P[..., 2] -= low ** 2.5 * r * .30
    if press:
        f = unit(V(*dirn)); x = unit(np.cross(V(0, 0, 1), -f)); u = unit(np.cross(f, x)); u = u * np.sign(u[2]); x = -np.cross(f, u) if 0 else x; m = facemap(sex, 2); s = r * press / .115; a, b, z = P @ x / s, P @ u / s, P @ f / s; fz = m(a * .98, b - .025) + r / s - .012; k = np.clip(1.25 - np.hypot(a / .068, (b + .005) / .10), 0, 1); k = k * k * (3 - 2 * k) * (P @ f > 0); nz = z + np.clip((fz - z) * 1.25 + .012, -.03, .07) * k; P = P + ((nz - z) * s)[..., None] * f
    W = np.zeros((nv, nu, 32), 'f4'); W[..., c.order.index(bone)] = 1; g = grid(c, P + at, None, mat, tint, None, 'balloon', W=W, flip=False); kn = at + V(0, 0, P[-1, 0, 2]); return kn
@fit
def balloon_cluster():
    c = K('carnival-balloon-cluster', 2.8, 7000, seed=34); c.kind = 'float'; c.J = {'n': 0}; c.dirt = .6; g = c.rng; knot = V(0, .0, .62); c.bone('all', knot, (0, 0, 2)); A = [(.02, -.34, 2.12, .37, 1., (.42, .39, .36), (0.05, -1, .0)), (-.52, -.14, 2.02, .31, .95, (.42, .33, .31), (-.35, -1, .05)), (.55, -.12, 2.26, .32, .95, (.40, .41, .38), (.35, -1, -.05)), (-.20, .10, 2.52, .30, .9, (.45, .39, .30), (-.1, -1, -.1)), (.26, -.30, 1.60, .25, .95, (.38, .30, .29), (.25, -1, .1)), (-.36, -.30, 1.47, .20, 0, (.36, .37, .37), (0, -1, 0)), (.10, .30, 2.1, .33, 0, (.36, .32, .29), (0, -1, 0)), (.58, .16, 1.72, .22, 0, (.42, .36, .32), (0, -1, 0)), (-.62, .2, 2.42, .2, 0, (.33, .24, .23), (0, -1, 0))]; B = []
    for i, (x, y, z, r, p, t, d) in enumerate(A):
        b = c.bone(f'k{i}', lerp(knot, (x, y, z), .25), (x, y, z), 'all'); B.append(b); n = 20 if p else 10; k = balloon(c, V(x, y, z), r, b, t, i * 1.7 + 1, p, d, n, 21 if p else 10, sex='female' if i % 2 else 'male', dense=.6 if p else 0); tube(c, [k + V(0, 0, .03), k + V(0, 0, -.015), k + V(.005, 0, -.045)], [.028, .012, .030], b, 'rubber', np.array(t) * .7, nu=8, nv=5, depth=0, part='knot', inner=False); m = lerp(k, knot, .5) + V(.05 * g.normal(), .04 * g.normal(), -.05); wire(c, [k + V(0, 0, -.01), m, knot + V(.02 * g.normal(), .02, 0)], .006, b, 'cloth', (.42, .38, .32), n=5, nu=3)
    for i in range(6): e = V(g.normal(0, .10), g.normal(0, .10), g.uniform(.03, .3)); wire(c, [knot, lerp(knot, e, .5) + V(g.normal(0, .06), g.normal(0, .06), 0), e], .006, 'all', 'cloth', (.40, .36, .30), n=6, nu=3)
    q = c.part('limp', 'rubber', .010, .12, k=.02); q.chain([knot + V(.03, -.02, 0), knot + V(.09, -.06, -.14), knot + V(.08, -.05, -.32)], [.014, .03, .045], 'all', tint=(.36, .2, .18), d=('wrinkle', .012, 12)); q.chain([knot, knot + V(-.05, -.05, -.18), knot + V(-.03, -.05, -.42)], [.012, .024, .038], 'all', tint=(.3, .32, .33), d=('wrinkle', .012, 12)); q.ell(knot, .032, 'all', mat='cloth', tint=(.4, .36, .3))
    an = lambda k: lambda p: {'all': ((2 * S_(p), 2.5 * S_(p, 1, .25), 5 * S_(p, 1, .1)), (0, 0, .04 * S_(p))), **{b: ((3 * S_(p, 1, i * .13) + 5 * k * hold(p, .3, .8) * (i < 5), 3 * S_(p, 2, i * .19), 6 * S_(p, 1, i * .31) * (1 - k)), (0, -.05 * k * hold(p) * (i < 5), .015 * S_(p, 2, i * .2))) for i, b in enumerate(B)}}
    c.anim('idle', 6, an(0), False); c.anim('near', 5, an(1), False); return c.finish()

@fit
def popcorn_cart():
    c = K('carnival-popcorn-cart', 2.8, 7000, seed=35); c.turn = 14; c.kind = 'thing'; c.J = {'n': 0}; c.bone('cart', (0, 0, .6), (0, 0, 2.4)); c.bone('mass', (0, 0, 1.3), (0, 0, 1.8), 'cart'); c.dirt = .65; red = (.44, .13, .10); cr = (.62, .55, .41); q = c.part('cart', 'paint', .0115, 1.3, k=.004); b = 'cart'; dk = (.17, .13, .11)
    board(c, (0, 0, .82), (.60, .44, .30), b, tint=red); board(c, (0, 0, 1.135), (.66, .50, .028), b, tint=cr); board(c, (0, 0, .515), (.63, .47, .022), b, tint=dk)
    for x in (-.40, 0, .40): board(c, (x, -.448, .82), (.165, .012, .22), b, tint=cr); board(c, (x, -.458, .82), (.135, .012, .19), b, tint=red)
    for x in (1, -1): board(c, (x * .608, 0, .82), (.012, .36, .22), b, tint=cr); board(c, (x * .616, 0, .82), (.012, .33, .19), b, tint=red)
    for x in (1, -1):
        for y in (1, -1): board(c, (x * .575, y * .415, 1.62), (.024, .024, .50), b, tint=dk); q.ell((x * .575, y * .415, 1.17), (.042, .042, .02), b, tint=(.45, .34, .15))
    for z in (1.18, 2.10):
        for y in (1, -1): board(c, (0, y * .415, z), (.60, .022, .025), b, tint=dk)
        for x in (1, -1): board(c, (x * .575, 0, z), (.022, .42, .025), b, tint=dk)
    board(c, (0, 0, 2.15), (.68, .52, .025), b, tint=cr); board(c, (.03, -.416, 1.62), (.012, .012, .46), b, tint=dk)
    for i, h in enumerate((1, 1, 1, 1, 1, 1, 0, 1, 1)): h and ball(c, (-.56 + .14 * i, -.545, 2.15), .026, b, (.40, .23, .08) if i in (2, 7) else (.50, .42, .28), 'glow' if i in (2, 7) else 'paint', n=(4, 7))
    # wheels: big spoked wheel left and right, one spoke missing, leg in front
    for x in (1, -1):
        ce = V(x * .70, .10, .46); pts = [ce + V(0, math.cos(a) * .43, math.sin(a) * .43) for a in np.linspace(0, 6.283, 19)]; q.chain(pts, [.030] * 19, b, tint=dk); q.cap(ce - V(.06, 0, 0), ce + V(.06, 0, 0), .065, .055, b, tint=(.42, .32, .14))
        for i in range(10):
            if (i, x) in ((3, 1), (7, -1), (8, -1)): continue
            a = i * .6283 + .2; q.cap(ce, ce + V(0, math.cos(a), math.sin(a)) * .42, .020, .013, b, tint=red)
    q.cap((-.72, .10, .46), (.72, .10, .46), .025, bone=b, tint=dk)
    for x in (.45, -.45): board(c, (x, -.36, .26), (.028, .028, .27), b, tint=dk)
    q.chain([V(-.60, .1, 1.12), V(-.98, .1, 1.16), V(-1.0, -.28, 1.16), V(-.60, -.28, 1.12)], [.020] * 4, b, tint=(.42, .32, .15))
    c.paint('cart', lambda P: np.where(P[:, 2] < 1.3, fbm(P, 2.7, 5, 3) - .42, -1), (.42, .33, .27), red, 'metal')
    c.paint('boards', lambda P: np.where(P[:, 2] < 1.16, fbm(P, 2.9, 5, 3) - .40 + .3 * np.clip(.62 - P[:, 2], 0, 1), -1), (.42, .33, .27), red, 'metal', .9)
    # inside: a dark breathing mass, kettle, many small eyes
    m = c.part('mass', 'paint', .022, .45, k=.10); g = c.rng; o = dict(tint=(.10, .085, .075)); m.box((0, .10, 1.62), (.53, .28, .44), .02, 'cart', **o)
    for i in range(12): m.ell((g.uniform(-.40, .40), -.20 + g.uniform(-.05, .05), 1.28 + .055 * i), V(.17, .13, .13) * g.uniform(.8, 1.2), 'mass', d=('lump', .03, 7), **o)
    ey = [(-.30, 1.50), (-.22, 1.43), (-.10, 1.62), (-.02, 1.57), (.05, 1.66), (.17, 1.48), (.25, 1.55), (.36, 1.42), (-.37, 1.72), (-.28, 1.78), (.24, 1.80), (.31, 1.74), (.02, 1.40), (.10, 1.36), (-.12, 1.84), (.40, 1.63)]
    for i, (x, z) in enumerate(ey): c.eye((x, -.335 - .03 * math.cos(x * 4) , z), .017 + .012 * ((i * 7) % 5) / 4, 'mass', (.85, .75, .5))
    # greasy panes: glass left at the edges, wiped or broken in the middle; heap of old corn below
    def pane(P0, U, W_, sd, op):
        nu = 9; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, 12)); P = V(*P0) + u[..., None] * V(*U) + v[..., None] * V(*W_); grid(c, P, b, 'paint', (.13, .12, .095), None, f'g{sd}', closed=False, flip=True)
    pn = lambda cx, w, op, sd: lambda P: np.minimum(w - np.abs(P[:, 0] - cx), .44 - np.abs(P[:, 2] - 1.64)) - op + .20 * noise(P, 2.6, sd) + .06 * noise(P, 8, sd)
    c.hole('g1', pn(-.265, .285, .09, 1), .10); c.hole('g4', pn(.295, .255, .11, 4), .10)
    pane((-.55, -.418, 1.2), (.57, 0, 0), (0, 0, .88), 1, .10); pane((.04, -.418, 1.2), (.51, 0, 0), (0, 0, .88), 4, .16); pane((.578, -.40, 1.2), (0, .8, 0), (0, 0, .88), 6, .6); pane((-.578, .40, 1.2), (0, -.8, 0), (0, 0, .88), 7, .14)
    k = c.part('corn', 'cloth', .014, .25, k=.01)
    for i in range(60): x = g.uniform(-.5, .5); k.ell((x, -.37 + g.uniform(-.02, .03), 1.21 + abs(g.normal(0, .035)) + .05 * math.sin(x * 5) ** 2), .026, 'cart', tint=np.array((.50, .42, .26)) * g.uniform(.6, 1.1))
    # striped canvas roof
    def roof(sgn):
        nu = 41; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, 9)); X = -.86 + 1.72 * u; y = -.70 * v; z = 2.74 - .36 * v ** 1.3 - .05 * np.sin(np.pi * u) * np.sin(np.pi * v) + .03 * noise(np.stack([u * 4, v * 3, u * 0 + sgn], -1), 1.5, 3); vl = v >= .99; z = np.where(vl, 2.74 - .36 - .17 + .05 * np.abs(np.cos(u * np.pi * 10)) ** 1.0, z); y = np.where(vl, -.71, y); z = z + (v > .85) * .02 * noise(np.stack([u * 9, v, u * 0], -1), 2, 8); P = np.stack([X, y * sgn, z], -1); st = lambda i, j: (i // 4) % 2
        grid(c, P, b, 'cloth', [cr, (.40, .14, .12), np.array(cr) * .6, (.24, .10, .09)], st, 'roof', closed=False, flip=sgn < 0)
    c.hole('roof', lambda P: np.where(P[:, 1] < -.05, np.maximum(.13 - np.hypot(P[:, 0] - .36, (P[:, 1] + .52) * .6) + .07 * noise(P, 9), .05 - np.hypot((P[:, 0] + .5) * .5, P[:, 1] + .3) + .05 * noise(P, 11, 2)), -1), .10); roof(1); roof(-1); q.cap((-.86, 0, 2.735), (.86, 0, 2.735), .018, bone=b, tint=dk)
    for x in (.62, -.62): board(c, (x, 0, 2.45), (.018, .018, .30), b, tint=dk)
    an = lambda k: lambda p: {'cart': (0, .5 * twitch(p, .3) - .4 * twitch(p, .36), 0), 'mass': ((2 * S_(p), 3 * S_(p, 1, .2), 0), (.05 * S_(p, 1, .3) * (1 - k), -.02 * rise(p) - .05 * k * hold(p), .03 * S_(p, 2)))}
    c.anim('idle', 5, an(0), False); c.anim('near', 4, an(1), False); return c.finish()

# ---------- 6-10 ----------
def glove(c, q, wr, di, side, bones, tint, s=1., curl=.5, spread=1., foot=True, k=.012):
    """Stuffed old glove: palm, five fat fingers, three sewn lines on the back, rolled cuff. di = where the hand points, side = across the palm; with foot the fingertips stand on the ground."""
    di = unit(di); side = unit(side - di * (side @ di)); up = np.cross(side, di); up = up * (1 if up[2] > 0 else -1); o = dict(tint=tint, k=k, d=('wrinkle', .006, 13)); pm = wr + di * .085 * s; hb, fb = bones
    q.ell(pm, .068 * s, hb, **o); q.cap(wr, pm + di * .03 * s, .040 * s, .062 * s, hb, **o)
    for x in (-.030, 0, .030): q.cap(pm + side * x * s + up * .062 * s - di * .035 * s, pm + side * x * 1.2 * s + up * .056 * s + di * .045 * s, .0065 * s, bone=hb, tint=(.12, .11, .11), k=.002)
    q.ell(wr - di * .012 * s, .052 * s, hb, tint=np.array(tint) * .8, k=.004)
    for i in range(5):
        a = (i - 1.7) * .36 * spread if i < 4 else -1.35 * spread; f = unit(di * math.cos(a) + side * math.sin(a)); L = (.145, .17, .162, .132, .115)[i] * s; b = pm + f * .055 * s; m = b + f * L * .6 + up * .03 * s * curl; e = b + f * L * (1.05 - .25 * curl) + V(0, 0, 0)
        if foot: e[2] = .016 * s; m[2] = max(m[2], b[2] * .75)
        else: e = e - up * .06 * s * curl
        q.chain([b, m, e], np.array([.027, .025, .021]) * s, fb, **{**o, 'k': .008 * s, 'd': ('wrinkle', .003, 22)})
@fit
def glove_crawler():
    c = K('carnival-glove-crawler', 1.0, 7000, seed=36); c.kind = 'spider'; c.dirt = .6; g = c.rng; W = (.70, .67, .58); ce = V(0, 0, .60); c.bone('chest', ce, ce + V(0, -.2, 0)); c.bone('hips', ce + V(0, .18, .04), ce + V(0, .5, .1), 'chest'); c.bone('head', ce + V(0, -.16, .02), ce + V(0, -.4, .02), 'chest'); c.J = {'H': .75, 'step': .9, 'n': 4, 'chest': ce}; q = c.part('body', 'cloth', .0085, 1., k=.03)
    q.ell(ce, (.19, .24, .15), 'chest', tint=W, d=('fold', .012, 7)); q.ell(ce + V(.01, .30, .07), (.20, .25, .19), 'hips', tint=W, d=('fold', .014, 6)); q.chain([ce + V(-.02, .10, .12), ce + V(0, .15, 0), ce + V(.02, .10, -.10)], [.05] * 3, 'chest', tint=np.array(W) * .7)
    # head: two gloves knotted at the wrist, the fingers hang like feelers and jaws
    glove(c, q, ce + V(.06, -.14, .06), V(.15, -1, .10), V(1, 0, 0), ('head', 'head'), W, 1.05, .9, .8, False); glove(c, q, ce + V(-.07, -.13, .0), V(-.25, -1, -.45), V(1, .1, 0), ('head', 'head'), np.array(W) * .9, .95, 1.2, .8, False)
    glove(c, q, ce + V(.05, .34, .22), V(.4, .5, .75), V(1, -.4, 0), ('hips', 'hips'), np.array(W) * .92, .95, .9, 1.1, False); glove(c, q, ce + V(-.10, .28, .20), V(-.9, .15, .45), V(.2, 1, 0), ('hips', 'hips'), np.array(W) * .85, .9, .9, 1.1, False)
    for s, x in (('L', 1), ('R', -1)):
        for i in range(4):
            a = math.radians(-58 + 39 * i) + g.normal(0, .07); d = V(x * math.cos(a), math.sin(a), 0); L = .74 * g.uniform(.92, 1.08); p0 = ce + d * V(.14, .19, 0); p1 = p0 + d * L * .45 + V(0, 0, .22 + g.normal(0, .02)); w = p0 + d * L * .92; w[2] = .20; na, nb = f'leg{i}a.{s}', f'leg{i}b.{s}'; c.bone(na, p0, p1, 'chest'); c.bone(nb, p1, w, na); t = np.array(W) * g.uniform(.82, 1.05)
            tube(c, [p0, lerp(p0, p1, .5) + V(0, 0, .02), p1, lerp(p1, w, .5) + d * .015, w], [.058, .062, .052, .056, .046], [na, na, nb, nb], pal=[t, t * .72], pat=lambda i, j: (j == 5) | (j == 11), nu=11, nv=15, folds=4, depth=.16, creases=(.12, .5, .9), crease=.24, inner=False, part='sleeve'); glove(c, q, w, d * .55 + V(0, 0, -.85), np.cross(V(0, 0, 1), d), (nb, nb), t, 1.22, .6, 1.25)
    c.paint('body', chips(4, .60, 3), (.42, .36, .27)); return c.finish()

@fit
def laughing_head():
    c = K('carnival-laughing-head', 2.3, 7000, seed=37); c.kind = 'thing'; c.J = {'n': 0}; c.dirt = .6; c.bone('big', (0, .1, .3), (0, .1, 2)); c.bone('jaw', (0, .05, .72), (0, -.8, .4), 'big'); ro = (7, -9, 0); RR = rotm(ro); pv = V(0, 0, .2); X = lambda *a: pv + RR @ (V(*a) - pv); W = (.74, .69, .57); q = c.part('head', 'bone', .0145, 1.3, k=.10); o = dict(bone='big', tint=W, rot=ro); oc = dict(bone='big', tint=W); red = (.38, .13, .10); blu = (.15, .20, .27); hair = (.36, .22, .13)
    q.ell(X(0, .12, 1.28), (.84, .78, .98), d=('lump', .022, 3), **o); q.ell(X(0, -.10, .80), (.74, .66, .52), **o)
    for x in (1, -1):
        q.ell(X(x * .43, -.50, .98), (.27, .24, .24), k=.12, **o); q.chain([X(x * .13, -.70, 1.60), X(x * .31, -.68, 1.72), X(x * .52, -.52, 1.66)], [.05, .06, .035], k=.10, bones='big', tint=W); q.ell(X(x * .30, -.70, 1.40), (.190, .14, .185), 'big', rot=ro, carve=True, k=.08); q.ell(X(x * .30, -.555, 1.40), (.160, .150, .160), 'big', tint=(.66, .62, .50), k=.006)
        ball(c, X(x * .285, -.690, 1.385), (.078, .026, .080), 'big', (.20, .26, .30), 'bone', ro, (6, 16)); ball(c, X(x * .280, -.708, 1.383), (.040, .016, .044), 'big', (.01,) * 3, 'black', ro, (6, 14))
        q.chain([X(x * .14, -.66, 1.42), X(x * .30, -.70, 1.565), X(x * .46, -.55, 1.44)], [.016, .024, .016], 'big', tint=W, k=.02); q.chain([X(x * .15, -.665, 1.36), X(x * .30, -.70, 1.225), X(x * .45, -.56, 1.34)], [.014, .022, .014], 'big', tint=W, k=.03)
        q.ell(X(x * .84, .08, 1.18), (.09, .16, .21), k=.04, **o); q.ell(X(x * .90, .02, 1.18), (.06, .08, .12), 'big', carve=True, k=.04)
        for i, (a, b, z, r) in enumerate(((.78, .20, 1.62, .27), (.86, .30, 1.34, .24), (.62, .34, 1.88, .25), (.74, .50, 1.05, .23), (.90, .10, 1.78, .16))): q.ell(X(x * a, b, z + .03 * x), r, 'big', tint=hair, k=.03, d=('twist', .035, 6))
    q.cap(X(0, -.70, 1.36), X(0, -.80, 1.16), .07, .10, k=.06, **oc); ball(c, X(0, -.90, 1.10), .178, 'big', red, 'bone', ro, (12, 20))
    lip = lambda P, r, b, **k: q.chain([X(*p) for p in P], r, b, tint=red, k=.025, **k)
    q.ell(X(0, -.62, .58), (.42, .50, .24), 'big', rot=ro, carve=True, k=.02); q.ell(X(0, -.30, .60), (.40, .40, .26), 'big', rot=ro, carve=True, k=.02); c.part('void', 'black', .03, .04).ell(X(0, -.06, .58), (.52, .46, .34), 'big', rot=ro, tint=(.02,) * 3)
    lip([(-.60, -.50, 1.02), (-.50, -.62, .86), (-.28, -.78, .79), (0, -.83, .775), (.28, -.78, .79), (.50, -.62, .86), (.60, -.50, 1.02)], [.025, .058, .070, .068, .070, .058, .025], 'big'); lip([(-.52, -.56, .86), (-.40, -.68, .50), (-.20, -.79, .34), (.05, -.81, .32), (.24, -.77, .36), (.42, -.66, .52), (.52, -.56, .86)], [.030, .055, .070, .076, .070, .055, .030], 'jaw'); q.ell(X(.02, -.46, .16), (.46, .34, .17), 'jaw', tint=W, k=.05); q.ell(X(0, -.72, .17), (.20, .14, .12), 'jaw', tint=W, k=.05)
    for i in range(8):
        a = -.34 + .097 * i
        if i != 5: q.box(X(a, -.735 + .55 * a * a, .665 + .10 * a * a + .012 * (i % 3)), (.041, .022, .075), .016, 'big', rot=(7, -9, a * 60), tint=(.66, .58, .38), k=.004)
        if i in (1, 2, 4, 6): q.box(X(a, -.69 + .6 * a * a, .43 + .25 * a * a), (.038, .020, .055), .016, 'jaw', rot=(7, -9 + 5 * (i % 3), a * 60), tint=(.58, .50, .32), k=.004)
    I = lambda P: (P - pv) @ RR + pv; f = lambda fn: (lambda P: (lambda q: np.where(q[:, 1] < -.22, fn(q), -1))(I(P)))
    c.paint('head', f(lambda q: np.maximum(1 - np.abs(np.abs(q[:, 0]) - .30) / .105 - (q[:, 2] - 1.55) / .34, -1) * (q[:, 2] > 1.57) - (q[:, 2] <= 1.57) + .10 * noise(q, 9)), blu); c.paint('head', f(lambda q: np.where(q[:, 2] < 1.23, 1 - np.abs(np.abs(q[:, 0]) - .30) / .085 - (1.23 - q[:, 2]) / .26, -1)), blu)
    c.paint('head', f(lambda q: np.where(q[:, 1] < -.55, .135 + .02 * noise(q, 7) - np.hypot(np.abs(q[:, 0]) - .49, q[:, 2] - 1.02), -1)), (.58, .30, .25))
    e_ = lambda P: (lambda q: .9 * np.clip(.30 - np.hypot(np.abs(q[:, 0]) - .29, q[:, 2] - 1.385), 0, 1) * (q[:, 1] < 0) * 4)(I(P)); c.paint('head', f(lambda q: np.minimum(np.hypot((np.abs(q[:, 0]) - .30), (q[:, 2] - 1.39)) - .150, .195 - np.hypot((np.abs(q[:, 0]) - .30), (q[:, 2] - 1.39)))), (.20, .20, .22)); c.paint('head', lambda P: chips(1.9, .42, 9)(P) - e_(P), (.40, .32, .23)); c.paint('head', lambda P: chips(1.9, .55, 9)(P) - e_(P), (.20, .16, .12))
    m = c.part('mud', 'mud', .03, .16, k=.12); m.ell((0, .05, .0), (1.22, 1.12, .17), tint=(.30, .25, .20), d=('lump', .06, 3)); m.ell((.7, -.45, .02), (.42, .36, .16), tint=(.28, .24, .19), d=('lump', .05, 4)); m.ell((-.75, .3, .05), (.42, .5, .2), tint=(.28, .24, .19), d=('lump', .05, 4)); c.cards('card_straw', scatter(c, 1.3, 46, .13), (0, -.2, .25), (.15, .34), 'root', (.42, .36, .22), .7, 1, .9)
    an = lambda k: lambda p: {'big': (1.0 * S_(p) + 3 * k * hold(p), 0, 1.2 * S_(p, 1, .3) + 6 * k * hold(p)), 'jaw': (7 * rise(p) + 2 * twitch(p, .8) + k * (6 * hold(p) + 3 * S_(p, 5) * hold(p)), 0, 0)}
    c.anim('idle', 6, an(0), False); c.anim('near', 4.5, an(1), False); return c.finish()

@fit
def tent_moth():
    c = K('carnival-tent-moth', 1.9, 7000, seed=38); c.kind = 'float'; c.J = {'n': 0}; g = c.rng; t = (.30, .26, .22); c.bone('body', (0, 0, 1.0), (0, 0, 1.4)); c.bone('tail', (0, .02, .95), (0, .1, .3), 'body'); c.bone('head', (0, -.02, 1.40), (0, -.2, 1.45), 'body'); q = c.part('body', 'fur', .012, 1., k=.05); o = dict(tint=t)
    q.cap((0, .02, 1.02), (0, 0, 1.28), .15, .17, 'body', d=('lump', .015, 9), **o); q.chain([V(0, .02, .98), V(0, .05, .72), V(0, .09, .46), V(0, .13, .24)], [.135, .145, .105, .035], 'tail', d=('rib', .014, 9), **o); q.ell((0, -.05, 1.46), (.105, .11, .10), 'head', **o); q.cap((0, -.14, 1.42), (0, -.17, 1.33), .035, .015, 'head', k=.02, **o)
    for x, s in ((1, 'L'), (-1, 'R')):
        c.eye(V(x * .075, -.105, 1.475), .036, 'head', (.75, .5, .25)); P = [V(x * .035, -.10, 1.54), V(x * .12, -.18, 1.70), V(x * .27, -.22, 1.80), V(x * .40, -.20, 1.78)]; q.chain(P, [.011, .009, .007, .004], 'head', k=.004, **o); T_ = np.linspace(.15, 1, 13); at = np.array([lerp(P[min(2, int(a * 3))], P[min(2, int(a * 3)) + 1], a * 3 - min(2, int(a * 3))) for a in T_]); [c.cards('card_hair', at, V(x * .25, 0, z), (.05, .13), 'head', (.26, .21, .16), .3, 1, .12) for z in (1, -1)]
        for i in range(3): b = V(x * .09, -.12, 1.24 - .12 * i); q.chain([b, b + V(x * .16, -.14, .02 - .05 * i), b + V(x * .13, -.20, -.20 - .06 * i), b + V(x * .17, -.25, -.30 - .07 * i)], [.024, .017, .012, .005], 'body', k=.008, d=('lump', .005, 20), **o)
        c.bone('fw.' + s, (x * .10, .05, 1.22), (x * .9, .05, 1.5), 'body'); c.bone('hw.' + s, (x * .10, .07, 1.05), (x * .6, .07, .6), 'body')
        for nm, a0, a1, R0, org, ns, sd in (('fw.', 62, -14, 1.32, V(x * .10, .04, 1.22), 8, 1), ('hw.', 4, -72, .98, V(x * .09, .08, 1.08), 7, 2)):
            nu = ns * 3 + 1; nv = 13; a = np.radians(np.linspace(a0, a1, nu)); e = np.linspace(0, 1, nu); sh = (.80 + .45 * np.sin(np.clip(e * 1.25 + .12, 0, 1) * np.pi) ** .8 * (1 - .35 * e)) if nm == 'fw.' else (.74 + .34 * np.sin(e * np.pi * .9 + .3)); sc = 1 - .055 * np.abs(np.sin(np.linspace(0, ns * np.pi, nu))) ** .8; rg = 1 + .07 * noise(np.stack([e * 9, e * 0 + sd, e * 0 + x], -1), 2.1, 4); r = np.linspace(.03, 1, nv)[:, None]; rr = R0 * sh * (1 + (sc * rg - 1) * r ** 4) * r; A = a[None] - .10 * r; fold = .035 * np.sin(np.linspace(0, ns * np.pi, nu)) ** 2 * r + .05 * noise(np.stack([rr * np.cos(A), rr * np.sin(A), rr * 0], -1), 2.6, sd) * r; P_ = np.stack([org[0] + x * rr * np.cos(A), org[1] + .16 * r ** 2 * np.ones_like(A) + fold - .10 * np.sin(np.pi * r), org[2] + rr * np.sin(A) - .06 * r ** 2 * np.cos(A)], -1)
            nz = noise(P_, 3.2, 6 + sd); hole = lambda i, j: (nz[j, i] + .25 * (j / nv) < .74) | (j < 4); stp = lambda i, j: (i // 3) % 2 + 4 * (j >= nv - 1)
            m = grid(c, P_, nm + s, 'cloth', [(.60, .54, .40), (.38, .12, .10), (.43, .37, .27), (.25, .09, .08), (.42, .36, .25), (.24, .08, .07), (.34, .29, .2), (.18, .07, .06)], stp, 'wing', closed=False, flip=x < 0)
            for k in range(0, ns + 1, 2 if nm == 'hw.' else 1): i = min(nu - 1, k * 3); tube(c, [P_[j, i] + V(0, -.004, 0) for j in range(0, nv, 3)], [.018, .013, .010, .008, .005], nm + s, 'fur', (.20, .15, .12), nu=4, nv=6, depth=.0, inner=False, part='rib')
    c.hole('wing', lambda P: np.where(np.hypot(P[:, 0], P[:, 2] - 1.15) > .5, fbm(P * V(1, 0, 1), 2.6, 8, 3) - .50, -1), .05); hi = np.array(t) * 1.3; c.fur('card_fur', ['body', 'head'], 330, (.07, .13), tint=hi, flow=(0, .3, -1), lift=.55, seg=1, where=lambda p: p[:, 1] > -.16, part='body'); c.fur('card_fur', ['tail'], 220, (.055, .10), tint=t, flow=(0, .1, -1), lift=.3, seg=1, part='body')
    def an(fl, sp, k=0):
        def f(p):
            o_ = {'root': ((0, 0, 0), (0, 0, .04 * S_(p, sp, .3))), 'tail': (4 * S_(p, sp, .2), 0, 0), 'head': (3 * S_(p, 2) + 8 * k * hold(p), 0, 14 * twitch(p, .4, .05) * (1 - k))}
            for s, x in (('L', 1), ('R', -1)): w = 8 + fl * S_(p, sp) - 14 * k * hold(p); o_['fw.' + s] = (0, -x * 3 * S_(p, sp, .1), x * w); o_['hw.' + s] = (0, 0, x * (w * .8 + 3 * S_(p, sp, -.12)))
            return o_
        return f
    c.anim('idle', 4, an(13, 4), False); c.anim('move', 1.5, an(26, 3), False); c.anim('near', 4, an(10, 4, 1), False); return c.finish()

@fit
def empty_bear_suit():
    c = K('carnival-empty-bear-suit', 3.3, 7000, seed=39, near='lean'); J = biped(c, 3.02, arm=1.02, hunch=12, spread=17, elbow=14, knee=5, shoulder=1.05, neck=.8, finger=.9, asym=.10); u = J['u']; t = np.array((.36, .30, .23)); be = np.array((.52, .47, .38)); c.dirt = .6; n, ch, sp, hp = J['neck'], J['chest'], J['spine'], J['hips']
    w = c.part('suit', 'fur', .020, 1.5, k=.05); o = dict(tint=t); D = ('lump', .022, 5); sag = V(0, -.02, -.03) * u                    # an old plush costume: baggy, sagging, nobody in it
    w.chain([n - V(0, 0, .03) * u, lerp(n, ch, .7), ch, lerp(ch, hp, .5) + sag, hp + sag], np.array([.115, .185, .225, .255, .235]) * u, ['chest', 'chest', 'chest', 'spine', 'hips'], d=D, **o)
    w.ell(lerp(ch, hp, .45) + V(0, -.155, -.02) * u, V(.165, .105, .215) * u, 'spine', tint=be, k=.012, d=('lump', .016, 6))
    for z, r in ((.12, .262), (-.10, .255)): w.cap(hp + V(-.2, -.10, z) * u, hp + V(.2, -.10, z) * u, .012 * u, bone='hips', carve=True, k=.03)
    for s, x in (('L', 1), ('R', -1)):
        a, f, h, pm = J['arm.' + s], J['fore.' + s], J['hand.' + s], J['palm.' + s]; th, k, fo = J['thigh.' + s], J['shin.' + s], J['foot.' + s]
        w.chain([lerp(n, a, .75) + V(0, 0, -.05) * u, a + V(0, 0, -.02) * u, lerp(a, f, .6), f, lerp(f, h, .6), h], np.array([.10, .108, .104, .096, .098, .080]) * u, ['chest', 'arm.' + s, 'arm.' + s, 'fore.' + s, 'fore.' + s], d=D, **o)
        w.chain([th + V(x * .02, 0, .03) * u, lerp(th, k, .5), k, lerp(k, fo, .55), fo + V(0, 0, .05) * u], np.array([.145, .140, .120, .132, .118]) * u, ['thigh.' + s, 'thigh.' + s, 'shin.' + s, 'shin.' + s], d=D, **o)
        for p0, p1, r, bn in ((a, f, .098, 'arm.'), (f, h, .094, 'fore.'), (th, k, .134, 'thigh.'), (k, fo, .125, 'shin.')):
            for e_ in (.72, .90): m_ = lerp(p0, p1, e_); ax_ = unit(p1 - p0); [w.cap(m_ + (V(math.cos(g_), math.sin(g_), 0) * r + ax_ * .012 * math.sin(3 * g_)) * u, m_ + (V(math.cos(g_ + .7), math.sin(g_ + .7), 0) * r + ax_ * .012 * math.sin(3 * g_ + 2)) * u, .010 * u, bone=bn + s, carve=True, k=.022) for g_ in np.arange(0, 6.2, .7)]
    q = c.part('head', 'fur', .0165, 1.25, k=.045); R = rotm((14, 9, 0)); hc = lerp(J['head'], J['top'], .5) + V(.01, -.03, .085) * u; X = lambda *a: hc + R @ (V(*a) * u); e = dict(bone='head', tint=t); d = ('lump', .010, 8)
    q.ell(X(0, .01, .01), V(.200, .185, .178) * u, d=d, **e); q.ell(X(0, -.05, -.06), V(.175, .14, .11) * u, d=d, **e); q.ell(X(0, -.165, -.050), V(.092, .085, .068) * u, 'head', tint=be, k=.012, d=('lump', .008, 9)); q.ell(X(0, -.245, -.016), V(.036, .022, .024) * u, 'head', mat='black', tint=(.09, .075, .07), k=.004); q.cap(X(0, -.249, -.030), X(0, -.243, -.072), .0055 * u, bone='head', mat='black', tint=(.03,) * 3, k=.001); q.chain([X(-.055, -.222, -.062), X(-.028, -.240, -.082), X(0, -.243, -.072), X(.028, -.240, -.084), X(.058, -.220, -.066)], [.0055 * u] * 5, 'head', mat='black', tint=(.03,) * 3, k=.001)
    for x in (1, -1):
        p = X(x * .150, .01, .150); q.ell(p, V(.072, .036, .072) * u, 'head', rot=(14, 9 + x * 25, 0), tint=t, k=.02); q.ell(p + R @ V(-x * .004, -.030, -.004) * u, V(.046, .016, .046) * u, 'head', rot=(14, 9 + x * 25, 0), tint=be * .8, k=.008)
    q.ell(X(-.072, -.158, .040), V(.036, .030, .040) * u, 'head', carve=True, k=.01); q.ell(X(-.072, -.146, .040), V(.021, .014, .021) * u, 'head', mat='black', tint=(.03,) * 3, k=.001); c.eye(X(-.072, -.150, .040), .0205 * u, 'head', (.5, .4, .25))
    q.ell(X(.074, -.150, .036), V(.027, .014, .029) * u, 'head', mat='black', tint=(.02,) * 3, k=.001); q.ell(X(.074, -.165, .036), V(.030, .038, .033) * u, 'head', carve=True, mat='black', k=.006)
    for a, b in ((.03, .06), (-.02, .07), (.045, .02)): q.chain([X(.074 + a * .5, -.166, .036 + .02), X(.074 + a, -.196, .01), X(.074 + a * .9, -.198, .036 - b)], [.003 * u] * 3, 'head', mat='black', tint=(.05, .04, .04), k=.001)
    # open neck: the dark of nobody, torn seam with threads
    q.cap(n + V(0, .01, .0) * u, X(0, .02, -.13), .096 * u, .10 * u, 'neck', mat='black', tint=(.02,) * 3, k=.004)
    for i in range(20): a = i * .314 + .1; r = V(math.cos(a) * .118, math.sin(a) * .112, 0) * u; z = n + V(0, 0, .0) * u + r; i % 4 and q.cap(z + V(0, 0, -.03) * u, z * V(.93, .93, 1) + V(.004 * (i % 3), 0, .055 + .014 * (i % 3)) * u, .004 * u, bone='neck', mat='black', tint=(.05,) * 3, k=.001)
    for s, x in (('L', 1), ('R', -1)):
        h, pm = J['hand.' + s], J['palm.' + s]; q.ell(lerp(h, pm, .75), V(.066, .085, .105) * u, 'hand.' + s, tint=t, k=.02, d=d); q.ell(lerp(h, pm, .3) + V(-x * .02, -.075, -.01) * u, V(.034, .036, .056) * u, 'hand.' + s, tint=t, k=.02); q.ell(lerp(h, pm, .85) + V(-x * .045, -.02, 0) * u, V(.036, .055, .068) * u, 'hand.' + s, mat='black', tint=(.24, .17, .13), k=.004)
        for i in range(4): p = pm + V(0, (i - 1.5) * .038, -.045 - .012 * (i in (1, 2))) * u; q.ell(p, V(.040, .026, .042) * u, 'hand.' + s, tint=t, k=.008)
        o = J['foot.' + s]; q.ell(V(o[0] + x * .008, o[1] - .075 * u, .062 * u), V(.095, .165, .068) * u, 'foot.' + s, tint=t, k=.03, d=d); q.ell(V(o[0] + x * .008, o[1] - .07 * u, .014 * u), V(.088, .155, .02) * u, 'foot.' + s, mat='black', tint=(.17, .13, .11), k=.004)
    c.hole('suit', lambda P: .10 - np.hypot(P[:, 0] + .30, P[:, 2] - 1.02) * .8 + .06 * noise(P, 9) - (P[:, 1] > 0), .05)
    c.fur('card_fur', None, 520, (.055, .065), tint=(.36, .30, .23), flow=(0, .1, -1), lift=.22, seg=1, where=lambda p: noise(p, 2.5, 8) > -.25, part='suit'); c.fur('card_fur', ['head'], 260, (.045, .055), tint=(.36, .30, .23), flow=(0, .4, -1), lift=.22, seg=1, where=lambda p: p[:, 1] > hc[1] - .11 * u, part='head'); return c.finish()

@fit
def jack_in_the_box():
    c = K('carnival-jack-in-the-box', 2.4, 7000, seed=40); c.turn = 0; c.kind = 'thing'; c.J = {'n': 0}; c.dirt = .55; B0 = .46; red, cr, blu = (.40, .12, .10), (.62, .56, .42), (.17, .25, .28); b = [c.bone('s0', (0, 0, .85), (0, -.02, 1.15)), c.bone('s1', (0, -.02, 1.15), (.03, -.06, 1.45), 's0'), c.bone('s2', (.03, -.06, 1.45), (.05, -.12, 1.72), 's1')]; nk, hd = V(.05, -.12, 1.74), V(.055, -.13, 1.86); u = 1.75; J = c.J; c.bone('neck', nk, hd, 's2'); c.bone('head', hd, hd + V(0, -.05, .32), 'neck'); c.bone('crank', (B0 + .06, 0, .52), (B0 + .3, 0, .52)); c.bone('lid', (0, B0, .96), (0, B0 + .5, 1.3)); J.update(neck=nk, head=hd, top=hd + V(0, -.05, .30), u=u, headsize=.17 * u * 1.0, H=2.4)
    q = c.part('box', 'metal', .0105, .5, k=.003)
    for i in range(4):
        R = rotm((0, 0, 90 * i)); g = lambda *a: R @ V(*a)
        for j in range(4): board(c, g(0, -B0 + .004 * (j % 2), .155 + .215 * j), (B0 - .01, .022, .1045), tint=(red, blu, red, blu)[i], rot=(0, .5 * (j - 1.5), 90 * i))
        board(c, g(B0, -B0, .48), (.045, .045, .48), tint=cr, rot=(0, 0, 90 * i))
        for z in (.045, .925): board(c, g(0, -B0 - .02, z), (B0 - .03, .018, .045), tint=cr, rot=(0, 0, 90 * i))
        for z in (.05, .92):
            for s in (1, -1): q.ell(g(s * (B0 + .0), -B0 - .046, z), .014, tint=(.4, .3, .2), mat='metal', k=.001)
    board(c, (0, 0, .05), (B0, B0, .03), tint=blu); LR = (28, 0, 0); board(c, V(0, B0 + .02, .97) + rotm((118, 0, 3)) @ V(0, -.46, 0), (B0 + .02, B0, .025), 'lid', rot=(118, 0, 3), tint=red)
    for s in (1, -1): q.cap((s * .3 - .06, B0 + .02, .965), (s * .3 + .06, B0 + .02, .965), .022, bone='root', mat='metal', tint=(.4, .32, .26)); board(c, V(0, B0 + .02, .97) + rotm((118, 0, 3)) @ V(s * .40, -.46, .02), (.04, B0, .02), 'lid', rot=(118, 0, 3), tint=cr)
    for i in range(4):
        R = rotm((0, 0, 90 * i))
        for w, d, tt in ((.275, .030, cr), (.165, .034, (.42, .30, .13))): m = c.mesh([R @ V(x * w, -B0 - d, .49 + z * w * 1.15) for x, z in ((0, -1), (1, 0), (0, 1), (-1, 0))], [(0, 1, 2), (0, 2, 3)], 'root', 'paint', tt); m['part'] = 'boards'; m['own'] = np.ones(4)
    c.paint('boards', lambda P: np.where(P[:, 1] < .5, fbm(P, 2.6, 6, 3) - .40 + .35 * np.clip(.22 - P[:, 2], 0, 1), -1), (.34, .27, .20), None, None, .9); c.paint('boards', lambda P: np.where(P[:, 1] < .5, fbm(P, 2.6, 6, 3) - .56, -1), (.15, .12, .10), None, None, .9)
    q.chain([V(B0 + .02, 0, .52), V(B0 + .13, 0, .52)], [.026, .024], 'crank', mat='metal', tint=(.42, .34, .28)); q.chain([V(B0 + .13, 0, .52), V(B0 + .15, 0, .74)], [.022, .020], 'crank', mat='metal', tint=(.42, .34, .28)); q.cap((B0 + .15, 0, .74), (B0 + .29, 0, .74), .034, .040, 'crank', tint=(.22, .15, .11), mat='paint')
    cl = lambda t: np.stack([.05 * t ** 1.5 + .02 * np.sin(t * 5), -.12 * t ** 1.2, .62 + 1.12 * t], -1); t = np.linspace(0, 1, 92); a = t * 6.283 * 8.5; r = .175 - .07 * t; H = cl(t) + np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a], -1); ob = [c.order.index(x) for x in b]
    def wl(P, W):
        z = np.clip((cl(t)[:, 2] - .85) / .30, 0, 2.99); W[:] = 0
        for i, x in enumerate(z): k = int(x); f = np.clip((x - k - .5) * 1.2, 0, .5) if k < 2 else 0; W[i, :, ob[k]] = 1 - f; W[i, :, ob[min(2, k + 1)]] += f
        return W
    tube(c, H, [.0165] * 92, 's0', 'metal', (.46, .34, .26), nu=3, nv=92, depth=0, inner=False, part='spring', wall=wl, ref=(0, 0, 1))
    W = (.76, .72, .62); human(c, 'female', thin=.8, mat='porcelain', tint=W, tris=1500, keep=('head',), face='normal', eyetint=(.5, .55, .5)); F = face(c); my = -.068
    L = lambda fn: (lambda P: (lambda q: np.where(q[:, 2] > -.02, fn(q, P), -1))(F(P)))
    c.paint('human', L(lambda q, P: .0050 - np.abs(q[:, 1] - my - 11 * q[:, 0] ** 2 + .002) - .09 * np.clip(np.abs(q[:, 0]) - .036, 0, 1)), (.34, .08, .08)); c.paint('human', L(lambda q, P: .0016 - np.abs(q[:, 1] - my - 11 * q[:, 0] ** 2 + .002) - .05 * np.clip(np.abs(q[:, 0]) - .040, 0, 1)), (.07, .04, .04)); c.paint('human', L(lambda q, P: .0165 - np.hypot(np.abs(q[:, 0]) - .047, q[:, 1] + .036)), (.55, .27, .23)); c.paint('human', L(lambda q, P: .0030 - np.abs(q[:, 1] - .024 + 14 * (np.abs(q[:, 0]) - .034) ** 2) - (np.abs(np.abs(q[:, 0]) - .034) > .019)), (.10, .08, .08)); c.paint('human', L(lambda q, P: np.where(q[:, 1] < -.004, .0042 - np.abs(np.abs(q[:, 0]) - .033) - .10 * np.clip(-q[:, 1] - .030, 0, 1), -1)), (.12, .13, .17)); c.paint('human', L(lambda q, P: .0145 - np.hypot(np.abs(q[:, 0]) - .033, (q[:, 1] - .001) * 1.3)), (.40, .36, .36))
    c.paint('human', lambda P: .0045 - np.abs((lambda q: q[:, 0] - .022 - .25 * (q[:, 1] - .02) - .012 * noise(P, 9))(F(P))) - (F(P)[:, 1] < .012), (.06, .05, .05))
    ruff(c, nk + V(0, 0, .06), .085, .34, 11, .055, 'neck', (.52, .46, .35), up=(0, -.25, 1), pal2=(.36, .11, .10), seed=5, rows=5); tube(c, [nk + V(-.01, .0, -.16), nk + V(0, 0, -.05), nk + V(0, 0, .07), hd + V(0, .02, .02)], [.15, .11, .085, .075], ['s2', 'neck', 'neck'], pal=[(.15, .22, .25), (.13, .19, .22)], nu=14, nv=8, folds=6, depth=.12, rag=.05)
    T = F.inv; cap = [T(0, .052, -.080), T(0, .082, -.070), T(.0, .110, -.070), T(.03, .150, -.095), T(.075, .165, -.12), T(.11, .135, -.13)]; es = J['es']; tube(c, cap, [(.083 * es, .100 * es), (.079 * es, .092 * es), (.055 * es, .064 * es), .038 * es, .023 * es, .010 * es], 'head', pal=[red, cr, np.array(cr) * .6], pat=lambda i, j: np.where(j < 2, 2, (i // 3) % 2), nu=18, nv=13, folds=5, depth=.08, creases=(.65, .85), crease=.12, close=(0, 1), ref=(1, 0, 0)); q.ell(cap[-1] + V(.01, 0, -.02), .030, 'head', tint=(.44, .33, .14), k=.002)
    an = lambda k: lambda p: {'crank': (360 * p, 0, 0), 's0': (2 * S_(p), 2.5 * S_(p, 1, .2) , 0), 's1': (3 * S_(p, 1, .1) + 7 * k * hold(p), 3 * S_(p, 1, .3), 0), 's2': (3 * S_(p, 1, .2) + 8 * k * hold(p), 3 * S_(p, 1, .4), 0), 'neck': (0, 0, 7 * S_(p, 1, .1)), 'head': (-14 * k * hold(p) - 2 * S_(p, 1, .4), 13 * k * hold(p) + 4 * twitch(p, .5), 0), 'lid': (1.5 * S_(p, 2), 0, 0)}
    c.anim('idle', 7, an(0), False); c.anim('near', 5, an(1), False); return c.finish()

# ---------- 11-15 ----------
@fit
def ruff_hound():
    c = K('carnival-ruff-hound', 1.8, 7000, seed=41); t = np.array((.56, .52, .45)); J = quadruped(c, 1.30, length=1.10, legs=.66, neck=.42, neckup=34, headlen=.37, tail=.55, tailup=-74, thin=.52, girth=1.02, ribs=1.5, tint=t, mat='fur', step=1.); q = c.parts[0]; T = beasthead(c, 'wolf', J['head'], J['nose'], q, tint=t * .95, ears=.72, earlen=.8, eyes=(.9, .75, .5), gape=5); L = c.J['skL']
    for x in (1, -1): b = T(x * .11, .05, .10); q.chain([b, b + V(x * .055, .02, .11), b + V(x * .10, -.05, .10), b + V(x * .115, -.10, .0)], [.050, .042, .034, .010], 'head', tint=(.30, .23, .17), k=.015)
    A = J['neck2'] if 'neck2' in J else c.bones['neck2']['h']; up = unit(J['head'] - J['neck']); at = lerp(J['neck'], J['head'], .52); H = 1.30; ruff(c, at, .075 * H, .30 * H, 14, .055 * H, 'neck2', (.62, .57, .47), up=up, rows=6, pal2=(.34, .11, .10), seed=3, sag=.02); ruff(c, at - up * .05, .075 * H, .245 * H, 12, .045 * H, 'neck2', (.50, .46, .38), up=up, rows=5, pal2=(.34, .11, .10), seed=7, sag=-.05); wire(c, [at + unit(np.cross(up, V(1, 0, 0)) * math.cos(a) + V(1, 0, 0) * math.sin(a)) * .088 * H + up * .04 for a in np.linspace(0, 6.283, 13)], .016, 'neck2', 'cloth', (.26, .11, .09), n=13)
    c.paint('body', lambda P: np.where(P[:, 1] > J['nose'][1] + .25, fbm(P, 1.7, 5, 2) - .28, -1), (.30, .23, .17))
    w = lambda p: (noise(p, 3.4, 2) > -.35); c.fur('card_fur', ['spine', 'hips', 'chest', 'neck', 'fleg0.L', 'fleg0.R', 'hleg0.L', 'hleg0.R', 'hleg1.L', 'hleg1.R'], 760, (.05, .062), where=w, tint=(.50, .46, .39), flow=(0, 1, -.6), lift=.07, seg=1, part='body'); c.fur('card_fur', ['tail0', 'tail1', 'tail2'], 90, (.045, .10), tint=(.50, .45, .38), flow=(0, .4, -1), lift=.3, seg=1, part='body'); c.fur('card_fur', ['head'], 150, (.035, .05), tint=(.50, .45, .38), flow=(0, 1, -.2), lift=.14, seg=1, where=lambda p: p[:, 1] > T(0, .45, 0)[1], part='body')
    for i in range(3): p = T(.075 - .01 * i, .72 + .07 * i, -.05); c.cards('card_hair', np.array([p, p * V(-1, 1, 1)]), V(0, -.2, -.2), (.012, .10), 'head', (.5, .46, .4), .4, 1, .5)
    return c.finish()

def plush(c, q, at, yaw, s, bone, hb, kind, t, bl, look=(0, 0), sit=True):
    """Stuffed prize animal: seams, flat worn body, button eyes."""
    R = rotm((look[0], 0, yaw)) if not sit else rotm((0, look[1], yaw)); Rh = rotm((look[0], look[1] * 1.6, yaw * .15)); at = V(*at); X = lambda *a: at + R @ (V(*a) * s); hc = X(0, -.02, .46); Y = lambda *a: hc + Rh @ (V(*a) * s); o = dict(tint=t, k=.02 * s, d=('lump', .012 * s, 5 / s)); t = np.array(t); e = (look[0], look[1] * 1.6, yaw * .15)
    q.ell(X(0, .02, .20), V(.17, .145, .20) * s, bone, rot=(0, look[1], yaw), **o); q.ell(X(0, -.05, .18), V(.115, .10, .145) * s, bone, rot=(0, look[1], yaw), tint=bl, k=.008 * s)
    for x in (1, -1): q.chain([X(x * .13, 0, .32), X(x * .23, -.05, .22), X(x * .25, -.12, .10)], np.array([.055, .058, .062]) * s, bone, **o); q.chain([X(x * .09, -.04, .07), X(x * .15, -.22, .065)], np.array([.075, .070]) * s, bone, **o); q.ell(X(x * .155, -.275, .07), V(.055, .02, .062) * s, bone, tint=bl, k=.004)
    q.ell(hc, V(.165, .15, .150) * s, hb, rot=e, **o)
    if kind == 'bear': [q.ell(Y(x * .125, .01, .125), V(.055, .03, .055) * s, hb, **o) for x in (1, -1)]; q.ell(Y(0, -.13, -.04), V(.075, .06, .055) * s, hb, tint=bl, k=.008 * s); q.ell(Y(0, -.19, -.02), V(.024, .014, .018) * s, hb, tint=(.08, .07, .07), k=.002)
    if kind == 'rabbit': [q.chain([Y(x * .06, .02, .12), Y(x * .10, .03, .28), Y(x * (.13 if x > 0 else .22), .0, .40 if x > 0 else .26)], np.array([.042, .050, .028]) * s, hb, **o) for x in (1, -1)]; q.ell(Y(0, -.13, -.045), V(.06, .045, .042) * s, hb, tint=bl, k=.01 * s); q.ell(Y(0, -.172, -.03), V(.016, .012, .012) * s, hb, tint=(.35, .18, .16), k=.002)
    if kind == 'elephant': [q.ell(Y(x * .20, .03, .02), V(.115, .025, .125) * s, hb, **o) for x in (1, -1)]; q.chain([Y(0, -.12, -.01), Y(0, -.21, -.08), Y(.01, -.23, -.18), Y(.03, -.28, -.21)], np.array([.055, .045, .036, .03]) * s, hb, **o)
    if kind == 'duck': q.ell(Y(0, -.18, -.04), V(.075, .075, .022) * s, hb, tint=(.50, .33, .13), k=.004); q.ell(Y(0, -.17, -.065), V(.055, .055, .015) * s, hb, tint=(.44, .28, .12), k=.004); q.chain([Y(0, 0, .13), Y(.02, .02, .2)], [.02 * s, .008 * s], hb, **o)
    if kind == 'monkey': [q.ell(Y(x * .17, .01, .0), V(.055, .025, .06) * s, hb, tint=bl, k=.01) for x in (1, -1)]; q.ell(Y(0, -.09, -.035), V(.115, .08, .085) * s, hb, tint=bl, k=.006); q.cap(Y(-.05, -.165, -.075), Y(.05, -.165, -.068), .006 * s, bone=hb, mat='black', tint=(.05,) * 3, k=.001)
    ex, ey = (.062, .035) if kind != 'monkey' else (.045, .02)
    for x in (1, -1):
        d = unit(V(x * ex, -.125, ey)); p = hc + Rh @ (d * V(.163, .152, .150) * s); q.cap(p, p + Rh @ V(0, .02 * s, 0), .021 * s, bone=hb, mat='black', tint=(.03,) * 3, k=.001); c.eye(p - Rh @ V(0, .003 * s, 0), .0185 * s, hb, (.8, .7, .5))
@fit
def prize_heap():
    c = K('carnival-prize-heap', 1.6, 7000, seed=42); c.kind = 'thing'; c.J = {'n': 0}; c.dirt = .7; c.reach = .2; B = []; q = c.part('toys', 'cloth', .0095, 1., k=.012)
    L = [('bear', (0, -.02, .84), 6, 1.12, (.42, .30, .19), (.52, .44, .32), (6, -6)), ('rabbit', (.46, -.12, .50), 22, 1.0, (.50, .44, .40), (.48, .32, .29), (4, 14)), ('elephant', (-.46, -.16, .46), -20, 1.08, (.30, .33, .36), (.42, .38, .34), (6, -12)), ('duck', (.03, -.46, .32), 4, .92, (.52, .43, .18), (.50, .44, .28), (0, 9)), ('monkey', (.62, -.52, .04), 26, .98, (.27, .19, .14), (.50, .38, .27), (-6, 18)), ('bear', (-.62, -.56, .03), -24, 1.0, (.43, .25, .25), (.52, .42, .36), (-8, -14)), ('rabbit', (.10, -.90, .0), 10, .80, (.26, .33, .31), (.45, .42, .34), (-14, -10))]
    for i, (k, at, yaw, s, t, bl, lk) in enumerate(L): R = rotm((0, 0, yaw)); n = c.bone(f'k{i}', V(*at) + V(0, 0, .30 * s), V(*at) + V(0, 0, .55 * s)); B.append(n); plush(c, q, at, yaw, s, 'root', n, k, t, bl, lk)
    h = c.part('heap', 'cloth', .018, .28, k=.02); g = c.rng; pc = [(.30, .13, .12), (.20, .24, .28), (.44, .36, .22), (.24, .18, .14), (.40, .30, .28), (.27, .29, .24)]; h.ell((0, .15, .20), (.62, .46, .46), tint=(.10, .08, .08), k=.05)
    for i in range(30): a = i * 2.4; z = .10 + .60 * (i / 30) ** 1.1; r = 1 - z / 1.0; p = V(math.cos(a) * .80 * r, .10 + math.sin(a) * .66 * r, z); h.ell(p, V(.16, .12, .13) * g.uniform(.75, 1.15), rot=(g.uniform(0, 90), g.uniform(0, 90), g.uniform(0, 180)), tint=pc[i % 6], k=.012, d=('lump', .008, 7)); i % 3 == 0 and h.cap(p, p + unit(p - V(0, .1, .25)) * .25 + V(0, 0, .02), .055, .062, tint=pc[i % 6], k=.01)
    c.anim('idle', 6, lambda p: {n: (0, 0, 9 * twitch(p, .15 + .1 * i, .02) * (-1) ** i) for i, n in enumerate(B)}, False); c.anim('near', 5, lambda p: {n: (5 * hold(p, .1 + .02 * i, .85), 12 * hold(p, .1 + .03 * i, .85) * (-1) ** i, -4 * S_(p, 1) * hold(p)) for i, n in enumerate(B)}, False); return c.finish()

@fit
def stilt_walker():
    c = K('carnival-stilt-walker', 5.2, 7000, seed=43, near='lean'); c.reach = .06; J = biped(c, 4.98, arm=1.45, leg=2.45, hunch=17, spread=24, elbow=30, knee=4, head=1.0, neck=1.25, shoulder=.88, finger=1.55, asym=.06, step=2.4); u = J['u']; W = (.70, .66, .58); n, ch, sp, hp = J['neck'], J['chest'], J['spine'], J['hips']
    human(c, thin=.58, tint=W, tris=1650, keep=('head', 'neck', 'hand'), mouth=.0, jaw=.3, eyetint=(.55, .5, .35)); F = face(c); my = F.m[1] - .008
    c.paint('human', lambda P: (lambda q: np.where((P[:, 2] > J['neck'][2]) & (q[:, 2] > -.02), .0125 - np.hypot(np.abs(q[:, 0]) - .033, (q[:, 1] + .004) * .75) + .003 * noise(P, 20), -1))(F(P)), (.24, .20, .20)); c.paint('human', lambda P: (lambda q: np.where((P[:, 2] > J['neck'][2]) & (q[:, 2] > 0), .0055 - np.abs(q[:, 1] - my + 4 * q[:, 0] ** 2) - .1 * np.clip(np.abs(q[:, 0]) - .024, 0, 1), -1))(F(P)), (.30, .12, .11))
    cr, ox, sh_ = np.array((.60, .54, .42)), np.array((.34, .13, .12)), np.array((.50, .47, .40)); pal = [cr, ox, cr * .6, ox * .6]; q = c.part('bits', 'wood', .0135, 1., k=.01); wd = dict(tint=(.46, .37, .27), d=('bark', .006, 9))
    tube(c, [n + V(0, 0, .02) * u, n - V(0, 0, .05) * u, lerp(n, ch, .6), ch, sp, hp + V(0, 0, .04) * u, hp - V(0, 0, .03) * u], [.055 * u, (.15 * u, .085 * u), (.165 * u, .105 * u), (.145 * u, .10 * u), (.13 * u, .095 * u), (.115 * u, .09 * u), (.10 * u, .08 * u)], ['chest', 'chest', 'chest', 'spine', 'hips', 'hips'], pal=[sh_, (.17, .16, .17)], pat=lambda i, j: np.isin(i, (14, 15, 19, 20)) * 1, nu=24, nv=15, folds=7, depth=.08, creases=(.75,), crease=.06)
    for s, x in (('L', 1), ('R', -1)):
        a, f, h, pm = J['arm.' + s], J['fore.' + s], J['hand.' + s], J['palm.' + s]; t, k, o = J['thigh.' + s], J['shin.' + s], J['foot.' + s]
        tube(c, [J['clav.' + s] + V(x * .05, .0, -.08) * u, a + V(0, 0, -.004) * u, lerp(a, f, .55), f, lerp(f, h, .6), h], np.array([.025, .054, .056, .052, .056, .040]) * u, ['clav.' + s, 'arm.' + s, 'arm.' + s, 'fore.' + s, 'fore.' + s], pal=[sh_, sh_ * .6], pat=lambda i, j: (j >= 13) * 1, nu=13, nv=16, folds=4, depth=.12, creases=(.25, .55, .88), crease=.13)
        if x > 0: tube(c, [sp + V(0, 0, .0) * u, hp + V(0, 0, .03) * u, hp - V(0, 0, .07) * u, hp - V(0, 0, .15) * u], [(.132 * u, .102 * u), (.158 * u, .125 * u), (.185 * u, .14 * u), (.16 * u, .12 * u)], ['spine', 'hips', 'hips'], pal=[cr, ox, (.13, .11, .11)], pat=lambda i, j: np.where(j < 1, 2, (i // 2) % 2), nu=24, nv=8, folds=6, depth=.05, wall=legW(c, J, hp[2] - .1, hp[2] - .5))
        e = V(o[0], o[1] - .0, .62); tube(c, [t + V(-x * .01, 0, -.01) * u, lerp(t, k, .3), lerp(t, k, .75), k, lerp(k, e, .5), e], [(.095 * u, .120 * u), .108 * u, .098 * u, .098 * u, .108 * u, .125 * u], ['thigh.' + s] * 3 + ['shin.' + s] * 2, pal=pal, pat=lambda i, j: (i // 2) % 2, nu=16, nv=19, folds=4, depth=.085, creases=(.12, .50, .93), crease=.07, freq=5, rag=.16, ref=(1, 0, 0))
        q.chain([lerp(k, o, .55), V(o[0], o[1], .10)], [.052, .060], 'shin.' + s, **wd); q.cap((o[0], o[1], .10), (o[0], o[1], .035), .072, .080, 'foot.' + s, mat='cloth', tint=(.12, .10, .09), k=.004)
        for z in (.40, .50): q.cap((o[0], o[1], z), (o[0], o[1], z + .02), .066, bone='shin.' + s, mat='cloth', tint=(.15, .12, .10), k=.002)
        button(q, sp + V(x * .045, -.112, .0) * u, .012 * u, 'spine', (.45, .36, .2), 'wood')
    hh = F.inv(0, .075, -.060); hr = rotm((14, -8, 0)); es = J['es']; d = ('lump', .006, 7); fe = dict(bone='head', mat='cloth', tint=(.15, .13, .13)); q.ell(hh, V(.118, .130, .012) * es, rot=(14, -8, 0), k=.012, **fe); q.ell(hh + hr @ V(0, 0, .035) * es, V(.078, .092, .072) * es, rot=(14, -8, 0), k=.012, d=d, **fe); q.ell(hh + hr @ V(0, 0, .014) * es, V(.082, .096, .012) * es, 'head', rot=(14, -8, 0), mat='cloth', tint=(.26, .10, .09), k=.002)
    bw = n + V(0, -.075, .0) * u
    for x in (1, -1): q.ell(bw + V(x * .045, 0, .0) * u, V(.040, .016, .028) * u, 'neck', rot=(0, x * 14, 0), mat='cloth', tint=(.26, .10, .09), k=.008)
    at = np.array([F.inv(x * .070, .045 - .012 * i, -.05 - .012 * (i % 4)) for x in (1, -1) for i in range(9)]); c.cards('card_hair', at, at - J['head'] - V(0, 0, .5), (.05, .17), 'head', (.30, .26, .22), 1, 2, .3)
    bal = lambda k: lambda p: {'arm.L': (0, -10 * k + 6 * S_(p), 0), 'arm.R': (0, 10 * k + 6 * S_(p, 1, .1), 0)}; c.anim('idle', 5, bal(1)); c.anim('move', 2.4, bal(1.6)); c.anim('near', 4, bal(1)); return c.finish()

def bend(c, name, pivot, rot, names):
    """Turn joints (and their bones) around a pivot before the shape is laid on them."""
    J = c.J; R = rotm(rot); p0 = np.array(pivot, 'f8')
    for k in names:
        if k in J: J[k] = p0 + R @ (J[k] - p0)
        if k in c.bones: b = c.bones[k]; b['h'] = p0 + R @ (b['h'] - p0); b['t'] = p0 + R @ (b['t'] - p0)
@fit
def ticket_taker():
    c = K('carnival-ticket-taker', 3.1, 7000, seed=44, near='tilt'); J = biped(c, 2.98, arm=1.03, hunch=7, spread=6, elbow=10, finger=1.12, shoulder=.96, asym=.05); u = J['u']; fr = ['hand.R', 'palm.R'] + [f'{a}{i}.R' for a in 'ft' for i in range(5)]; bend(c, 'R', J['arm.R'], (-20, 0, 0), ['fore.R'] + fr); bend(c, 'R', J['fore.R'], (-58, 0, 0), fr); c.bones['fore.R']['t'] = J['hand.R']; c.bones['arm.R']['t'] = J['fore.R']; c.bones['hand.R']['h'] = J['hand.R']; bend(c, 'R', J['hand.R'], (0, 62, 0), fr[1:]); c.bones['hand.R']['t'] = J['palm.R']
    W = (.52, .44, .37); human(c, thin=.7, tint=W, tris=1350, keep=('head', 'neck', 'hand'), face='normal', eyetint=(.5, .45, .3)); F = face(c); c.paint('human', lambda P: np.where((P[:, 0] < -.1) & (P[:, 2] < J['neck'][2] - .1), 1., -1.), (.66, .63, .55), None, 'cloth'); n, ch, sp, hp = J['neck'], J['chest'], J['spine'], J['hips']
    # plain white mask from the relief of a real face, mouth smoothed away
    m1, m2 = facemap('male', 1), facemap('male', 40); es = J['es']; nu, nv = 22, 25; a, b = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv)); y = -.018 + b * .094; hw = .069 * np.sqrt(np.clip(1 - (np.abs(b) ** 2.6) * .80, 0, 1)) * (1 - .12 * np.clip(-b, 0, 1)); x = a * hw; k = np.clip((F.m[1] + .016 - y) / .012, 0, 1); z = m1(x, y) * (1 - k) + (m2(x, y) + .008) * k; z = np.maximum(z, m2(x, y) - .002) + .0075; z = np.where((np.abs(a) > .97) | (np.abs(b) > .97), z - .010, z); P = np.array([F.inv(*p) for p in np.stack([x, y, z], -1).reshape(-1, 3)]).reshape(nv, nu, 3); ho = lambda i, j: np.hypot((np.abs(x[j, i] + x[j, np.minimum(i + 1, nu - 1)]) / 2 - .033) / .0155, (y[j, i] + .003) / .0085) > 1; mk = grid(c, P, 'head', 'porcelain', (.80, .77, .68), None, 'mask', closed=False, keep=ho, flip=True); pb = np.stack([x * .94, y * .96, x * 0 - .022], -1); bk = grid(c, np.array([F.inv(*p) for p in pb[::3, ::3].reshape(-1, 3)]).reshape(9, 8, 3), 'head', 'cloth', (.03, .03, .03), None, 'maskb', closed=False, flip=True); c.hole('human', lambda P: (lambda q: np.where((P[:, 2] > n[2]) & (q[:, 2] > -.03), 1 - np.hypot(q[:, 0] / .063, (q[:, 1] + .016) / .086), -1))(F(P)))
    c.paint('mask', lambda P: (lambda q: .0022 - np.abs(q[:, 0] + .030 + .35 * (q[:, 1] - .03) + .010 * noise(P, 11)) - (q[:, 1] < .008))(F(P)), (.10, .08, .07))
    ox, bl, br = np.array((.33, .12, .12)), np.array((.13, .13, .15)), (.52, .40, .18); jr = lambda i, j: np.where(j >= 16, 1, 0)
    tube(c, [n + V(0, 0, .045) * u, n + V(0, 0, -.01) * u, n - V(0, 0, .055) * u, lerp(n, ch, .6), ch, sp, hp, hp - V(0, 0, .09) * u], [(.066 * u, .070 * u), (.070 * u, .074 * u), (.165 * u, .095 * u), (.185 * u, .125 * u), (.165 * u, .125 * u), (.152 * u, .120 * u), (.185 * u, .145 * u), (.205 * u, .165 * u)], ['neck', 'chest', 'chest', 'chest', 'spine', 'hips', 'hips'], pal=[ox, ox * .55, ox * .72, ox * .5], pat=jr, nu=24, nv=18, folds=5, depth=.045, creases=(.62,), crease=.05, wall=legW(c, J, hp[2], hp[2] - .3), rag=.02)
    q = c.part('bits', 'porcelain', .0098, 1.0, k=.006); q.ell(n + V(0, .004, .030) * u, V(.075, .080, .022) * u, 'neck', mat='cloth', tint=ox * .7, k=.01)
    for i in range(5):
        p = lerp(n - V(0, 0, .07) * u, hp, i / 4.4)
        for x in (1, -1): yy = -.112 - .022 * math.sin(i / 4 * 3.1); button(q, p + V(x * (.062 - .006 * i), yy - .008, 0) * u, .0125 * u, 'chest' if i < 3 else 'spine', br, 'metal', (x * .3, -1, 0))
    q.chain([n + V(.0, -.080, .02) * u, ch + V(.012, -.132, .06) * u, sp + V(.014, -.124, 0) * u, hp + V(.016, -.145, -.02) * u], [.0045 * u] * 4, 'spine', mat='cloth', tint=ox * .4, k=.002); wst = sp + V(0, 0, -.005) * u; q.chain([wst + V(math.sin(a) * .156, -math.cos(a) * .124, 0) * u for a in np.linspace(0, 6.283, 17)], [.013 * u] * 17, 'spine', tint=(.12, .09, .08), k=.002, flat=1); q.box(wst + V(0, -.136, 0) * u, V(.022, .006, .019) * u, .004, 'spine', mat='metal', tint=br, k=.001)
    for s, x in (('L', 1), ('R', -1)):
        a, f, h = J['arm.' + s], J['fore.' + s], J['hand.' + s]; t, k, o = J['thigh.' + s], J['shin.' + s], J['foot.' + s]
        tube(c, [J['clav.' + s] + V(x * .05, .0, -.085) * u, a + V(0, 0, -.004) * u, lerp(a, f, .55), f, lerp(f, h, .55), lerp(h, J['palm.' + s], .12)], np.array([.03, .064, .064, .058, .055, .053]) * u, ['clav.' + s, 'arm.' + s, 'arm.' + s, 'fore.' + s, 'fore.' + s], pal=[ox, bl, br], pat=lambda i, j: np.where(j == 11, 2, np.where(j > 11, 1, 0)), nu=13, nv=16, folds=4, depth=.06, creases=(.28, .56, .8), crease=.10, ref=(1, 0, 0))
        tube(c, [t + V(0, 0, .04) * u, lerp(t, k, .5), k, lerp(k, o, .55), o + V(0, -.005, .015) * u], np.array([.082, .084, .072, .066, .070]) * u, ['thigh.' + s, 'thigh.' + s, 'shin.' + s, 'shin.' + s], pal=[bl, np.array(br) * .7], pat=lambda i, j, x=x: (i == (0 if x > 0 else 7)) * 1, nu=14, nv=12, folds=4, depth=.05, creases=(.5, .90, .98), crease=.08); shoe(c, q, J, s, (.12, .10, .095), 1.05, mat='porcelain')
        q.ell(a + V(-x * .004, 0, .050) * u, V(.050, .052, .016) * u, 'arm.' + s, rot=(0, x * 6, 0), mat='metal', tint=br, k=.002)
        for i in range(9): w = -1.4 + i * .35; p = a + V(x * (.040 * math.cos(w) + .008), .052 * math.sin(w), .044) * u; q.cap(p, p + V(x * .010, 0, -.045) * u, .0062 * u, bone='arm.' + s, mat='metal', tint=np.array(br) * .8, k=.002)
    T = F.inv; ho = [T(0, .052, -.078), T(0, .078, -.076), T(0, .112, -.076), T(0, .118, -.076)]; tube(c, ho, [(.083 * es, .103 * es), (.084 * es, .104 * es), (.087 * es, .106 * es), (.080 * es, .098 * es)], 'head', pal=[ox, br, ox * .6], pat=lambda i, j: np.where((j < 3) & (j > 0), 1, 0), nu=20, nv=9, depth=.012, folds=3, close=(0, 1)); q.ell(T(0, .052, .035), V(.066, .044, .007) * es, 'head', rot=(20, 0, 0), tint=(.07, .06, .06), k=.004)
    q.chain([T(x * .085 * 1, .046 - .11 * (1 - abs(x)) * 0, -.05) for x in (-1, 1)], [.001, .001], 'head', tint=(.1,) * 3); return c.finish()

@fit
def backbend_crawler():
    c = K('carnival-backbend-crawler', 1.7, 7000, seed=45); c.kind = 'thing'; c.reach = .2; u = 1.72; hp, sp, ch, n = V(0, .52, 1.22), V(0, .26, 1.40), V(0, -.10, 1.36), V(0, -.42, 1.12); hd = V(.01, -.60, 1.20); J = c.J = {'n': 0, 'u': u, 'neck': n + V(0, -.02, .02), 'head': hd, 'top': hd + V(.02, -.06, .32), 'headsize': .17 * u, 'H': 1.7, 'step': 1.0}
    c.bone('hips', hp, sp); c.bone('spine', sp, ch, 'hips'); c.bone('chest', ch, n, 'spine'); c.bone('neck', n, hd, 'chest'); c.bone('head', hd, J['top'], 'neck'); cr, bl = np.array((.62, .56, .44)), np.array((.15, .22, .27)); W = (.70, .65, .57); G = {}
    for s, x in (('L', 1), ('R', -1)):
        j = .05 * x; a, e, w = n + V(x * .30, .02, -.02), V(x * .56, -.42 + j, .58), V(x * .46, -.62 + j, .10); t, k, o = hp + V(x * .16, .02, -.05), V(x * .40, 1.02 - j, .98), V(x * .38, .98 - j, .11); G[s] = (a, e, w, t, k, o); c.bone('arm.' + s, a, e, 'chest'); c.bone('fore.' + s, e, w, 'arm.' + s); c.bone('hand.' + s, w, w + V(0, -.2, -.08), 'fore.' + s); c.bone('thigh.' + s, t, k, 'hips'); c.bone('shin.' + s, k, o, 'thigh.' + s); c.bone('foot.' + s, o, o + V(0, .2, -.08), 'shin.' + s)
    J.update(hips=hp, spine=sp, chest=ch)
    for s, x in (('L', 1), ('R', -1)): a_, e_, w_, t_, k_, o_ = G[s]; J.update({'arm.' + s: a_, 'fore.' + s: e_, 'hand.' + s: w_, 'palm.' + s: w_ + V(0, -.1, 0), 'thigh.' + s: t_, 'shin.' + s: k_, 'foot.' + s: o_, 'toe.' + s: o_ + V(0, .2, -.05)})
    human(c, 'female', thin=.7, tint=W, tris=1500, keep=('head',), mouth=.0, eyetint=(.38, .34, .25), headscale=1.04); F = face(c); my = F.m[1]
    c.paint('human', lambda P: (lambda q: np.where(q[:, 2] > -.02, .0125 - np.hypot(np.abs(q[:, 0]) - .033, q[:, 1] * .8) + .003 * noise(P, 21), -1))(F(P)), (.17, .15, .16)); c.paint('human', lambda P: (lambda q: np.where(q[:, 2] > 0, .0055 - np.abs(q[:, 1] - my - 2 * q[:, 0] ** 2) - .12 * np.clip(np.abs(q[:, 0]) - .020, 0, 1), -1))(F(P)), (.32, .13, .12)); c.paint('human', lambda P: (lambda q: np.where((q[:, 2] > -.02), .0032 - np.abs(np.abs(q[:, 0]) - .033) - .08 * np.clip(-q[:, 1] - .050, 0, 1), -1) * (q[:, 1] < -.008) - (q[:, 1] >= -.008))(F(P)), (.13, .12, .13))
    st = lambda i, j: (j // 2) % 2; pal = [cr, bl, cr * .62, bl * .65]
    ribs = lambda A, T_: .035 * np.exp(-((T_ - .62) / .16) ** 2) * np.sin(T_ * 95) * (np.abs(np.sin(A)) > .15) - .13 * np.exp(-((T_ - .40) / .12) ** 2) * (np.sin(A) > 0)
    tube(c, [hp + V(0, .16, -.10), hp + V(0, .02, .0), sp, lerp(sp, ch, .5) + V(0, 0, .03), ch, lerp(ch, n, .65), n + V(0, -.02, -.0)], [(.13, .12), (.235, .185), (.20, .145), (.205, .155), (.25, .19), (.24, .15), (.10, .09)], ['hips', 'hips', 'spine', 'spine', 'chest', 'chest'], pal=pal, pat=st, nu=22, nv=23, folds=5, depth=.018, creases=(.35,), crease=.03, disp=ribs, close=(1, 0), inner=False)
    tube(c, [lerp(ch, n, .8), n + V(0, -.05, .02), hd + V(0, .045, .03)], [.12, .085, .080], ['chest', 'neck'], 'skin', W, nu=14, nv=8, folds=5, depth=.05, inner=False, part='nk')
    ruff(c, n + V(0, -.09, .055), .09, .27, 10, .045, 'neck', (.60, .55, .45), up=(0, -.55, 1), rows=5, seed=4, pal2=(.15, .20, .24), sag=.2); q = c.part('ends', 'skin', .0085, 1., k=.012)
    for s, x in (('L', 1), ('R', -1)):
        a, e, w, t, k, o = G[s]; tube(c, [lerp(a, n, .55), a + V(0, 0, .01), lerp(a, e, .5), e, lerp(e, w, .4), lerp(e, w, .97)], [.115, .100, .075, .062, .064, .045], ['chest', 'arm.' + s, 'arm.' + s, 'fore.' + s, 'fore.' + s], pal=pal, pat=st, nu=11, nv=19, folds=4, depth=.05, creases=(.25, .55), crease=.08); tube(c, [lerp(t, hp, .45), t + V(x * .03, .05, 0), lerp(t, k, .5), k, lerp(k, o, .35), lerp(k, o, .95)], [.14, .145, .115, .085, .088, .055], ['hips', 'thigh.' + s, 'thigh.' + s, 'shin.' + s, 'shin.' + s], pal=pal, pat=st, nu=12, nv=21, folds=4, depth=.04, creases=(.18, .55), crease=.07)
        H = V(w[0] + x * .01, w[1] - .10, .045); sk = dict(tint=W, k=.012); q.cap(w + V(0, 0, .05), w + V(0, -.02, -.02), .036, .040, 'fore.' + s, **sk); q.ell(H, (.062, .078, .032), 'hand.' + s, **sk)
        for i in range(5):
            an = (i - 1.6) * .33 if i < 4 else -1.25; dr = V(x * math.sin(an), -math.cos(an), 0); L_ = (.17, .20, .19, .15, .13)[i] * 1.1; b = H + dr * .060; m = b + dr * L_ * .42 + V(0, 0, .035); m2 = b + dr * L_ * .76 + V(0, 0, .012); z = b + dr * L_ - V(0, 0, .026); q.chain([H + dr * .03, b, m, m2, z], [.020, .0185, .0150, .0130, .0095], 'hand.' + s, tint=W, k=.006); q.ell(z + V(0, 0, .006), (.007, .010, .005), 'hand.' + s, tint=(.30, .24, .20), k=.001)
        f = dict(mat='leather', tint=(.42, .38, .31), k=.015); q.cap(o + V(0, 0, .02), o + V(0, .02, -.05), .052, .046, 'foot.' + s, **f); q.chain([o + V(0, -.04, -.055), o + V(x * .01, .10, -.06), o + V(x * .02, .22, -.075)], [.046, .048, .030], 'foot.' + s, d=('wrinkle', .006, 14), **f)
    T = F.inv; g = c.rng; es = J['es']; q.ell(T(0, .052, -.088), V(.074, .088, .070) * es, 'head', mat='leather', tint=(.10, .085, .08), k=.006, d=('twist', .010, 12)); q.ell(T(0, .115, -.115), V(.036, .036, .034) * es, 'head', mat='leather', tint=(.10, .085, .08), k=.006, d=('twist', .010, 14))
    at = np.array([T(g.uniform(-.07, .07), .085 - .5 * abs(g.uniform(-.06, .06)), g.uniform(-.06, -.005)) for _ in range(16)]); c.cards('card_hair', at, (0, -.3, -1), (.03, .22), 'head', (.13, .10, .09), .8, 2, .35)
    def an(sp_, w, k=0):
        def f(p):
            h = hold(p) * k; r = {'hips': ((1.5 * S_(p, 2), 0, 2.5 * S_(p) * w), (0, 0, .015 * S_(p, 2))), 'spine': (1.5 * S_(p, 2, .1), 0, 0), 'chest': (-1.5 * S_(p, 2, .1) - 3 * h, 0, -2 * S_(p) * w), 'neck': (-6 * h, 0, 4 * S_(p, 1, .2) * (1 - w)), 'head': (6 * h, 22 * h + 5 * twitch(p, .55) * (1 - w), 4 * S_(p, 1, .4) * (1 - w))}
            for s, x in (('L', 0), ('R', .5)):
                for b, a in (('arm.', x), ('thigh.', x + .5)): l = max(0, S_(p, 1, a + .25)) * w; r[b + s] = (-13 * S_(p, 1, a) * w, 0, 0); r[('fore.' if b == 'arm.' else 'shin.') + s] = ((-20 if b == 'arm.' else 22) * l, 0, 0)
            return r
        return f
    c.anim('idle', 5, an(1, 0), False); c.anim('move', 1.1, an(1, 1), False); c.anim('near', 4.5, an(1, 0, 1), False); return c.finish()
