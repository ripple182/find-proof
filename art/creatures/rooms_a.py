"""The Rooms Below, 1-6: Backward Man, Coat Stand, Carpet Crawler, Chair Spider, Lamp Neck, Drawer Snail.
Cloth, wood and brass are direct meshes (loft, patch, bx, lathe, rope); flesh, leather and hats are the kit's parts."""
from kit import *
import kit
from carnival_b import PI, cr, wts, grid, loft, drape, crumple, rope, sheet, bx, beam, lathe, fin, human, loc, wor, smile, trunk, sleeve, legging, shoe, pose, reach, ball
from factory_b import felthat, CR, SG, WR
F_ = -PI / 2     # the angle of the front on a loft

# ---------- helpers ----------
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def patch(c, at, A, T, off, bones, mat='cloth', tint=(.4, .4, .4), own=.4, rim=True, face=None):
    """Cloth laid on a loft: A angles, T places (nu, nv), off = distance from it; the rim goes down to the cloth below."""
    A, T = np.broadcast_arrays(np.asarray(A, 'f8'), np.asarray(T, 'f8')); off = np.ones(A.shape) * off
    if rim: off[0] = off[-1] = off[:, 0] = off[:, -1] = .002
    g = lambda d: np.array([[at(a, t, o) for a, t, o in zip(*r)] for r in zip(A, T, off - d)]); P = g(0); O = P - g(.02); return grid(c, P, wts(c, P, bones), mat, tint if not callable(tint) else tint(A, T, P), face, False, 'patch', own, O)
def rows_at(rows, t): return cr(np.array(rows, 'f8'), np.atleast_1d(np.asarray(t, 'f8')).ravel() * (len(rows) - 1))
def ang(rows, x, t, mid=F_):
    """Angle on the loft for a sideways distance x at place t (mid = front or back)."""
    x, t = np.broadcast_arrays(np.asarray(x, 'f8'), np.asarray(t, 'f8')); rx = rows_at(rows, t)[:, 3].reshape(t.shape); return mid + np.arcsin(np.clip(x / rx, -.98, .98)) * (1 if mid < 0 else -1)
