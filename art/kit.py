"""Creature kit (runs inside Blender). See art/COOKBOOK.md. Blender axes: Z up, creature faces -Y, +X is its left."""
import bpy, sys, os, json, math, time, struct
import numpy as np, openvdb
from mathutils import Matrix, Vector, Quaternion
from mathutils.kdtree import KDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.abspath(os.path.join(ROOT, '..', 'find-proof-art'))
MATS = 'bark moss skin wetskin bone fur leather cloth sack mud stone ice snow straw wood metal scales feather leaves paint concrete rubber porcelain paper carpet glow black eye'.split()
CARDS = ['card_' + k for k in 'hair fur feather moss leaf straw rag needle twig pine fern grass oakleaves corn reed web'.split()]
try: _A = json.load(open(ROOT + '/assets/mat/cards.json'))      # the engine's atlas layout: root of the strand at the smaller v (glTF)
except Exception: _A = {'grid': 3, 'cells': {k: [i % 3, i // 3] for i, k in enumerate('hair fur feather moss leaf straw rag needle twig'.split())}}
GRID = _A['grid']; ATLAS = {n: _A['cells'].get(n[5:]) or _A['cells'][{'pine': 'needle', 'fern': 'needle', 'grass': 'straw', 'oakleaves': 'leaf', 'corn': 'leaf', 'reed': 'straw', 'web': 'hair'}.get(n[5:], 'hair')] for n in CARDS}
V = lambda *a: np.array(a, 'f8')
def unit(v): v = np.asarray(v, 'f8'); return v / (np.linalg.norm(v) + 1e-9)
def lerp(a, b, t): return np.asarray(a, 'f8') * (1 - t) + np.asarray(b, 'f8') * t

# ---------- noise ----------
_L = np.random.default_rng(7).random((32, 32, 32)).astype('f4') * 2 - 1
def noise(p, f=1., s=0):
    q = np.asarray(p, 'f4') * f + s * 7.31 + 100; i = np.floor(q).astype('i4'); t = q - i; t = t * t * (3 - 2 * t); r = 0
    a = i & 31; b = (i + 1) & 31
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (t[..., 0] if dx else 1 - t[..., 0]) * (t[..., 1] if dy else 1 - t[..., 1]) * (t[..., 2] if dz else 1 - t[..., 2])
                r = r + w * _L[(b if dx else a)[..., 0], (b if dy else a)[..., 1], (b if dz else a)[..., 2]]
    return r
def fbm(p, f=1., s=0, o=3): return sum(noise(p, f * 2 ** i, s + i) * .5 ** i for i in range(o))
def detail(kind, amp, f, p, along, s):
    """Added to a distance: positive cuts in. p points, along = coordinate along the limb (0..length)."""
    if kind == 'bark':
        q = p.copy(); q[..., 2] *= .22; n = noise(q, f, s); return amp * (1 - 2 * np.minimum(1, np.abs(n) * 3.2)) * .6 + amp * .5 * noise(p, f * 1.7, s + 3)
    if kind == 'twist':
        a = np.arctan2(p[..., 1] - p[..., 1].mean(), p[..., 0] - p[..., 0].mean()); return amp * np.sin(a * 4 + along * f * 2 + 2 * noise(p, f * .4, s)) * .7 + amp * .5 * noise(p, f, s)
    if kind == 'rib': return amp * np.sin(along * f * 6.283 + noise(p, 2, s) * .8)
    if kind == 'wrinkle': return amp * (1 - np.abs(noise(p * V(1, 1, 2.2), f, s)) * 3).clip(-1, 1) * .7
    if kind == 'crack': return amp * (1 - np.abs(fbm(p, f, s, 2)) * 9).clip(0, 1)
    if kind == 'fold': return amp * np.sin(p[..., 0] * f * 5 + 3 * noise(p * V(1, 1, .3), f * .5, s))
    return -amp * fbm(p, f, s)      # lump

# ---------- shape ----------
class Part:
    def __init__(s, c, name, cell, tris, mat, k): s.c, s.name, s.cell, s.tris, s.mat, s.k, s.P = c, name, cell, tris, mat, k, []
    def _add(s, lo, hi, f, bone, mat, tint, k, d, carve):
        m = d[1] * 1.5 if d else 0
        s.P.append(dict(lo=np.asarray(lo) - m, hi=np.asarray(hi) + m, f=f, bone=bone, mat=mat or s.mat, tint=tint, k=s.k if k is None else k, d=d, carve=carve, s=len(s.P))); return s
    def cap(s, a, b, ra, rb=None, bone='root', mat=None, tint=None, k=None, d=None, carve=False, flat=1.):
        """Tapered capsule a->b. flat < 1 squeezes it along X."""
        a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); rb = ra if rb is None else rb; ab = b - a; L2 = ab @ ab + 1e-9; L = L2 ** .5; r = max(ra, rb)
        def f(p):
            q = p - a; t = np.clip(q @ ab / L2, 0, 1); w = q - t[..., None] * ab
            if flat != 1: w = w * V(1 / flat, 1, 1)
            return (np.sqrt((w * w).sum(-1)) - (ra + (rb - ra) * t)) * (flat if flat < 1 else 1), t * L
        return s._add(np.minimum(a, b) - r, np.maximum(a, b) + r, f, bone, mat, tint, k, d, carve)
    def ell(s, c, r, bone='root', rot=None, mat=None, tint=None, k=None, d=None, carve=False):
        """Ellipsoid; r = radius or (x,y,z); rot = (x,y,z) degrees."""
        c = np.asarray(c, 'f8'); r = np.ones(3) * r; R = rotm(rot) if rot is not None else np.eye(3); m = r.max() if rot is not None else r
        def f(p):
            q = (p - c) @ R; a = np.sqrt(((q / r) ** 2).sum(-1)); g = np.sqrt(((q / r ** 2) ** 2).sum(-1)) + 1e-6; return a * (a - 1) / g, q[..., 1] + r[1]
        return s._add(c - m, c + m, f, bone, mat, tint, k, d, carve)
    def box(s, c, h, r=.02, bone='root', rot=None, **o):
        """Rounded box; h = half sizes."""
        c = np.asarray(c, 'f8'); h = np.asarray(h, 'f8'); R = rotm(rot) if rot is not None else np.eye(3); m = np.linalg.norm(h) + r
        def f(p):
            q = np.abs((p - c) @ R) - h + r; return np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) + np.minimum(q.max(-1), 0) - r, p[..., 2] - c[2]
        o = {**dict(mat=None, tint=None, k=None, d=None, carve=False), **o}; return s._add(c - m, c + m, f, bone, **o)
    def chain(s, pts, r, bones, **o):
        """Capsules through the points; r = list or (start, end); bones = one name or one per segment."""
        n = len(pts); r = np.linspace(r[0], r[1], n) if len(r) == 2 else r
        for i in range(n - 1): s.cap(pts[i], pts[i + 1], r[i], r[i + 1], bones if isinstance(bones, str) else bones[min(i, len(bones) - 1)], **o)
        return s
    def robe(s, rows, bones, folds=9, depth=.12, ragged=.12, open_=True, **o):
        """Thick folded cloth. rows from top to bottom: (x, y, z, rx, ry); bones: one name per row gap."""
        R = np.array(rows, 'f8'); z = R[::-1, 2]; ph = s.c.rng.random() * 9; H = R[0, 2] - R[-1, 2]
        def shape(p):
            g = lambda i: np.interp(p[..., 2], z, R[::-1, i]); x, y = p[..., 0] - g(0), p[..., 1] - g(1); rx, ry = g(3), g(4); a = np.arctan2(y, x); t = np.clip((R[0, 2] - p[..., 2]) / H, 0, 1)
            w = noise(np.stack([np.cos(a) * 1.5, np.sin(a) * 1.5, p[..., 2] * .5], -1), 1.3, ph); fo = np.sin(a * folds + w * 4 + ph) * .6 + np.sin(a * folds * 1.7 + w * 6) * .4
            q = np.sqrt((x / rx) ** 2 + (y / ry) ** 2); d = (q - 1 - depth * fo * t ** .6) * np.minimum(rx, ry) * .8
            hem = R[-1, 2] + ragged * H * (noise(np.stack([np.cos(a) * 3, np.sin(a) * 3, a * 0], -1), 1.6, ph + 4) + .35 * np.sin(a * 13)); th = np.minimum(rx, ry)
            if open_: d = np.maximum(d, -(d + .05 * H ** .5))
            return np.maximum(np.maximum(d, hem - p[..., 2]), p[..., 2] - R[0, 2] - .02)
        for i in range(len(R) - 1):
            b = bones if isinstance(bones, str) else bones[min(i, len(bones) - 1)]; hi, lo = R[i, 2] + (.06 if i == 0 else .0), R[i + 1, 2] - (ragged * H if i == len(R) - 2 else .0)
            def f(p, hi=hi, lo=lo): return np.maximum(shape(p), np.maximum(p[..., 2] - hi - .02, lo - .02 - p[..., 2])), p[..., 2]
            m = np.maximum(R[i], R[i + 1]); q = np.minimum(R[i], R[i + 1]); e = 1 + depth
            s._add([q[0] - m[3] * e, q[1] - m[4] * e, lo], [m[0] + m[3] * e, m[1] + m[4] * e, hi], f, b, **{**dict(mat=None, tint=None, k=.03, d=None, carve=False), **o})
        return s
def rotm(e): x, y, z = np.radians(e); return np.array((Matrix.Rotation(z, 3, 'Z') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(x, 3, 'X')))
def dist(P, p, det=True):
    d, al = P['f'](p)
    if det and P['d']: d = d + detail(P['d'][0], P['d'][1], P['d'][2], p, al, P['s'])
    return d
def evaluate(prims, lo, cell, shape, det=True):
    F = np.full(shape, 9., 'f4'); ax = [lo[i] + cell * np.arange(shape[i]) for i in range(3)]
    for P in sorted(prims, key=lambda P: P['carve']):
        m = P['k'] + 3 * cell; a = np.clip(((P['lo'] - m - lo) / cell).astype(int), 0, shape); b = np.clip(((P['hi'] + m - lo) / cell).astype(int) + 1, 0, shape)
        if (b <= a).any(): continue
        sl = tuple(slice(i, j) for i, j in zip(a, b)); p = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'), -1).astype('f4')
        d = dist(P, p, det).astype('f4'); k = max(P['k'], 1e-4); G = F[sl]
        if P['carve']: x, y = -G, d; h = np.maximum(k - np.abs(x - y), 0) / k; F[sl] = -(np.minimum(x, y) - h * h * k * .25)
        else: h = np.maximum(k - np.abs(G - d), 0) / k; F[sl] = np.minimum(G, d) - h * h * k * .25
    return F
def sample(F, lo, cell, p):
    q = np.clip((p - lo) / cell, 0, np.array(F.shape) - 1.001); i = q.astype(int); t = q - i; r = 0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); r = r + np.prod(np.where(o, t, 1 - t), -1) * F[tuple((i + o).T)]
    return r

class Creature:
    def __init__(s, id, height, tris=7000, seed=1, near='tilt'):
        s.id, s.height, s.tris, s.seed, s.near = id, height, tris, seed, near; s.rng = np.random.default_rng(seed); s.bones = {}; s.order = []; s.parts = []; s.meshes = []; s.cardq = []; s.an = {}; s.kind = 'thing'; s.J = {}; s.ao = 1.; s.dirt = .35; s.tm = time.time(); s.bone('root', (0, 0, 0), (0, 0, .1), None)
    def bone(s, name, head, tail=None, parent='root'):
        if len(s.bones) >= 32: raise ValueError('at most 32 bones')
        s.bones[name] = dict(h=np.asarray(head, 'f8'), t=np.asarray(tail if tail is not None else head, 'f8'), p=parent); s.order.append(name); return name
    def limb(s, name, pts, parent='root'):
        """Chain of bones name0, name1 ... through the points; returns their names."""
        o = []
        for i in range(len(pts) - 1): parent = s.bone(f'{name}{i}', pts[i], pts[i + 1], parent); o.append(parent)
        return o
    def part(s, name='body', mat='skin', cell=None, tris=1., k=.05):
        """A separate closed surface. cell = grid size (default height/150); tris = share of the triangles."""
        p = Part(s, name, cell or s.height / 150, tris, mat, k); s.parts.append(p); return p
    def mesh(s, v, f, w, mat, col, n=None, uv=None, matf=None):
        """Raw triangles. w = bone name or array (n, bones)."""
        v = np.asarray(v, 'f8'); f = np.asarray(f, 'i4')
        if isinstance(w, str): W = np.zeros((len(v), 32), 'f4'); W[:, s.order.index(w)] = 1; w = W
        s.meshes.append(dict(v=v, f=f, w=w, mat=mat, col=np.ones((len(v), 3)) * np.asarray(col), n=vnorm(v, f) if n is None else n, uv=uv, matf=matf)); return s.meshes[-1]
    def eye(s, at, r, bone='head', tint=(1, 1, 1), mat='eye'):
        """Small wet eye ball. Sink it into its socket."""
        v, f = sphere(8, 12); s.mesh(v * r + np.asarray(at), f, bone, mat, tint, n=v)
    def cards(s, kind, at, dirs, size, bone, tint=(1, 1, 1), droop=.5, seg=3, jitter=.25, normal=None):
        """Alpha cards. at (n,3) roots, dirs (n,3), size (width, length), droop = how much they fall. bone = name or list."""
        s.cardq.append((kind, np.atleast_2d(at).astype('f8'), np.atleast_2d(dirs).astype('f8'), size, bone, np.asarray(tint, 'f8'), droop, seg, jitter, normal))
    def fur(s, kind='card_fur', on=None, n=250, size=(.12, .25), where=None, tint=(1, 1, 1), droop=.5, lift=.35, flow=(0, .4, -1), seg=2, part=None):
        """Cards on the finished surface: on = bone names (or None), where = f(points)->mask, flow = combing direction."""
        s.cardq.append(('fur', kind, on, n, size, where, np.asarray(tint, 'f8'), droop, lift, np.asarray(flow, 'f8'), seg, part))

    # ----- finish -----
    def finish(s):
        base = min((P['lo'] for q in s.parts for P in q.P), key=lambda a: a[2], default=V(0, 0, 0)); tot = sum(p.tris for p in s.parts) or 1; used = sum(len(m['f']) for m in s.meshes); cardt = sum((len(c[1]) * c[7] if c[0] != 'fur' else c[3] * c[10]) * 2 for c in s.cardq)
        left = max(1200, s.tris - used - cardt); al = [P for q in s.parts for P in q.P]; s.surf = []; glob = None
        if al:
            lo = np.min([P['lo'] for P in al], 0) - .1; hi = np.max([P['hi'] for P in al], 0) + .1; cell = max((hi - lo).max() / 90, .015); glob = (evaluate(al, lo, cell, np.ceil((hi - lo) / cell).astype(int) + 1, False), lo, cell)
        for q in s.parts:
            ad = [P for P in q.P if not P['carve']]; lo = np.min([P['lo'] for P in ad], 0) - 4 * q.cell; hi = np.max([P['hi'] for P in ad], 0) + 4 * q.cell; cell = q.cell; n = np.prod((hi - lo) / cell)
            if n > 5e6: cell *= (n / 5e6) ** (1 / 3)
            F = evaluate(q.P, lo, cell, np.ceil((hi - lo) / cell).astype(int) + 1); g = openvdb.FloatGrid(3 * cell); g.copyFromArray(np.clip(F, -3 * cell, 3 * cell)); g.transform = openvdb.createLinearTransform(cell); v, quads = g.convertToQuads(0.); v = v + lo
            f = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])
            v, f = decimate(v, f, int(left * q.tris / tot)); G = np.stack([sample(F, lo, cell, v + e) - sample(F, lo, cell, v - e) for e in np.eye(3) * cell * 1.3], -1); G /= np.linalg.norm(G, axis=1)[:, None] + 1e-9
            N = vnorm(v, f)
            if (N * G).sum() < 0: f = f[:, ::-1]; N = -N
            bad = (N * G).sum(1) < .2; N = np.where(bad[:, None], N, G * .7 + N * .3); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
            D = np.stack([dist(P, v.astype('f4'), False) for P in ad], 1); soft = max(cell * 2.5, q.k * .6); E = np.exp(-(D - D.min(1)[:, None]) / soft); W = np.zeros((len(v), 32), 'f4'); T = np.zeros((len(v), 3)); mi = {m: i for i, m in enumerate(dict.fromkeys(P['mat'] for P in ad))}; M = np.full((len(v), len(mi)), 9.)
            for i, P in enumerate(ad):
                j = s.order.index(P['bone']); W[:, j] = np.maximum(W[:, j], E[:, i]); T += E[:, i:i + 1] * np.asarray(P['tint'] if P['tint'] is not None else (1, 1, 1)); M[:, mi[P['mat']]] = np.minimum(M[:, mi[P['mat']]], D[:, i])
            T /= E.sum(1)[:, None]; W = smoothw(W, f, 3); mf = M[f].mean(1).argmin(1); m = s.mesh(v, f, W, None, T, n=N, matf=np.array(list(mi))[mf]); m['part'] = q.name; m['cav'] = np.clip(.5 + sample(F, lo, cell, v + N * cell * 4) / (cell * 8), .35, 1)
        for m in s.meshes:
            if m['mat'] in ('eye', 'glow'): continue
            a = np.ones(len(m['v']))
            if glob:
                for h, w in ((.03, .5), (.08, .35), (.18, .3)): d = h * s.height; a -= w * np.clip(1 - sample(glob[0], glob[1], glob[2], m['v'] + m['n'] * d) / d, 0, 1) * s.ao
            if m.get('own') is not None: a = np.maximum(a, m['own'])
            a = np.clip(a, .12, 1) * m.get('cav', 1); z = m['v'][:, 2]; dn = fbm(m['v'], 5 / s.height ** .5, s.seed, 3); g = 1 - s.dirt * np.clip(dn * 1.4 + .25 + .5 * np.clip(1 - z / (.25 * s.height), 0, 1), 0, 1); m['col'] = np.clip(m['col'], 0, 1) ** 1.7 * (a * g)[:, None]
        s._docards(); s._anims(); return s.write()
    def _docards(s):
        body = [m for m in s.meshes if m['mat'] not in ('eye', 'black', 'glow')]
        for c in s.cardq:
            if c[0] == 'fur':
                _, kind, on, n, size, where, tint, droop, lift, flow, seg, part = c; idx = [s.order.index(b) for b in on] if on else None; pts = []; ns = []; ws = []; cs = []
                for m in body:
                    if part and m.get('part') != part: continue
                    t = m['v'][m['f']]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); ok = np.ones(len(t), bool)
                    if idx is not None: ok &= np.isin(m['w'][m['f'][:, 0]].argmax(1), idx)
                    if where: ok &= where(t.mean(1))
                    pts.append(t.mean(1)[ok]); ns.append(m['n'][m['f'][:, 0]][ok]); ws.append(m['w'][m['f'][:, 0]][ok]); cs.append(np.c_[ar[ok], m['col'][m['f'][:, 0]][ok].mean(1)])
                if not pts or not sum(map(len, pts)): continue
                pts, ns, ws, cs = map(np.concatenate, (pts, ns, ws, cs)); i = s.rng.choice(len(pts), n, p=cs[:, 0] / cs[:, 0].sum()); fl = flow - (ns[i] @ flow)[:, None] * ns[i]; fl /= np.linalg.norm(fl, axis=1)[:, None] + 1e-6; d = ns[i] * lift + fl
                s._cards(kind, pts[i] - ns[i] * size[1] * .04, d, size, ws[i], tint ** 1.7 * np.clip(cs[i, 1:2] * 4, .5, 1.1), droop, seg, .25, ns[i])
            else:
                kind, at, dirs, size, bone, tint, droop, seg, jit, nor = c; W = np.zeros((len(at), 32), 'f4')
                for i in range(len(at)): W[i, s.order.index(bone if isinstance(bone, str) else bone[i % len(bone)])] = 1
                s._cards(kind, at, np.broadcast_to(dirs, at.shape), size, W, np.ones((len(at), 3)) * tint ** 1.7, droop, seg, jit, nor)
    def _cards(s, kind, at, dirs, size, W, tint, droop, seg, jit, nor):
        cx, cy = ATLAS[kind]; v = []; f = []; uv = []; n = []; w = []; col = []
        for i in range(len(at)):
            d = unit(unit(dirs[i]) + s.rng.normal(0, jit, 3)); L = size[1] * s.rng.uniform(.7, 1.25); wd = size[0] * s.rng.uniform(.75, 1.2) / 2; nn = unit(nor[i] if nor is not None and np.ndim(nor) == 2 else (at[i] * V(1, 1, 0) + V(0, -.01, 0)) if nor is None else nor); sd = np.cross(d, nn); sd = unit(sd) if np.linalg.norm(sd) > .05 else unit(np.cross(d, V(1, .3, 0))); p = at[i].copy(); b = len(v); m0 = s.rng.random() < .5
            for j in range(seg + 1):
                t = j / seg
                for e in (-1, 1): v.append(p + sd * wd * e); uv.append(((cx + .02 + .96 * ((e > 0) ^ m0)) / GRID, (cy + .012 + .97 * t) / GRID)); n.append(unit(nn + V(0, 0, .25))); w.append(W[i]); col.append(tint[i] * (.55 + .5 * t))
                if j < seg: d = unit(d + V(0, 0, -1) * droop / seg); p = p + d * L / seg; f += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 2), (b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2)]
        s.mesh(v, f, np.array(w), kind, np.array(col), n=np.array(n), uv=np.array(uv))
    # ----- animation: s.an[name] = (seconds, fn(phase 0..1) -> {bone: (rx, ry, rz) degrees or ((rx,ry,rz),(dx,dy,dz))}) -----
    def anim(s, name, seconds, fn, add=True):
        """add=True plays on top of the automatic one."""
        s.an.setdefault(name, []).append((seconds, fn, add))
    def _anims(s):
        s.clips = {}
        for name in ('idle', 'move', 'near'):
            au = AUTO.get((s.kind, name)); ex = s.an.get(name, [])
            if name == 'move' and not au and not ex: continue
            fs = ([] if any(not e[2] for e in ex) else [au or AUTO[('thing', name if name != 'move' else 'idle')]]) + [e[1] for e in ex]; T = ex[0][0] if ex else {'idle': 5., 'move': s.J.get('step', 1.6), 'near': 4.}[name]; K = max(9, int(T * 7)) if name != 'move' else 17; out = {}
            for k in range(K):
                r = {}
                for fn in fs:
                    for b, a in (fn(s, k / (K - 1)) if fn in AUTO.values() else fn(k / (K - 1))).items():
                        if b not in s.bones: continue
                        a = a if np.ndim(a[0]) else (a, (0, 0, 0)); o = r.setdefault(b, [np.zeros(3), np.zeros(3)]); o[0] += a[0]; o[1] += a[1]
                for b, (e, t) in r.items(): out.setdefault(b, []).append((rotq(e), t))
            s.clips[name] = (T, K, out)
    # ----- GLB -----
    def write(s):
        z0 = min(m['v'][:, 2].min() for m in s.meshes); Y = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1); B = bytearray(); views = []; acc = []; nb = len(s.order)
        def put(a, ct, ty, target=None, norm=False, mm=False):
            while len(B) % 4: B.append(0)
            views.append({'buffer': 0, 'byteOffset': len(B), 'byteLength': a.nbytes, **({'target': target} if target else {}), **({'byteStride': a.strides[0]} if target == 34962 else {})}); B.extend(a.tobytes())
            acc.append({'bufferView': len(views) - 1, 'componentType': ct, 'count': len(a), 'type': ty, **({'normalized': True} if norm else {}), **({'min': a.min(0).tolist() if a.ndim > 1 else [float(a.min())], 'max': a.max(0).tolist() if a.ndim > 1 else [float(a.max())]} if mm else {})}); return len(acc) - 1
        G = {}
        for m in s.meshes:
            mf = np.array([m['mat']] * len(m['f'])) if m['matf'] is None else m['matf']
            for k in dict.fromkeys(mf.tolist()):
                f = m['f'][mf == k]; k = next((x for x in G if x.startswith('card')), k) if k.startswith('card') else k; u, inv = np.unique(f, return_inverse=True); g = G.setdefault(k, dict(v=[], n=[], c=[], w=[], uv=[], f=[], o=0)); g['v'].append(m['v'][u]); g['n'].append(m['n'][u]); g['c'].append(m['col'][u]); g['w'].append(m['w'][u][:, :nb]); g['uv'].append(m['uv'][u] if m['uv'] is not None else np.zeros((len(u), 2))); g['f'].append(inv.reshape(-1, 3) + g['o']); g['o'] += len(u)
        prims = []; tris = 0
        for k, g in G.items():
            v, n, c, w, uv, f = (np.concatenate(g[x]) for x in ('v', 'n', 'c', 'w', 'uv', 'f')); v = v - V(0, 0, 0); j = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, j, 1)
            if ww.shape[1] < 4: ww = np.pad(ww, ((0, 0), (0, 4 - ww.shape[1]))); j = np.pad(j, ((0, 0), (0, 4 - j.shape[1])))
            ww = ww / (ww.sum(1)[:, None] + 1e-9); q = np.round(ww * 255).astype('i4'); q[:, 0] += 255 - q.sum(1); j = np.where(q > 0, j, 0); at = {'POSITION': put(Y(v).astype('<f4'), 5126, 'VEC3', 34962, mm=True)}
            at['NORMAL'] = put(np.pad(np.round(Y(n) * 127).clip(-127, 127).astype('i1'), ((0, 0), (0, 1))), 5120, 'VEC3', 34962, True); at['COLOR_0'] = put(np.pad(np.round(np.clip(c, 0, 1) * 255).astype('u1'), ((0, 0), (0, 1)), constant_values=255), 5121, 'VEC4', 34962, True); at['JOINTS_0'] = put(j.astype('u1'), 5121, 'VEC4', 34962); at['WEIGHTS_0'] = put(q.clip(0, 255).astype('u1'), 5121, 'VEC4', 34962, True)
            if k.startswith('card'): at['TEXCOORD_0'] = put(uv.astype('<f4'), 5126, 'VEC2', 34962)
            idx = f.reshape(-1); prims.append({'attributes': at, 'indices': put(idx.astype('<u2' if len(v) < 65535 else '<u4'), 5123 if len(v) < 65535 else 5125, 'SCALAR', 34963), 'material': len(prims)}); tris += len(f)
        nodes = []; ib = np.zeros((nb, 16), '<f4')
        for i, b in enumerate(s.order):
            q = s.bones[b]; h = Y(q['h']); p = Y(s.bones[q['p']]['h']) if q['p'] else V(0, 0, 0); nodes.append({'name': b, 'translation': (h - p).tolist(), 'children': [s.order.index(x) for x in s.order if s.bones[x]['p'] == b]}); ib[i] = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -h[0], -h[1], -h[2], 1]
            if not nodes[-1]['children']: del nodes[-1]['children']
        an = []
        for name, (T, K, out) in s.clips.items():
            t = put(np.linspace(0, T, K).astype('<f4'), 5126, 'SCALAR', mm=True); sm = []; ch = []
            for b, ks in out.items():
                qs = np.array([k[0] for k in ks]); i = s.order.index(b)
                for k in range(1, K): qs[k] *= 1 if qs[k] @ qs[k - 1] >= 0 else -1
                sm.append({'input': t, 'output': put(qs.astype('<f4'), 5126, 'VEC4')}); ch.append({'sampler': len(sm) - 1, 'target': {'node': i, 'path': 'rotation'}}); tr = np.array([k[1] for k in ks])
                if np.abs(tr).max() > 1e-5: sm.append({'input': t, 'output': put((Y(tr) + np.array(nodes[i]['translation'])).astype('<f4'), 5126, 'VEC3')}); ch.append({'sampler': len(sm) - 1, 'target': {'node': i, 'path': 'translation'}})
            an.append({'name': name, 'samplers': sm, 'channels': ch})
        nodes.append({'name': s.id, 'mesh': 0, 'skin': 0}); js = {'asset': {'version': '2.0', 'generator': 'find-proof kit'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': [0, len(nodes) - 1]}], 'nodes': nodes, 'materials': [{'name': k, 'doubleSided': k.startswith('card') or k == 'black', 'pbrMetallicRoughness': {'roughnessFactor': .15 if k == 'eye' else .9, 'metallicFactor': 0}} for k in G], 'skins': [{'joints': list(range(nb)), 'skeleton': 0, 'inverseBindMatrices': put(ib, 5126, 'MAT4')}], 'animations': an, 'meshes': [{'name': s.id, 'primitives': prims}]}
        while len(B) % 4: B.append(0)
        js['bufferViews'] = views; js['accessors'] = acc; js['buffers'] = [{'byteLength': len(B)}]; t = json.dumps(js, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); out = f'{ROOT}/assets/creatures'; os.makedirs(out, exist_ok=True); fn = f'{out}/{s.id}.glb'
        open(fn, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(B)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); top = max(m['v'][:, 2].max() for m in s.meshes)
        warn = ([f'{len(G)} materials (max 5)'] if len(G) > 5 else []) + ([f'z0={z0:.2f}'] if z0 < -.7 or z0 > .1 and s.kind != 'float' else [])
        print(f'OK {s.id}: {tris} tris, {os.path.getsize(fn) // 1024} KB, height {top:.2f}, {nb} bones, {list(G)}, {time.time() - s.tm:.1f} s', *warn, flush=True); return fn

# ---------- mesh helpers ----------
def rotq(e): q = Matrix(rotm(e)).to_quaternion(); return np.array([q.x, q.z, -q.y, q.w])
def vnorm(v, f):
    v = np.asarray(v, 'f8'); f = np.asarray(f); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); N = np.zeros_like(v)
    for i in range(3): np.add.at(N, f[:, i], n)
    return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
def smoothw(W, f, it):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); c = np.bincount(e[:, 0], minlength=len(W))[:, None] + 1
    for _ in range(it): S = W.copy(); np.add.at(S, e[:, 0], W[e[:, 1]]); W = S / c
    return W / (W.sum(1)[:, None] + 1e-9)