def strip(c, at, rows, x0, x1, t0, t1, off, bones, tint, nu=4, nv=8, mat='cloth', mid=F_, own=.4, rim=True):
    """Patch between two edges given as functions of v (0 top .. 1 bottom), x in units sideways."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); f = lambda q: q(v) if callable(q) else q * np.ones(v.shape); a, b = f(x0), f(x1); ta, tb = f(t0), f(t1); t = ta + (tb - ta) * v; return patch(c, at, ang(rows, a + (b - a) * u, t, mid), t, off, bones, mat, tint, own, rim)
def turn(c, n0, bones, R, off=(0, 0, 0), piv=(0, 0, 0)):
    """Turns all meshes since n0, and these bones."""
    f = lambda p: (np.asarray(p) - piv) @ np.asarray(R).T + piv + off
    for m in c.meshes[n0:]: m['v'] = f(m['v']); m['n'] = m['n'] @ np.asarray(R).T
    for b in bones: c.bones[b]['h'], c.bones[b]['t'] = f(c.bones[b]['h']), f(c.bones[b]['t'])
def aim(d, roll=0.):
    """3x3 that turns -z into d, roll in degrees round it."""
    return np.array(Vector((0, 0, -1)).rotation_difference(Vector(unit(d))).to_matrix()) @ rotm((0, 0, roll))
def hand_at(c, at, d, side, bone, fb, size=1., curl=.3, roll=0., tint=(.5, .5, .48), tris=300, finger=1.3, fore=0., thin=.55, spread=.02, thumb=True, palm=None):
    """A real hand with its wrist at `at`, pointing along d. Fingers hang on the bone fb."""
    t = Creature('tmp', 3., seed=c.seed + len(c.meshes)); j = biped(t, 3., asym=0, finger=finger); x = 1 if side == 'L' else -1; w0 = V(.5 * x, 0, 1.2); reach(t, j, side, (.5 * x, 0, 1.72), w0, (0, 0, -1), curl, spread); o = 'R' if side == 'L' else 'L'; reach(t, j, o, (-.5 * x, 0, 1.72), V(-.5 * x, 0, 1.2), (0, 0, -1), curl, spread)
    for s_, e in ((side, x), (o, -x)):
        nw = {}
        j[f'f0.{s_}'] = nw[f'f0.{s_}'] = V(.5 * e, 0, 1.2) + V(-e * .014, -.030, -.060) * j['u']
        for i in range(5): b_ = j[f'f{i}.{s_}']; L_ = np.linalg.norm(j[f't{i}.{s_}'] - b_); nw[f't{i}.{s_}'] = b_ + unit(V(-e * 1.3 * curl * (1 if i else .5), (-.42 if i == 0 else (i - 2.5) * .10), -(1 - curl * .8))) * L_
        pose(t, j, nw)
    human(t, 'male', thin=thin, tint=tint, tris=tris * 2, keep=('hand', 'fore') if fore else ('hand',), eyes=False, mat='skin'); m = t.meshes[0]; ok = (m['v'][:, 0] * x > 0) & (m['v'][:, 2] < 1.2 + fore) & (thumb | (m['w'][:, t.order.index(f'f0.{side}')] < .35)); f = m['f'][ok[m['f']].all(1)]; u, inv = np.unique(f, return_inverse=True); f = np.asarray(inv).reshape(-1, 3); R = aim(d, roll); q = m['v'][u] - w0; nn = m['n'][u].copy()
    if palm is not None: a_ = unit(d); b_ = unit(np.asarray(palm, 'f8') - a_ * np.dot(a_, palm)); M = np.array([b_ * -x, np.cross(-a_, b_ * -x), -a_]).T; R = M
    k = smooth((-.040 - q[:, 1]) / .035) * smooth((q[:, 2] + .135) / .012); th = np.radians(58) * k; pv = V(0, -.048, -.045); e_ = q - pv; e_ = e_ * (1 + .30 * k)[:, None]; cs, sn = np.cos(th), np.sin(th)   # the thumb comes down next to the palm
    q = np.stack([e_[:, 0], e_[:, 1] * cs - e_[:, 2] * sn, e_[:, 1] * sn + e_[:, 2] * cs], -1) + pv; nn = np.stack([nn[:, 0], nn[:, 1] * cs - nn[:, 2] * sn, nn[:, 1] * sn + nn[:, 2] * cs], -1)
    v = q @ R.T * size + np.asarray(at); W = np.zeros((len(u), 32), 'f4'); fi = [t.order.index(f'f{i}.{side}') for i in range(5)]; k = m['w'][u][:, fi].sum(1); W[:, c.order.index(fb)] = k; W[:, c.order.index(bone)] = np.maximum(0, 1 - k)
    q = c.mesh(v, f, W, 'skin', m['col'][u], n=nn @ R.T); q['part'] = 'human'; q['own'] = np.full(len(u), .55); return lambda p: (np.asarray(p, 'f8') * size) @ R.T + at
def whole_turn(c, deg):
    """Everything was built facing -Y with the body; now the whole thing is turned, animations too."""
    R = rotm((0, 0, deg)); old = c.write
    def w():
        for m in c.meshes: m['v'] = m['v'] @ R.T; m['n'] = m['n'] @ R.T
        for b in c.bones.values(): b['h'], b['t'] = b['h'] @ R.T, b['t'] @ R.T
        for n, (T, K, out) in c.clips.items():
            for b, ks in out.items():
                for i, (q, t) in enumerate(ks): e = R @ V(q[0], -q[2], q[1]); ks[i] = (np.array([e[0], e[2], -e[1], q[3]]), R @ np.asarray(t))
        return old()
    c.write = w
def grime(t, k=.35, f=2.2, s=3): return lambda a, tt, p: np.ones(p.shape) * np.asarray(t) * (1 - k * np.clip(noise(p * V(1, 1, .6), f, s) + .25, 0, 1))[..., None]

def arm(c, J, s, r=1., cuff=1., end=.95, tint=(.4, .4, .4), nu=12, nv=15, amp=.006):
    """Set-in sleeve: a low crown that runs on from the shoulder, hard creases in the bend of the elbow."""
    u = J['u']; a, f, h = J['arm.' + s], J['fore.' + s], J['hand.' + s]; x = np.sign(a[0]); e = lerp(f, h, end); q = lambda p, k: (*p, k * u * r, k * u * r); el = lambda a_, t, p: amp * u * (np.sin(t * 62 + 2.2 * np.sin(a_) + np.sin(2 * a_)) * (np.exp(-((t - .60) / .10) ** 2) + .5 * np.exp(-((t - .95) / .07) ** 2)) + .7 * np.sin(a_ * 3 + t * 6) * smooth(t * 3))
    return loft(c, [q(a + V(-x * .060, .002, -.012) * u, .046), q(a + V(-x * .012, .004, -.032) * u, .058), q(lerp(a, f, .25) + V(0, .002, -.01) * u, .058), q(lerp(a, f, .65), .052), q(f + V(0, .004, 0) * u, .049), q(lerp(f, e, .5), .045), q(e, .043 * cuff)], ['clav.' + s, 'arm.' + s, 'fore.' + s], nu, nv, el, tint, tilt=True, hem=.005 * u)
def trouser(c, J, s, tint, r=(.078, .070, .055, .053, .057), end=.93, crease=.007, nu=12, nv=13, amp=.005):
    """Trouser leg with a pressed crease, a few hard folds behind the knee and a break over the shoe."""
    u = J['u']; t, k, a = J['thigh.' + s], J['shin.' + s], J['foot.' + s]; q = lambda p, d: (*p, d * u, d * u); x = np.sign(t[0])
    fo = lambda A, T, p: u * (crease * np.abs(np.sin(A)) ** 12 * smooth(T * 3) + amp * np.sin(T * 70 + 2 * np.sin(A) + 1.1 * np.sin(2 * A + 1)) * (np.exp(-((T - .52) / .07) ** 2) + 1.3 * np.exp(-((T - .96) / .07) ** 2)) + .4 * amp * np.sin(A * 2 + T * 9))
    return loft(c, [q(t + V(-x * .012, 0, .05) * u, r[0]), q(lerp(t, k, .5), r[1]), q(k + V(0, -.003, 0) * u, r[2]), q(lerp(k, a, .5) + V(0, .006, 0) * u, r[3]), q(lerp(k, a, end), r[4])], ['hips', 'thigh.' + s, 'shin.' + s], nu, nv, fo, tint, tilt=True, hem=.004 * u, pw=6, crease=.25)
def collar(c, n, u, r0, r1, z0, z1, tint, gap, w=0., mid=F_, nu=22, bone='neck'):
    """Turned-down collar with an opening of `gap` radians at mid and points (w) next to it."""
    a_ = lambda a: mid + PI + (a - .5) * (2 * PI - gap); return sheet(c, lambda a, b: n + np.stack([np.cos(a_(a)) * (r0 + (r1 - r0) * b) * u, np.sin(a_(a)) * (r0 + (r1 - r0) * b) * u * 1.05 + .008 * u, (z0 + (z1 - z0) * b - w * np.abs(2 * a - 1) ** 8 * b - (.022 * np.abs(2 * a - 1) ** 5 * (1 - b) if w == 0 else 0) + (.6 * (z0 - z1) * np.abs(2 * a - 1) ** 7 * b if w == 0 else 0)) * u], -1), nu, 4, bone, tint=tint, own=.88)
def trim(m, keep):
    """Only the triangles whose points all pass keep(points)."""
    f = m['f'][keep(m['v'])[m['f']].all(1)]; u, inv = np.unique(f, return_inverse=True); m['f'] = np.asarray(inv).reshape(-1, 3)
    for k in ('v', 'n', 'col', 'w', 'own'): m[k] = m[k][u]
def cuffless(c, m, J, at=.55):
    """Takes away the arm above the cuff, so that no elbow comes through the sleeve."""
    def k(p):
        ok = np.ones(len(p), bool)
        for s in 'LR': f, h = J['fore.' + s], J['hand.' + s]; d = h - f; t = (p - f) @ d / (d @ d); ok &= ~((t < at) & (np.sign(p[:, 0]) == np.sign(f[0])) & (np.abs(p[:, 0]) > .15 * J['u']))
        return ok
    trim(m, k)
def felt(c, at, r, tilt, tint, band, bone='head', n=22):
    """Old felt hat: curled brim, creased crown pinched in front."""
    R = rotm(tilt); a = np.arange(n) * 2 * PI / n; prof = [(.90, .06), (1.60, .0), (1.66, .06), (1.60, .075), (1.10, .09), (1.0, .14), (.985, .35), (.95, .72), (.86, .98), (.62, 1.05), (.30, .98), (.02, .96)]
    P = np.array([[V(math.cos(b) * q * .90, math.sin(b) * q * 1.06, z + (.16 * abs(math.cos(b)) ** 2 - .10 * max(0, -math.sin(b)) ** 2 + .03 * math.sin(3 * b)) * (q > 1.2) * (q - 1)) for q, z in prof] for b in a]); k = P[:, 6:10]; f = np.clip(-k[..., 1], 0, 1); k[..., 0] *= 1 - .30 * f * smooth((k[..., 2] - .3) / .6); k[..., 2] += .10 * np.abs(k[..., 0]) * (k[..., 2] > .8) - .10 * f * (k[..., 2] > .8)
    O = P - V(0, 0, .5); O[:, :2] = V(0, 0, -1); O[:, 3:5] = V(0, 0, 1); O[:, 2] = P[:, 2] * V(1, 1, 0); col = np.ones(P.shape) * np.asarray(tint) * (1 - .30 * np.clip(noise(P, 2.2, 4) + .1, 0, 1))[..., None]; G = lambda q: np.asarray(at) + (q * r) @ R.T; grid(c, G(P), wts(c, P, bone), 'cloth', col, None, True, 'hat', .45, O @ R.T)
    B = np.array([[V(math.cos(b) * q * .90, math.sin(b) * q * 1.06, z) for q, z in ((1.03, .10), (1.03, .34), (1.0, .35))] for b in a]); grid(c, G(B), wts(c, B, bone), 'cloth', band, None, True, 'hat', .45, (B * V(1, 1, 0)) @ R.T)

# ---------- 1 Backward Man ----------
def backward_man():
    c = Creature('rooms-backward-man', 3.1, 5700, seed=11); H = 3.0; TH = 164.; c.lod = .64
    J = biped(c, H, arm=1.05, hunch=7, neck=1.35, shoulder=.98, finger=1.2, spread=7, elbow=20, knee=7, asym=.05); u = J['u']; n, h, hp = J['neck'].copy(), J['head'].copy(), J['hips']
    m = human(c, thin=.72, tint=(.60, .57, .51), tris=2100, keep=('head', 'neck', 'hand', 'fore'), face='gaunt', eyetint=(.62, .60, .5)); cuffless(c, m, J); smile(m, J, .042, 6., .006, .0024); J0 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in J.items()}; L0 = lambda p: loc(J0, p)[:, 2]
    hw = np.clip((L0(m['v']) + .075) / .03, 0, 1)[:, None]; hw = hw * (np.abs(m['v'][:, :1]) < .15 * u); one = np.zeros(32); one[c.order.index('head')] = 1; m['w'] = (m['w'] * (1 - hw) + one * hw).astype('f4')
    q = loc(J0, m['v']); hr = smooth((q[:, 2] - .072) / .02) * smooth((-.024 - .25 * np.clip(.135 - q[:, 2], 0, 1) - q[:, 1]) / .012); m['col'] = m['col'] * (1 - hr[:, None] * V(.55, .58, .62))
    ed = np.sort(np.concatenate([m['f'][:, [0, 1]], m['f'][:, [1, 2]], m['f'][:, [2, 0]]]), 1); eu, en = np.unique(ed, axis=0, return_counts=True); rm_ = np.unique(eu[en == 1]); rm_ = rm_[(np.abs(q[rm_, 0]) < .12) & (q[rm_, 2] < .0) & (m['v'][rm_, 2] > n[2])]; zj = h[2] - .030 * u; m['v'][rm_] = np.stack([m['v'][rm_, 0] * .62, h[1] + (m['v'][rm_, 1] - h[1]) * .62, np.maximum(m['v'][rm_, 2], zj)], -1)
    # the head looks over the back
    R = rotm((0, 0, -TH)); ax = V(0, h[1] + .02 * u, 0)
    for q in c.meshes: k = (q['v'][:, 2] > n[2] - .02 * u) & (np.abs(q['v'][:, 0]) < .13 * u) | (q['v'][:, 2] > n[2] + .05 * u); q['v'][k] = (q['v'][k] - ax) @ R.T + ax; q['n'][k] = q['n'][k] @ R.T
    back = lambda p: (p - ax) @ R + ax; L = lambda p: loc(J0, back(p))
    lq = L(m['v']); ja = (np.abs(lq[:, 0]) < .06) & (lq[:, 2] < -.030); jc = m['v'][ja].mean(0)
    sk = c.part('neck', 'skin', .011, .28, k=.012); sk.ell(jc + (ax - jc) * V(.30, .30, 0) + V(0, 0, .016) * u, V(.036, .040, .020) * u, 'head', tint=(.58, .54, .48)); t = (.55, .50, .45); sk.chain([n + V(0, .01, -.05) * u, lerp(n, h, .40), h + V(0, .018, -.040) * u], np.array([.058, .044, .034]) * u, 'neck', tint=t)
    for i in range(7):   # wrung skin
        a = i * 2 * PI / 7 + c.rng.normal(0, .15); pts = [lerp(n + V(0, .01, -.03) * u, h + V(0, .018, -.045) * u, s) + V(math.cos(a - s * math.radians(TH)), math.sin(a - s * math.radians(TH)), 0) * (.055 - .020 * s - .006 * math.sin(s * PI)) * u for s in np.linspace(0, 1, 7)]; sk.chain(pts, [.012 * u, .009 * u], 'neck', tint=np.array(t) * .92)
    g = (.40, .41, .42); T = trunk(J, 1.0, .20); T[1] = (*T[1][:3], .140 * u, .094 * u); T[-1] = (*T[-1][:3], .196 * u, .152 * u); fo = lambda a, t, p: drape(6, .016 * u, .55)(a, t, p) + .010 * u * np.sin(p[..., 2] * 17 + 2.6 * np.sin(a) + 1.5 * np.sin(3 * a)) * np.exp(-((t - .74) / .13) ** 2) + .004 * u * np.sin(p[..., 2] * 9 + 3 * np.cos(a))
    TB = ['hips', 'spine', 'chest', 'clav.L', 'clav.R']; at = loft(c, T, TB, 32, 15, fo, grime(g), hem=.008 * u); B = PI / 2; X = .01 * u; st = lambda *a, **k: strip(c, at, T, *a, **{'mid': B, **k})
    # shirt, tie, lapels, edge, buttons, pockets: all of it over the spine
    st(lambda v: (-.062 + .058 * v) * u, lambda v: (.062 - .054 * v) * u, .05, .60, .008, TB, grime((.66, .64, .57), .3), 5, 9)
    st(lambda v: (-.014 - .016 * v) * u, lambda v: (.014 + .018 * v + .004 * np.sin(v * 9)) * u, .135, .64, .022, TB, (.30, .13, .12), 5, 10); st(lambda v: (-.020 + .008 * v) * u, lambda v: (.021 - .009 * v) * u, .085, .145, .038, TB, (.27, .115, .105), 4, 4)
    for x in (1, -1):
        st(lambda v, x=x: x * (.050 - .048 * v) * u, lambda v, x=x: x * (.088 + .034 * np.sin(np.clip(v * 1.5, 0, 1) * PI * .62) - .115 * np.clip(v - .55, 0, 1) ** 1.2 * 1.9) * u, .055, lambda v: .655 * np.ones(v.shape), .026, TB, np.array(g) * .88, 5, 10)
        st(x * .070 * u, x * .135 * u, .865, .905, .020, ['hips'], np.array(g) * .85, 5, 3)
    st(lambda v: (-.014 - .0 * v) * u, lambda v: (.012 + .012 * v ** 3) * u, .63, .995, .016, ['hips', 'spine'], np.array(g) * .93, 4, 9); st(.072 * u, .118 * u, .40, .425, .016, TB, np.array(g) * .8, 4, 3)
    st(.078 * u, .112 * u, .375, .405, .014, TB, (.62, .60, .54), 4, 3)
    for t_ in (.66, .745, .83): p = at(ang(T, -.002 * u, t_, B).ravel()[0], t_, .018); q = at(ang(T, -.002 * u, t_, B).ravel()[0], t_, .034); lathe(c, p, q, [(0, .024), (.7, .024), (1, .016), (.8, .008)], 'spine' if t_ < .8 else 'hips', 'leather', (.13, .11, .10), 9, .5, False)
    # collar of the shirt, two points at the back; collar of the jacket
    collar(c, n, u, .060, .080, .052, .0, (.68, .66, .59), .30, .040, B); collar(c, n, u, .076, .100, .036, -.035, np.array(g) * .9, 1.3, 0, B)
    leg = (.36, .37, .38)
    for s in 'LR':
        arm(c, J, s, 1.02, 1.05, .93, g); f, w_ = J['fore.' + s], J['hand.' + s]; q = lambda k, r: (*lerp(f, w_, k), r * u, r * u); loft(c, [q(.88, .040), q(.95, .041), q(1.0, .040)], 'fore.' + s, 14, 3, None, (.64, .62, .55), tilt=True, hem=.004 * u); trouser(c, J, s, leg)
        for k in range(3): p = lerp(f, w_, .80 + .035 * k) + V(0, .046 * u, 0); ball(c, p, .010, 'fore.' + s, 'leather', (.13, .11, .10), (3, 5))
    sh = c.part('shoes', 'leather', .012, .40, k=.03); [shoe(sh, J, s, (.20, .13, .10), 1.05, 1.12) for s in 'LR']
    c.fur('card_hair', ['head'], 172, (.058, .14), where=lambda p: (L(p)[:, 2] > .075) & ((L(p)[:, 1] < -.028 - .25 * np.clip(.135 - L(p)[:, 2], 0, 1))), tint=(.30, .26, .21), droop=.3, lift=-.04, flow=R @ V(.25, .9, -.30), part='human')
    c.anim('idle', 6, lambda p: {'head': (2, 9 + 2 * S_(p), -4 * S_(p)), 'root': (0, 0, 0)}); c.anim('move', 1.9, lambda p: {'root': (0, 0, -TH), 'head': (4, 4 * S_(p, 2), 5), 'spine': (4, 0, 0)})
    c.anim('near', 5, lambda p: {**{b: v for s, x in (('L', 1), ('R', -1)) for b, v in ((f'arm.{s}', ((34 + 6 * x) * hold(p), -6 * x * hold(p), 0)), (f'fore.{s}', ((46 + 5 * x) * hold(p), 0, 0)), (f'hand.{s}', (22 * hold(p), 0, 0)))}, 'head': (2, 22 * hold(p), 0), 'spine': (-5 * hold(p), 0, 0)})
    whole_turn(c, TH); c.dirt = .3; return fin(c, mats={'black': 'leather'})

# ---------- 2 Coat Stand ----------
def coat_stand():
    c = Creature('rooms-coat-stand', 3.2, 6600, seed=21); thing(c, 2.9); g = c.rng; c.lod = .52; wd = (.34, .26, .20); sk = [(.56, .53, .47), (.50, .48, .45), (.53, .49, .42)]
    c.bones['head']['h'], c.bones['head']['t'] = V(0, 0, 2.84), V(0, 0, 3.1)
    lathe(c, (0, 0, .30), (0, 0, 3.0), [(0, .0), (0, .05), (.02, .065), (.05, .065), (.06, .045), (.16, .042), (.17, .06), (.185, .06), (.195, .04), (.80, .034), (.81, .05), (.83, .052), (.845, .036), (.95, .032), (.96, .05), (.985, .045), (1, .0)], 's0', 'wood', wd, 12)
    for k in range(4): a = PI / 4 + k * PI / 2; d = V(math.cos(a), math.sin(a), 0); rope(c, [d * .04 + V(0, 0, .86), d * .12 + V(0, 0, .74), d * .145 + V(0, 0, .52), d * .22 + V(0, 0, .30), d * .40 + V(0, 0, .14), d * .58 + V(0, 0, .05), d * .66 + V(0, 0, .03), d * .70 + V(0, 0, .07)], [.024, .028, .028, .028, .026, .028, .03, .02], 'root', 'wood', wd, 7, 14)
    A = np.linspace(0, 2 * PI, 25); rope(c, [V(math.cos(a) * .31, math.sin(a) * .31, .34) for a in A], .017, 'root', 'wood', wd, 5, 25)
    for k in range(6): a = .2 + k * PI / 3; d = V(math.cos(a), math.sin(a), 0); rope(c, [d * .03 + V(0, 0, 2.60), d * .12 + V(0, 0, 2.56), d * .20 + V(0, 0, 2.64), d * .24 + V(0, 0, 2.76), d * .32 + V(0, 0, 2.80), d * .37 + V(0, 0, 2.86)], [.018, .019, .018, .017, .018, .024], 's2', 'wood', wd, 6, 11)
    coats = [(-.10, (.30, .33, .29), .86, 1.0, .30), (2.02, (.38, .25, .20), 1.10, .95, .26), (-2.15, (.42, .41, .36), .98, 1.04, .27)]; hb = []
    for i, (phi, col, hem, w, rad) in enumerate(coats):
        n0 = len(c.meshes); K = f'c{i}'; c.bone(K, (0, 0, 2.72), (0, -.05, 1.6), 's1'); rows = [(0, .05, 2.76, .060, .045), (0, .03, 2.70, .115, .075), (0, .0, 2.60, .225 * w, .105), (0, -.02, 2.42, .262 * w, .135), (0, -.03, 2.0, .262 * w, .150), (.01, -.03, 1.5, .285 * w, .165), (.02, -.02, hem, .335 * w, .195)]
        at = loft(c, rows, K, 38, 15, lambda a, t, p, i=i: drape(8, .038, .22, i)(a, t, p) + .012 * np.sin(p[..., 2] * 11 + 2 * np.sin(a * 2 + i)) * t, grime(col, .45, 2, i), hem=.010)
        q = lambda *a, **k: strip(c, at, rows, *a, **k); q(lambda v: -.012 - .016 * v - .045 * v ** 3, lambda v: .010 + .012 * v + .035 * v ** 2, .12, .995, .006, K, (.045, .04, .04), 3, 7, rim=False, own=.2)
        for x in (1, -1): q(lambda v, x=x: x * (.020 + .004 * v), lambda v, x=x: x * (.085 + .050 * np.sin(np.clip(v * 1.6, 0, 1) * PI * .6) - .17 * np.clip(v - .55, 0, 1)), .09, .47, .024, K, np.array(col) * .82, 4, 7); q(x * .11, x * .205, .70, .745, .034, K, np.array(col) * .85, 4, 3)
        for t_ in (.50, .60, .70): p = at(ang(rows, .045, t_).ravel()[0], t_, .004); ball(c, p, (.021, .012, .021), K, 'cloth', (.10, .085, .075), (4, 6))
        sheet(c, lambda a, b: np.stack([np.cos((a - .5) * 5.0 + PI / 2) * (.075 + .045 * b), .035 + np.sin((a - .5) * 5.0 + PI / 2) * (.060 + .045 * b), 2.80 - .10 * b - .02 * np.sin(a * 5) * b], -1), 14, 3, K, tint=np.array(col) * .8)
        names = [K]
        for s, x in (('L', 1), ('R', -1)):
            e, hn, fn = f'e{i}{s}', f'h{i}{s}', f'g{i}{s}'; S0, E1, W1 = V(x * .185 * w, -.01, 2.57), V(x * (.305 + g.uniform(0, .03)) * w, .01 + g.uniform(-.03, .02), 2.06), V(x * (.315 + g.uniform(-.01, .05)) * w, -.06 + g.uniform(-.03, .03), 1.52 + g.uniform(-.06, .06)); c.bone(e, S0, W1, K); d = unit(W1 - E1); c.bone(hn, W1, W1 + d * .18, e); c.bone(fn, W1 + d * .19, W1 + d * .40, hn); names += [e, hn, fn]; r = lambda p, k: (*p, k, k)
            loft(c, [r(S0 + V(-x * .05, 0, .045), .05), r(S0 + V(x * .015, 0, -.02), .092), r(lerp(S0, E1, .5), .088), r(E1, .078), r(lerp(E1, W1, .55), .080), r(W1, .075)], [K, e], 13, 15, lambda a, t, p: crumple(.018, (.62, .98), .12, 34)(a, t, p), np.array(col) * .97, tilt=True, hem=.012); hand_at(c, W1 - d * .005, d + V(0, -.10, 0), s, hn, fn, 1.05, g.uniform(.10, .42), g.uniform(-25, 25) + (35 * x), sk[i], 184, 1.45, .17)
        turn(c, n0, names, rotm((0, 0, math.degrees(phi))), rotm((0, 0, math.degrees(phi))) @ V(0, -rad, 0))
    # the seventh hand comes out between the buttons of the first coat
    R = rotm((0, 0, math.degrees(coats[0][0]))); P = R @ V(.03, -coats[0][4] - .135, 2.20); c.bone('h7', P, P + V(-.05, -.1, 0), 'c0'); c.bone('g7', P + R @ V(-.12, -.06, .0), P + R @ V(-.2, -.06, -.1), 'h7'); hand_at(c, P + R @ V(.118, .050, .0), R @ V(-.92, -.33, .12), 'L', 'h7', 'g7', 1.25, .26, 0, sk[0], 320, 1.45, .03, palm=R @ V(-.2, 1, -.1))
    felt(c, V(.0, -.005, 2.96), .142, (13, 7, 0), (.27, .24, .21), (.13, .11, .10)); q = c.part('under', 'cloth', .02, .1, k=.02); q.ell((0, 0, 2.98), (.105, .12, .09), 'head', tint=(.05, .045, .04))
    hs = [f'{i}{s}' for i in range(3) for s in 'LR']
    def f(p, k): return {**{f'g{h_}': (-(4 + 4 * S_(p, 1, j * .17) + 20 * twitch(p, .12 + .14 * j, .03)) - 26 * k * hold(p, .2 + .05 * j), 0, 0) for j, h_ in enumerate(hs)}, **{f'h{h_}': (3 * S_(p, 1, j * .2), 0, 5 * S_(p, 1, j * .31)) for j, h_ in enumerate(hs)}, 'h7': (0, 0, .8 * S_(p)), 'g7': (0, 0, -2 + 2 * S_(p, 2) - 5 * k * hold(p)), 'head': (2 * k * hold(p), 3 * S_(p) + 9 * k * hold(p), 6 * S_(p) + 20 * k * hold(p)), **{f'c{i}': (.8 * S_(p, 1, i * .3), 1.1 * S_(p, 1, i * .4), 1.5 * S_(p, 1, i * .2)) for i in range(3)}}
    c.anim('idle', 7, lambda p: f(p, 0), False); c.anim('near', 6, lambda p: {**f(p, 1), **{f'e{i}{s}': (-(24 if i == 0 else 9) * hold(p, .3 + .1 * i) * (1 if s == 'L' else .6), (-7 if s == 'L' else 7) * hold(p), 0) for i in range(3) for s in 'LR'}}, False); c.dirt = .35; return fin(c)

# ---------- 3 Carpet Crawler ----------
def carpet_crawler():
    c = Creature('rooms-carpet-crawler', .9, 6800, seed=31, near='rise'); g = c.rng; HW, HL = .86, 1.30; NB = 6
    pts = [V(0, HL * (1 - 2 * i / NB), .25) for i in range(NB + 1)]; B = c.limb('b', pts); c.bone('head', (-.05, -.86, .30), (.1, -1.2, .6), B[-1]); c.bone('lip', (.30, -.98, .42), (.45, -1.0, .8), 'head'); LU = [c.bone(f'l{i}', (x, y, .4), (x, y, .6), B[j]) for i, (x, y, j) in enumerate(((.10, .85, 0), (-.12, .42, 2), (.12, .0, 3), (-.05, -.42, 4)))]; LG = {s: [c.bone(f'{s}{i}', (x * HW, HL * (.8 - .4 * i), .10), (x * (HW + .15), HL * (.8 - .4 * i), 0), B[min(5, round((1 - (.8 - .4 * i)) / 2 * NB))]) for i in range(5)] for s, x in (('L', 1), ('R', -1))}
    EY = ((-.22, -.27), (.17, -.24))
    def body(U, W, off=0.):
        """U -1..1 across, W 0 front .. 1 back."""
        x = U * HW * (1 - .05 * np.cos(W * 9)) + .03 * np.sin(W * 7 + 1); y = -HL + 2 * HL * W; core = np.clip(1 - np.abs(U) ** 2.3, 0, 1) ** .9
        hump = .10 + .27 * 1.35 * np.exp(-((W - .41) / .12) ** 2) + .42 * np.exp(-((W - .66) / .13) ** 2) + .10 * np.exp(-((W - .88) / .08) ** 2); wr = .030 * np.sin(W * 42 + 2.2 * np.sin(U * 2.5) + 1.2 * np.sin(U * 5 + 1)) * np.exp(-((W - .54) / .09) ** 2) + .020 * np.sin(W * 31 + 3 * U) * np.clip(1 - W * 1.2, 0, 1) + .022 * noise(np.stack([x, y, x * 0], -1), 3, 4); edge = np.abs(U) ** 6 * (.035 + .035 * np.sin(W * 27 + np.sign(U)) + .02 * np.sin(W * 61)); ey = sum(.15 * np.exp(-((x - a) / .10) ** 2 - ((y - b) / .09) ** 2) for a, b in EY); z = .05 + core * (1.30 * hump + ey) + wr * core ** .5 + edge; y = y + .10 * np.sin(W * PI) * U ** 2
        # the front corner curls up and back like a lip
        ln = .46 + .16 * smooth((U + .75) / 1.5); s = np.clip(ln - W * 2 * HL * .78, 0, 9); r = ln / (.55 + 1.05 * smooth((U + .9) / 1.5) - .25 * smooth((U - .6) / .5)); y0 = y + s / .78; an = s / r; z = np.where(s > 0, z + .13 * smooth(s / .3) + r * (1 - np.cos(an)), z); y = np.where(s > 0, y0 - r * np.sin(an), y); z = np.maximum(z, .02); return np.stack([x, y, z], -1)
    def mk(nu, nv, th):
        u, w = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv) ** 1.0, indexing='ij'); P = body(u, w); e = 1e-3; O = np.cross(body(u + e, w) - body(u - e, w), body(u, w + e) - body(u, w - e)); O /= np.linalg.norm(O, axis=-1)[..., None] + 1e-9; rim = np.minimum(np.minimum(1 - np.abs(u), 1) * 8, np.minimum(w, 1 - w) * 12).clip(0, 1); return u, w, P + O * (th * (.35 + .65 * rim))[..., None], O
    def W_(P, u, w):
        Q = np.stack([P[..., 0] * 0, -HL + 2 * HL * w, .25 + 0 * w], -1); W = wts(c, Q, B, 4); W = W.reshape(*u.shape, 32); hd = smooth((.24 - w) / .14); lp = smooth((.14 - w) / .10) * smooth((u + .5) / 1.) ; W = W * (1 - hd)[..., None]; W[..., c.order.index('head')] += hd * (1 - lp); W[..., c.order.index('lip')] += hd * lp
        for b in LU: q = c.bones[b]['h']; k = np.exp(-((P[..., 0] - q[0]) / .24) ** 2 - ((P[..., 1] - q[1]) / .23) ** 2) * (w > .2); k = np.maximum(k, sum(np.exp(-(((P[..., 0] - a) / .17) ** 2 + ((P[..., 1] - b_) / .17) ** 2) ** 2) for a, b_ in EY)) if b == LU[3] else k * np.prod([1 - np.exp(-(((P[..., 0] - a) / .17) ** 2 + ((P[..., 1] - b_) / .17) ** 2) ** 2) for a, b_ in EY], 0); W = W * (1 - k)[..., None]; W[..., c.order.index(b)] += k
        for s, x in (('L', 1), ('R', -1)):
            for b in LG[s]: k = np.clip((u * x - .86) / .14, 0, 1) * np.exp(-((P[..., 1] - c.bones[b]['h'][1]) / .25) ** 2) * (w > .16); W = W * (1 - k)[..., None]; W[..., c.order.index(b)] += k
        return W.reshape(-1, 32).astype('f4')
    ox, sand, blue, dk = V(.36, .17, .15), V(.46, .40, .29), V(.20, .24, .25), V(.21, .11, .10); nu, nv = 34, 45
    def face(i, j):
        u = np.abs(i / (nu - 1) * 2 - 1) * HW; y = np.abs(j / (nv - 1) * 2 - 1) * HL; e = np.minimum(HW - u, HL - y); k = np.select([e < .045, e < .10, e < .22, e < .26], [0, 1, 2, 1], 3); dia = (u / .46 + y / .80); k = np.where((k == 3) & (dia < 1), 4, k); k = np.where((k == 4) & (dia > .82), 1, k); k = np.where((k == 4) & (dia < .58) & (dia > .34), 2, k); k = np.where((k == 3) & ((u / .46 + np.abs(y - .98) / .16) < 1), 2, k); return np.array([dk, sand, blue, ox, dk * 1.25, sand * .85])[k]
    u, w, P, O = mk(nu, nv, .020); worn = np.clip(noise(P, 2.6, 7) * 1.5 + .1, 0, 1) * .5 + .35 * smooth((P[..., 2] - .28) / .2); col = np.ones(P.shape) * (1 - .35 * np.clip(noise(P, 4, 2), 0, 1))[..., None] * (1 + worn[..., None] * V(.55, .75, .85)); grid(c, P, W_(P, u, w), 'carpet', col, face, False, 'pile', .45, O)
    u, w, P, O = mk(17, 26, -.022); grid(c, P, W_(P, u, w), 'sack', np.ones(P.shape) * V(.25, .21, .165) * (.35 + .65 * smooth((.20 - w) / .12))[..., None], None, False, 'back', .35, -O)
    # carpet tacks along the lip, darkness with small wet eyes below it
    for u_ in np.linspace(-.80, .93, 17):
        a, b = body(np.array([u_]), np.array([.016]))[0], body(np.array([u_]), np.array([.05]))[0]; e = 1e-3; o = unit(np.cross(body(np.array([u_ + e]), np.array([.02]))[0] - body(np.array([u_ - e]), np.array([.02]))[0], body(np.array([u_]), np.array([.02 + e]))[0] - body(np.array([u_]), np.array([.02 - e]))[0])); L = g.uniform(.075, .12); lathe(c, a - o * .02, a - o * (.02 + L) + unit(a - b) * .02, [(0, .013), (.3, .011), (1, .0)], 'lip' if u_ > .1 else 'head', 'metal', (.55, .47, .38), 6, .6, False)
    sheet(c, lambda a, b: np.stack([(a - .5) * 1.45 * np.clip(.55 + 2 * b, 0, 1), -.62 + 1.7 * b + .5 * (2 * a - 1) ** 2 * (1 - b) ** 2, .012 + 0 * a], -1), 9, 7, 'b3', 'black', (.02, .016, .015)); sheet(c, lambda a, b: np.stack([(a - .5) * 1.3, -.10 + 0 * a - .25 * (2 * a - 1) ** 2, .30 * b * (1 - (2 * a - 1) ** 2) + .01], -1), 9, 3, 'b4', 'black', (.02, .016, .015), flip=True)
    ld = c.part('lids', 'carpet', .010, .5, k=.006)   # two holes worn in the pile, something wet looks through
    for i, (a, b) in enumerate(EY):
        p = body(np.array([a / (HW * .96)]), np.array([(b + HL) / 2 / HL]))[0]; lo, hi = 0., 1.
        for _ in range(3): w_ = (b + HL) / 2 / HL; p = np.array(min((body(np.array([a / HW]), np.array([w_ + k * .005]))[0] for k in range(-20, 21)), key=lambda q: abs(q[1] - b)))
        o = unit(V(a * .5, -.75, .75)); r_ = .078 - .014 * i; e = p + o * .022; c.eye(e, r_, 'l3', (.80, .70, .40)); t1, t2 = unit(np.cross(o, V(0, 0, 1))), None; t2 = np.cross(t1, o)
        for sg, h_ in ((1, .98), (-1, .90)): ld.chain([e + (t1 * math.cos(q) * 1.35 + t2 * sg * math.sin(q) * h_ + o * (.10 + .22 * math.sin(q))) * r_ for q in np.linspace(0, PI, 7)], np.array([.16, .24, .30, .32, .30, .24, .16]) * r_, 'l3', tint=(.30, .15, .13), d=('lump', .004, 30))
        for k in range(9): q = k * .7 + i; q0 = e + (t1 * math.cos(q) * 1.4 + t2 * math.sin(q) * .9 + o * .5) * r_; rope(c, [q0, q0 + (t1 * math.cos(q) + t2 * math.sin(q)) * .035 + o * .012], [.005, .002], 'l3', 'sack', (.48, .42, .31), 3, 2)
    # the fringe walks
    for s, x in (('L', 1), ('R', -1)):
        for k in range(25):
            w_ = .15 + .82 * (k + .5) / 25; p = body(np.array([x * .985]), np.array([w_]))[0]; b = min(LG[s], key=lambda q: abs(c.bones[q]['h'][1] - p[1])); f = g.uniform(-.07, .07); ln = g.uniform(.10, .20); rope(c, [p, p + V(x * ln * .5, f * .3, .035), p + V(x * ln * .9, f * .8, -.5 * p[2]), V(p[0] + x * ln, p[1] + f, .006)], [.020, .017, .015, .005], b, 'sack', np.array([.52, .46, .34]) * g.uniform(.6, 1.1), 3, 4)
    for k in range(20): u_ = -.93 + 1.86 * k / 19; p = body(np.array([u_]), np.array([.995]))[0]; f = g.uniform(-.06, .06); ln = g.uniform(.12, .24); rope(c, [p, p + V(f * .4, ln * .5, .02), V(p[0] + f, p[1] + ln, .006)], [.020, .016, .005], 'b0', 'sack', np.array([.52, .46, .34]) * g.uniform(.6, 1.1), 3, 3)
    c.kind = 'thing'; c.J['n'] = 0
    def f(p, k, h_=0.):
        o = {b: ((1.2 * S_(p, k, -.13 * i), 0, 2.2 * S_(p, 1, -.11 * i)), (0, 0, (.006 if k == 1 else .03) * S_(p, k, -.16 * i))) for i, b in enumerate(B)}
        for i, b in enumerate(LU): q = (p * (1 if k == 1 else 2) + .25 * (3 - i)) % 1; o[b] = ((0, 0, 0), (0, 0, .15 * max(0, math.sin(PI * 2 * q)) ** 1.5))
        for s, x in (('L', 1), ('R', -1)):
            for i, b in enumerate(LG[s]): q = i * .22 + (.5 if x < 0 else 0); a = 3 if k == 1 else 24; o[b] = (0, -x * (2 if k == 1 else 16) * max(0, S_(p, k, q + .25)), x * a * S_(p, k, q))
        o['head'] = (-8 * h_ + 2 * S_(p, 1, .1), 0, 4 * S_(p, 1, .2)); o['lip'] = (-4 * S_(p) - 7 * twitch(p, .6, .04) - 16 * h_, 3 * S_(p, 1, .3), 0); return o
    c.anim('idle', 5, lambda p: f(p, 1), False); c.anim('move', 1.1, lambda p: f(p, 1) | {b: v for b, v in f(p, 2).items() if b[0] in 'LRb'}, False); c.anim('near', 4, lambda p: f(p, 1, hold(p)), False); c.dirt = .3; return fin(c)

# ---------- 4 Chair Spider ----------
TURN = [(0, .030), (.04, .036), (.08, .030), (.10, .022), (.13, .034), (.17, .038), (.21, .034), (.24, .021), (.30, .025), (.50, .033), (.72, .027), (.80, .020), (.83, .031), (.87, .034), (.91, .030), (.94, .020), (1, .024)]
TAPER = [(0, .024), (.04, .034), (.09, .036), (.13, .028), (.15, .020), (.19, .029), (.24, .027), (.60, .020), (.85, .014), (.87, .018), (.90, .018), (.97, .016), (1, .0)]
def chair_spider():
    c = Creature('rooms-chair-spider', 1.7, 6700, seed=41); c.lod = .44; c.kind = 'spider'; c.J = {'step': .9}; g = c.rng; wd = (.37, .30, .22); lt = V(.30, .36, .31); Z = .86
    c.bone('chest', (0, 0, Z), (0, -.3, Z)); c.bone('hips', (0, .36, Z + .05), (0, .55, 1.6), 'chest'); c.bone('head', (0, -.28, Z), (0, -.55, Z), 'chest'); c.bone('jawL', (.10, -.42, Z - .10), (.10, -.55, Z - .28), 'head'); c.bone('jawR', (-.10, -.42, Z - .10), (-.10, -.55, Z - .28), 'head')
    q = c.part('seat', 'leather', .0125, 1., k=.03); w = ('wrinkle', .008, 6)
    q.box((0, 0, Z + .075), (.44, .42, .085), .075, 'chest', tint=lt, d=w); q.ell((0, -.04, Z + .125), (.40, .37, .085), 'chest', tint=lt * 1.06, k=.06, d=w)
    for x, y in ((-.18, -.12), (.17, -.14), (0, .08), (-.2, .24), (.2, .22)): q.ell((x, y, Z + .225), (.05, .05, .05), 'chest', carve=True, tint=lt * .55, k=.06)
    bk = lambda x, z, y=0.: V(x, .44 + .30 * z + y, Z + .05 + z); q.chain([bk(-.285, .28), bk(.285, .28)], [.105, .105], 'hips', tint=lt, k=.08, d=w); q.chain([bk(-.29, .50), bk(.29, .50)], [.105, .105], 'hips', tint=lt * 1.04, k=.1, d=w); q.chain([bk(-.28, .71), bk(.28, .71)], [.088, .088], 'hips', tint=lt * 1.05, k=.1, d=w)
    # the front seam has burst: a mouth of padding
    q.ell((.02, -.45, Z + .070), (.30, .13, .062), 'head', rot=(0, 4, 0), carve=True, tint=(.05, .04, .035), k=.02); q.chain([(-.28, -.40, Z + .10), (-.1, -.455, Z + .155), (.12, -.455, Z + .15), (.31, -.39, Z + .07)], [.018, .026, .026, .016], 'head', tint=lt * .9, k=.02, d=('wrinkle', .006, 14)); q.chain([(-.27, -.40, Z + .03), (-.08, -.44, Z + .008), (.14, -.44, Z + .0), (.30, -.39, Z + .05)], [.014, .020, .020, .014], 'head', tint=lt * .85, k=.02)
    # frame, apron, backrest posts with turned ends
    for y, x in ((-.42, 0), (.42, 0)): bx(c, (0, y, Z - .045), (.43, .026, .050), 'chest', tint=wd)
    for x in (1, -1): bx(c, (x * .425, 0, Z - .045), (.026, .42, .050), 'chest', tint=wd); p0, p1 = bk(x * .375, -.06), bk(x * .395, .86); beam(c, p0, p1, .030, .026, 'hips', tint=wd); d = unit(p1 - p0); lathe(c, p1 - d * .01, p1 + d * .11, [(0, .03), (.15, .038), (.3, .024), (.5, .042), (.8, .036), (1, 0)], 'hips', 'wood', wd, 9)
    bx(c, bk(0, .84), (.40, .024, .050), 'hips', (-16, 0, 0), tint=wd); bx(c, bk(0, .14), (.37, .02, .030), 'hips', (-16, 0, 0), tint=wd); bx(c, bk(0, .52, .075), (.35, .012, .30), 'hips', (-16, 0, 0), 'leather', lt * .5)
    br = (.66, .52, .28)
    for k in range(9): x = -.41 + .82 * k / 8; lathe(c, (x, -.440, Z - .0), (x, -.462, Z - .0), [(0, .016), (.5, .013), (1, 0)], 'chest', 'metal', br, 6, .7, False) if abs(x + .2) > .05 else None
    for x in (1, -1):
        for k in range(6): lathe(c, (x * .445, -.38 + .76 * k / 5, Z), (x * .466, -.38 + .76 * k / 5, Z), [(0, .016), (.5, .013), (1, 0)], 'chest', 'metal', br, 6, .7, False)
        for k in range(4): p = bk(x * .345, .18 + .6 * k / 3, -.075); lathe(c, p, p + V(0, -.02, .006), [(0, .014), (.5, .012), (1, 0)], 'hips', 'metal', br, 6, .7, False)
    # eyes where the buttons were
    for x, z, r in ((-.135, .53, .042), (.14, .54, .040), (-.045, .39, .028), (.055, .385, .030), (-.24, .36, .022), (.25, .37, .020)): p = bk(x, z, -.095); q.ell(p, (r * 1.7, r * 1.2, r * 1.6), 'hips', carve=True, tint=lt * .4, k=.035); c.eye(p + V(0, .022, 0), r, 'hips', (.62, .50, .30))
    # jaws: two small carved claws
    for s, x in (('L', 1), ('R', -1)): rope(c, [(x * .13, -.42, Z - .06), (x * .17, -.52, Z - .11), (x * .14, -.60, Z - .20), (x * .05, -.60, Z - .28)], [.030, .032, .024, .004], 'jaw' + s, 'wood', np.array(wd) * .8, 7, 8)
    sp = np.linspace(0, 1, 26); rope(c, np.stack([.10 + .032 * np.cos(sp * 26) + .03 * sp, -.45 - .10 * sp, Z + .05 + .032 * np.sin(sp * 26) - .05 * sp ** 2], 1), .006, 'head', 'metal', (.45, .38, .30), 3, 30)
    P = np.stack([g.uniform(-.25, .28, 42), np.full(42, -.43), Z + .030 + g.normal(0, .010, 42)], 1); c.cards('card_straw', P, np.stack([g.normal(0, .5, 42), np.full(42, -1.), g.normal(-.5, .4, 42)], 1), (.05, .13), 'head', (.50, .43, .31), 1.2, 2, .3); P = np.array([[.36, -.1, Z + .10]] * 16) + g.normal(0, .03, (16, 3)); c.cards('card_straw', P, np.stack([np.ones(16), g.normal(0, .5, 16), g.normal(.2, .4, 16)], 1), (.05, .12), 'chest', (.50, .43, .31), 1., 2, .3)
    for s, x in (('L', 1), ('R', -1)):
        for i, (a, L, kz) in enumerate(((-58, 1.08, 1.30), (-20, .98, 1.22), (20, 1.0, 1.26), (56, 1.12, 1.34))):
            a = math.radians(a + g.uniform(-5, 5)); dr = V(x * math.cos(a), math.sin(a), 0); p0 = V(x * .36, .34 * math.sin(a) / .85, Z - .07); kn = p0 + dr * L * .47; kn[2] = kz * .92 + g.uniform(-.04, .04); ft = p0 + dr * L * 1.02; ft[2] = .0; na, nb = f'leg{i}a.{s}', f'leg{i}b.{s}'; c.bone(na, p0, kn, 'chest'); c.bone(nb, kn, ft, na); t_ = np.array(wd) * g.uniform(.85, 1.1)
            lathe(c, p0, kn, TURN, na, 'wood', t_, 8); ball(c, kn, .037, na, 'wood', t_ * .9, (5, 7)); lathe(c, kn, ft, TAPER, nb, 'wood', t_, 8, tints=[t_] * 10 + [np.array(br) * .8] * 2)
    jw = lambda p, k: {'jawL': (0, (5 * S_(p, 3) + 14 * k), 0), 'jawR': (0, -(5 * S_(p, 3, .1) + 14 * k), 0)}
    c.anim('idle', 5, lambda p: {**jw(p, 0), 'hips': (2 * S_(p), 0, 0)}); c.anim('move', .85, lambda p: {**jw(p, .3), 'hips': (2.5 * S_(p, 2), 0, 0)}); c.anim('near', 4, lambda p: {**jw(p, hold(p)), 'hips': (-9 * hold(p), 0, 0)}); c.dirt = .3; return fin(c)

# ---------- 5 Lamp Neck ----------
def lamp_neck():
    c = Creature('rooms-lamp-neck', 3.9, 6870, seed=51, near='reach'); c.lod = .7; H = 3.66; J = biped(c, H, arm=1.18, leg=1.0, hunch=24, neck=5.9, shoulder=.86, finger=1.45, spread=5, elbow=16, knee=6, asym=.05); u = J['u']; n, h, hp = J['neck'], J['head'], J['hips']; br = (.58, .44, .23)
    h[1] += .10; mid = lerp(n, h, .55) + V(0, .11, .04); c.bones['neck']['t'] = mid; c.bone('neck2', mid, h, 'neck'); c.bones['head'].update(h=h, t=h + V(0, -.04, .3), p='neck2')
    cuffless(c, human(c, thin=.5, tint=(.56, .52, .46), tris=1260, keep=('hand', 'fore'), eyes=False), J)
    # skin that grows up the pole
    q = c.part('throat', 'skin', .012, .30, k=.05); t = (.53, .48, .42); dn = unit(mid - n); q.chain([n + V(0, .012, -.06) * u, n + V(0, .005, .02) * u, n + dn * .11 * u, n + dn * .19 * u], np.array([.050, .050, .027, .015]) * u, ['chest', 'neck', 'neck'], tint=t, d=('wrinkle', .006, 9))
    for i in range(6): a = i * 1.05 + .3; d = V(math.cos(a), math.sin(a), 0); q.chain([n + (d * .058 + V(0, .010, -.045)) * u, n + (d * .042 + V(0, 0, .03)) * u, n + dn * (.10 + .025 * (i % 3)) * u + d * .020 * u, n + dn * (.15 + .02 * (i % 3)) * u + d * .014 * u], np.array([.014, .013, .011, .005]) * u, ['chest', 'neck', 'neck'], tint=np.array(t) * .95, k=.02)
    K = [n + dn * .10 * u, lerp(n, mid, .6), mid, lerp(mid, h, .5) + V(0, .03, 0), h + V(0, 0, .06)]; rope(c, K, .024, ['neck', 'neck2'], 'metal', br, 9, 18)
    for k, b in ((.42, 'neck'), (1.95, 'neck2'), (3.55, 'neck2')): a, e = cr(K, np.array([k, k + .12])); d = unit(e - a); lathe(c, a - d * .05, a + d * .05, [(0, .026), (.12, .040), (.3, .030), (.5, .046), (.7, .030), (.88, .040), (1, .026)], b, 'metal', br, 10)
    # socket, bulb, shade
    up = unit(V(.04, -.14, 1)); lathe(c, h + up * .05, h + up * .18, [(0, .026), (.1, .05), (.7, .05), (.75, .040), (1, .036)], 'head', 'metal', np.array(br) * .8, 10); lathe(c, h + up * .18, h + up * .36, [(0, .030), (.25, .034), (.55, .062), (.8, .052), (1, 0)], 'head', 'glow', (.85, .52, .22), 10, .9, False)
    rr = [(.47, .165), (.44, .170), (.30, .225), (.14, .300), (.0, .385)]; rows = [(*(h + up * z), r, r) for z, r in rr]; fo = lambda a, t, p: -.030 * np.abs(np.cos(4 * a)) * (.3 + t) + .006 * np.sin(a * 23) * t + .012 * np.sin(a * 2 + 1) * t; stain = lambda p: np.clip(noise(p, 5, 3) * 1.6 + .1, 0, 1)
    def sc(a, t, p): k = np.exp(-(((a % (2 * PI)) - 5.0) / .32) ** 2 - ((t - .62) / .16) ** 2); rib = np.clip(1 - np.abs(np.sin(4 * a)) * 7, 0, 1); return np.ones(p.shape) * V(.66, .52, .33) * ((1 - .45 * stain(p)) * (1 - .8 * np.clip(k * 1.7, 0, 1)) * (1 - .4 * rib) * (.75 + .25 * np.sin(t * PI)))[..., None]
    loft(c, rows, 'head', 44, 8, fo, sc, 'cloth', tilt=True, own=.75, crease=0); n1 = len(c.meshes)
    loft(c, [(*(h + up * z), r - .012, r - .012) for z, r in rr], 'head', 32, 7, lambda a, t, p: fo(a, t, p), lambda a, t, p: np.ones(p.shape) * V(.60, .34, .13) * (.35 + .65 * np.sin(np.clip(t * 1.15, 0, 1) * PI) ** 1.5)[..., None], 'glow', tilt=True, crease=0); m = c.meshes[n1]; m['f'] = m['f'][:, ::-1]; m['n'] = -m['n']
    X = unit(np.cross(up, V(0, 1, 0))) * -1; Y = np.cross(up, X); rim = lambda a, z, r: h + up * z + (X * math.cos(a) + Y * math.sin(a)) * r
    for z, r, w in ((.470, .170, .014), (.0, .375, .013)): rope(c, [rim(a, z, r - .02 * abs(math.cos(4 * a)) * (r > .2)) for a in np.linspace(0, 2 * PI, 41)], w, 'head', 'cloth', (.34, .17, .13), 4, 41)
    for a in np.linspace(0, 2 * PI, 36, endpoint=False): r = .375 - .02 * abs(math.cos(4 * a)); L = .10 + .02 * c.rng.random() + (.07 if c.rng.random() < .1 else 0); c.rng.random() < .09 or rope(c, [rim(a, -.005, r), rim(a + c.rng.normal(0, .03), -L, r + c.rng.normal(.0, .012))], [.008, .0095], 'head', 'cloth', V(.44, .25, .17) * c.rng.uniform(.7, 1.15), 3, 2)
    for a in range(3): d = X * math.cos(a * 2.09) + Y * math.sin(a * 2.09); rope(c, [h + up * .18, h + up * .42 + d * .16], .005, 'head', 'metal', br, 3, 2)
    ch = rim(-1.0, -.02, .10); rope(c, [h + up * .15 + V(.03, -.04, 0), ch, ch + V(0, 0, -.30)], .006, 'head', 'metal', br, 4, 7); [ball(c, ch + V(0, 0, -.04 * k), .010, 'head', 'metal', br, (3, 5)) for k in range(1, 7)]; ball(c, ch + V(0, 0, -.32), (.022, .022, .034), 'head', 'metal', br, (5, 7))
    # cardigan, shirt, trousers, slippers
    g = V(.37, .34, .25); T = trunk(J, .88, .19); T[1] = (*T[1][:3], .122 * u, .088 * u); T[-1] = (*T[-1][:3], .182 * u, .148 * u); TB = ['hips', 'spine', 'chest', 'clav.L', 'clav.R']; fo2 = lambda a, t, p: drape(7, .020 * u, .5)(a, t, p) + .010 * u * np.sin(p[..., 2] * 15 + 2.3 * np.sin(a) + 1.4 * np.sin(3 * a)) * np.exp(-((t - .75) / .16) ** 2); knit = lambda a, t, p: grime(g, .35)(a, t, p) * (1 - .30 * (t > .93) * (np.sin(a * 60) > 0))[..., None]; at = loft(c, T, TB, 44, 19, fo2, knit, hem=.010 * u); st = lambda *a, **k: strip(c, at, T, *a, **k)
    st(lambda v: (-.060 + .055 * v) * u, lambda v: (.060 - .055 * v) * u, .05, .50, .008, TB, grime((.58, .56, .49), .35), 5, 8); [ball(c, at(F_, t_, .010), .011, 'chest', 'cloth', (.3, .28, .25), (3, 5)) for t_ in (.16, .25, .34)]
    for x in (1, -1): st(lambda v, x=x: x * (.058 - .060 * smooth(v / .5)) * u - .004, lambda v, x=x: x * (.084 - .060 * smooth(v / .5)) * u + .004, .05, .995, .016, TB, g * .80, 4, 15); st(x * .060 * u, x * .135 * u, .80, .93, .020, ['hips'], g * .90, 5, 5); st(x * .060 * u, x * .135 * u, .795, .82, .028, ['hips'], g * .72, 5, 3)
    for k, t_ in enumerate((.56, .66, .76, .86)): k != 2 and ball(c, at(F_, t_, .024), (.022, .012, .022), 'spine' if t_ < .8 else 'hips', 'cloth', (.20, .13, .09), (4, 7))
    collar(c, n, u, .064, .084, .040, -.015, (.56, .54, .47), .35, .045); collar(c, n, u, .078, .100, .022, -.045, g * .8, 1.5, 0)
    for s in 'LR':
        arm(c, J, s, .94, 1.12, .93, g, amp=.008); trouser(c, J, s, (.27, .25, .23), (.072, .062, .050, .048, .054), .95, .003, amp=.007)
    sh = c.part('shoes', 'leather', .014, .36, k=.03); [shoe(sh, J, s, (.30, .19, .15), 1.08, 1.05, 'leather', False) for s in 'LR']
    fl = lambda p, k: {'head': (6 + 10 * k + 2 * S_(p) + 5 * twitch(p, .4, .02) - 4 * twitch(p, .44, .02), 3 * S_(p, 1, .2) + 10 * k, 0), 'neck2': (2 * S_(p, 1, .1) + 10 * k, 1.5 * S_(p), 0), 'neck': (1 * S_(p) + 5 * k, 0, 0)}
    c.anim('idle', 6, lambda p: fl(p, 0)); c.anim('move', 2.0, lambda p: {'neck': (2 * S_(p, 2), 3 * S_(p), 0), 'neck2': (3 * S_(p, 2, .1), 3 * S_(p, 1, .1), 0), 'head': (5 + 3 * S_(p, 2, .2), 0, 0)}); c.anim('near', 5, lambda p: fl(p, hold(p))); c.dirt = .3; return fin(c, mats={'leather': 'cloth'})

# ---------- 6 Drawer Snail ----------
def drawer_snail():
    c = Creature('rooms-drawer-snail', 1.5, 6980, seed=61); g = c.rng; c.kind = 'thing'; S = V(.52, .55, .56)
    Y = [1.30, .80, .35, -.10, -.55]; B = c.limb('b', [V(0, y, .12) for y in Y]); c.bone('shell', (0, .28, .34), (0, .34, 1.2), B[1]); c.bone('head', (0, -.72, .30), (0, -1.05, .40), B[3]); K = {}
    R = rotm((-9, 5, -17)); O = V(0, .25, .30); Q = lambda *p: O + R @ V(*p); rot = (-9, 5, -17); Q0 = R @ V(0, -1, 0); c.bone('drawer', Q(0, -.2, .78), Q(0, -.5, .78), 'shell')
    for s, x in (('L', 1), ('R', -1)): a = V(x * .085, -.95, .46); K[s] = [a, a + V(x * .10, -.07, .20), a + V(x * (.24 + .03 * x), -.12, .42 + .03 * x), a + V(x * (.36 + .05 * x), -.16, .60 + .09 * x)]; c.limb('st' + s, [K[s][0], K[s][1], K[s][2], K[s][3]], 'head')
    q = c.part('body', 'wetskin', .0125, 1., k=.09); d = ('lump', .011, 17); o = dict(tint=S, d=d)
    for y, rx, rz, b in ((1.02, .15, .09, 'b0'), (.72, .27, .15, 'b0'), (.32, .40, .24, 'b1'), (-.12, .40, .24, 'b2'), (-.48, .31, .22, 'b3')): q.ell((.03 * math.sin(y * 4), y, rz * .72), (rx, .34, rz), b, **o)
    q.cap((.03, .95, .06), (.07, 1.36, .02), .12, .02, 'b0', **o); q.cap((0, -.45, .24), (0, -.86, .38), .22, .165, 'head', **o); q.ell((0, -.98, .36), (.155, .15, .13), 'head', **o); q.cap((-.075, -1.10, .285), (.075, -1.10, .285), .045, .045, 'head', tint=S * .95, k=.05); q.ell((0, -1.135, .300), (.060, .04, .014), 'head', carve=True, tint=(.10, .08, .08), k=.015)
    for s, x in (('L', 1), ('R', -1)):
        q.chain(K[s], [.052, .030, .023, .020], [f'st{s}{i}' for i in range(3)], tint=S * 1.05, k=.03, d=('wrinkle', .004, 22)); q.ell(K[s][-1], .040, f'st{s}2', tint=S * 1.1, k=.02); dd = unit(V(x * .25, -1, .15)); c.eye(K[s][-1] + dd * .020, .028, f'st{s}2', (.50, .46, .36)); q.chain([(x * .075, -1.08, .33), (x * .115, -1.20, .29), (x * .13, -1.27, .22)], [.030, .020, .016], 'head', tint=S * 1.05, k=.02)
    # flesh that has closed round the feet of the chest
    for k in range(18): a = k * 2 * PI / 18; rr = g.uniform(.055, .085); q.ell(Q(math.cos(a) * .47, math.sin(a) * .32, .05 + g.uniform(-.02, .03)), (rr * 1.25, rr * 1.2, rr), 'shell', tint=S * g.uniform(.82, 1.02), k=.06, d=d)
    def skirt(u, v): t = u * 2 * PI; w = np.sin(t); y = .10 - 1.0 * np.cos(t) * np.where(np.cos(t) > 0, .78, 1.12); r = .40 * np.abs(w) ** .7 * np.sign(w) * np.where(y > .5, 1 - .55 * (y - .5), 1); ru = .020 * np.sin(u * 2 * PI * 23); return np.stack([r * (.96 + .17 * v) + ru * v * np.sign(w), y + ru * v * np.cos(t) + np.where(np.abs(w) < .3, -np.cos(t) * .05 * v, 0), .10 * (1 - v) ** 1.6 + .010 + .006 * np.sin(u * 2 * PI * 23 + 1) * v], -1)
    sheet(c, skirt, 110, 3, B, 'wetskin', S * 1.06, own=.5)
    # the chest of drawers
    wd = V(.38, .30, .22); dk = wd * .62; W, D, H = .45, .27, .98
    def box(x, y, z, hx, hy, hz, t=wd, mat='wood', b=.010, bone='shell', **k): return bx(c, Q(x, y, z), (hx, hy, hz), bone, rot, mat, t, b, **k)
    for x in (1, -1): box(x * (W - .018), 0, .52, .018, D, .48, wd); box(x * (W - .025), -D - .004, .52, .026, .016, .48, wd * 1.1)
    box(0, D - .01, .52, W, .012, .48, dk); box(0, 0, 1.02, W + .045, D + .05, .022, wd * 1.1, b=.012); box(0, 0, .985, W + .02, D + .025, .016, wd * .9); box(0, 0, .075, W + .02, D + .02, .045, wd * .9); [box(0, -D + .01, z, W - .02, .02, .012, wd * .95) for z in (.395, .675)]; box(0, .02, .395, W - .03, D - .03, .008, dk); box(0, .02, .675, W - .03, D - .03, .008, dk)
    def handle(x, y, z, bone): [lathe(c, Q(x + e * .065, y, z), Q(x + e * .065, y - .022, z), [(0, .022), (.3, .022), (.5, .010), (1, .010)], bone, 'metal', (.60, .46, .25), 8, .5, False) for e in (1, -1)]; rope(c, [Q(x - .065, y - .022, z), Q(x - .05, y - .032, z - .035), Q(x + .05, y - .032, z - .037), Q(x + .065, y - .022, z)], .0075, bone, 'metal', (.62, .48, .26), 5, 7)
    def front(z, hz, y, bone, t): box(0, y, z, W - .05, .016, hz, t, bone=bone); box(0, y - .016, z, W - .085, .006, hz - .032, t * 1.10, b=.005, bone=bone, ao=False); handle(-.20, y - .022, z, bone); handle(.20, y - .022, z, bone); lathe(c, Q(0, y - .02, z + hz * .45), Q(0, y - .03, z + hz * .45), [(0, .017), (.8, .015), (1, 0)], bone, 'metal', (.55, .42, .22), 8, .5, False)
    front(.255, .125, -D - .004, 'shell', wd * .98); front(.535, .125, -D + .012, 'shell', wd * .9); y = -D - .33; front(.825, .125, y, 'drawer', wd * 1.05)
    for x in (1, -1): box(x * (W - .065), y + .25, .815, .010, .24, .095, dk * 1.1, bone='drawer', b=.004)
    box(0, y + .25, .725, W - .07, .24, .008, dk, bone='drawer', b=.004); box(0, y + .49, .815, W - .07, .010, .09, dk, bone='drawer', b=.004); box(0, .04, .85, W - .06, D - .08, .12, (.03, .025, .02), ao=False, b=0)
    pa = V(.66, .58, .42)
    for k in range(15):
        x, yy = g.uniform(-.28, .28), y + .07 + .035 * k * .8; e = (g.uniform(-24, 6), g.uniform(-16, 16), g.uniform(-14, 14)); M = R @ rotm(e); ang_ = np.degrees(np.array(Matrix(M).to_euler())); t = pa * g.uniform(.62, 1.12) * V(1, g.uniform(.92, 1.), g.uniform(.8, 1.)); p = Q(x, yy, .87 + g.uniform(-.02, .05)); bx(c, p, (.085, .0035, .060), 'drawer', ang_, 'cloth', t, 0, .55, False); z_ = M @ V(0, 0, 1); x_ = M @ V(1, 0, 0); f_ = M @ V(0, -1, 0); k % 2 or bx(c, p + f_ * .005 + x_ * .058 + z_ * .035, (.016, .001, .018), 'drawer', ang_, 'cloth', [V(.45, .17, .13), V(.20, .30, .34), V(.30, .36, .22)][k // 2 % 3], 0, .55, False)
    for x, yy, e, t in ((-.24, -.62, 20, 1.), (.30, -.50, -33, .8), (-.36, -.40, 64, .9)): bx(c, V(x * 1.6, yy - .55, .012), (.085, .060, .004), 'root', (0, 0, e), 'cloth', pa * t, 0, .6, False)
    bx(c, Q(-.30, y - .012, .955), (.075, .003, .055), 'drawer', (-24, 12, 3), 'cloth', pa * .9, 0, .6, False)
    def f(p, k, a, h_=0.):
        o = {b: ((1.0 * S_(p, k, -.2 * i), 0, 1.6 * S_(p, 1, -.15 * i)), (0, a * S_(p, k, -.22 * i), .006 * (1 + S_(p, k, -.22 * i)))) for i, b in enumerate(B)}; o['shell'] = (1.5 * S_(p, 1, .1), 2.5 * S_(p), 0); o['drawer'] = ((0, 0, 0), tuple(Q0 * (.035 * S_(p, 1, .3) - .02 * twitch(p, .7, .03) + .10 * h_))); o['head'] = (3 * S_(p, 1, .2) - 8 * h_, 0, 7 * S_(p, 1, .1))
        for s, x in (('L', 1), ('R', -1)):
            e = .15 if x > 0 else .5
            for i in range(3): o[f'st{s}{i}'] = (4 * S_(p, 1, e - .1 * i) + 9 * h_ + 16 * twitch(p, e + .1, .05), x * (3 * S_(p, 2, e - .1 * i) - 9 * h_), 0)
        return o
    c.anim('idle', 7, lambda p: f(p, 1, .006), False); c.anim('move', 2.6, lambda p: f(p, 1, .045), False); c.anim('near', 5, lambda p: f(p, 1, .006, hold(p)), False); c.dirt = .3; return fin(c)