def sphere(a, b):
    t = np.linspace(0, np.pi, a + 1); p = np.arange(b) * 2 * np.pi / b; v = np.array([[math.sin(i) * math.cos(j), math.sin(i) * math.sin(j), math.cos(i)] for i in t for j in p]); f = []
    for i in range(a):
        for j in range(b): k = (j + 1) % b; f += [(i * b + j, i * b + b + j, i * b + b + k), (i * b + j, i * b + b + k, i * b + k)]
    return v, np.array(f)
def decimate(v, f, n, keep=None):
    if len(f) <= n: return v, f
    me = bpy.data.meshes.new('d'); me.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / len(f)
    if keep is not None:
        g = o.vertex_groups.new(name='k')
        for w in np.unique(keep): g.add(np.nonzero(keep == w)[0].tolist(), float(w), 'REPLACE')
        m.vertex_group = 'k'; m.invert_vertex_group = True; m.vertex_group_factor = 1.
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; e.calc_loop_triangles(); V2 = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', V2); F2 = np.empty(len(e.loop_triangles) * 3, 'i4'); e.loop_triangles.foreach_get('vertices', F2); bpy.data.objects.remove(o); return V2.reshape(-1, 3), F2.reshape(-1, 3)

# ---------- ready anatomies: bones + joints; they return J (dict of joints), shape is added after ----------
def biped(c, H=None, arm=1., leg=1., hunch=0., neck=1., shoulder=1., head=1., finger=1., spread=8., elbow=12., knee=4., step=1.6, lean=0., asym=.04, sit=False):
    """Human proportions for total height H, changed by factors. hunch in degrees (0-70), spread = arms away from the body, elbow and knee = bend in degrees. Fingers: 'f0.L'(thumb)..'f4.L'."""
    H = H or c.height; c.kind = 'biped'; L0 = .885 * leg; sp = .50; nk = .10 * neck; hd = .17 * head; total = L0 + (sp + nk) * math.cos(math.radians(hunch * .55)) + hd * 1.15; u = H / total; J = {'u': u, 'H': H, 'step': step, 'headsize': hd * u, 'girth': u, 'fk': finger}
    up = lambda deg: V(0, -math.sin(math.radians(deg)), math.cos(math.radians(deg))); hip = V(0, 0, L0 * u); r = c.rng; spn = hip + up(lean + hunch * .2) * .10 * u; che = spn + up(lean + hunch * .5) * .18 * u; nec = che + up(lean + hunch * .95) * .22 * u; hea = nec + up(lean + hunch * 1.1) * nk * u
    J.update(hips=hip, spine=spn, chest=che, neck=nec, head=hea, top=hea + V(0, -.02, 1) * hd * u); par = 'root'
    for a, b in (('hips', 'spine'), ('spine', 'chest'), ('chest', 'neck'), ('neck', 'head'), ('head', 'top')): c.bone(a, J[a], J[b], par); par = a
    for sd, x in (('L', 1), ('R', -1)):
        off = 1 + asym * x; sh = nec + V(x * .185 * shoulder * u, .01 * u, (-.045 - asym * x * .5) * u); cl = nec + V(x * .03 * u, 0, -.03 * u); c.bone('clav.' + sd, cl, sh, 'chest'); s, cs = math.sin(math.radians(spread + 2 * x)), math.cos(math.radians(spread + 2 * x)); e0 = math.radians(hunch * .15 - 4); e1 = math.radians(elbow + hunch * .15 + 3 * x)
        el = sh + V(x * s, -math.sin(e0) * cs, -math.cos(e0) * cs) * .285 * arm * off * u; wr = el + V(x * s * .8, -math.sin(e1), -math.cos(e1)) * .265 * arm * off * u; d = unit(wr - el); ha = wr + d * .10 * u * (.6 + .4 * finger); c.bone('arm.' + sd, sh, el, 'clav.' + sd); c.bone('fore.' + sd, el, wr, 'arm.' + sd); c.bone('hand.' + sd, wr, ha, 'fore.' + sd)
        J.update({'clav.' + sd: cl, 'arm.' + sd: sh, 'fore.' + sd: el, 'hand.' + sd: wr, 'palm.' + sd: ha})
        for i in range(5):
            y = (i - 2.5) * .021 if i else -.045; b = ha + V(0, y, 0) * u + d * (-.055 if i == 0 else [0, .0, .006, .0, -.008][i]) * u; t = unit(d + V(-x * .12, -.75 if i == 0 else (i - 2.5) * .09, 0)); ln = [.065, .078, .088, .08, .062][i] * finger * (1 + r.uniform(-.06, .16) * (finger > 1.1)) * u; c.bone(f'f{i}.{sd}', b, b + t * ln, 'hand.' + sd); J[f'f{i}.{sd}'] = b; J[f't{i}.{sd}'] = b + t * ln
        h = hip + V(x * .095 * u, 0, -.02 * u); k = math.radians(knee + 2 * x); kn = h + V(x * .02, -math.sin(k), -math.cos(k)) * (.42 * leg * u); an = V(h[0] + x * .035 * u, .05 * u, .085 * u); kn[2] = an[2] + (h[2] - an[2]) * .49; to = V(an[0] + x * .025 * u, an[1] - .15 * u, .02 * u)
        c.bone('thigh.' + sd, h, kn, 'hips'); c.bone('shin.' + sd, kn, an, 'thigh.' + sd); c.bone('foot.' + sd, an, to, 'shin.' + sd); J.update({'thigh.' + sd: h, 'shin.' + sd: kn, 'foot.' + sd: an, 'toe.' + sd: to})
    c.J = J; return J
BASE = {'hips': (0, .01, .92), 'spine': (0, .01, 1.02), 'chest': (0, .015, 1.19), 'neck': (0, .03, 1.41), 'head': (0, .0, 1.51), 'top': (0, -.02, 1.69)}
for _s, _x in (('L', 1), ('R', -1)):
    BASE.update({'clav.' + _s: (_x * .03, .02, 1.385), 'arm.' + _s: (_x * .19, .035, 1.37), 'fore.' + _s: (_x * .285, .035, 1.12), 'hand.' + _s: (_x * .372, -.03, .885), 'palm.' + _s: (_x * .405, -.06, .80), 'thigh.' + _s: (_x * .095, .01, .90), 'shin.' + _s: (_x * .125, .03, .49), 'foot.' + _s: (_x * .172, .085, .085), 'toe.' + _s: (_x * .205, -.07, .02)})
    for _i, (_a, _b) in enumerate((((.385, -.096, .855), (.40, -.14, .814)), ((.40, -.092, .807), (.42, -.133, .751)), ((.41, -.072, .795), (.43, -.108, .728)), ((.413, -.057, .79), (.43, -.078, .722)), ((.415, -.033, .794), (.425, -.028, .73)))): BASE[f'f{_i}.{_s}'] = (_x * _a[0], *_a[1:]); BASE[f't{_i}.{_s}'] = (_x * _b[0], *_b[1:])
NEXT = {'hips': 'spine', 'spine': 'chest', 'chest': 'neck', 'neck': 'head', 'head': 'top', 'clav': 'arm', 'arm': 'fore', 'fore': 'hand', 'hand': 'palm', 'thigh': 'shin', 'shin': 'foot', 'foot': 'toe', **{f'f{i}': f't{i}' for i in range(5)}}
RAD = {'hips': .15, 'spine': .14, 'chest': .15, 'neck': .06, 'head': .10, 'clav': .07, 'arm': .045, 'fore': .036, 'hand': .032, 'thigh': .075, 'shin': .05, 'foot': .04}
def human(c, sex='male', thin=.8, mat='skin', tint=(1, 1, 1), tris=4500, keep=None, face='gaunt', mouth=0., eyes=True, eyetint=(1, 1, 1), headscale=1., jaw=0.):
    """Real human body (CC0 base mesh) bent onto biped(). thin = girth (.55 starved, 1 normal, 1.4 heavy). keep = only these bones, e.g. ('head','neck','hand','fore') under a robe.
    face: 'normal' | 'gaunt' (sunken cheeks, deep sockets) | 'blank' (no features) | 'hollow' (black pit). mouth 0..1 opens it unnaturally; jaw lengthens the lower face. eyes=False: empty black sockets."""
    J = c.J; u = J['u']; z = np.load(f'{SRC}/human/base.npz'); v = z[sex + '_v'].astype('f8'); q = z[sex + '_f']; f = np.concatenate([q[:, [0, 1, 2]], q[q[:, 2] != q[:, 3]][:, [0, 2, 3]]]); E = z[sex + '_eyes'].astype('f8'); sc = 1.69 / v[:, 2].max(); v *= sc; E *= sc
    names = [b for b in c.order if b.split('.')[0] in NEXT]; seg = {}
    for b in names:
        k, _, sd = b.partition('.'); n = NEXT[k] + ('.' + sd if sd else ''); seg[b] = (np.array(BASE[b]), np.array(BASE[n]), J[b], J[n])
    D = np.zeros((len(v), len(names)))
    for i, b in enumerate(names):
        a, e = seg[b][:2]; ab = e - a; t = np.clip((v - a) @ ab / (ab @ ab), 0, 1); D[:, i] = np.linalg.norm(v - a - t[:, None] * ab, axis=1) / RAD.get(b.split('.')[0], .011 if b[0] == 'f' else .05)
        if b.endswith('.L'): D[:, i] += 9 * (v[:, 0] < -.005)
        if b.endswith('.R'): D[:, i] += 9 * (v[:, 0] > .005)
        if b[:5] in ('thigh', 'shin.', 'foot.'): D[:, i] += 9 * (np.abs(v[:, 0]) > .26)
        if b == 'head': D[:, i] += 9 * (v[:, 2] < 1.43)
        if b == 'hand.L' or b == 'hand.R': D[:, i] *= 1.0
    w = 1 / (D + .15) ** 5; w /= w.sum(1)[:, None]; w = smoothw(w, f, 5); hw = w[:, names.index('head')]; col = np.ones((len(v), 3)) * np.asarray(tint)
    # face, in base pose metres: front is -y
    front = np.clip((-.02 - v[:, 1]) / .05, 0, 1) * (v[:, 2] > 1.42); mo = V(0, E[0, 1] - .012, 1.495 if sex == 'male' else 1.455); blob = lambda p, r: np.exp(-(((v - p) / r) ** 2).sum(1))
    if sex == 'female': hw = hw * (v[:, 2] > 1.4)
    if face == 'gaunt' or face == 'normal':
        g = 1. if face == 'gaunt' else .35
        for e in E: b = blob(e, V(.021, .04, .017)); v[:, 1] += b * .012 * g; col *= (1 - .75 * g * b)[:, None]; sgn = np.sign(e[0]); b = blob(V(sgn * .047, e[1] + .02, mo[2] + .018), V(.016, .04, .022)); v[:, 0] -= b * .013 * g * sgn; col *= (1 - .25 * g * b)[:, None]
    if face in ('blank', 'hollow'):
        ce = V(0, -.012, (E[0, 2] + mo[2]) / 2 + .012); R = V(.069, .088, .105); d = v - ce; k = np.sqrt(((d / R) ** 2).sum(1)); m = np.clip((-.035 - d[:, 1]) / .03, 0, 1) * (np.abs(d[:, 2]) < .11) * (hw > .4); t = ce + d / k[:, None]; v = v + (t - v) * m[:, None] * .97
        if face == 'hollow': b = np.clip(1.25 - np.sqrt((d[:, 0] / .052) ** 2 + (d[:, 2] / .075) ** 2), 0, 1) * m; b = b * b * (3 - 2 * b); v[:, 1] += b * .085; col *= (1 - .985 * np.clip(b * 1.6, 0, 1))[:, None]
    if jaw or mouth:
        k = np.clip((mo[2] + .003 - v[:, 2]) / .03, 0, 1) * front * (v[:, 2] > 1.425); v[:, 2] -= k * (.05 * jaw + .035 * mouth)
        if mouth: b = np.exp(-(((v - mo + V(0, 0, .014 * mouth)) / V(.016 + .006 * mouth, .05, .010 + .026 * mouth)) ** 2).sum(1) ** 2) * front; v[:, 1] += b * .055; col *= (1 - .97 * np.clip(b * 1.5, 0, 1))[:, None]
    # bend
    out = np.zeros_like(v); hs = headscale
    for i, b in enumerate(names):
        a, e, a2, e2 = seg[b]; l, l2 = np.linalg.norm(e - a), np.linalg.norm(e2 - a2); k = b.split('.')[0]; d0, d1 = unit(e - a), unit(e2 - a2); R = np.array(Vector(d0).rotation_difference(Vector(d1)).to_matrix())
        if k == 'head': R = np.array(Matrix.Rotation(math.atan2(-d1[1], d1[2]) * .35, 3, 'X')); st = gi = J['headsize'] / .17 * hs; q0 = (v - a)
        else: st = l2 / l; gi = u * (thin if k in ('hips', 'spine', 'chest', 'arm', 'fore', 'thigh', 'shin', 'clav') else .5 + .5 * thin if k in ('hand', 'neck', 'foot') else .45 + .55 * thin); q0 = v - a
        t = (q0 @ d0)[:, None] * d0; p = (t * st + (q0 - t) * gi) @ R.T + a2; out += p * w[:, i:i + 1]
        if k == 'head': Eh = ((E - a) * st) @ R.T + a2; hR = R; hst = st
    v = out; n = vnorm(v, f); W = np.zeros((len(v), 32), 'f4')
    for i, b in enumerate(names): W[:, c.order.index(b)] = w[:, i]
    dom = np.array([b.split('.')[0] for b in names])[w.argmax(1)]
    if keep: ok = np.isin(dom, [x for k in keep for x in ([k] + ([f'f{i}' for i in range(5)] if k == 'hand' else []))]); f = f[ok[f].all(1)]; u_, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); v, n, W, col, dom = v[u_], n[u_], W[u_], col[u_], dom[u_]
    imp = np.where(dom == 'head', 1., np.where((dom == 'hand') | np.char.startswith(dom.astype(str), 'f'), .75, .1)); v2, f2 = decimate(v, f, tris); kd = KDTree(len(v))
    for i, p in enumerate(v): kd.insert(p, i)
    kd.balance(); ix = np.array([kd.find(p)[1] for p in v2]); m = c.mesh(v2, f2, W[ix], mat, col[ix], n=n[ix]); m['part'] = 'human'; m['own'] = np.full(len(v2), .55); fwd = hR @ V(0, -1, 0); J['eyes'] = Eh; J['es'] = hst; J['fwd'] = fwd; J['mouth'] = ((mo - np.array(BASE['head'])) * hst) @ hR.T + J['head']
    if eyes and face in ('normal', 'gaunt'):
        for e in Eh: c.eye(e - fwd * .004 * hst, .0125 * hst, tint=eyetint)
    return m

def quadruped(c, H=None, length=1.15, legs=.62, neck=.42, neckup=40., headlen=.34, tail=.5, tailup=-50., girth=1., thin=1., crouch=0., foot='paw', mat='fur', tint=(1, 1, 1), step=1.1, ribs=.5, paws=1., part=None, k=.07):
    """Four-legged body to shoulder height; H = height of the back. All lengths are factors of H. foot: paw | hoof | hand. Returns J: head = skull base, face = nose direction point. Add a head with skull() or beasthead()."""
    H = H or c.height * .72; c.kind = 'quad'; J = {'H': H, 'step': step, 'headlen': headlen * H}; r = c.rng; Lb = length * H; zs, zh = H * (1 - crouch * .25), H * (.97 - crouch * .1); leg = legs * H
    P = lambda *a: V(*a) * H; hips = V(0, Lb * .42, zh * .9); mid = V(0, Lb * .05, zh * .93); che = V(0, -Lb * .28, zs * .9); a = math.radians(neckup); nk = che + V(0, -Lb * .14, .03 * H); hd = nk + V(0, -math.cos(a), math.sin(a)) * neck * H; nose = hd + V(0, -math.cos(math.radians(18)), -math.sin(math.radians(18))) * headlen * H
    c.bone('hips', hips, mid); c.bone('spine', mid, che, 'hips'); c.bone('chest', che, nk, 'spine'); nm = lerp(nk, hd, .5) + V(0, .02 * H, -.01 * H); c.bone('neck', nk, nm, 'chest'); c.bone('neck2', nm, hd, 'neck'); c.bone('head', hd, nose, 'neck2'); ta = math.radians(tailup); tp = [hips + V(0, .13 * H, .03 * H)]
    if tail:
        for i in range(3): tp.append(tp[-1] + V(r.normal(0, .02), math.cos(ta), math.sin(ta)) * tail * H / 3); ta -= .15
        c.limb('tail', tp, 'hips')
    g = girth; q = part or c.part('body', mat, k=k * H); w = .155 * g * thin * H; o = dict(tint=tint); rb = ('rib', .011 * H * ribs, 7.5 / H * 1., ) if ribs else None
    q.cap(che + V(0, .02, -.04) * H, mid + V(0, 0, -.02) * H, .205 * g * H, .165 * g * H, 'spine', flat=.62 * thin ** .4, d=('rib', .012 * H * ribs, 9 / H) if ribs else None, **o); q.cap(mid + V(0, 0, .02) * H, hips, .125 * g * thin * H, .14 * g * thin * H, 'hips', flat=.8, **o); q.cap(che + V(0, -.05, -.02) * H, nk + V(0, .02, -.05) * H, .17 * g * H, .12 * g * H, 'chest', flat=.75, **o)
    q.chain([hips + V(0, .08, .09) * H, mid + V(0, 0, .11 * thin) * H, che + V(0, .05, .13) * H, nk + V(0, .03, .07) * H], [.03 * H] * 4, ['hips', 'spine', 'chest'], d=('lump', .012 * H, 14 / H), **o); q.chain([nk + V(0, .04, 0) * H, nm, hd], [.125 * g * thin ** .5 * H, .092 * g * thin ** .5 * H, .072 * H], ['neck', 'neck2'], flat=.85, **o)
    if tail: q.chain(tp, [.04 * H, .012 * H], ['tail0', 'tail1', 'tail2'], **o)
    J.update(hips=hips, spine=mid, chest=che, neck=nk, head=hd, nose=nose, tail=tp[-1])
    for sd, x in (('L', 1), ('R', -1)):
        j = r.normal(0, .03, 4) * H; X = x * .115 * g * thin ** .3 * H
        s0 = che + V(X * .8, -.04 * H, -.02 * H); el = V(X * 1.15, che[1] + .07 * H, leg * .92 - crouch * .1 * H); wr = V(X * 1.0, che[1] - .02 * H + j[0], leg * .42); an = V(X * 1.05, che[1] - .02 * H + j[0], .075 * H); toe = an + V(x * .01, -.085, -.055) * H
        for b, p, t, pa in (('fleg0.', s0, el, 'chest'), ('fleg1.', el, wr, 'fleg0.' + sd), ('fleg2.', wr, an, 'fleg1.' + sd), ('ffoot.', an, toe, 'fleg2.' + sd)): c.bone(b + sd, p, t, pa)
        q.cap(s0, el, .095 * g * thin ** .7 * H, .058 * thin ** .5 * H, 'fleg0.' + sd, flat=.7, **o); q.cap(el, wr, .052 * thin ** .5 * H, .027 * H, 'fleg1.' + sd, k=.03 * H, **o); q.cap(wr, an, .03 * H, .023 * H, 'fleg2.' + sd, k=.02 * H, **o)
        h0 = hips + V(X * .75, .0, -.02 * H); kn = V(X * 1.25, hips[1] - .10 * H, leg * .98 - crouch * .1 * H); hk = V(X * 1.0, hips[1] + .17 * H + j[1], leg * .52); ah = V(X * 1.05, hips[1] + .10 * H + j[1], .075 * H); th = ah + V(x * .01, -.085, -.055) * H
        for b, p, t, pa in (('hleg0.', h0, kn, 'hips'), ('hleg1.', kn, hk, 'hleg0.' + sd), ('hleg2.', hk, ah, 'hleg1.' + sd), ('hfoot.', ah, th, 'hleg2.' + sd)): c.bone(b + sd, p, t, pa)
        q.cap(h0, kn, .12 * g * thin ** .8 * H, .06 * thin ** .5 * H, 'hleg0.' + sd, flat=.62, **o); q.cap(kn, hk, .056 * thin ** .5 * H, .024 * H, 'hleg1.' + sd, k=.03 * H, **o); q.cap(hk, ah, .03 * H, .022 * H, 'hleg2.' + sd, k=.015 * H, **o)
        for b, p, t in (('ffoot.', an, toe), ('hfoot.', ah, th)):
            b += sd; J[b] = p
            if foot == 'hoof': q.cap(p, p + V(0, -.03, -.035) * H, .024 * H, .03 * H, b, k=.01 * H, **o); q.cap(p + V(0, -.032, -.04) * H, p + V(0, -.045, -.06) * H, .032 * H, .038 * H, b, mat='bone', k=.004, tint=(.25, .22, .2))
            else:
                q.cap(p, p + V(0, -.05, -.045) * H, .028 * H, .034 * H * paws, b, k=.02 * H, **o); ln = 2.4 if foot == 'hand' else 1.
                for i in range(4): a = (i - 1.5) * .27; e = p + V(math.sin(a) * .06 * ln ** .5, -.05 - .055 * math.cos(a) * ln * paws, -.06) * H; q.cap(p + V((i - 1.5) * .015, -.045, -.045) * H, e, .017 * H * paws, .014 * H * paws / ln ** .3, b, k=.008 * H, **o); q.cap(e, e + V(math.sin(a) * .015, -.032, -.008) * H, .008 * H, .002 * H, b, mat=None, k=.002, tint=(.2, .18, .16))
    c.J = J; return J

def frame(at, nose):
    """Matrix for a head: local x left, y forward (nose), z up."""
    y = unit(np.asarray(nose) - at); x = unit(np.cross(V(0, 0, 1), -y)); return np.stack([x, y, np.cross(y, x) * -1 if np.cross(y, x)[2] < 0 else np.cross(y, x)], 1)
SK = {  # width, cranium height, snout width, snout height, eye position, eye size, cheek, teeth, jaw gap
    'deer': (.21, .20, .062, .075, .42, .066, .165, 'back', .02), 'fox': (.24, .20, .055, .055, .42, .068, .20, 'fang', .05), 'wolf': (.27, .23, .075, .075, .42, .06, .23, 'fang', .06), 'bear': (.31, .28, .10, .10, .46, .055, .27, 'fang', .06), 'horse': (.19, .20, .075, .10, .34, .052, .14, 'front', .03), 'cow': (.27, .20, .085, .085, .36, .060, .19, 'back', .03),
    'goat': (.23, .21, .06, .075, .40, .066, .16, 'back', .03), 'boar': (.24, .26, .065, .075, .33, .05, .20, 'tusk', .04), 'croc': (.20, .13, .09, .055, .25, .045, .16, 'saw', .05), 'ape': (.50, .52, .20, .17, .60, .12, .36, 'fang', .08), 'human': (.56, .60, .16, .14, .66, .13, .34, 'front', .05), 'cat': (.38, .34, .10, .10, .50, .11, .30, 'fang', .06), 'bird': (.24, .23, .055, .06, .30, .085, .10, None, .015), 'owl': (.55, .50, .10, .12, .52, .16, .26, None, .02)}
def skull(c, kind, at, nose, bone='head', gape=0., tint=(.86, .80, .68), jaw=True, cell=None, tris=.35, long=1., eyes=None, seed=0, cracks=1.):
    """Bare weathered animal skull from the skull base `at` to the nose tip `nose` (SK lists the kinds; 'bird' has a long bill: long=1 raven, 1.8 heron). gape = jaw open in degrees. eyes = (r,g,b) puts dim wet eyes deep in the sockets. Returns fn(x,y,z) -> world point (skull lengths)."""
    at = np.asarray(at, 'f8'); L = np.linalg.norm(np.asarray(nose) - at); R = frame(at, nose); wd, ch, sw, sh, ey, es, zy, teeth, gap = SK[kind]; q = c.part('skull', 'bone', cell or L / 62, tris, k=.045 * L); T = lambda x, y, z: at + R @ (V(x, y, z) * L); e = np.degrees(np.array(Matrix(R).to_euler())); d = ('crack', .006 * L * cracks, 7 / L); bird = kind in ('bird', 'owl'); o = dict(tint=tint, bone=bone); cy = .16 if not bird else wd * .5; dk = dict(bone=bone, carve=True, mat='black', k=.012 * L)
    q.ell(T(0, cy, .02), V(wd * .47, .20 if not bird else wd * .62, ch * .5) * L, rot=e, d=d, **o); q.cap(T(0, cy + .1, .03 + ch * .08), T(0, ey + .10, .0 + sh * .55), ch * .36 * L, sh * .75 * L, k=.06 * L, **o)
    if bird:
        n = 7; ln = long; pts = [T(0, ey + (1 - ey) * i / (n - 1), .02 - .05 * (i / (n - 1)) ** 2.2 / ln) for i in range(n)]; rr = [sw * (1 - (i / (n - 1)) ** 1.6 * .93) * L for i in range(n)]; q.chain(pts, rr, bone, tint=np.array(tint) * .62, k=.02 * L)
        for x in (1, -1): q.cap(T(x * sw * .55, ey + .12, .03), T(x * sw * .4, ey + .22, .02), .012 * L, .006 * L, **dk)
        jp = [T(0, .10 + (.86) * i / 5, -.055 - sw * .5 - math.sin(math.radians(gape)) * .8 * (i / 5) - (.0 if i else -.02)) for i in range(6)]; jaw and q.chain(jp, [.035 * L, .008 * L], bone, tint=np.array(tint) * .55, k=.01 * L)
    else:
        q.cap(T(0, ey, sh * .35), T(0, .93, -.02), sh * 1.0 * L, sw * .62 * L, k=.05 * L, d=d, **o); q.cap(T(0, ey + .05, -.02), T(0, .95, -.045), sw * 1.05 * L, sw * .72 * L, k=.03 * L, **o); q.cap(T(0, .80, .035), T(0, .985, .012 - sh * .3), .032 * L, .022 * L, **dk); q.cap(T(0, .86, .03), T(0, 1.05, -.01), sw * .42 * L, sw * .34 * L, **dk); q.cap(T(0, .80, sh * .72), T(0, ey + .12, sh * .85), .010 * L, .02 * L, k=.02 * L, **o)
    for x in (1, -1):
        z = .045 if not bird else .03; ex = (wd * .40 if kind not in ('human', 'ape', 'owl', 'cat') else wd * .27)
        if not bird: q.chain([T(x * wd * .42, .10, -.03), T(x * zy, ey - .16, -.055), T(x * zy * .93, ey - .02, -.045), T(x * sw * 1.05, ey + .15, -.03)], np.array([.018, .022, .026, .03]) * L, bone, k=.025 * L, tint=tint); q.cap(T(x * ex * .9, ey - .10, z + es * .8), T(x * ex * .85, ey + .07, z + es * .75), .024 * L, .018 * L, k=.02 * L, **o)
        q.ell(T(x * (ex + es * .35), ey, z), es * L, k=.015 * L, bone=bone, carve=True, mat='black'); q.ell(T(x * (ex - es * .35), ey - .01, z - .005), es * .8 * L, k=.01 * L, bone=bone, carve=True, mat='black')
        if not bird: q.ell(T(x * wd * .46, .22, -.0), V(.05, .10, .055) * L, rot=e, k=.03 * L, bone=bone, carve=True)
        if eyes is not None: c.eye(T(x * (ex - es * .30), ey + es * .05, z - es * .1), es * .25 * L, bone, eyes)
        g = math.radians(gape); jt = lambda y, zz, xx: T(xx, .10 + (y - .10) * math.cos(g), -.10 - gap + zz - (y - .10) * math.sin(g))
        if jaw and not bird: q.chain([T(x * wd * .38, .10, -.03), jt(.12, -.05, x * wd * .36), jt(.45, -.045, x * sw * 1.05), jt(.92, 0, x * sw * .28)], np.array([.020, .036, .030, .022]) * L, bone, k=.02 * L, tint=np.array(tint) * .92)
        if teeth:
            tt = dict(bone=bone, k=.003 * L, tint=np.array(tint) * V(1, .95, .82)); tz = -.045 - sw * .55
            for i in range(6 if teeth != 'saw' else 11): y = (.46 if teeth != 'saw' else .34) + i * .055; q.cap(T(x * sw * (.92 - .05 * i), y, tz + .03), T(x * sw * (.92 - .05 * i), y, tz - .012 - (.02 if teeth == 'saw' else 0)), .017 * L, (.010 if teeth != 'saw' else .003) * L, **tt); jaw and q.cap(jt(y, .0, x * sw * (.9 - .06 * i)), jt(y, .035, x * sw * (.9 - .06 * i)), .014 * L, .007 * L, **tt)
            if teeth == 'fang': q.chain([T(x * sw * .72, .84, tz + .05), T(x * sw * .82, .86, tz - .02), T(x * sw * .78, .845, tz - .075)], [.018 * L, .015 * L, .003 * L], **{**tt, 'bones': bone, 'bone': None} if 0 else dict(bones=bone, k=.003 * L, tint=tt['tint'])); jaw and q.cap(jt(.88, .0, x * sw * .55), jt(.90, .085, x * sw * .62), .014 * L, .003 * L, **tt)
            if teeth == 'tusk': q.chain([jt(.80, .0, x * sw * .8), jt(.86, .06, x * sw * 1.7), jt(.80, .15, x * sw * 1.9)], [.022 * L, .02 * L, .004 * L], bone, k=.004 * L, tint=tint)
            if teeth in ('front', 'fang', 'tusk'):
                q.cap(T(x * sw * .16, .945, tz + .045), T(x * sw * .16, .965, tz - .0), .014 * L, .010 * L, **tt); q.cap(T(x * sw * .42, .925, tz + .045), T(x * sw * .42, .945, tz - .0), .013 * L, .009 * L, **tt)
    c.J['skull'] = T; c.J['skL'] = L; return T
def beasthead(c, kind, at, nose, part, bone='head', mat=None, tint=(1, 1, 1), ears=1., eyes=(.9, .8, .6), gape=0., earlen=1., eyesize=1.):
    """Living animal head with skin on (same kinds as skull) added to a part: brow, cheeks, nose, lips, ears, small deep wet eyes."""
    at = np.asarray(at, 'f8'); L = np.linalg.norm(np.asarray(nose) - at); R = frame(at, nose); wd, ch, sw, sh, ey, es, zy, teeth, gap = SK[kind]; q = part; T = lambda x, y, z: at + R @ (V(x, y, z) * L); e = np.degrees(np.array(Matrix(R).to_euler())); o = dict(bone=bone, tint=tint, mat=mat, k=.06 * L); es *= .5 if kind in ('human', 'ape', 'owl', 'cat') else .8
    q.ell(T(0, .16, .0), V(wd * .58, .22, ch * .60) * L, rot=e, **o); q.cap(T(0, ey - .06, .02), T(0, .92, -.03), sh * 1.35 * L, sw * .95 * L, **o); g = math.radians(gape); q.cap(T(0, .15, -.09), T(0, .10 + .76 * math.cos(g), -.085 - .76 * math.sin(g)), .085 * L, sw * .6 * L, **{**o, 'k': .03 * L}); q.ell(T(0, .965, -.0), V(sw * .62, .045, sw * .5) * L, rot=e, bone=bone, mat='wetskin', tint=(.18, .16, .16), k=.01 * L)
    if gape: q.cap(T(0, .35, -.09 - .1 * math.sin(g)), T(0, .97, -.075 - .35 * math.sin(g)), sw * .5 * L, (sw * .55 + .1 * math.sin(g)) * L, bone=bone, mat='black', carve=True, k=.01 * L)
    for x in (1, -1):
        ex = wd * .44 if kind not in ('human', 'ape', 'owl', 'cat') else wd * .30; p = T(x * ex, ey - .02, .055); q.ell(T(x * wd * .42, ey - .16, -.05), V(.07, .13, .085) * L, rot=e, **o); q.cap(T(x * ex * .85, ey - .10, .10), T(x * ex * .8, ey + .06, .085), .035 * L, .025 * L, **{**o, 'k': .03 * L}); q.ell(p + R @ V(x * .012, .012, 0) * L, es * .62 * L * eyesize, bone=bone, carve=True, k=.02 * L); q.cap(T(x * sw * .42, .985, -.0), T(x * sw * .62, .95, .005), .012 * L, .008 * L, bone=bone, carve=True, k=.006 * L)
        if eyes is not None: c.eye(p - R @ V(x * .010, 0, 0) * L, es * .50 * L * eyesize, bone, eyes)
        if ears: b = T(x * wd * .36, .06, ch * .42); t = b + R @ V(x * .10, -.05, .24 * earlen) * L * ears; q.cap(b, lerp(b, t, .55), .055 * L, .042 * L, flat=.6, **{**o, 'k': .03 * L}); q.cap(lerp(b, t, .5), t, .042 * L, .008 * L, flat=.6, **{**o, 'k': .02 * L}); q.cap(lerp(b, t, .25) + R @ V(0, .035, 0) * L, lerp(b, t, .85) + R @ V(0, .025, 0) * L, .028 * L, .008 * L, bone=bone, carve=True, k=.012 * L)
    c.J['skull'] = T; c.J['skL'] = L; return T
def antlers(c, part, at, size, bone='head', tines=5, spread=1., tint=(.62, .54, .44), mat='bone', branch=1., broken=True, r=.028):
    """Branching antlers; at = (left base, right base)."""
    g = c.rng
    for x, b in ((1, at[0]), (-1, at[1])):
        p = np.asarray(b, 'f8'); d = unit(V(x * .55 * spread, .25, .9)); pts = [p]; n = 8; lim = n if not (broken and x < 0) else n - 2
        for i in range(n): t = i / n; d = unit(d + V(x * (.30 - .62 * t) * spread, -.05 - .22 * t, .10 + .2 * t) * .6 + g.normal(0, .07, 3)); pts.append(pts[-1] + d * size / n)
        pts = pts[:lim + 1]; rr = np.linspace(r, r * .28, n + 1)[:lim + 1] * size; part.chain(pts, rr, bone, mat=mat, tint=tint, k=.012 * size, d=('lump', .006 * size, 9 / size))
        for i in range(tines):
            j = min(1 + int(i * (n - 1) / tines), lim - 1); q = pts[j]; t = unit(V(x * g.uniform(-.25, .5), -g.uniform(.5, 1.), g.uniform(.6, 1.1))); ln = size * g.uniform(.2, .36) * branch * (1 - .3 * i / tines); m = q + t * ln * .5; part.chain([q, m, m + unit(t + V(0, .25, .7)) * ln * .5], [rr[j] * .8, rr[j] * .55, .003 * size], bone, mat=mat, tint=np.array(tint) * 1.1, k=.01 * size)

def bird(c, H=None, lean=35., legs=.4, neck=.12, fat=1., wings='folded', mat='feather', tint=(1, 1, 1), headr=.12, perch=False):
    """Bird body; wings folded | spread. J: head, beakdir, wingL/R tips. Bones hips, chest, neck, head, tail0, wing0-2.L/R, leg0-1.L/R."""
    H = H or c.height; c.kind = 'bird'; a = math.radians(lean); up = V(0, -math.sin(a), math.cos(a)); lz = legs * H; hip = V(0, .06 * H, lz + .06 * H); body = H * (1 - legs - neck) * .62; che = hip + up * body * .6; nk = hip + up * body; hd = nk + V(0, -.25, 1) * neck * H; q = c.part('body', mat, k=.06 * H); o = dict(tint=tint)
    c.bone('hips', hip, che); c.bone('chest', che, nk, 'hips'); c.bone('neck', nk, hd, 'chest'); c.bone('head', hd, hd + V(0, -.2 * H, 0), 'neck'); tl = hip - up * .3 * H + V(0, .06 * H, 0); c.bone('tail0', hip - up * .05 * H, tl, 'hips'); q.cap(hip, che, .13 * fat * H, .16 * fat * H, 'hips', **o); q.cap(che, nk, .15 * fat * H, .085 * fat * H, 'chest', **o); q.chain([nk, lerp(nk, hd, .5) + V(0, .02 * H, 0), hd], [.085 * fat * H, headr * .72 * H, headr * .8 * H], 'neck', **o); q.cap(hip - up * .05 * H, tl, .09 * H, .03 * H, 'tail0', flat=.99, **o); J = c.J = {'H': H, 'hips': hip, 'chest': che, 'neck': nk, 'head': hd, 'tail': tl, 'body': q}
    for sd, x in (('L', 1), ('R', -1)):
        s = che + V(x * .12 * fat, .02, .05) * H
        if wings == 'folded': e = s + V(x * .05, .10, -.16) * H; w = e + V(-x * .02, .08, -.20) * H; t = w + V(-x * .05, .08, -.16) * H
        else: e = s + V(x * .28, .05, .16) * H; w = e + V(x * .30, -.02, .06) * H; t = w + V(x * .36, .06, -.12) * H
        c.bone('wing0.' + sd, s, e, 'chest'); c.bone('wing1.' + sd, e, w, 'wing0.' + sd); c.bone('wing2.' + sd, w, t, 'wing1.' + sd); q.chain([s, e, w, t], [.06 * H, .045 * H, .035 * H, .012 * H], [f'wing{i}.{sd}' for i in range(3)], **o); J['wing.' + sd] = (s, e, w, t); l0 = hip + V(x * .07, 0, -.05) * H; k = V(l0[0] * 1.1, hip[1] + .05 * H, lz * .5); f = V(l0[0] * 1.1, hip[1] - .01 * H, .02 * H); c.bone('leg0.' + sd, l0, k, 'hips'); c.bone('leg1.' + sd, k, f, 'leg0.' + sd); lt = dict(mat='scales', tint=(.45, .42, .38), k=.02 * H); q.cap(l0, k, .055 * fat * H, .016 * H, 'leg0.' + sd, **o); q.cap(k, f, .014 * H, .013 * H, 'leg1.' + sd, **lt)
        for a in (-.5, 0, .5, 3.14): q.cap(f, f + V(math.sin(a) * .07, -math.cos(a) * .08, -.012) * H, .012 * H, .004 * H, 'leg1.' + sd, **{**lt, 'k': .005 * H})
    return J
def feathers(c, J, tint=(1, 1, 1), size=.16, rows=3, n=9, ruff=160, body=True):
    """Flight feathers along the wings plus overlapping body feathers for bird(); works with folded and spread wings."""
    H = J['H']
    for sd, x in (('L', 1), ('R', -1)):
        P = J['wing.' + sd]; sp = abs(P[3][0] - P[0][0]) > .5 * H
        for r in range(rows):
            for i in range(3): m = n if r == 0 else n * 2 // 3; t = (np.arange(m) + .5) / m; at = np.array([lerp(P[i], P[i + 1], a) for a in t]) + V(x * .015 * r, -.012 * r, -.012 * r) * H; di = np.array([unit(V(x * (.15 + .35 * i * a) if sp else -x * .05, .35, -1)) for a in t]); c.cards('card_feather', at, di, (size * .42 * H * (1 - .1 * r), size * H * ((2.1 if sp else 1.25) + .35 * i - .5 * r)), f'wing{i}.{sd}', np.asarray(tint) * (1 - .1 * r), .15, 2, .07, V(0, -1, .2) if sp else V(x, -.2, .2))
    if body: c.fur('card_feather', ['hips', 'chest', 'neck', 'tail0'], ruff, size=(.07 * H, .11 * H), tint=tint, droop=.2, lift=.22, flow=(0, .35, -1), where=lambda p: (p[:, 2] > J['hips'][2] - .1 * H) & (p[:, 2] < J['head'][2] - .03 * H), part='body')

def spider(c, H=None, legs=8, span=1.5, body=.32, thick=.05, mat='skin', tint=(1, 1, 1), knee=1.25, abdomen=1.4, d=None, legmat=None, bend=1., wob=0.):
    """Insect or spider; H = body height above the ground at the back. Bones hips(abdomen) chest head, leg{i}a/b.L/R. Up to 8 legs with two bones each, more legs share bones."""
    H = H or c.height * .6; c.kind = 'spider'; r = body * H; ce = V(0, 0, H * .72); q = c.part('body', mat, k=.06 * H); ab = ce + V(0, r * 1.9 * abdomen ** .5, r * .35); hd = ce + V(0, -r * 1.15, 0); c.bone('chest', ce, hd); c.bone('hips', ce + V(0, r * .6, 0), ab, 'chest'); c.bone('head', ce + V(0, -r * .7, 0), hd, 'chest'); o = dict(tint=tint, d=d); q.ell(ce, V(.75, 1, .55) * r, 'chest', **o); q.ell(ab, V(.95, 1.25, .9) * r * abdomen, 'hips', **o); q.ell(hd, V(.55, .5, .45) * r, 'head', **o); J = c.J = {'H': H, 'body': q, 'chest': ce, 'abdomen': ab, 'head': hd, 'r': r, 'step': .9, 'n': legs // 2}
    n = legs // 2
    for sd, x in (('L', 1), ('R', -1)):
        for i in range(n):
            a = math.radians(-62 + 124 * i / max(1, n - 1)) + c.rng.normal(0, .06); dr = V(x * math.cos(a), math.sin(a), 0); L = span * H * (1 + .18 * abs(math.sin(a))) * c.rng.uniform(.93, 1.08); p0 = ce + dr * V(.6, .8, 0) * r; p1 = p0 + dr * L * .38 + V(0, 0, (knee - .72) * H); p2 = p0 + dr * L * .78 + V(0, 0, -H * .42); p3 = V(*(p0 + dr * L)[:2], .015 * H); na = f'leg{i}a.{sd}'; nb = f'leg{i}b.{sd}'; c.bone(na, p0, p1, 'chest'); c.bone(nb, p1, p3, na); ph = c.rng.normal(0, wob * H, (3, 3)); q.chain([p0, lerp(p0, p1, .5) + ph[0], p1, p2 + ph[1], p3], np.array([1.15, .95, .9, .55, .18]) * thick * H, [na, na, nb, nb], mat=legmat, tint=tint, d=d, k=.02 * H); J[f'leg{i}.{sd}'] = (p0, p1, p2, p3)
    return J
def serpent(c, H=None, coils=1.2, r=.12, rise=.75, n=14, mat='scales', tint=(1, 1, 1), d=None, length=2.4):
    """Long body on the ground that rises at the front. Bones b0 (tail) .. b{n-1}, head. J['pts'], J['dir'] = where the head looks."""
    H = H or c.height; c.kind = 'serpent'; pts = []; m = n + 1
    for i in range(m):
        t = i / (m - 1); up = max(0, (t - .55) / .45); w = (1 - up) ** 1; pts.append(V(math.sin(t * 6.283 * coils) * .42 * H * w * (.4 + t), (.5 - t) * length * H * .55 * (1 - up * .0) if t < .55 else (.5 - .55) * length * H * .55 - math.sin(up * 2.6) * .28 * H, r * H * .9 + rise * H * up ** 1.15))
    b = c.limb('b', pts); hd = pts[-1]; di = unit(V(0, -1, -.15)); c.bone('head', hd, hd + di * .2 * H, b[-1]); q = c.part('body', mat, k=.05 * H); rr = np.interp(np.arange(m) / (m - 1), [0, .3, .6, .9, 1], [.12, .8, 1, .68, .42]) * r * H; q.chain(pts, rr, b, tint=tint, d=d); c.J = {'H': H, 'body': q, 'pts': pts, 'head': hd, 'dir': di, 'rr': rr, 'n': n, 'step': 2.}; return c.J
def hand_shape(c, q, at, size, bones_up='root', fingers=4, open_=.35, r=.11, mat=None, tint=(1, 1, 1), d=None, strands=1, wob=.04, thumb=True, tips=None, x=1):
    """Giant hand standing on a wrist: bones palm, g{i}0..2 (near closes them). strands > 1 = every finger is a rope of roots. Returns fingertips."""
    at = np.asarray(at, 'f8'); S = size; g = c.rng; pal = at + V(0, 0, .38 * S); c.bone('palm', at, pal, bones_up); tipsout = []; n = fingers + (1 if thumb else 0)
    def rope(pts, rr, bs):
        for k in range(strands):
            if strands == 1: q.chain(pts, rr, bs, mat=mat, tint=tint, d=d, k=.05 * S); continue
            a0 = 6.283 * k / strands + g.random(); P = [p + V(math.cos(a0 + i * .9) * .62, math.sin(a0 + i * .9) * .62, 0) * rr[i] * (1 if i < len(pts) - 1 else .2) + g.normal(0, wob * S * .3, 3) for i, p in enumerate(pts)]; q.chain(P, np.array(rr) * g.uniform(.45, .7), bs, mat=mat, tint=np.array(tint) * g.uniform(.75, 1.15), d=d, k=.012 * S)
    for i in range(n):
        th = thumb and i == n - 1; f = (i - (fingers - 1) / 2) / max(1, fingers - 1); b = at + V(x * f * .62, 0, .42 - .12 * f * f * 2) * S if not th else at + V(-x * .20, -.03, .16) * S; ln = S * (.62 - .35 * f * f) * g.uniform(.92, 1.1) * (1 if not th else .75); di = unit(V(x * f * .95, .15, 1)) if not th else unit(V(-x * .9, -.35, .75)); pts = [b]; cu = open_
        for s_ in range(3): pts.append(pts[-1] + di * ln * [.42, .33, .27][s_] + g.normal(0, wob * S * .25, 3)); di = unit(di + V(0, -cu * 1.1, -cu * .55))
        bs = c.limb(f'g{i}', pts, 'palm'); rr = np.array([.80, .66, .5, .12]) * r * S * (1.1 if th else 1); w0 = at + V((pts[0][0] - at[0]) * .45, .02 * S, -.05 * S); rope([w0, lerp(w0, b, .5) + V(0, .03 * S, 0), b], [r * S * .85] * 3, 'palm'); rope(pts, rr, bs); tipsout.append(pts)
    c.kind = 'hand'; c.J = {**c.J, 'H': c.height, 'n': n, 'size': S, 'tips': tipsout, 'palm': pal}; return tipsout
def rooted(c, H=None, bend=.1, n=5):
    """Upright spine of bones s0..s{n-1} + head for stumps, trees, mounds, wells. J['pts']."""
    H = H or c.height; c.kind = 'rooted'; pts = [V(math.sin(i / n * 3) * bend * H, -bend * H * (i / n) ** 2, H * .85 * i / n) for i in range(n + 1)]; b = c.limb('s', pts); c.bone('head', pts[-1], pts[-1] + V(0, 0, .1 * H), b[-1]); c.J = {'H': H, 'pts': pts, 'n': n}; return c.J
def floater(c, H=None, n=5): J = rooted(c, H, 0, n); c.kind = 'float'; return J
def thing(c, H=None, n=3): J = rooted(c, H, 0, n); c.kind = 'thing'; return J
def roots(c, q, n=9, r=1., length=1., thick=.05, bone='root', mat='bark', tint=(.8, .7, .6), z=.2, center=(0, 0, 0), wob=.2, d=('bark', .012, 9)):
    """Crawling roots around the foot of something."""
    g = c.rng; ce = np.asarray(center, 'f8')
    for i in range(n):
        a = 6.283 * i / n + g.normal(0, .25); L = length * g.uniform(.6, 1.2); p = ce + V(math.cos(a) * r * .5, math.sin(a) * r * .5, z * g.uniform(.6, 1.3)); pts = [p]
        for k in range(5): a += g.normal(0, wob * 1.6); pts.append(pts[-1] + V(math.cos(a), math.sin(a), 0) * L / 5); pts[-1][2] = max(-.02, z * (1 - (k + 1) / 4) ** 2 * (1 if k < 3 else 0) + g.uniform(-.01, .03))
        q.chain(pts, [thick * g.uniform(.7, 1.3), thick * .15], bone, mat=mat, tint=np.array(tint) * g.uniform(.8, 1.15), d=d, k=thick * .8)
def scatter(c, r, n, z=0.): a = c.rng.random(n) * 6.283; q = np.sqrt(c.rng.random(n)) * r; return np.stack([np.cos(a) * q, np.sin(a) * q, np.full(n, z)], 1)

# ---------- automatic animation: p = phase 0..1, whole numbers of waves so that loops close ----------
S_ = lambda p, n=1, o=0.: math.sin(6.28318 * (p * n + o))
def twitch(p, at, w=.02): return math.exp(-((p - at) / w) ** 2)
def rise(p): return .5 - .5 * math.cos(6.28318 * p)     # 0 -> 1 -> 0
def hold(p, a=.25, b=.8): q = lambda t: max(0, min(1, t)) ** 2 * (3 - 2 * max(0, min(1, t))); return q(p / a) * (1 - q((p - b) / (1 - b)))
def _bi(c, p):
    o = {'hips': ((0, 1.2 * S_(p), 0), (.010 * c.height * S_(p), 0, 0)), 'chest': (-1.6 * S_(p, 2), 0, 1.0 * S_(p, 1, .2)), 'spine': (-.8 * S_(p, 2), -1.2 * S_(p), 0), 'neck': (1.2 * S_(p, 2, .1), 0, 2 * S_(p, 1, .3)), 'head': (0, 5 * twitch(p, .62) - 3 * twitch(p, .67, .03), 3 * S_(p, 1, .4) + 7 * twitch(p, .62, .025))}
    for sd, x in (('L', 1), ('R', -1)):
        o['arm.' + sd] = (1.5 * S_(p, 1, .1 * x), -1.2 * x * S_(p, 2), 0); o['fore.' + sd] = (-1.5 + 1.5 * S_(p, 1, .3 * x), 0, 0); o['thigh.' + sd] = (0, -1.2 * S_(p), 0)
        for i in range(5): o[f'f{i}.{sd}'] = (-2 - 3 * S_(p, 1, i * .11) - 12 * twitch(p, .3 + .07 * i + .2 * (x > 0), .025), 0, 0)
    return o
def _bm(c, p):
    o = {'hips': ((0, 2.5 * S_(p), 4 * S_(p)), (0, 0, .012 * c.height * S_(p, 2, .1))), 'spine': (4, -2 * S_(p), -3 * S_(p)), 'chest': (2, 0, -5 * S_(p)), 'head': (-4 + 1.5 * S_(p, 2), 0, 3 * S_(p))}
    for sd, x in (('L', 1), ('R', -1)): a = 0 if x > 0 else .5; o['thigh.' + sd] = (-3 - 21 * S_(p, 1, a), 0, 0); o['shin.' + sd] = (6 + 24 * max(0, S_(p, 1, a + .22)), 0, 0); o['foot.' + sd] = (-3 + 10 * S_(p, 1, a + .1), 0, 0); o['arm.' + sd] = (13 * S_(p, 1, a), 0, 0); o['fore.' + sd] = (-8 + 6 * S_(p, 1, a), 0, 0)
    return o
def _bn(c, p):
    h = hold(p); o = _bi(c, p); a = c.near; k = {'lean': 14, 'rise': -10}.get(a, 5); o['spine'] = (k * .5 * h, 0, 0); o['chest'] = (k * .6 * h - 1.5 * S_(p, 2), 0, 3 * h); o['neck'] = (-k * .4 * h, 6 * h, 0); o['head'] = (-4 * h, 17 * h + 2 * twitch(p, .5), 5 * h)
    for sd, x in (('L', 1), ('R', -1)):
        q = h if x > 0 or a == 'reach' else .35 * h; o['arm.' + sd] = (-(38 if a == 'reach' else 9) * q, -4 * x * h, 0); o['fore.' + sd] = (-(22 if a == 'reach' else 14) * q, 0, 0); o['hand.' + sd] = (10 * q, 0, 0)
        for i in range(5): o[f'f{i}.{sd}'] = (-24 * hold(p, .3 + .05 * i, .75) * (.5 + .5 * q), 0, 0)
    return o
def _qi(c, p):
    o = {'chest': ((-1 * S_(p, 2), 0, 0), (0, 0, .006 * c.height * S_(p, 2))), 'spine': (.8 * S_(p, 2), 0, 1.0 * S_(p)), 'neck': (2 * S_(p), 0, 3 * S_(p, 1, .2)), 'neck2': (1.5 * S_(p, 1, .1), 0, 3 * S_(p, 1, .3)), 'head': (2 * S_(p, 1, .5) + 4 * twitch(p, .7), 6 * twitch(p, .4) - 4 * twitch(p, .45), 8 * twitch(p, .4, .03))}
    for i in range(3): o[f'tail{i}'] = (2 * S_(p, 1, -.1 * i), 0, 5 * S_(p, 2, -.12 * i))
    return o
def _qm(c, p):
    o = {'hips': ((1.5 * S_(p, 2), 0, 2 * S_(p)), (0, 0, .010 * c.height * S_(p, 2))), 'spine': (-1.5 * S_(p, 2), 0, -3 * S_(p)), 'neck': (3 * S_(p, 2, .2), 0, 0), 'head': (-3 * S_(p, 2, .25), 0, 0)}
    for i in range(3): o[f'tail{i}'] = (0, 0, 6 * S_(p, 1, -.12 * i))
    for b, a in (('f', .25), ('h', 0)):
        for sd, x in (('L', 0), ('R', .5)): q = a + x; f = b == 'f'; o[f'{b}leg0.{sd}'] = (-17 * S_(p, 1, q), 0, 0); l = max(0, S_(p, 1, q + .25)); o[f'{b}leg1.{sd}'] = ((34 if f else 26) * l * (1 if f else 1) * (1 if f else -.0) + (16 * l if not f else 0), 0, 0); o[f'{b}leg2.{sd}'] = ((26 if f else -20) * l + 7 * S_(p, 1, q), 0, 0); o[f'{b}foot.{sd}'] = (10 * S_(p, 1, q) - 6 * l, 0, 0)
    return o
def _qn(c, p): h = hold(p); o = _qi(c, p); o['neck'] = (-9 * h, 0, 0); o['neck2'] = (-5 * h, 6 * h, 0); o['head'] = (10 * h, 20 * h + 2 * S_(p, 6) * h, 4 * h); o['chest'] = ((4 * h, 0, 0), (0, 0, -.012 * c.height * h)); return o
def _di(c, p):
    o = {'hips': (1.5 * S_(p), 0, 0), 'chest': (1.5 * S_(p, 2), 0, 0), 'neck': (0, 0, 4 * S_(p)), 'head': (0, 0, 22 * twitch(p, .35, .08) - 26 * twitch(p, .75, .08)), 'tail0': (3 * S_(p), 0, 0)}; fl = c.J.get('flap', 0)
    for sd, x in (('L', 1), ('R', -1)):
        for i in range(3): o[f'wing{i}.{sd}'] = (0, -x * ((fl * S_(p, 4, -.1 * i)) if fl else 1.6 * S_(p, 2, -.1 * i)), 0)
    if fl: o['hips'] = ((0, 0, 0), (0, 0, .03 * c.height * S_(p, 4, .3)))
    return o
def _dn(c, p):
    h = hold(p); o = _di(c, p); o['neck'] = (6 * h, 0, 0); o['head'] = (0, 48 * h, 10 * h)
    for sd, x in (('L', 1), ('R', -1)): o['wing0.' + sd] = (0, -x * 16 * h, 0); o['wing1.' + sd] = (0, -x * 8 * h, 0)
    return o
def _dm(c, p):
    o = _di(c, p); o['head'] = (6 * S_(p, 2), 0, 0)
    for sd, x in (('L', 0), ('R', .5)): o['leg0.' + sd] = (-20 * S_(p, 1, x), 0, 0); o['leg1.' + sd] = (24 * max(0, S_(p, 1, x + .25)), 0, 0)
    return o
def _si(c, p):
    o = {'chest': ((0, 0, 0), (0, 0, .012 * c.height * S_(p, 2))), 'hips': (3 * S_(p, 2, .1), 0, 0), 'head': (4 * S_(p, 3), 0, 0)}
    for i in range(4):
        for sd, x in (('L', 1), ('R', -1)): t = twitch(p, .2 + .17 * i + .06 * x, .03); o[f'leg{i}a.{sd}'] = (0, -x * 12 * t, 0); o[f'leg{i}b.{sd}'] = (0, x * 9 * t, 0)
    return o
def _sm(c, p):
    o = {'chest': ((0, 1.5 * S_(p), 0), (0, 0, .01 * c.height * S_(p, 2)))}
    for i in range(4):
        for sd, x in (('L', 1), ('R', -1)): q = (i % 2) * .5 + (.5 if x < 0 else 0); l = max(0, S_(p, 1, q + .25)); o[f'leg{i}a.{sd}'] = (0, -x * 14 * l, x * 13 * S_(p, 1, q)); o[f'leg{i}b.{sd}'] = (0, x * 8 * l, 0)
    return o
def _sn(c, p):
    h = hold(p); o = _si(c, p); o['chest'] = ((-9 * h, 0, 0), (0, 0, .03 * c.height * h)); q = 1 + .12 * S_(p, 5)
    for sd, x in (('L', 1), ('R', -1)): o['leg0a.' + sd] = (-34 * h * q, -x * 10 * h, 0); o['leg0b.' + sd] = (-12 * h, x * 6 * h, 0)
    return o
def _wave(c, p, k, sp=1):
    o = {}; n = c.J.get('n', 14)
    for i in range(n): o[f'b{i}'] = (.6 * S_(p, 2, i * .07) * (i > n * .55), 0, k * S_(p, sp, -i * .13))
    return o
def _wi(c, p): o = _wave(c, p, 2.); o['head'] = (3 * S_(p), 0, 6 * S_(p, 1, .3)); return o
def _wn(c, p):
    h = hold(p); o = _wi(c, p); n = c.J.get('n', 14)
    for i in range(int(n * .6), n): o[f'b{i}'] = (-3.4 * h, 0, 1.5 * S_(p, 1, i * .1))
    o['head'] = (14 * h, 12 * h, 0); return o
def _ti(c, p):
    n = c.J.get('n', 3); o = {f's{i}': (.9 * S_(p, 1, -.08 * i), 1.1 * S_(p, 1, .25 - .08 * i), .8 * S_(p, 2)) for i in range(n)}; o['head'] = (0, 4 * twitch(p, .6), 5 * S_(p))
    if c.kind == 'float': o['root'] = ((0, 0, 0), (0, 0, .03 * c.height * S_(p)))
    return o
def _tn(c, p): h = hold(p); o = _ti(c, p); n = c.J.get('n', 3); o.update({f's{i}': (7 * h / n + .8 * S_(p, 2), 5 * h / n, 0) for i in range(n)}); o['head'] = (4 * h, 14 * h, 8 * h); return o
def _hi(c, p, h=0.):
    o = {'palm': (1.5 * S_(p), 1.5 * S_(p, 1, .3), 5 * S_(p))}
    for i in range(c.J['n']):
        q = h if h else .5 - .5 * math.cos(6.283 * (p - .06 * i)); a = (52 if h else 15) * q
        for k in range(3): o[f'g{i}{k}'] = (a * [.55, .9, .9][k] + 2 * S_(p, 2, i * .2), 0, 0)
    return o
AUTO = {('biped', 'idle'): _bi, ('biped', 'move'): _bm, ('biped', 'near'): _bn, ('quad', 'idle'): _qi, ('quad', 'move'): _qm, ('quad', 'near'): _qn, ('bird', 'idle'): _di, ('bird', 'near'): _dn, ('bird', 'move'): _dm, ('spider', 'idle'): _si, ('spider', 'move'): _sm, ('spider', 'near'): _sn, ('serpent', 'idle'): _wi, ('serpent', 'move'): lambda c, p: _wave(c, p, 8.), ('serpent', 'near'): _wn, ('hand', 'idle'): _hi, ('hand', 'near'): lambda c, p: _hi(c, p, hold(p, .4, .7) + .001), ('float', 'move'): _ti}
for _k in ('thing', 'rooted', 'float'): AUTO[(_k, 'idle')] = _ti; AUTO[(_k, 'near')] = _tn
