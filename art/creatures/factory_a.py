from kit import *
import kit
ZONE = 'factory'
RUST, DARKR = (.46, .33, .26), (.27, .21, .18); SICK = (.45, .62, .18); BLK = (.17, .17, .165)

# ---------- helpers ----------
def mid(J, t=.5): return lerp(J['head'], J['top'], t)
def cyl(q, a, b, r, bone='root', rb=None, e=.008, mat=None, tint=None, k=None, d=None, carve=False):
    """Cylinder with flat ends and slightly worn edges (drums, pipes, flanges, bolts)."""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); L = np.linalg.norm(b - a); ax = (b - a) / L; rb = r if rb is None else rb; m = max(r, rb)
    def f(p):
        w = p - a; t = w @ ax; rho = np.sqrt(np.maximum(0, (w * w).sum(-1) - t * t)); x = rho - (r + (rb - r) * np.clip(t / L, 0, 1)) + e; y = np.abs(t - L / 2) - L / 2 + e; return np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - e, t
    return q._add(np.minimum(a, b) - m, np.maximum(a, b) + m, f, bone, mat, tint, k, d, carve)
def ring(q, c, n, R, r, bone='root', mat=None, tint=None, k=None, d=None, carve=False):
    c = np.asarray(c, 'f8'); n = unit(n)
    def f(p): w = p - c; t = w @ n; return np.hypot(np.sqrt(np.maximum(0, (w * w).sum(-1) - t * t)) - R, t) - r, t
    return q._add(c - R - r, c + R + r, f, bone, mat, tint, k, d, carve)
def axes(n): n = unit(n); x = unit(np.cross(V(0, 0, 1) if abs(n[2]) < .9 else V(0, 1, 0), n)); return x, np.cross(n, x)
def bolts(q, c, n, R, cnt, r, bone, h=.02, **o):
    x, y = axes(n); n = unit(n)
    for i in range(cnt): a = 6.283 * (i + .5) / cnt; p = np.asarray(c) + (x * math.cos(a) + y * math.sin(a)) * R; cyl(q, p - n * .01, p + n * h, r, bone, e=.002, **o)
def disp(q, i0, fn):
    """Own surface relief on all shapes added since index i0: fn(p, along) is added to the distance (+ cuts in)."""
    for P in q.P[i0:]: P['lo'] = P['lo'] - .05; P['hi'] = P['hi'] + .05; P['f'] = (lambda g: lambda p: (lambda r: (r[0] + fn(p, r[1]), r[1]))(g(p)))(P['f'])
def cloth(q, pts, rr, bones, amp=.018, f=5., skew=1.4, slack=.35, **o):
    """Baggy sleeve or trouser leg: puffs with sharp slanting creases, strongest at the joints."""
    for i in range(len(pts) - 1):
        a, b = np.asarray(pts[i], 'f8'), np.asarray(pts[i + 1], 'f8'); L = np.linalg.norm(b - a); X, Y = axes(b - a); i0 = len(q.P); s = q.c.rng.random() * 6; q.cap(a, b, rr[i], rr[i + 1], bones if isinstance(bones, str) else bones[min(i, len(bones) - 1)], **o)
        def fn(p, al, a=a, L=L, X=X, Y=Y, s=s, e0=i > 0, e1=True):
            an = np.arctan2((p - a) @ Y, (p - a) @ X); ph = al * f * 3.1416 + skew * np.sin(an + s) + .8 * np.sin(2 * an + s * 3) + 1.5 * noise(p, 3.2, 3 + s); env = slack + e0 * np.exp(-(al / (.28 * L)) ** 2) + e1 * np.exp(-((L - al) / (.30 * L)) ** 2); cr = 1 - np.abs(np.sin(ph)); mk = np.clip(.55 + 1.5 * noise(p, 2.6, s + 7), 0, 1.2); return amp * env * mk * (2.3 * cr ** 3 - .35) + amp * .35 * noise(p, 5, s)
        disp(q, i0, fn)
def trunk(q, rows, bones, amp=.02, f=3.2, sq=2.5, slump=None, **o):
    """Solid clothed torso, rows from top to bottom (x, y, z, rx, ry), sagging creases."""
    R = np.array(rows, 'f8'); z = R[::-1, 2]; s = q.c.rng.random() * 6; o = {**dict(mat=None, tint=None, k=.03, d=None, carve=False), **o}
    def shape(p):
        g = lambda i: np.interp(p[..., 2], z, R[::-1, i]); x, y = p[..., 0] - g(0), p[..., 1] - g(1); rx, ry = g(3), g(4); an = np.arctan2(y, x); rr = (np.abs(x / rx) ** sq + np.abs(y / ry) ** sq) ** (1 / sq); ph = p[..., 2] * f * 3.1416 + 1.2 * np.sin(an * 2 + s) + .9 * np.sin(an + s * 2) + 1.6 * noise(p, 2.2, s); w = 1. if slump is None else .35 + np.exp(-((p[..., 2] - slump) / .28) ** 2)
        return (rr - 1) * np.minimum(rx, ry) * .85 + amp * w * np.clip(.55 + 1.5 * noise(p, 2., s + 7), 0, 1.2) * (2.3 * (1 - np.abs(np.sin(ph))) ** 3 - .35) + amp * .35 * noise(p, 5, s)
    for i in range(len(R) - 1):
        hi, lo = R[i, 2] + (0 if i == 0 else .03), R[i + 1, 2] - (0 if i == len(R) - 2 else .03); m, n = np.maximum(R[i], R[i + 1]), np.minimum(R[i], R[i + 1])
        def g(p, hi=hi, lo=lo): return np.maximum(shape(p), np.maximum(p[..., 2] - hi, lo - p[..., 2])), p[..., 2]
        q._add([n[0] - m[3] * 1.15, n[1] - m[4] * 1.15, lo], [m[0] + m[3] * 1.15, m[1] + m[4] * 1.15, hi], g, bones[min(i, len(bones) - 1)], o['mat'], o['tint'], o['k'], o['d'], o['carve'])
def paint(c, fn):
    """fn(mesh, v) -> colour factor (n,1) or (n,3), on top of tint, shade and dirt."""
    old = c._docards
    def go():
        for m in c.meshes:
            if m['mat'] not in ('eye', 'glow'): m['col'] = np.clip(m['col'] * fn(m, m['v']), 0, 1)
        old()
    c._docards = go
def grime(c, runs=.5, spots=.4, low=.5, zlow=.5, f=5., s=5):
    def fn(m, v):
        r = np.clip(noise(v * V(1, 1, .12), f, s) * 2.2 - .1, 0, 1); t = np.clip(fbm(v, f * .55, s + 2) * 2.2 - .2, 0, 1); g = np.clip(1 - v[:, 2] / zlow + .5 * noise(v, 4, s + 5), 0, 1); return (1 - runs * r * V(1, 1.05, 1.15)[:, None]).T * (1 - spots * t)[:, None] * (1 - low * g)[:, None]
    paint(c, fn)
def boots(q, J, tint=BLK, mat='rubber', top=.32, r=1., sole=True, cr=1.):
    u = J['u']
    for s in 'LR':
        k, a, t = J['shin.' + s], J['foot.' + s], J['toe.' + s]; F = unit((t - a) * V(1, 1, 0)); yaw = math.degrees(math.atan2(F[0], -F[1])); up = lerp(a, k, top); o = dict(mat=mat, tint=tint)
        q.cap(a + V(0, 0, -.01) * u, up, .052 * u * r, .064 * u * r * cr, 'shin.' + s, k=.03 * u, d=('wrinkle', .010, 7), **o); ring(q, up, up - a, .064 * u * r * cr, .009 * u, 'shin.' + s, k=.004, **o)
        q.cap(a + V(0, 0, -.035) * u - F * .012 * u, a + F * .10 * u + V(0, 0, -.045) * u, .050 * u * r, .044 * u * r, 'foot.' + s, k=.03 * u, d=('wrinkle', .008, 9), **o); q.ell(a + F * .125 * u + V(0, 0, -.048) * u, V(.050, .058, .036) * u * r, 'foot.' + s, rot=(0, 0, yaw), k=.02 * u, **o)
        if sole: q.box(a + F * .065 * u + V(0, 0, -.076) * u, V(.050 * r, .125, .010) * u, .008 * u, 'foot.' + s, rot=(0, 0, yaw), k=.003, mat=mat, tint=np.array(tint) * .75)
def gloves(q, J, tint=BLK, mat='rubber', r=1., cuff=.35, sides='LR', cr=1.):
    u = J['u']
    for s in sides:
        f, h, p = J['fore.' + s], J['hand.' + s], J['palm.' + s]; o = dict(mat=mat, tint=tint); c0 = lerp(h, f, cuff); q.cap(h, c0, .038 * u * r, .056 * u * r * cr, 'fore.' + s, k=.012 * u, d=('wrinkle', .008, 9), **o); ring(q, c0, h - f, .055 * u * r * cr, .008 * u, 'fore.' + s, k=.004, **o)
        q.cap(h, p, .036 * u * r, .044 * u * r, 'hand.' + s, flat=.72, k=.02 * u, **o)
        for i in range(5): b, t = J[f'f{i}.{s}'], J[f't{i}.{s}']; m = lerp(b, t, .52) + V(0, .008, 0) * u; q.chain([lerp(p, b, .3), b, m, t], np.array([.022, .0195, .0175, .0135]) * u * r, ['hand.' + s, f'f{i}.{s}', f'f{i}.{s}'], k=.006 * u, **o)
def workwear(c, J, tint, mat='cloth', w=1., amp=.022, cell=None, tris=1., hood=False, legs=1., arms=1., name='suit', sleeve=.95, ankle=.10):
    """Overalls or protective suit as one bag of cloth: torso, seat, sleeves, trouser legs."""
    u = J['u']; q = c.part(name, mat, cell or c.height / 165, tris, k=.045 * u); n, ch, sp, hp = J['neck'], J['chest'], J['spine'], J['hips']; o = dict(tint=tint)
    trunk(q, [(0, n[1] + .01 * u, n[2] + .02 * u, .072 * u * w, .074 * u * w), (0, n[1] + .02 * u, n[2] - .055 * u, .128 * u * w, .100 * u * w), (0, ch[1] + .01 * u, ch[2] + .05 * u, .180 * u * w, .138 * u * w), (0, sp[1] + .005 * u, sp[2] + .03 * u, .166 * u * w, .138 * u * w), (0, hp[1] + .01 * u, hp[2] - .01 * u, .176 * u * w, .148 * u * w), (0, hp[1] + .015 * u, hp[2] - .12 * u, .155 * u * w, .125 * u * w)], ['chest', 'chest', 'chest', 'spine', 'hips'], amp=amp * u * .55, f=3.4 / u * 1.8, slump=sp[2], k=.05 * u, **o)
    for s in 'LR':
        a, f, h = J['arm.' + s], J['fore.' + s], J['hand.' + s]; e = lerp(f, h, sleeve); dz = V(0, 0, -.022) * u; cloth(q, [lerp(J['clav.' + s], a, .45) + dz * .3, a + dz, f, e], np.array([.060, .064 * arms, .056 * arms, .052 * arms]) * u * w, ['clav.' + s, 'arm.' + s, 'fore.' + s], amp=amp * u * .62, f=6.4 / u * 1.8, k=.035 * u, **o)
        t, k, ft = J['thigh.' + s], J['shin.' + s], J['foot.' + s]; g = lerp(ft, k, ankle); cloth(q, [t, k + V(0, 0, .01) * u, g], np.array([.098, .074, .070]) * u * w * legs, ['thigh.' + s, 'shin.' + s], amp=amp * u * .70, f=5.4 / u * 1.8, k=.04 * u, **o)
    return q
def hose(q, pts, r, bone, tint=BLK, mat='rubber', amp=.12, f=None, k=.006):
    """Corrugated hose through smooth points."""
    P = spline(pts, 5); L = 0; f = f or .42 / r
    for i in range(len(P) - 1):
        i0 = len(q.P); q.cap(P[i], P[i + 1], r, r, bone if isinstance(bone, str) else bone[min(int(i / 5), len(bone) - 1)], mat=mat, tint=tint, k=k); disp(q, i0, lambda p, al, L=L: r * amp * np.sin((al + L) * f * 6.283)); L += np.linalg.norm(P[i + 1] - P[i])
    return P
def spline(pts, n=5):
    P = [np.asarray(p, 'f8') for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; o = []
    for i in range(1, len(P) - 2):
        for j in range(n): t = j / n; a, b, c_, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (3 * b - a - 3 * c_ + d) * t ** 3))
    return o + [P[-2]]
def gasmask(c, J, sc=1., tint=BLK, glass=(.78, .80, .66), can=1, off=V(0, 0, 0), bone='head', part=None):
    """Rubber face piece, two round clouded lenses in metal rims, filter canister, straps."""
    u = J['u'] * sc; m = mid(J, .46) + off; q = part or c.part('mask', 'rubber', .0125 * u / 1.8, .55, k=.02 * u); X = lambda x, y, z: m + V(x, y, z) * u; o = dict(bone=bone, tint=tint)
    q.ell(X(0, -.060, -.012), V(.084, .080, .112) * u, k=.02 * u, **o); q.ell(X(0, -.100, .052), V(.062, .040, .030) * u, k=.03 * u, **o); q.ell(X(0, -.128, -.052), V(.046, .048, .050) * u, k=.025 * u, d=('wrinkle', .004, 14), **o); q.cap(X(0, -.142, .035), X(0, -.150, -.03), .016 * u, .022 * u, k=.02 * u, **o)
    q.ell(X(0, -.075, -.115), V(.050, .055, .030) * u, k=.02 * u, **o)
    for x in (1, -1):
        n = unit(V(x * .42, -1, .06)); p = X(x * .042, -.121, .022); cyl(q, p - n * .035 * u, p + n * .008 * u, .040 * u, bone, k=.012 * u, tint=tint); ring(q, p + n * .010 * u, n, .034 * u, .0065 * u, bone, mat='metal', tint=(.42, .39, .34), k=.002); q.ell(p + n * .001 * u, .0315 * u, bone, mat='ice', tint=glass, k=.002)
        for a, b in (((x * .070, -.085, .060), (x * .092, -.02, .085)), ((x * .080, -.070, -.03), (x * .108, .02, -.02)), ((x * .060, -.065, -.085), (x * .088, .02, -.09))): q.cap(X(*a), X(*b), .0085 * u, k=.003, **o); q.box(X(*lerp(a, b, .32)) + V(x * .004, -.002, 0) * u, V(.004, .012, .013) * u, .002 * u, bone, k=.002, mat='metal', tint=(.40, .36, .30))
    if can:
        a, b = X(0, -.165, -.062), X(.006, -.235, -.088); n = unit(b - a); cyl(q, a - n * .02 * u, a + n * .012 * u, .030 * u, bone, k=.004, mat='metal', tint=(.36, .33, .29)); cyl(q, a + n * .008 * u, b, .044 * u, bone, k=.003, mat='metal', tint=(.34, .36, .28)); [ring(q, lerp(a, b, t), n, .044 * u, .004 * u, bone, k=.002, mat='metal', tint=(.31, .32, .26)) for t in (.28, .62, .98)]; cyl(q, b - n * .006 * u, b + n * .02 * u, .030 * u, bone, k=.002, carve=True, mat='black')
    return q, X

def grow(c, k):
    """Scale the finished creature (shape and bones) to the height of the list."""
    old = c._docards
    def go():
        old()
        for m in c.meshes: m['v'] = m['v'] * k
        for b in c.bones.values(): b['h'] = b['h'] * k; b['t'] = b['t'] * k
    c._docards = go
def ribcage(q, J, H, g, thin, tint, n=8, r=.013, amt=.98):
    a0, b0 = J['chest'] + V(0, .02, -.04) * H, J['spine'] + V(0, 0, -.02) * H; fl = .62 * thin ** .4
    for i in range(n):
        t = i / n * .95; ce = lerp(a0, b0, t); R = (.205 + (.165 - .205) * t) * g * H * amt
        for x in (1, -1): q.chain([ce + V(x * R * fl * math.sin(a), (.03 + .055 * (a - .5)) * H * .8, R * math.cos(a)) for a in (.55, 1.0, 1.5, 2.0, 2.4)], np.array([.8, 1, 1, .9, .5]) * r * H, 'spine', k=.022 * H, tint=tint)

# ---------- common ----------
def hazmat_walker():
    c = Creature('factory-hazmat-walker', 3.1, 7000, seed=301, near='tilt'); c.dirt = .3; YL = (.68, .61, .37)
    J = biped(c, 3.02, arm=1.12, hunch=20, finger=1.15, spread=11, elbow=20, knee=9, asym=.07, head=1.08, shoulder=1.02); u = J['u']; m = mid(J, .5)
    q = workwear(c, J, YL, 'rubber', w=1.02, amp=.034, tris=1.25, sleeve=.74, ankle=.33); q.ell(m + V(0, .018, .012) * u, V(.112, .122, .146) * u, 'head', tint=YL, k=.04 * u, d=('wrinkle', .014, 6)); i0 = len(q.P); q.cap(m + V(0, .03, -.09) * u, J['neck'] + V(0, .01, -.03) * u, .098 * u, .135 * u, 'neck', tint=YL, k=.05 * u); disp(q, i0, lambda p, al: .022 * (.6 - 1.2 * np.abs(np.sin(p[..., 2] * 17 + 2 * noise(p, 3, 2)))))
    ring(q, m + V(0, -.062, -.01) * u, (0, -1, .1), .096 * u, .012 * u, 'head', tint=np.array(YL) * .8, k=.012 * u)                                               # hood hem round the mask
    n, h = J['neck'], J['hips']; z0, z1 = n[2] - .06 * u, h[2] - .05 * u
    for i in range(9): t = i / 8; z = z0 + (z1 - z0) * t; y = np.interp(z, [J['hips'][2], J['chest'][2], n[2]], [h[1], J['chest'][1], n[1]]) - u * np.interp(t, [0, .25, 1], [.105, .15, .158]); q.cap((.012, y, z), (.012, y, z + (z0 - z1) / 8), .013, bone='chest' if t < .5 else 'hips', tint=np.array(YL) * .62, k=.012)       # closed front seam
    g = c.part('gear', 'rubber', .015, .75, k=.01); gloves(g, J, (.23, .235, .225), r=1.12, cr=1.16); boots(g, J, (.21, .21, .20), r=1.18, top=.40, cr=1.16)
    ring(g, h + V(0, .005, .06 * u), (0, 0, 1), .158 * u, .02 * u, 'hips', tint=(.18, .17, .15), k=.004); g.box(h + V(.02, -.168 * u, .06 * u), (.055, .02, .045), .008, 'hips', mat='metal', tint=(.45, .40, .33), k=.003)
    B = lerp(J['chest'], n, .35) + V(0, .20 * u, 0); tx = unit(n - J['chest'])
    cyl(g, B - tx * .19 * u, B + tx * .15 * u, .072 * u, 'chest', e=.05, mat='metal', tint=(.40, .42, .36), k=.004); [ring(g, B + tx * z * u, tx, .072 * u, .007 * u, 'chest', mat='metal', tint=(.27, .24, .2), k=.003) for z in (-.12, .08)]; cyl(g, B + tx * .14 * u, B + tx * .20 * u, .022 * u, 'chest', mat='metal', tint=(.35, .31, .25), k=.004)
    for x in (1, -1): g.chain([B + V(x * .07, -.03, .12) * u, n + V(x * .10, .055, -.005) * u, n + V(x * .115, -.09, -.06) * u, J['chest'] + V(x * .125, -.145, .03) * u, J['spine'] + V(x * .14, -.10, .0) * u, J['spine'] + V(x * .06, .16, .02) * u], [.017] * 6, 'chest', tint=(.16, .15, .13), k=.004)
    X = gasmask(c, J, 1.06, tris if (tris := (.15, .155, .15)) else None)[1]
    hose(g, [X(.05, -.13, -.10), X(.13, -.14, -.19), X(.20, -.03, -.22), n + V(.17, .10, .04) * u, B + tx * .19 * u + V(.01, 0, 0)], .023 * u, 'chest')
    c.limb('hz', [B - tx * .19 * u, V(-.12, .62, .85), V(-.2, .95, .06), V(-.05, 1.6, .05)], 'hips') if 0 else None
    P = hose(g, [B - tx * .17 * u + V(-.05, .04, 0), V(-.18, .66, 1.25), V(-.24, .80, .55), V(-.18, 1.05, .07), V(.02, 1.45, .05), V(-.10, 1.85, .05), V(.10, 2.15, .055)], .024 * u, 'hips'); e = P[-1]; d = unit(P[-1] - P[-3])
    for a in (.4, 2.2, 4.4): g.cap(e, e + d * .10 + V(math.cos(a), 0, math.sin(a) * .8) * .05, .02, .006, 'hips', tint=BLK, k=.004)
    grime(c, .5, .42, .55, .9, 5); return c.finish()

def two_headed_guard_dog():
    c = Creature('factory-two-headed-guard-dog', 1.9, 7000, seed=302); t = (.56, .53, .51); S = (.44, .39, .37); H = 1.38
    J = quadruped(c, H, length=1.12, legs=.60, neck=.42, neckup=42, headlen=.46, tail=.46, tailup=-28, girth=1.0, thin=.78, mat='skin', tint=t, ribs=0, paws=1.1, k=.055); q = c.parts[0]; q.cell = .0125; q.tris = 1.; q.P = [P for P in q.P if P['bone'] not in ('neck', 'neck2')]; nk = J['neck']; o = dict(tint=t)
    B = {}; hq = c.part('heads', 'skin', .0088, .95, k=.03)
    for s, n1, hd, nose in (('', (.14, -.20, .14), (.22, -.37, .26), (.31, -.90, .14)), ('B', (-.17, -.21, .03), (-.25, -.42, .0), (-.35, -.87, -.26))):
        a, b, h, e = nk + V((.07 if s == '' else -.07), .02, 0), nk + V(*n1), nk + V(*hd), nk + V(*nose)
        for nm, p, r, pa in (('neck' + s, a, b, 'chest'), ('neck2' + s, b, h, 'neck' + s), ('head' + s, h, e, 'neck2' + s)):
            if nm in c.bones: c.bones[nm]['h'], c.bones[nm]['t'] = p, r
            else: c.bone(nm, p, r, pa)
        q.chain([a + V(0, .10, -.02), b, h], np.array([.130, .086, .066]) * H, ['neck' + s, 'neck2' + s], flat=.85, d=('wrinkle', .016, 7), **o); q.chain([a + V(0, -.06, -.14), b + V(0, -.05, -.09), h + V(0, -.10, -.09)], np.array([.070, .045, .034]) * H, ['neck' + s, 'neck2' + s], flat=.7, k=.05, d=('wrinkle', .014, 8), **o)
        q.chain([a + V(0, .05, .08), b + V(0, .05, .07), h + V(0, .07, .03)], np.array([.055, .045, .035]) * H, ['neck' + s, 'neck2' + s], k=.05, **o)
        T = beasthead(c, 'wolf', h, e, hq, 'head' + s, tint=t, ears=1.0 if s == '' else .9, eyes=(.80, .74, .55) if s == '' else None, gape=9 if s == '' else 0, earlen=.72 if s == '' else .6); L = c.J['skL']; B[s] = (T, L, a, b, h)
        hq.ell(T(0, .15, .055), V(.185, .17, .125) * L, 'head' + s, k=.05 * L, **o); hq.cap(T(0, .50, .035), T(0, .93, .01), .060 * L, .066 * L, 'head' + s, k=.04 * L, **o)      # broad skull, blunt muzzle: a dog, not a horse
        for x in (1, -1):
            hq.ell(T(x * .125, .25, -.03), V(.085, .13, .105) * L, 'head' + s, k=.05 * L, **o)
            hq.cap(T(x * .10, .24, -.09), T(x * .085, .40, -.075), .062 * L, .045 * L, 'head' + s, k=.03 * L, **o); hq.cap(T(x * .062, .62, -.075), T(x * .052, .90, -.085), .030 * L, .024 * L, 'head' + s, k=.012 * L, tint=(.27, .24, .23))       # jaw muscle, loose lip
            hq.cap(T(x * .10, .50, -.088), T(x * .050, .97, -.070), .010 * L, bone='head' + s, carve=True, k=.006 * L); hq.ell(T(x * .055, .36, .115), V(.045, .09, .035) * L, 'head' + s, tint=t, k=.03 * L)
            if not s: [hq.cap(T(x * .042, y_, -.055), T(x * .044, y_ + .005, -.055 - l_), .010 * L, .003 * L, 'head', k=.002, tint=(.80, .74, .60)) for y_, l_ in ((.90, .062), (.80, .03), (.72, .03), (.64, .03))]
            for i in range(3): q.cap(T(x * .06, .50 + .08 * i, .075), T(x * .072, .53 + .08 * i, .02), .008 * L, bone='head' + s, carve=True, k=.014 * L)
            if s: hq.ell(T(x * .118, .40, .055), V(.034, .055, .030) * L, 'head' + s, tint=(.33, .30, .29), k=.008 * L); hq.cap(T(x * .150, .355, .040), T(x * .138, .45, .034), .005 * L, bone='head' + s, carve=True, mat='black', k=.004 * L)
    C, HP, M = J['chest'], J['hips'], J['spine']; ribcage(q, J, H, 1., .78, t)
    for x, s in ((1, 'L'), (-1, 'R')):                                                        # muscles, loose skin, veins
        q.ell(C + V(x * .135, -.05, -.02), (.06, .13, .20), 'fleg0.' + s, k=.05, **o); q.cap(C + V(x * .12, .02, .16), C + V(x * .155, -.10, -.18), .05, .04, 'chest', k=.03, **o); q.ell(HP + V(x * .13, .02, -.12), (.06, .15, .21), 'hleg0.' + s, k=.05, **o); q.cap(HP + V(x * .10, .0, .10), HP + V(x * .09, .15, .02), .035, .03, 'hips', k=.03, **o)
        q.chain([C + V(x * .10, .10, -.22), M + V(x * .09, .10, -.10), HP + V(x * .13, -.12, -.16)], [.03, .018, .03], 'spine', k=.05, **o)
    for f_ in ('ffoot.L', 'ffoot.R', 'hfoot.L', 'hfoot.R'):                                      # toes and claws
        p = J[f_]
        for i in range(4): a = (i - 1.5) * .34; d = V(math.sin(a), -math.cos(a), 0); e = p + V((i - 1.5) * .030, -.10, -.070) + d * V(1, .05 * (i in (1, 2)) + 1, 1) * .04; hq.ell(e, (.024, .038, .026), f_, tint=t, k=.004); hq.cap(e + d * .03, e + d * .068 + V(0, 0, -.012), .010, .003, f_, tint=(.24, .21, .19), k=.002)
    b = lerp(B[''][3], B[''][4], .25); ax = unit(B[''][4] - B[''][3]); g = c.part('collar', 'metal', .010, .28, k=.004); ring(g, b + V(0, -.012, -.02), ax, .128, .022, 'neck2', mat='leather', tint=(.22, .17, .13)); ring(g, b + V(.01, -.135, -.10), (1, .2, .1), .035, .008, 'neck2', tint=RUST)
    p = b + V(.01, -.150, -.14)
    for i in range(5): X = V(1, 0, 0) if i % 2 else V(0, 1, 0); ring(g, p, X, .024, .0075, 'neck2', tint=RUST); g.P[-1]['f'] = (lambda c0, X: lambda q_: (np.hypot(np.sqrt((((q_ - c0) * (1 - np.abs(X)) * V(1, 1, .68)) ** 2).sum(-1)) - .021, (q_ - c0) @ X) - .0075, q_[..., 2]))(p.copy(), X); p = p + V(0, 0, -.050)
    [P.update(mat='skin') for P in q.P if P['mat'] == 'wetskin']
    paint(c, lambda m, v: (1 - .30 * np.clip(fbm(v, 4, 3) * 2.4, 0, 1)[:, None] * V(1, 1, .9)) * (1 + .10 * np.clip(noise(v, 7, 9), -1, 1))[:, None])
    c.anim('idle', 6., lambda p: {'neckB': (2.5 * S_(p, 1, .1), 0, 1.5 * S_(p)), 'neck2B': (3 * S_(p, 1, .2), 0, 0), 'headB': (3 * S_(p, 1, .3) - 7 * twitch(p, .55, .03), 0, 0)}); c.anim('near', 4.5, lambda p: {'neckB': (-14 * hold(p, .4), 0, 0), 'neck2B': (-12 * hold(p, .45), 0, 8 * hold(p, .45)), 'headB': (-16 * hold(p, .5), 0, 10 * hold(p, .5))}); c.anim('move', 1.1, lambda p: {'neckB': (4 * S_(p, 2), 0, 3 * S_(p)), 'headB': (5 * S_(p, 2, .2), 0, 3 * S_(p, 1, .2))})
    return c.finish()

def drum(q, a, b, r, bone, tint, mat='paint', lid=True, open_=False, rim=(.33, .26, .21), rust='metal'):
    """200 litre drum from bottom a to top b: rolled rims, two swages, worn base in rust."""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); L = np.linalg.norm(b - a); n = (b - a) / L; X, Y = axes(n); s = q.c.rng.random() * 9
    i0 = len(q.P); cyl(q, a, b, r, bone, mat=mat, tint=tint, k=.004); disp(q, i0, lambda p, al: -.012 * np.exp(-((al / L - .34) / .02) ** 2) - .012 * np.exp(-((al / L - .67) / .02) ** 2) + .035 * r * np.clip(noise(p, 2.2 / r * .5, s) * 1.6 - .25, 0, 1))
    for t in (.012, .988): ring(q, lerp(a, b, t), n, r, .020, bone, mat=rust, tint=rim, k=.004)
    if open_: cyl(q, b - n * open_, b + n * .1, r - .025, bone, carve=True, mat='black', k=.004, e=.004)
    elif lid: cyl(q, b - n * .025, b + n * .05, r - .035, bone, carve=True, k=.004, e=.004); p = b + X * r * .55 - n * .02; cyl(q, p - n * .02, p + n * .02, .045, bone, mat=rust, tint=rim, k=.003); p = b - X * r * .6 + Y * r * .2 - n * .02; cyl(q, p - n * .02, p + n * .012, .028, bone, mat=rust, tint=rim, k=.003)
    return n, X, Y

def barrel_crab():
    c = Creature('factory-barrel-crab', 1.5, 7000, seed=303); c.kind = 'spider'; c.J = dict(H=1., n=3, step=.9); t = (.70, .62, .56); g = c.rng
    O, E = V(0, -.22, .86), V(.06, .98, .52); ce = V(0, -.34, .74); c.bone('chest', ce, ce + V(0, -.3, 0)); c.bone('hips', O, E, 'chest'); c.bone('head', ce + V(0, -.12, .05), ce + V(0, -.4, .1), 'chest')
    q = c.part('drum', 'paint', .0135, .75, k=.004); n, X, Y = drum(q, E, O, .425, 'hips', (.62, .50, .22), open_=.45)
    q.box(lerp(E, O, .50) + V(.0, -.02, .40), (.12, .15, .02), .004, 'hips', rot=(16, 0, 0), tint=(.30, .28, .24), k=.003) if 0 else None
    b = c.part('crab', 'bone', .0115, 1., k=.014); o = dict(tint=t, d=('lump', .008, 14)); D = np.array(t) * .72
    b.ell(ce + V(0, .05, .03), (.33, .27, .20), 'chest', k=.03, **o); b.ell(ce + V(0, -.10, .02), (.24, .20, .15), 'head', k=.04, **o); b.ell(ce + V(0, -.22, -.09), (.14, .10, .10), 'head', k=.03, tint=D, d=('wrinkle', .008, 12))
    for x in (1, -1):
        b.cap(ce + V(x * .06, -.27, .08), ce + V(x * .115, -.35, .20), .022, .019, 'head', k=.01, tint=t); e = ce + V(x * .12, -.355, .225); b.ell(e, .036, 'head', k=.006, tint=D); c.eye(e + V(x * .004, -.012, .008), .033, 'head', (.55, .50, .42))
        for j in range(3): b.chain([ce + V(x * (.03 + .035 * j), -.30, -.06), ce + V(x * (.05 + .035 * j), -.36, -.11), ce + V(x * (.02 + .03 * j), -.38, -.20 + .02 * j)], [.022, .019, .008], 'head', k=.005, tint=D)
        b.chain(spline([ce + V(x * .05, -.28, .04), ce + V(x * .16, -.52, .22), ce + V(x * .36, -.70, .20)], 3), [.013, .005], 'head', k=.004, tint=D)
        s = 'L' if x > 0 else 'R'
        for i in range(3):
            a = math.radians((-38, 2, 40)[i] + g.normal(0, 4)); dr = V(x * math.cos(a), math.sin(a), 0); p0 = ce + V(x * .24, -.10 + .10 * i, -.02); L = (.98, 1.08, 1.0)[i]; p1 = p0 + dr * L * .20 + V(0, 0, .04); p2 = p0 + dr * L * .52 + V(0, 0, .26 - .05 * i); p3 = p0 + dr * L * .80 + V(0, 0, -.18); p4 = V(*(p0 + dr * L * .92)[:2], .0); c.bone(f'leg{i}a.{s}', p0, p2, 'chest'); c.bone(f'leg{i}b.{s}', p2, p4, f'leg{i}a.{s}')
            b.cap(p0, p1, .058, .050, f'leg{i}a.{s}', k=.012, **o); b.cap(p1, p2, .046, .060, f'leg{i}a.{s}', flat=1, k=.008, **o); b.ell(p2, .046, f'leg{i}a.{s}', tint=D, k=.004); b.cap(p2 + (p3 - p2) * .08, p3, .055, .040, f'leg{i}b.{s}', k=.006, **o); b.cap(lerp(p3, p4, .04), p4, .036, .006, f'leg{i}b.{s}', k=.006, tint=(.40, .33, .28))
            for j in range(4): z = lerp(p2, p3, .2 + .2 * j); b.cap(z + V(0, 0, .03), z + dr * .05 + V(0, 0, .085), .012, .002, f'leg{i}b.{s}', k=.006, tint=D)
        sc = 1.3 if x > 0 else .82; P = [ce + V(x * .20, -.18, -.04), ce + V(x * .44, -.36, .10 * sc), ce + V(x * .38, -.60, -.08), ce + V(x * .26, -.74, -.14)]
        c.bone('claw0.' + s, P[0], P[1], 'chest'); c.bone('claw1.' + s, P[1], P[2], 'claw0.' + s); w = P[3]; c.bone('claw2.' + s, w + V(-x * .05, -.10, .06) * sc, w + V(0, -.4, 0), 'claw1.' + s)
        b.cap(P[0], P[1], .055 * sc, .075 * sc, 'claw0.' + s, k=.01, **o); b.cap(lerp(P[1], P[2], .12), P[2], .072 * sc, .062 * sc, 'claw1.' + s, k=.008, **o); b.ell(P[2], .055 * sc, 'claw1.' + s, k=.004, tint=D); b.ell(w + V(0, -.02, 0), V(.105, .165, .125) * sc, 'claw1.' + s, k=.02, **o)
        F = spline([w + V(x * .05, -.10, -.05) * sc, w + V(x * .06, -.27, -.07) * sc, w + V(-x * .02, -.42, -.02) * sc], 3); b.chain(F, np.linspace(.062, .010, len(F)) * sc, 'claw1.' + s, k=.02, tint=D); G = spline([w + V(-x * .03, -.10, .08) * sc, w + V(-x * .03, -.27, .10) * sc, w + V(-x * .03, -.42, .02) * sc], 3); b.chain(G, np.linspace(.050, .009, len(G)) * sc, 'claw2.' + s, k=.01, tint=D)
        for j in range(1, 5): b.ell(F[j] + V(-x * .01, 0, .045 - .006 * j) * sc, .016 * sc, 'claw1.' + s, k=.006, tint=(.78, .72, .62))
    for i in range(16): a = g.uniform(.2, 2.9); p = ce + V(math.cos(a) * .27, g.uniform(-.15, .05), .03 + math.sin(a) * .15); b.cap(p, p * 1.0 + V(math.cos(a), 0, math.sin(a)) * .04, .018, .004, 'chest', k=.012, tint=D)
    c.fur('card_hair', [f'leg{i}b.{s}' for i in range(3) for s in 'LR'], 46, (.02, .08), tint=(.32, .27, .22), lift=.9, droop=.3, seg=1)
    def pn(m, v):
        if m.get('part') == 'crab': return 1 - .45 * np.clip(fbm(v, 5, 4) * 2.4, 0, 1)[:, None] * V(.8, 1, 1.1)
        r = np.clip(fbm(v * V(1, 1, .5), 2.6, 7) * 2.6 + .25, 0, 1)[:, None]; return 1 - r * V(.42, .60, .52)
    paint(c, pn); c.anim('near', 4., lambda p: {'chest': ((9 * hold(p), 0, 0), (0, .05 * hold(p), -.14 * hold(p))), 'claw0.L': (-20 * hold(p), 0, -16 * hold(p)), 'claw0.R': (-14 * hold(p), 0, 14 * hold(p)), 'claw2.L': (-16 * abs(S_(p, 2)) * hold(p), 0, 0), 'claw2.R': (-14 * abs(S_(p, 2, .1)) * hold(p), 0, 0)}); c.anim('idle', 5., lambda p: {'claw2.L': (-9 * twitch(p, .4, .05), 0, 0), 'claw2.R': (-9 * twitch(p, .7, .04), 0, 0)})
    grow(c, 1.16); return c.finish()

def sludge_man():
    c = Creature('factory-sludge-man', 2.7, 7000, seed=304, near='reach'); c.dirt = .2; t = (.40, .44, .27); D = (.26, .28, .19); g = c.rng
    J = biped(c, 2.66, arm=1.2, hunch=26, finger=1.5, spread=13, elbow=16, knee=10, asym=.10, neck=.9, head=1.12); u = J['u']; human(c, thin=1.0, mat='mud', tint=t, tris=2400, keep=('head', 'neck', 'hand', 'fore'), face='gaunt', mouth=.9, jaw=.7, eyetint=(.36, .38, .24))
    q = c.part('sludge', 'mud', .0145, 1, k=.075); o = dict(tint=t); n, ch, hp = J['neck'], J['chest'], J['hips']; m = mid(J)
    q.chain([n + V(0, .03, -.02), ch + V(0, .02, .02), J['spine'], hp + V(0, .01, -.05)], np.array([.115, .185, .160, .165]) * u, ['chest', 'chest', 'spine'], **o); q.cap(J['arm.L'], J['arm.R'], .085 * u, .10 * u, 'chest', **o)
    q.ell(m + V(.01, .045, .045) * u, V(.092, .092, .105) * u, 'head', **o); q.cap(m + V(0, .06, -.02) * u, n + V(0, .04, 0) * u, .085 * u, .11 * u, 'neck', **o)
    for a, l in ((-.75, .10), (-.35, .04), (.12, .06), (.45, .03), (.85, .15), (-1.0, .17)): p = m + V(math.sin(a) * .088, -math.cos(a) * .088 + .004, .050 + .012 * math.sin(a * 5)) * u; q.cap(p + V(-math.sin(a) * .03, .035, .045) * u, p + V(math.sin(a) * .012, -.012 * math.cos(a), -l) * u, .022 * u, .013 * u, 'head', k=.03, **o)
    for s in 'LR':
        a, f, h = J['arm.' + s], J['fore.' + s], J['hand.' + s]; q.chain([a, f, lerp(f, h, .85)], np.array([.085, .066, .045]) * u, ['arm.' + s, 'fore.' + s], **o); T, K, F = J['thigh.' + s], J['shin.' + s], J['foot.' + s]; q.chain([T, K, F * V(1, 1, .6)], np.array([.12, .098, .125]) * u, ['thigh.' + s, 'shin.' + s], **o); q.ell(F * V(1, 1, 0) + V(0, -.06, .02), (.27, .31, .085), 'foot.' + s, **o)
    i1 = len(q.P); disp(q, 0, lambda p, al: (-.060 * np.clip(noise(p * V(1, 1, .10), 5.5, 3) * 1.6, -.45, 1)) * np.clip((n[2] + .12 - p[..., 2]) / .35, 0, 1) - .016 * noise(p * V(1, 1, .12), 11, 5) * (p[..., 2] < n[2] + .1))
    for i in range(34):                                                                                                                            # hanging drops: thin neck, heavy end
        s = 'LR'[i % 2]; w = i % 17; P, B, r = ((lerp(J['arm.' + s], J['fore.' + s], .3 + .1 * w), 'arm.' + s, .07) if w < 7 else (lerp(J['fore.' + s], J['hand.' + s], .1 * (w - 7) + .1), 'fore.' + s, .05) if w < 12 else (hp + V(g.uniform(-.17, .17), g.uniform(-.15, .15), -.10) * u, 'hips', .06)); L = g.uniform(.10, .36); a = P - V(0, 0, r * u * .7); b = a - V(0, 0, L); q.cap(a, b, .022, .010, B, k=.05, **o); q.cap(b, b - V(0, 0, .035), .012, .020, B, k=.02, **o)
    for i in range(26):                                                                                                                            # thick runs down the front and back
        a = g.uniform(-1.3, 1.3) + (3.14 if i % 3 == 0 else 0); tp = lerp(ch, hp, g.uniform(-.1, .8)); d_ = V(math.sin(a) * .165, -math.cos(a) * .135, 0) * u; L = g.uniform(.25, .75); w_ = g.uniform(.016, .030); q.cap(tp + d_, tp + d_ * 1.10 - V(0, 0, L), w_, w_ * .8, 'spine' if tp[2] > hp[2] + .2 else 'hips', k=.022, tint=np.array(t) * g.uniform(.8, 1.7)); q.ell(tp + d_ * 1.12 - V(0, 0, L), (w_ * 1.5, w_ * 1.5, w_ * 2.1), 'hips', k=.02, tint=np.array(t) * g.uniform(1.1, 1.8))
    q.ell((0, .02, -.05), (.86, .80, .12), tint=D, d=('lump', .03, 5), k=.10)
    for i in range(9): a = g.random() * 6.283; r = g.uniform(.6, .92); q.ell((math.cos(a) * r, math.sin(a) * r, .0), (g.uniform(.06, .17), g.uniform(.06, .14), .045), tint=D, k=.06)
    paint(c, lambda m, v: 1 + np.clip(noise(v * V(1, 1, .14), 5, 8) * 1.6, -.45, .9)[:, None] * V(.9, 1., .35))
    c.anim('idle', 6., lambda p: {'hips': ((0, 0, 0), (0, 0, -.05 * rise(p))), 'arm.L': ((0, 0, 0), (0, 0, -.05 * rise(p))), 'arm.R': ((0, 0, 0), (0, 0, -.06 * rise((p + .3) % 1))), 'head': (5 * rise(p), 4 * S_(p), 0)}); return c.finish()

def pipe_worm():
    c = Creature('factory-pipe-worm', 2.2, 7000, seed=305); t, t2 = (.72, .70, .62), (.50, .47, .42); n = 14; g = c.rng
    K = spline([V(.05, .95, .46), V(0, .45, .46), V(0, -.05, .42), V(.12, -.45, .40), V(.34, -.72, .74), V(.30, -.62, 1.26), V(.02, -.52, 1.72), V(-.16, -.78, 1.92)], 2); K = [K[i] for i in range(15)]; b = c.limb('b', K); hd = K[-1]; di = unit(K[-1] - K[-2] + V(0, -.45, -.45)); c.bone('head', hd, hd + di * .2, b[-1]); c.kind = 'serpent'; c.J = dict(H=2.2, n=n, pts=K, step=2.)
    q = c.part('worm', 'wetskin', .0115, 1.25, k=.008); L = [0]; [L.append(L[-1] + np.linalg.norm(K[i + 1] - K[i])) for i in range(14)]; N = 34; at = lambda z: np.array([np.interp(z, L, [k[a] for k in K]) for a in range(3)])
    for i in range(N):                                                                     # hard overlapping rings like a bristle worm, a pair of bristle feet on each
        z0, z1 = L[-1] * i / N, L[-1] * (i + 1) / N; a, e = at(z0), at(z1); d = unit(e - a); f = i / N; r = np.interp(f, [0, .4, .75, 1], [.200, .205, .165, .120]); bn = b[min(13, int(np.searchsorted(L, (z0 + z1) / 2) - 1))]; X, Y = axes(d); X = unit(np.cross(d, V(0, -1, .3))) if abs(d[1]) < .9 else X; Y = np.cross(d, X)
        q.cap(a - d * .008, e - d * .012, r * .90, r, bn, tint=np.array(t) * (1 - .10 * (i % 2)), d=('wrinkle', .006, 9)); 
        if i > 12:
            for x in (1, -1): p = lerp(a, e, .5) + X * x * r * .93; q.cap(p, p + X * x * .055 - d * .012, .034, .012, bn, tint=t2, k=.012); c.cards('card_needle', np.tile(p + X * x * .045, (2, 1)), np.array([X * x - d * .5, X * x - d * .1 + Y * .4]), (.035, .15), bn, (.42, .38, .30), .1, 1, .12)
    X, Y = axes(di); q.ell(hd + di * .03, .125, 'head', tint=t, k=.02); m_ = hd + di * .15; q.ell(m_, (.082, .10, .082), 'head', carve=True, k=.02, tint=(.1, .08, .07)); m2 = c.part('mouth', 'black', .02, .04); m2.ell(hd + di * .075, .07, 'head', tint=(.03, .03, .03))
    for i in range(12): a = 6.283 * i / 12; e = X * math.cos(a) + Y * math.sin(a); q.chain([hd + di * .11 + e * .098, hd + di * .21 + e * .125, hd + di * .27 + e * .085], [.024, .016, .005], 'head', tint=(.40, .34, .27), k=.010)
    for x in (1, -1):
        for j, (sp, ln) in enumerate(((.55, .42), (1.0, .28))): e = unit(X * x * sp + Y * .5 * (1 if Y[2] > 0 else -1)); p = hd + e * .10; q.chain(spline([p, p + e * ln * .5 + di * ln * .35, p + e * ln * .75 + di * ln * .95 + V(0, 0, -.06)], 3), [.020, .005], 'head', tint=t2, k=.01)
    p = c.part('pipe', 'metal', .0135, .75, k=.004); R = .30; a, m = V(.05, 1.45, .46), V(0, -.02, .44); ax = unit(m - a); i0 = len(p.P); cyl(p, a, m, R, tint=(.40, .31, .26)); X, Y = axes(ax)
    P0 = p.P[-1]; f0 = P0['f']; P0['f'] = lambda q_: (lambda r: (np.maximum(r[0], -(np.linalg.norm(a - m) - .20 + .17 * noise(np.stack([np.arctan2((q_ - a) @ Y, (q_ - a) @ X) * 1.1, q_[..., 0] * 0, q_[..., 0] * 0], -1), 1.7, 3) + .05 * np.sin(5 * np.arctan2((q_ - a) @ Y, (q_ - a) @ X)) - r[1]) * .7), r[1]))(f0(q_))
    cyl(p, a + ax * .06, m + ax * .3, R - .032, carve=True, mat='black', e=.002, tint=(.2, .15, .12))
    for y in (.30, .42): z = a + ax * (1.47 * y); cyl(p, z - ax * .028, z + ax * .028, R + .085, tint=(.36, .28, .23) if y < .4 else (.43, .33, .26), e=.006)
    bolts(p, a + ax * (1.47 * .30 - .028), -ax, R + .045, 10, .022, 'root', h=.03, tint=(.30, .24, .2)); bolts(p, a + ax * (1.47 * .42 + .028), ax, R + .045, 10, .022, 'root', h=.03, tint=(.30, .24, .2))
    cyl(p, (.05, 1.32, -.05), (.05, 1.32, .60), R + .02, tint=(.38, .29, .24)); cyl(p, (.0, .42, -.05), (0, .42, .18), .10, mat='concrete', tint=(.5, .49, .46)); p.box((0, .42, .02), (.42, .20, .10), .015, mat='concrete', tint=(.50, .49, .46), k=.004, d=('lump', .02, 6))
    p.ell((0, -.35, -.03), (.62, .50, .06), mat='wetskin', tint=(.20, .19, .14), k=.05, d=('lump', .03, 5))
    for i in range(6): x = g.uniform(-.2, .2); e = V(x, -.02 + g.uniform(-.12, .05), .17); p.cap(e, e - V(0, 0, g.uniform(.06, .16)), .02, .010, mat='wetskin', tint=(.30, .28, .18), k=.02)
    grime(c, .45, .35, .5, .5, 6); c.anim('near', 4.5, lambda q_: {'b10': (4 * hold(q_), 0, 0), 'b11': (8 * hold(q_), 0, 0), 'head': (8 * hold(q_), 0, 9 * S_(q_, 2) * hold(q_))}); return c.finish()

def glow_roach():
    c = Creature('factory-glow-roach', 1.0, 7000, seed=306); c.kind = 'spider'; c.J = dict(H=.7, n=3, step=.7); c.dirt = .25; B, L = (.36, .20, .12), (.44, .27, .15); g = c.rng; ce = V(0, -.18, .50); ax = unit(V(0, 1, -.10))
    c.bone('chest', ce, ce + V(0, -.3, 0)); c.bone('hips', ce + V(0, .10, 0), ce + V(0, 1., -.1), 'chest'); c.bone('head', ce + V(0, -.28, -.03), ce + V(0, -.5, -.12), 'chest'); [c.bone('wing' + s, ce + V(x * .06, -.02, .14), ce + V(x * .2, 1.1, .05), 'hips') for x, s in ((1, 'L'), (-1, 'R'))]
    q = c.part('body', 'wetskin', .0105, 1., k=.02)
    for i in range(9): t = i / 8; w = .335 * math.sin(math.pi * (.30 + .62 * t)) ** .7; p = ce + V(0, .12 + .92 * t, -.03 - .07 * t); q.ell(p, (w, .088, .155 - .05 * t), 'hips', tint=np.array((.40, .26, .15)) * (.85 + .3 * (i % 2)), k=.004)
    q.ell(ce + V(0, .0, -.04), (.27, .22, .14), 'chest', tint=B); q.ell(ce + V(0, -.16, .055), (.315, .235, .095), 'chest', rot=(14, 0, 0), tint=(.42, .25, .13), k=.008); q.ell(ce + V(0, -.16, .135), (.17, .12, .03), 'chest', rot=(14, 0, 0), tint=(.16, .09, .07), k=.02)
    hd = ce + V(0, -.36, -.09); q.ell(hd, (.125, .085, .155), 'head', rot=(-24, 0, 0), tint=B, k=.01); q.ell(hd + V(0, -.05, -.11), (.07, .05, .06), 'head', tint=L, k=.015)
    for x, s in ((1, 'L'), (-1, 'R')):
        c.eye(hd + V(x * .092, -.035, .045), .042, 'head', (.45, .40, .30)); q.chain([hd + V(x * .05, -.06, -.10), hd + V(x * .10, -.13, -.16), hd + V(x * .06, -.15, -.25)], [.017, .014, .007], 'head', tint=L, k=.004)
        A = spline([hd + V(x * .055, -.07, .05), hd + V(x * .16, -.28, .26), hd + V(x * .42, -.62, .40), hd + V(x * .80, -.80, .26)], 4); q.chain(A, [.016, .0045], 'head', tint=B, k=.003)
        for i in range(3):
            a = math.radians((-52, 6, 52)[i] + g.normal(0, 4)); dr = V(x * math.cos(a), math.sin(a), 0); p0 = ce + V(x * .13, -.12 + .16 * i, -.10); Ln = (.62, .78, 1.02)[i]; p1 = p0 + dr * .16 + V(0, 0, -.03); p2 = p0 + dr * Ln * .55 + V(0, 0, .17); p3 = p0 + dr * Ln + V(0, 0, -.36); p3[2] = .05; p4 = p3 + dr * .20 + V(0, 0, -.04); na, nb = f'leg{i}a.{s}', f'leg{i}b.{s}'; c.bone(na, p0, p2, 'chest'); c.bone(nb, p2, p4, na)
            q.cap(p0, p1, .060, .050, na, tint=L, k=.01); q.cap(p1, p2, .050, .036, na, tint=B, k=.004); q.cap(p2, p3, .032, .018, nb, tint=L, k=.004); q.chain([p3, lerp(p3, p4, .5) + V(0, 0, .012), p4], [.014, .011, .006], nb, tint=B, k=.004)
            for j in range(6): z = lerp(p2, p3, .15 + .14 * j); sd = unit(np.cross(p3 - p2, V(0, 0, 1))) * (1 if j % 2 else -1); q.cap(z, z + sd * .055 + (p3 - p2) * .06, .008, .0015, nb, tint=(.18, .10, .08), k=.004)
        q.cap(ce + V(x * .10, 1.0, -.10), ce + V(x * .20, 1.22, -.06), .024, .006, 'hips', tint=B, k=.005)
    w = c.part('wings', 'wetskin', .0105, .62, k=.003)
    for x, s in ((1, 'L'), (-1, 'R')):                                                                # hard wing cases, veined, cracked, one a little open
        o0 = ce + V(x * .125, .50, .085 + .012 * x); op = 5 if x > 0 else 13; i0 = len(w.P); w.ell(o0 + V(x * .01 * (op > 9) * 5, 0, 0), (.205, .60, .105), 'wing' + s, rot=(-5, x * 13, -x * op), tint=(.50, .30, .16) if x > 0 else (.44, .26, .15)); w.ell(o0 + V(0, .02, -.05), (.20, .60, .10), 'wing' + s, rot=(-5, x * 13, -x * op), carve=True, tint=(.1, .07, .05))
        disp(w, i0, lambda p, al, x=x: .0045 * np.sin((np.abs(p[..., 0]) * 9 - (p[..., 1]) * 2.2) * 9) * .8)
        C = [ce + V(x * .30, .30, .13), ce + V(x * .20, .40, .20), ce + V(x * .17, .52, .21), ce + V(x * .06, .62, .22)]; w.chain(C, [.013, .010, .010, .006], 'wing' + s, carve=True, tint=(.08, .05, .04)); w.chain([C[1], ce + V(x * .22, .60, .19), ce + V(x * .15, .80, .16)], [.010, .008, .005], 'wing' + s, carve=True, tint=(.08, .05, .04))
    w.ell(ce + V(-.30, .92, .08), (.10, .13, .12), 'wingR', carve=True, k=.01)
    b = c.part('belly', 'glow', .013, .10, k=.02)
    for i in range(1, 8): t = i / 8 - .0; W = .335 * math.sin(math.pi * (.30 + .62 * t)) ** .7; b.ell(ce + V(0, .065 + .92 * t, -.045 - .07 * t), (W * .955, .030, .142 - .05 * t), 'hips', tint=np.array(SICK) * (.34 + .28 * math.sin(3.1 * t)), k=.01)
    paint(c, lambda m, v: (1 - .4 * np.clip(fbm(v, 5, 4) * 2.2, 0, 1)[:, None]) * np.where((np.abs(v[:, 0]) < .012) & (v[:, 1] > 0) & (v[:, 2] > .55), .5, 1.)[:, None])
    c.anim('idle', 5., lambda p: {'wingR': (0, -3 * twitch(p, .3, .03) - 3 * twitch(p, .38, .03), -4 * twitch(p, .34, .05)), 'hips': (2 * S_(p, 3), 0, 0)}); c.anim('near', 3.5, lambda p: {'wingL': (12 * hold(p), 0, -16 * hold(p)), 'wingR': (14 * hold(p), 0, 20 * hold(p)), 'head': (-14 * hold(p), 0, 0)}); grow(c, 1.2); return c.finish()

def pale_newt():
    c = Creature('factory-pale-newt', 1.2, 7000, seed=307); c.kind = 'quad'; c.dirt = .22; t = (.74, .70, .67); P_ = (.68, .56, .52); g = c.rng
    S = dict(tail2=V(-.28, 2.15, .16), tail1=V(-.05, 1.75, .17), tail0=V(.14, 1.30, .24), hips=V(.12, .85, .36), spine=V(.0, .35, .40), chest=V(-.05, -.20, .44), neck=V(-.02, -.45, .53), neck2=V(.0, -.60, .62), head=V(.0, -.72, .70), nose=V(.02, -1.26, .70)); c.J = dict(H=.6, step=1.6, **S)
    for a, b, pa in (('hips', 'spine', 'root'), ('spine', 'chest', 'hips'), ('chest', 'neck', 'spine'), ('neck', 'neck2', 'chest'), ('neck2', 'head', 'neck'), ('head', 'nose', 'neck2')): c.bone(a, S[a], S[b], pa)
    T = [lerp(S['hips'], S['tail0'], .5), S['tail0'], S['tail1'], S['tail2']]; [c.bone(f'tail{i}', T[i], T[i + 1], 'hips' if i == 0 else f'tail{i - 1}') for i in range(3)]
    q = c.part('body', 'wetskin', .0125, 1., k=.06); o = dict(tint=t); K = [S['hips'], S['spine'], S['chest'], S['neck'], S['head']]; q.chain(K, [.17, .215, .20, .155, .15], ['hips', 'spine', 'chest', 'neck'], d=('wrinkle', .012, 6), **o)
    for i in range(11): y = .75 - i * .088; x = np.interp(y, [-.2, .35, .85], [-.05, 0, .12]); z = np.interp(y, [-.2, .35, .85], [.42, .38, .34]); [q.cap((x + s * .16, y, z + .10), (x + s * .215, y - .015, z - .08), .020, .024, 'spine' if y < .5 else 'hips', k=.05, **o) for s in (1, -1)]     # rib folds of a newt
    q.chain([S['hips'], S['spine'], S['chest'], S['neck']] + V(0, 0, .175), [.03, .035, .03, .02], ['hips', 'spine', 'chest'], k=.05, **o)
    TT = spline([S['hips']] + T, 4); q.chain(TT, np.linspace(.155, .02, len(TT)), ['hips'] * 4 + ['tail0'] * 4 + ['tail1'] * 4 + ['tail2'] * 4, flat=.62, **o)
    q.chain([TT[i] + V(0, 0, .02 + .17 * math.sin(3.1 * (i - 3) / (len(TT) - 3))) for i in range(4, len(TT))], [.040] * (len(TT) - 5) + [.012], ['tail0'] * 4 + ['tail1'] * 4 + ['tail2'] * 4, tint=P_, flat=.5, k=.09)
    h, n = S['head'], S['nose']; H = lambda x, y, z: lerp(h, n, y) + V(x, 0, z); q.ell(H(0, .38, -.0), (.235, .30, .125), 'head', k=.05, **o); q.ell(H(0, .72, -.015), (.185, .185, .095), 'head', k=.05, **o); q.ell(H(0, .45, -.085), (.20, .30, .07), 'head', k=.03, tint=(.72, .62, .58))
    M = [H(-.226, .10, -.085), H(-.222, .45, -.045), H(-.150, .88, -.022), H(0, 1.04, -.018), H(.150, .88, -.022), H(.222, .45, -.045), H(.226, .10, -.085)]; M = spline(M, 3); q.chain(M, [.0125] * len(M), 'head', carve=True, mat='black', k=.012)
    for x in (1, -1):
        E = H(x * .135, .66, .072); q.ell(E, (.024, .030, .018), 'head', k=.03, tint=(.36, .36, .42)); q.ell(H(x * .05, .985, .015), .010, 'head', carve=True, mat='black', k=.01)
        s = 'L' if x > 0 else 'R'; G = c.part('gill' + s, 'wetskin', .0095, .13, k=.008)
        for i in range(3):
            b = h + V(x * .165, .02 + .055 * i, .04 - .035 * i); A = spline([b, b + V(x * .15, .10 + .03 * i, .17 - .06 * i), b + V(x * .27, .24 + .05 * i, .23 - .13 * i), b + V(x * .33, .40, .16 - .15 * i)], 3); G.chain(A, [.036, .010], 'neck2' if i else 'head', tint=(.68, .52, .49))
            at = np.array([A[j] for j in range(1, len(A)) for _ in range(5)]); D = np.array([unit(V(x * g.normal(0, .5), g.normal(.1, .5), g.choice([-1, 1]) * 1.)) for _ in at]); c.cards('card_feather', at, D, (.06, .17), 'neck2' if i else 'head', (.64, .47, .45), .6, 1, .2)
        for nm, y0, a0, bn in (('f', -.20, -30, 'chest'), ('h', .85, 38, 'hips')):
            a = math.radians(a0 + 6 * x); r = V(x * math.cos(a), math.sin(a), 0); B = S[bn]; p0 = B + V(x * .13, 0, -.06); p1 = p0 + r * .30 + V(0, 0, .03); p2 = p1 + V(x * .10, -.16 if nm == 'f' else -.10, -.30); p2[2] = .055; p3 = p2 + V(x * .05, -.12, -.03)
            for nn, u, v, pa in ((f'{nm}leg0.{s}', p0, p1, bn), (f'{nm}leg1.{s}', p1, p2, f'{nm}leg0.{s}'), (f'{nm}foot.{s}', p2, p3, f'{nm}leg1.{s}')): c.bone(nn, u, v, pa)
            q.cap(p0, p1, .085, .060, f'{nm}leg0.{s}', k=.05, **o); q.cap(p1, p2, .058, .040, f'{nm}leg1.{s}', k=.03, **o); q.ell(p3 - V(0, -.02, .005), (.062, .070, .028), f'{nm}foot.{s}', k=.03, **o)
            for j in range(4): f = math.radians(-46 + 30 * j) + .25 * x; d = V(math.sin(f), -math.cos(f), 0); q.chain([p3, p3 + d * .10 + V(0, 0, .012), p3 + d * (.20 + .03 * (j in (1, 2))) - V(0, 0, .02)], [.026, .019, .017], f'{nm}foot.{s}', k=.010, tint=P_)
    def pn(m, v): z = np.clip((.42 - v[:, 2]) / .25, 0, 1)[:, None]; s = np.clip(noise(v, 7, 4) * 2.4 - .9, 0, 1)[:, None]; return (1 - z * V(.05, .22, .22)) * (1 - .45 * s) * (1 - .22 * np.clip(fbm(v, 3, 7) * 2, 0, 1)[:, None] * V(.9, .8, .6))
    paint(c, pn)
    def mv(p):
        o = {'hips': (0, 0, 9 * S_(p)), 'spine': (0, 0, -9 * S_(p)), 'chest': (0, 0, -7 * S_(p)), 'neck': (0, 0, 5 * S_(p)), 'head': (0, 0, 4 * S_(p, 1, .1)), 'tail0': (0, 0, 10 * S_(p, 1, -.2)), 'tail1': (0, 0, 14 * S_(p, 1, -.35)), 'tail2': (0, 0, 16 * S_(p, 1, -.5))}
        for s, x in (('L', 1), ('R', -1)):
            for nm, a in (('f', 0), ('h', .5)): q_ = a + (.5 if x < 0 else 0); o[f'{nm}leg0.{s}'] = (0, -x * 16 * max(0, S_(p, 1, q_ + .25)), -x * 24 * S_(p, 1, q_)); o[f'{nm}leg1.{s}'] = (0, x * 8 * max(0, S_(p, 1, q_ + .25)), 0)
        return o
    c.anim('move', 1.8, mv, add=False); return c.finish()

def cable_spider():
    c = Creature('factory-cable-spider', 1.7, 7000, seed=308); c.kind = 'spider'; c.J = dict(H=1.1, n=4, step=1.); g = c.rng; ce = V(0, 0, 1.06); PT = (.43, .47, .42); R0 = (-10, 4, 0); R = rotm(R0); W = lambda x, y, z: ce + R @ V(x, y, z)
    c.bone('chest', ce, ce + V(0, -.3, 0)); c.bone('hips', ce + V(0, .1, 0), ce + V(0, .4, 0), 'chest'); c.bone('head', W(0, -.10, .0), W(0, -.4, 0), 'chest'); c.bone('door', W(.33, -.22, 0), W(-.3, -.22, 0), 'chest'); DR = (-10, 4, 62); 
    q = c.part('box', 'paint', .0105, 1., k=.004); o = dict(tint=PT, d=('lump', .006, 5)); q.box(ce, (.35, .20, .42), .015, 'chest', rot=R0, **o); q.box(W(0, -.10, 0), (.315, .20, .385), .01, 'chest', rot=R0, carve=True, mat='black', tint=(.05, .05, .05)); q.box(W(0, .02, .435), (.39, .27, .014), .006, 'chest', rot=R0, **o)
    hg = W(.35, -.215, 0); Q = R @ rotm((0, 0, 84)); D = lambda x, y, z: hg + Q @ V(-x, y, z); e = tuple(np.degrees(np.array(Matrix(Q).to_euler()))); q.box(D(.34, 0, 0), (.34, .014, .415), .006, 'door', rot=e, **o); q.box(D(.34, -.016, 0), (.27, .008, .34), .004, 'door', rot=e, tint=np.array(PT) * .85); q.cap(D(.60, -.02, .08), D(.60, -.055, -.05), .014, bone='door', mat='metal', tint=(.35, .30, .26))
    q.box(D(.32, -.028, .16), (.10, .004, .085), .003, 'door', rot=e, tint=(.62, .52, .20))
    for z in (-.3, .3): cyl(q, W(.36, -.215, z - .06), W(.36, -.215, z + .06), .018, 'chest', mat='metal', tint=RUST)
    for x in (-.22, .02, .24): cyl(q, W(x, .02, -.41), W(x, .02, -.50), .055, 'chest', mat='metal', tint=(.36, .31, .27)); ring(q, W(x, .02, -.47), R @ V(0, 0, 1), .058, .012, 'chest', mat='metal', tint=RUST)
    for x, z in ((-.17, .16), (.12, .17), (-.03, -.05)): q.box(W(x, .06, z), (.09, .05, .07), .006, 'chest', rot=R0, mat='rubber', tint=(.20, .18, .16)); cyl(q, W(x, .02, z), W(x, -.02, z), .022, 'chest', mat='metal', tint=(.55, .36, .22))
    c.part('dark', 'black', .02, .02).box(W(0, .085, 0), (.312, .010, .382), .004, 'chest', rot=R0, tint=(.05, .05, .05)); w = c.part('wires', 'rubber', .0125, 1.15, k=.006); COL = [(.21, .21, .21), (.25, .23, .21), (.50, .20, .16), (.56, .53, .45), (.24, .31, .40)]
    for i in range(9): a = W(g.uniform(-.24, .24), 0, g.uniform(-.1, .3)); b = W(g.uniform(-.26, .26), -.10, g.uniform(-.36, -.2)); w.chain(spline([a, lerp(a, b, .5) + V(g.normal(0, .08), -.10 - .1 * g.random(), g.normal(0, .06)), b], 4), [.013] * 9, 'head', tint=COL[i % 5])
    for x, r in ((-.105, .030), (.045, .024), (-.03, .017)): c.eye(W(x, -.085, .035 + (r < .02) * .10), r, 'head', (.62, .62, .42)); w.ell(W(x, -.055, .035 + (r < .02) * .10), r * 1.5, 'head', tint=(.16, .15, .14))
    for s, x in (('L', 1), ('R', -1)):
        for i in range(4):
            a = math.radians((-58, -20, 22, 60)[i] + g.normal(0, 4)); dr = V(x * math.cos(a), math.sin(a), 0); L = g.uniform(.98, 1.18); p0 = ce + V(x * (.10 + .10 * (i in (1, 2))), -.06 + .05 * i, -.44); p1 = p0 + dr * L * .50 + V(0, 0, g.uniform(.62, .80)); p2 = p0 + dr * L * .98 + V(0, 0, 0); p2[2] = .34; p3 = p0 + dr * L * 1.10; p3[2] = .02; na, nb = f'leg{i}a.{s}', f'leg{i}b.{s}'; c.bone(na, p0, p1, 'chest'); c.bone(nb, p1, p3, na)
            A = spline([p0, p0 + dr * L * .16 + V(0, 0, .22), p1, p2, p3], 4); r = .040 if i % 3 else .046; m = len(A); w.chain(A, [r] * (m - 1) + [r * .9], [na] * 8 + [nb] * 9, tint=COL[(0, 1, 0, 1)[i]], d=('wrinkle', .006, 6))
            [w.chain([p + V(math.cos(j * .8 + i + o_), math.sin(j * .8 + i + o_), .1) * .058 for j, p in enumerate(A[:-3])], [r_] * (m - 3), [na] * 8 + [nb] * 9, tint=COL[2 + (i + k_ + (x > 0)) % 3]) for k_, (o_, r_) in enumerate(((0, .026), (2.6, .017)))]
            for j in (5, 11): ring(w, A[j], A[j + 1] - A[j - 1], r + .018, .010, na if j < 8 else nb, mat='metal', tint=(.35, .31, .27), k=.003)
            d = unit(A[-1] - A[-3]); w.cap(A[-3], A[-2], r * 1.12, r * 1.05, nb, tint=(.12, .12, .12), k=.003)
            for j in range(5): f = 1.257 * j + i; e_ = V(math.cos(f), math.sin(f), 0); w.chain([A[-2] + e_ * .018, p3 + e_ * .030, p3 + e_ * (.075 + .03 * (j % 2)) + V(0, 0, -.005)], [.014, .012, .006], nb, mat='metal', tint=(.72, .40, .22), k=.004)
    paint(c, lambda m, v: np.where((np.linalg.norm(((v - ce) @ R) / V(.325, .215, .395), axis=1, ord=np.inf) < 1) & (m.get('part') == 'box'), .14, 1.)[:, None]); grime(c, .5, .5, .3, .4, 5); c.anim('idle', 5., lambda p: {'door': (0, 0, 3 * S_(p) + 5 * twitch(p, .5, .03)), 'head': (0, 0, 4 * S_(p, 2))}); c.anim('move', 1., lambda p: {'door': (0, 0, 7 * S_(p, 2))}); c.anim('near', 4., lambda p: {'door': (0, 0, 24 * hold(p)), 'head': ((0, 0, 0), (0, -.10 * hold(p), 0))}); return c.finish()

def facebones(c, at, S, tilt=0, back=.1):
    """Only the bones that human() needs for one real head: at = base of the skull, S = scale (1 = life size in metres, 1.75 = a person in the game)."""
    at = np.asarray(at, 'f8'); u = V(math.sin(math.radians(tilt)), 0, math.cos(math.radians(tilt))); J = dict(u=S, H=c.height, headsize=.17 * S, hips=at - u * .59 * S, spine=at - u * .49 * S, chest=at - u * .32 * S, neck=at - u * .10 * S + V(0, .03, 0) * S, head=at, top=at + (u * .18 + V(0, -.02, 0)) * S); pa = 'root'
    for a, b in (('hips', 'spine'), ('spine', 'chest'), ('chest', 'neck'), ('neck', 'head'), ('head', 'top')): c.bone(a, J[a], J[b], pa); pa = a
    c.J.update(J); return c.J

def locker_thing():
    c = Creature('factory-locker-thing', 3.0, 7000, seed=309); PT = (.36, .42, .43); g = c.rng; th = 64; t = (.50, .48, .45)
    J = facebones(c, V(-.215, .06, 2.04), 1.72, tilt=-12); hg = V(.46, -.02, 0); a = math.radians(th); w = V(-math.cos(a), -math.sin(a), 0); n = V(math.sin(a), -math.cos(a), 0); D = lambda x, y, z: hg + w * x + n * y + V(0, 0, z); c.bone('door', hg, D(.9, 0, 0)); O = V(0, .40, 0)
    q = c.part('locker', 'paint', .0125, 1., k=.004); o = dict(tint=PT, d=('lump', .008, 4)); q.box((0, .42, 1.52), (.49, .43, 1.42), .018, **o); q.box((0, .36, 1.54), (.455, .43, 1.36), .008, carve=True, mat='black', tint=(.05, .05, .05)); q.box((0, .42, 2.955), (.515, .455, .022), .012, **o); q.box((0, .42, .10), (.47, .41, .08), .01, tint=np.array(PT) * .6)
    for z in (.45, 1.5, 2.55): cyl(q, (.485, -.03, z - .09), (.485, -.03, z + .09), .022, mat='metal', tint=RUST)
    d = c.part('door', 'paint', .0115, 1., k=.004); R = (0, 0, th); d.box(D(.455, 0, 1.54), (.455, .018, 1.335), .010, 'door', rot=R, **o); d.box(D(.455, .018, 1.54), (.40, .010, 1.27), .008, 'door', rot=R, tint=np.array(PT) * 1.06, d=('lump', .010, 3))
    for zz in (2.42, .62):
        for i in range(5): d.box(D(.455, .012, zz + .062 * i), (.21, .05, .011), .006, 'door', rot=R, carve=True, mat='black'); d.box(D(.455, .042, zz + .024 + .062 * i), (.225, .012, .013), .006, 'door', rot=(0, 0, th), tint=PT)
    d.box(D(.76, .035, 1.50), (.045, .012, .13), .008, 'door', rot=R, mat='metal', tint=(.36, .32, .28)); d.cap(D(.76, .055, 1.55), D(.76, .075, 1.40), .017, bone='door', mat='metal', tint=(.45, .41, .36))
    human(c, thin=.55, tint=(.40, .39, .37), tris=1500, keep=('head', 'neck'), face='gaunt', eyetint=(.60, .57, .42)); h = c.part('hands', 'skin', .0095, .62, k=.016); H = dict(tint=t, d=('wrinkle', .005, 16))
    for k, (z0, sc) in enumerate(((1.86, 1.), (1.02, .92))):                                     # long fingers round the free edge of the door
        c.bone(f'hand{k}', D(.70, -.20, z0), D(.92, -.04, z0), 'door'); h.cap(D(.42, -.26, z0 - .18), D(.72, -.16, z0 - .02), .045, .055, f'hand{k}', **H); h.ell(D(.80, -.10, z0), (.09, .09, .11), f'hand{k}', k=.03, **H)
        for i in range(4):
            z = z0 + (.105 - .068 * i) * sc; ln = (.86, 1., .96, .74)[i] * sc; A = [D(.84, -.09, z * .6 + z0 * .4), D(.955, -.035, z), D(.955, .058, z + .012), D(.955 - .20 * ln, .078, z + .030 * (1 - i * .6)), D(.955 - .40 * ln, .052, z + .045 * (1 - i * .8))]; c.bone(f'k{k}{i}', A[2], A[4], f'hand{k}'); b = f'k{k}{i}'
            h.chain(A, np.array([.030, .029, .026, .0215, .015]) * sc, [f'hand{k}', f'hand{k}', b, b], **H); h.ell(A[3], .0255 * sc, b, k=.012, **H); h.ell(A[2], .031 * sc, b, k=.012, **H); h.cap(lerp(A[3], A[4], .75) + n * .010, A[4] + n * .012 - (A[3] - A[4]) * .22, .011 * sc, .007 * sc, b, k=.003, tint=(.24, .21, .17))
    c.part('dark', 'black', .03, .02).box((0, .775, 1.54), (.45, .010, 1.355), .004, tint=(.05, .05, .05)); s_ = c.part('body', 'skin', .02, .16, k=.05); s_.chain([J['head'] + V(0, .05, -.04), J['head'] + V(.02, .10, -.30), V(-.12, .36, 1.2), V(-.10, .40, .3)], [.075, .10, .17, .14], ['neck', 'chest', 'root'], tint=(.3, .29, .28))
    for k, z0 in enumerate((1.86, 1.02)): sh = V(-.05 if k == 0 else -.30, .22, 1.62); el = lerp(sh, D(.45, -.30, z0 - .2), .5) + V(-.06, -.05, -.22); s_.chain([sh, el, D(.46, -.26, z0 - .16)], [.07, .05, .042], ['chest', f'hand{k}'], tint=(.4, .39, .37))
    def pn(m, v):
        if m.get('part') in ('human', 'body', 'hands'): return (np.clip(1.05 - (v[:, 1] + .62) * 1.35, .10, 1) if m['part'] != 'human' else np.full(len(v), .55))[:, None]
        r = np.clip(fbm(v * V(1, 1, .35), 2.4, 6) * 2.4 - .1 + .8 * np.clip(1 - v[:, 2] / .5, 0, 1) + .35 * (v[:, 2] > 2.85), 0, 1)[:, None]
        I = ((np.abs(v[:, 0]) < .462) & (v[:, 1] > .0) & (v[:, 1] < .80) & (v[:, 2] > .17) & (v[:, 2] < 2.92))[:, None]; return (1 - r * V(.10, .38, .55)) * np.where(I, .16, 1.) if m.get('part') in ('locker', 'door') else 1 - .3 * r
    paint(c, pn); F = lambda p, a_: {f'k{k}{i}': (0, 0, a_ * twitch(p, .2 + .06 * i + .45 * k, .03)) for k in range(2) for i in range(4)}
    c.anim('idle', 6., lambda p: {**F(p, 16), 'door': (0, 0, 1.6 * S_(p)), 'head': ((0, 5 * S_(p), 3 * S_(p, 1, .3)), (0, 0, .012 * S_(p, 2)))}, add=False); c.anim('near', 5., lambda p: {**F(p, 20), 'door': (0, 0, -11 * hold(p, .4)), 'neck': ((0, 0, 0), (-.03 * hold(p, .5), -.20 * hold(p, .5), 0)), 'head': (0, -14 * hold(p, .5), 0)}, add=False); return c.finish()

def drum_stack():
    c = Creature('factory-drum-stack', 2.5, 7000, seed=310); g = c.rng; Y, G, B = (.60, .48, .20), (.36, .42, .34), (.30, .35, .42); r = .435
    q = c.part('drums', 'paint', .0135, 1.3, k=.004); l = c.part('lids', 'paint', .0125, .75, k=.004); s = c.part('ooze', 'wetskin', .0125, .6, k=.05); gl = c.part('light', 'glow', .02, .12)
    E = []
    for i, (a, n, h, tint, yaw) in enumerate(((V(.455, .03, 0), V(.02, .0, 1), 1.16, Y, 60), (V(-.455, -.05, 0), V(-.02, -.02, 1), 1.16, G, 200), (V(.05, .0, 1.27), V(.045, -.03, 1), 1.12, Y if 0 else (.52, .43, .22), 120))):
        n = unit(n); b = a + n * h; c.bone(f'd{i}', a, b) if i < 2 else c.bone('d2', a, b); drum(q, a, b, r, f'd{i}', tint, open_=.20)
        X, W = axes(n); hd = unit(X * math.cos(math.radians(yaw)) + W * math.sin(math.radians(yaw))); hp = b - hd * r; nl = unit(n + hd * -(.075 if i < 2 else .16)); c.bone(f'l{i}', hp, hp + hd * .4, f'd{i}'); o = hp + unit(hd + n * (.075 if i < 2 else .16)) * r + n * .035
        cyl(l, o - nl * .012, o + nl * .030, r + .018, f'l{i}', tint=np.array(tint) * .95, d=('lump', .008, 5)); cyl(l, o + nl * .018, o + nl * .08, r - .04, f'l{i}', carve=True); ring(l, o + nl * .012, nl, r + .022, .020, f'l{i}', mat='metal', tint=(.34, .26, .21)); p = o + X * .2; cyl(l, p, p + nl * .045, .045, f'l{i}', mat='metal', tint=RUST)
        gl.ell(b - n * .055, (r - .028, r - .028, .03), f'd{i}', tint=np.array(SICK) * (.75 if i == 2 else .6)); E.append((b, n, X, W, hd))
        for j in range(5 if i < 2 else 7):                                                                           # runs of dried and wet waste from the rim
            f = -1.57 + g.uniform(-1.25, 1.25); e = V(math.cos(f), math.sin(f), 0) * (r - .004); T = b + e - n * .02; L = g.uniform(.15, .75) * (1 if j else 1.2); s.chain([T + n * .03 - e * .05, T, T - n * L * .55, T - n * L], np.array([.030, .034, .020, .025]) * g.uniform(.7, 1.3), f'd{i}', tint=(.27, .29, .15), k=.05)
    s.ell((0, -.1, -.05), (1.0, .78, .10), tint=(.16, .17, .11), d=('lump', .03, 5), k=.08)
    def pn(m, v):
        k = np.clip(fbm(v * V(1, 1, .45), 2.6, 9) * 2.6 + .15 + .7 * np.clip(1 - v[:, 2] / .35, 0, 1) + .5 * np.clip(1 - np.abs(v[:, 2] - 1.38) / .12, 0, 1), 0, 1)[:, None]; return 1 - k * V(.32, .56, .56) if m.get('part') in ('drums', 'lids') else 1.
    paint(c, pn); ax = [np.cross(e[4], (0, 0, 1)) for e in E]
    def br(p, k): o = {f'l{i}': tuple(-ax[i] * -k[i] * rise((p + .33 * i) % 1)) for i in range(3)}; return o
    c.anim('idle', 5., lambda p: {**br(p, (7, 7, 12)), 'd2': ((1.2 * S_(p), 1.4 * S_(p, 1, .2), 0), (0, 0, .03 + .045 * rise(p)))}, add=False); c.anim('near', 4., lambda p: {**br(p, (7, 7, 8)), 'l2': tuple(ax[2] * (24 * hold(p) + 2 * S_(p, 6) * hold(p))), 'd2': ((2.5 * S_(p, 3) * hold(p), 1.6 * S_(p, 2) * hold(p), 0), (0, 0, .06 * hold(p)))}, add=False); return c.finish()

def plate(c, at, d, nor, w, l, bone, mat='metal', tint=RUST, curl=.15, bend=.25, rows=3, taper=.75, th=.006):
    """Thin bent piece of sheet metal with a torn end."""
    g = c.rng; d = unit(d); nor = unit(np.asarray(nor) - d * (np.asarray(nor) @ d)); sd = np.cross(d, nor); v = []; n = []; p = np.asarray(at, 'f8').copy(); T = [g.uniform(-.12, .12) for _ in range(3)]
    for i in range(rows + 1):
        t = i / rows; hw = w / 2 * (1 + (taper - 1) * t)
        for j, x in enumerate((-1, 0, 1)): pp = p + sd * x * hw - nor * abs(x) * hw * bend + (d * T[j] * l if i == rows else 0); v.append(pp); n.append(unit(nor + sd * x * bend * 1.6))
        a = curl / rows; d, nor = unit(d - nor * a), unit(nor + d * a); p = p + d * l / rows
    v, n = np.array(v), np.array(n); m = len(v); f = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 3) for i in range(rows) for j in (0, 1)] + [(i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(rows) for j in (0, 1)]; f = np.array(f)
    if np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]]) @ n[0] < 0: f = f[:, ::-1]
    shade = np.repeat(np.linspace(.62, 1.08, rows + 1), 3)[:, None] * V(1, .92, 1)[None].repeat(1, 0); c.mesh(np.r_[v, v - n * th], np.r_[f, f[:, ::-1] + m], bone, mat, np.r_[np.asarray(tint) * shade, np.asarray(tint) * shade * .5], n=np.r_[n, -n])

def scrap_crow():
    c = Creature('factory-scrap-crow', 1.9, 7000, seed=311); g = c.rng; H = 1.85; J = bird(c, H, lean=44, legs=.36, neck=.16, fat=.92, mat='metal', tint=(.20, .17, .15), headr=.075); q = J['body']; q.tris = .8; q.cell = .0125
    q.P = []; q.chain([J['hips'] - unit(J['chest'] - J['hips']) * .1, J['hips'], J['chest'], J['neck'], J['head']], [.10, .17, .19, .10, .08], ['hips', 'hips', 'chest', 'neck'], tint=(.20, .17, .15)); G, R1, P1 = (.36, .34, .33), (.48, .32, .23), (.24, .29, .33)
    for sd, x in (('L', 1), ('R', -1)):
        k, f = c.bones['leg1.' + sd]['h'], c.bones['leg1.' + sd]['t']; q.cap(k + V(0, .05, .06), f + V(0, 0, .02), .027, .024, 'leg1.' + sd, k=.005, tint=RUST, d=('rib', .0035, 20)); q.cap(k + V(.02 * x, -.05, .02), f + V(.012 * x, 0, .06), .013, .013, 'leg1.' + sd, k=.004, tint=G); ring(q, lerp(k, f, .45), f - k, .036, .010, 'leg1.' + sd, k=.003, tint=G)
        for a in (-.5, 0, .5, 3.14): t = f + V(math.sin(a) * .21, -math.cos(a) * .24, -.012); q.chain([f + V(0, 0, .02), lerp(f, t, .5) + V(0, 0, .05), t], [.022, .019, .007], 'leg1.' + sd, k=.005, tint=RUST, d=('rib', .003, 24))
    hd = J['head'] + V(0, -.03, .03); K = c.part('head', 'metal', .0092, .75, k=.005); F = unit(V(0, -1, -.10)); T = lambda x, y, z: hd + V(x, 0, 0) + F * y + V(0, .1, 1) * z
    K.ell(T(0, .02, .01), (.125, .17, .125), 'head', tint=G, k=.02, d=('lump', .012, 7)); K.cap(T(0, .0, .115), T(0, .20, .055), .030, .022, 'head', tint=R1); [K.chain([T(x * .10, -.06, .05), T(x * .105, .07, .068), T(x * .06, .19, .045)], [.022, .026, .018], 'head', tint=R1, k=.008) for x in (1, -1)]
    U = spline([T(0, .12, .015), T(0, .30, .025), T(0, .46, .008), T(0, .60, -.055)], 3); K.chain(U, np.linspace(.070, .008, len(U)), 'head', flat=.62, tint=(.30, .27, .25), k=.02); U = spline([T(0, .10, -.055), T(0, .30, -.075), T(0, .50, -.115)], 3); K.chain(U, np.linspace(.050, .009, len(U)), 'head', flat=.6, tint=(.26, .22, .20), k=.006)
    for x in (1, -1): cyl(K, T(x * .09, .075, .025), T(x * .128, .080, .028), .040, 'head', tint=R1); cyl(K, T(x * .10, .075, .025), T(x * .15, .082, .028), .027, 'head', carve=True, mat='black'); c.eye(T(x * .108, .078, .026), .0225, 'head', (.80, .72, .50)); bolts(K, T(x * .03, .22 + 0 * x, .062), (x * .5, 0, 1), .001, 1, .012, 'head', h=.014, tint=G)
    TI = [(.50, .47, .45), (.62, .42, .30), (.36, .43, .48), (.42, .32, .27), (.55, .50, .45), (.60, .46, .34)]; tin = lambda: np.array(TI[g.integers(0, 6)]) * g.uniform(.75, 1.15); mt = lambda: 'paint' if g.random() < .35 else 'metal'
    hp, ch, nk = J['hips'], J['chest'], J['neck']; ax = unit(nk - hp); X = V(1, 0, 0); N = np.cross(X, ax); N = N if N[1] < 0 else -N                       # N = belly side
    for t, r, L, b, cnt in ((-.05, .20, .34, 'hips', 6), (.18, .235, .34, 'hips', 7), (.42, .255, .32, 'chest', 7), (.66, .235, .30, 'chest', 7), (.86, .18, .26, 'chest', 6), (1.0, .13, .20, 'neck', 5)):
        for i in range(cnt): a = 6.283 * (i + .5 * (cnt % 2)) / cnt + g.normal(0, .1); e = X * math.sin(a) + N * math.cos(a); p = lerp(hp, nk, t) + e * r * .98; plate(c, p, -ax + e * .20 + V(0, 0, -.15), e, g.uniform(.20, .27) * (.75 if t > .8 else 1), L * g.uniform(.85, 1.15), b, mt(), tin(), curl=g.uniform(-.1, .35))
    for i in range(6): a = 6.283 * i / 6; e = V(math.sin(a), -math.cos(a), 0); plate(c, lerp(nk, J['head'], .75) + e * .095, V(0, .15, -1) + e * .35, e, .13, .20, 'neck', mt(), tin(), curl=.1)
    for sd, x in (('L', 1), ('R', -1)):                                                          # wings: three rows of torn strips
        s, e, w, t = J['wing.' + sd]
        for r_, (n, l, wd) in enumerate(((9, .74, .135), (7, .46, .15), (5, .30, .17))):
            for i in range(n): k = (i + .3) / n; p = lerp(s, e, k * 2) if k < .5 else lerp(e, w, k * 2 - 1); b = 'wing0.' + sd if k < .5 else 'wing1.' + sd if k < .85 else 'wing2.' + sd; plate(c, p + V(x * (.055 + .022 * r_), -.02 * r_, .04), V(-x * .07 + g.normal(0, .05), .30 + .30 * k + g.normal(0, .04), -1), V(x, .12, .15), wd, l * g.uniform(.82, 1.1) * (.75 + .4 * k), b, mt(), tin(), curl=g.uniform(-.05, .16), bend=.12, taper=.7)
    for i in range(7): a = (i - 3) * .13; plate(c, J['hips'] + V(math.sin(a) * .22, .14, -.02), V(math.sin(a) * .8, .62, -.72 + .05 * (i % 2)), V(0, .7, .6), .135, .66 * g.uniform(.85, 1.1), 'tail0', mt(), tin(), curl=.05, bend=.08)
    for i in range(7):                                                                                                    # loose wire
        a = g.uniform(0, 6.28); p = lerp(hp, nk, g.uniform(.1, 1)) + V(math.cos(a) * .22, math.sin(a) * .18, 0); K.chain(spline([p, p + V(math.cos(a) * .12, math.sin(a) * .12, .14), p + V(math.cos(a) * .20 + g.normal(0, .06), math.sin(a) * .22, -.05), p + V(math.cos(a) * .12, math.sin(a) * .12, -.24)], 3), [.0085, .006], 'chest', tint=(.38, .24, .17))
    grime(c, .3, .35, .2, .3, 6); grow(c, 1.16); return c.finish()

def concrete_face():
    c = Creature('factory-concrete-face', 2.5, 7000, seed=312); t = (.60, .59, .56); g = c.rng; S = 6.1; J = facebones(c, V(.02, .19, 1.12), S, tilt=5)
    m = human(c, thin=1., mat='concrete', tint=t, tris=5600, keep=('head', 'neck', 'chest'), face='normal', eyes=False); m['w'][:] = 0; m['w'][:, c.order.index('head')] = 1; cen = m['v'][m['f']].mean(1); m['f'] = m['f'][(cen[:, 1] < .10) & (cen[:, 2] > .66)]; u_, iv = np.unique(m['f'], return_inverse=True); m['f'] = iv.reshape(-1, 3); m.update({k: m[k][u_] for k in ('v', 'n', 'w', 'col', 'own')})
    q = c.part('wall', 'concrete', .0165, 1., k=.012); o = dict(tint=t)
    q.box((0, .16, 1.10), (1.02, .19, 1.16), .012, d=('lump', .012, 5), **o); q.ell((.02, .02, 1.40), (.80, .16, .92), k=.10, d=('lump', .006, 5), **o)
    for x, z, r, y in ((-1.08, 2.25, .34, 0), (-.78, 2.42, .22, .1), (1.02, 2.38, .46, 0), (.55, 2.50, .20, 0), (1.15, 1.75, .24, 0), (-1.15, 1.05, .20, 0), (1.12, .55, .24, .1), (-1.12, .30, .26, 0), (-.25, 2.42, .13, 0)): q.box((x, .16 + y * .3, z), (r * .9, .5, r * .8), .02, rot=(g.uniform(-14, 14), g.uniform(20, 70), g.uniform(-14, 14)), carve=True, d=('lump', .07, 6), k=.02)
    for i in range(9):                                                                                             # cracks that start at the face
        a = 6.283 * (i + g.uniform(-.25, .25)) / 9; d = V(math.sin(a), 0, math.cos(a)); p = V(.02, -.03, 1.40) + d * V(.60, 0, .74); P = [p]
        for j in range(5): d = unit(d + V(g.normal(0, .5), 0, g.normal(0, .5))); P.append(P[-1] + d * .11)
        q.chain([V(p_[0], -.035 - .10 * max(0, 1 - np.linalg.norm((p_ - V(.02, 0, 1.4)) / V(.95, 1, 1.1)) ** 2), p_[2]) for p_ in P], [.022, .017, .014, .011, .008, .004], 'root', carve=True, k=.006, tint=(.2, .2, .2))
    r = c.part('iron', 'metal', .0115, .28, k=.004)
    for x, y, z, dx, dy, dz in ((-.62, .2, 2.02, -.10, -.1, .52), (-.32, .2, 2.12, .10, .08, .34), (.18, .2, 2.12, .22, -.16, .33), (.62, .2, 1.95, .16, .1, .50), (.88, .2, 1.35, .42, -.12, .10), (-.90, .2, .85, -.38, -.05, -.10), (-.92, .2, 1.45, -.30, -.18, .14), (.9, .2, .75, .30, .1, -.22)):
        a = V(x, y, z); b = a + V(dx, dy, dz); r.chain(spline([a - V(dx, 0, dz) * .3, a + V(dx, 0, dz) * .3, b, b + V(dy, -.12, .02 if dz > .2 else -.10)], 3), [.021] * 10, 'root', tint=(.47, .30, .21), d=('rib', .0035, 22))
    for i in range(13): a = g.uniform(0, 6.283); d = g.uniform(.5, 1.12); s = g.uniform(.05, .17); q.box((math.cos(a) * d, -.05 + math.sin(a) * d * .55, s * .35), (s, s * .8, s * .55), .012, rot=tuple(g.uniform(-40, 40, 3)), d=('lump', .03, 7), **o)
    for x, E in zip((-1, 1), sorted(J['eyes'], key=lambda e: e[0])): L = c.part('lid' + str(x), 'concrete', .012, .07, k=.01); L.ell(E + V(0, .0005, .0005) * S, V(.0148, .0112, .0100) * S, 'head', tint=np.array(t) * .93); L.cap(E + V(-.012, -.0090, -.0045) * S, E + V(.012, -.0090, -.0045) * S, .0012 * S, bone='head', carve=True, tint=(.25, .24, .23), k=.004)
    def pn(m, v): w = np.clip(noise(v * V(1, 1, .10), 5, 5) * 2 - .2, 0, 1)[:, None] * np.clip(v[:, 2:3] / 1.2, .3, 1); r_ = np.clip(noise(v * V(1, 1, .12), 4, 9) * 3 - 1.3, 0, 1)[:, None]; return (1 - .42 * w) * (1 - r_ * V(.12, .35, .5)) * (1 - .3 * np.clip(fbm(v, 2.4, 3) * 2, 0, 1))[:, None]
    paint(c, pn); c.anim('idle', 6., lambda p: {'head': ((1.2 * S_(p), 0, 1.0 * S_(p, 1, .3)), (0, -.035 * rise(p), 0))}, add=False); c.anim('near', 5., lambda p: {'head': ((5 * hold(p, .5), 0, 4 * hold(p, .5) * S_(p)), (0, -.17 * hold(p, .5), 0))}, add=False); return c.finish()

def wheel(q, at, n, R, bone, tint=(.44, .20, .15), mat='paint', spokes=5, stem=.12):
    n = unit(n); X, Y = axes(n); at = np.asarray(at, 'f8'); ring(q, at, n, R, R * .115, bone, mat=mat, tint=tint, k=.004); cyl(q, at - n * R * .16, at + n * R * .22, R * .22, bone, mat=mat, tint=tint, k=.006); cyl(q, at + n * R * .15, at + n * R * .38, R * .11, bone, mat='metal', tint=(.42, .38, .33), k=.003); cyl(q, at - n * stem, at, R * .10, bone, mat='metal', tint=(.42, .38, .33), k=.004)
    for i in range(spokes): a = 6.283 * i / spokes; e = X * math.cos(a) + Y * math.sin(a); f = X * math.cos(a + .25) + Y * math.sin(a + .25); q.chain([at + e * R * .15, at + e * R * .6 - n * R * .06, at + f * R * .96], [R * .085, R * .07, R * .08], bone, mat=mat, tint=tint, k=.006)

def valve_head():
    c = Creature('factory-valve-head', 3.2, 7000, seed=313, near='tilt'); BL = (.44, .49, .54); J = biped(c, 3.0, arm=1.12, hunch=13, finger=1.25, spread=9, elbow=14, knee=5, asym=.05, shoulder=.95); u = J['u']; n, ch, hp, sp = J['neck'], J['chest'], J['hips'], J['spine']; m = mid(J, .5)
    q = workwear(c, J, BL, 'cloth', w=.90, amp=.026, tris=1.15, ankle=.02); human(c, thin=1.05, tint=(.58, .51, .45), tris=1500, keep=('hand',), eyes=False); g = c.part('gear', 'leather', .0145, .5, k=.006); boots(g, J, (.20, .17, .15), 'leather', top=.08, r=1.06)
    for x in (1, -1): g.chain([n + V(x * .075, .10, -.07) * u, n + V(x * .085, .015, .012) * u, n + V(x * .082, -.115, -.085) * u, ch + V(x * .075, -.160, .02) * u], [.020] * 4, 'chest', mat='cloth', tint=np.array(BL) * .72, k=.01)
    g.box(ch + V(.0, -.150, -.02) * u, V(.085, .012, .075) * u, .01, 'chest', rot=(6, 0, 0), mat='cloth', tint=np.array(BL) * .88); g.box(ch + V(.0, -.163, .042) * u, V(.088, .008, .006) * u, .005, 'chest', mat='cloth', tint=np.array(BL) * .6); ring(g, hp + V(0, .006, .05) * u, (0, 0, 1), .150 * u, .015 * u, 'hips', tint=(.20, .15, .11))
    h = c.part('head', 'metal', .0098, 1.35, k=.005); X = lambda x, y, z: m + V(x, y, z) * u; I, D = (.42, .34, .29), (.33, .28, .25); H = 'head'
    cyl(h, n + V(0, .02, -.03) * u, X(0, .02, -.10), .058 * u, 'neck', tint=D); [ring(h, lerp(n + V(0, .02, -.03) * u, X(0, .02, -.10), t), (0, 0, 1), .060 * u, .010 * u, 'neck', tint=I) for t in (.15, .5, .85)]
    cyl(h, X(0, .02, -.115), X(0, .02, -.085), .092 * u, H, tint=I); bolts(h, X(0, .02, -.085), (0, 0, 1), .076 * u, 8, .011 * u, H, tint=D, h=.022)
    cyl(h, X(0, .02, -.10), X(.0, .015, .085), .056 * u, H, tint=(.40, .36, .32)); cyl(h, X(0, .015, .075), X(0, .015, .10), .078 * u, H, tint=I); bolts(h, X(0, .015, .10), (0, 0, 1), .064 * u, 7, .010 * u, H, tint=D, h=.02)
    def pipe(P, r, t): A = spline([X(*p) for p in P], 4); h.chain(A, [r * u] * len(A), H, tint=t, k=.012); [cyl(h, A[k] - unit(A[k + s] - A[k]) * .012 * u, A[k] + unit(A[k + s] - A[k]) * .014 * u, r * 1.45 * u, H, tint=D) for k, s in ((1, 1), (len(A) - 2, -1))]
    pipe([(.03, .02, -.05), (.095, .01, -.05), (.135, .0, -.01), (.130, .0, .07), (.075, .01, .125), (.0, .02, .13)], .027, I); pipe([(-.03, .03, .03), (-.10, .035, .03), (-.135, .02, -.02), (-.115, -.01, -.085), (-.06, -.03, -.13), (-.045, -.02, -.21)], .024, (.36, .33, .30)); pipe([(.0, .05, .05), (.02, .11, .06), (.03, .135, .0), (.02, .10, -.10), (.0, .06, -.2)], .026, D); pipe([(-.03, .0, .10), (-.05, -.0, .17), (-.10, .02, .195), (-.135, .05, .15), (-.10, .08, .05)], .018, (.45, .30, .20))
    c.bone('vw0', X(-.062, -.10, -.035), X(-.07, -.2, -.035), H); c.bone('vw1', X(.02, .015, .16), X(.02, .015, .25), H)
    cyl(h, X(-.05, .0, -.035), X(-.062, -.085, -.035), .030 * u, H, tint=D); wheel(h, X(-.066, -.118, -.035), (-.12, -1, .05), .066 * u, 'vw0', (.46, .19, .14)); cyl(h, X(.01, .015, .09), X(.012, .015, .15), .026 * u, H, tint=D); wheel(h, X(.015, .012, .185), (.1, -.25, 1), .055 * u, 'vw1', (.42, .36, .20))
    G = X(.052, -.115, .045); gn = unit(V(.16, -1, .05)); a, b = axes(gn); cyl(h, X(.035, -.0, .035), G, .018 * u, H, tint=D); cyl(h, G - gn * .018 * u, G + gn * .012 * u, .062 * u, H, tint=(.46, .38, .24)); cyl(h, G + gn * .004 * u, G + gn * .03 * u, .052 * u, H, carve=True, mat='porcelain'); cyl(h, G - gn * .004 * u, G + gn * .0065 * u, .053 * u, H, mat='porcelain', tint=(.74, .69, .55), k=.001)
    for i in range(9): f = math.radians(-215 + 250 * i / 8); e = a * math.cos(f) - b * math.sin(f); 
    k = c.part('needle', 'metal', .006, .12, k=.002)
    for i in range(9): f = math.radians(215 - 250 * i / 8); e = a * math.cos(f) + b * math.sin(f); k.cap(G + gn * .0072 * u + e * .038 * u, G + gn * .0072 * u + e * .047 * u, .0022 * u, bone=H, tint=(.10, .09, .08))
    c.bone if 0 else None; e = a * math.cos(2.2) + b * math.sin(2.2); k.cap(G + gn * .010 * u - e * .010 * u, G + gn * .010 * u + e * .040 * u, .0036 * u, .0015 * u, H, tint=(.30, .07, .05)); cyl(k, G + gn * .006 * u, G + gn * .014 * u, .007 * u, H, tint=(.16, .13, .11))
    paint(c, lambda m, v: 1 - np.clip(fbm(v * V(1, 1, .6), 1.7, 12) * 2.6 - .1, 0, 1)[:, None] * V(.38, .46, .55) if m.get('part') == 'suit' else np.ones((len(v), 1))); grime(c, .5, .55, .6, 1.1, 5); c.anim('idle', 6., lambda p: {'vw0': (0, 360 * (hold(p, .35, .36) if p < .36 else 1) * 1. if 0 else 40 * S_(p), 0), 'vw1': (0, 0, 60 * S_(p, 1, .25))}); c.anim('near', 4., lambda p: {'vw0': (0, 170 * hold(p, .5, .6), 0), 'vw1': (0, 0, -150 * hold(p, .5, .6))}); return c.finish()

def shroom(q, at, up, R, bone, tint, stem=None, h=.42, gill=22, droop=.16, stint=(.60, .56, .48)):
    """Mushroom cap with gills below and a wavy, thin edge; stem = point where it grows from."""
    at = np.asarray(at, 'f8'); up = unit(up); X, Y = axes(up); s = q.c.rng.random() * 9
    def f(p):
        w = p - at; t = w @ up; x, y = w @ X, w @ Y; rho = np.sqrt(x * x + y * y); an = np.arctan2(y, x); Rr = R * (1 + .09 * np.sin(an * 3 + s) + .05 * np.sin(an * 7 + s * 2)); z = t + droop * R * (rho / R) ** 2; top = np.sqrt((rho / Rr) ** 2 + (z / (h * R)) ** 2); return np.maximum((top - 1) * R * h * .8, -(z + .02 * R) + .055 * R * np.sin(an * gill)), t + R
    q.c.__dict__.setdefault('caps', []).append((at, up, R))
    if stem is not None: q.chain(spline([np.asarray(stem, 'f8'), lerp(stem, at, .55) + (at - stem) @ up * up * -.10, at], 3), [R * .17, R * .22], bone, tint=stint, k=R * .10)
    return q._add(at - R * 1.25, at + R * 1.25, f, bone, None, tint, .006, None, False)

def fungus_worker():
    c = Creature('factory-fungus-worker', 3.0, 7000, seed=314, near='lean'); OR = (.52, .57, .53); J = biped(c, 2.88, arm=1.1, hunch=32, finger=.9, spread=12, elbow=22, knee=11, asym=.10, neck=.9); u = J['u']; n, ch, hp = J['neck'], J['chest'], J['hips']; m = mid(J, .45); g = c.rng
    q = workwear(c, J, OR, 'cloth', w=1.10, amp=.034, tris=.95, ankle=.06); b = c.part('gear', 'leather', .015, .34, k=.006); boots(b, J, (.19, .16, .14), 'leather', top=.08, r=1.10)
    for t in (.32, .40): ring(b, lerp(ch, J['spine'], t * 1.4) + V(0, -.0, 0), (0, 0, 1), .001, .001, 'chest') if 0 else None
    f = c.part('fungus', 'bone', .0110, 2.1, k=.02); A, B, C = (.80, .74, .62), (.58, .52, .44), (.86, .80, .68)
    f.ell(m + V(0, .01, 0) * u, V(.085, .095, .115) * u, 'head', tint=B, k=.06, d=('lump', .03, 7)); f.cap(m + V(0, .03, -.05) * u, n + V(0, .02, -.02) * u, .08 * u, .10 * u, 'neck', tint=B, k=.06, d=('lump', .03, 7))
    for x, y, z, R, dx, dy, dz in ((-.01, .02, .17, .165, -.12, -.10, 1), (.10, -.07, .075, .105, .45, -.45, 1), (-.105, -.06, .06, .115, -.5, -.35, 1), (.02, -.125, .0, .090, .1, -.65, 1), (.12, .03, -.03, .095, .7, -.1, .9), (-.115, .015, -.05, .085, -.8, -.1, .9), (-.05, -.12, -.075, .070, -.2, -.8, .9), (.075, -.11, -.085, .066, .35, -.8, .9), (.07, .11, .10, .10, .3, .5, 1), (-.08, .12, .08, .095, -.3, .6, 1), (.0, -.10, .095, .060, .0, -.5, 1)):
        shroom(f, m + V(x, y, z) * u, (dx, dy, dz), R * u, 'head', np.array(A if R < .1 else C) * g.uniform(.82, 1.08), stem=m + V(x * .35, y * .35 + .01, z - .11) * u)
    for i in range(13): a = g.uniform(-2.2, 2.2); p = m + V(math.sin(a) * .08, -math.cos(a) * .085, g.uniform(-.13, .0)) * u; t = p + V(math.sin(a) * .07, -math.cos(a) * .08, g.uniform(.02, .10)) * u; f.chain(spline([p, lerp(p, t, .6) + V(0, 0, -.02), t], 2), [.011, .008], 'head', tint=(.62, .58, .47), k=.006); f.ell(t, (.022, .022, .017), 'head', tint=(.52, .44, .33), k=.004)
    for s, x in (('L', 1), ('R', -1)):                                                                      # hands
        h, p = J['hand.' + s], J['palm.' + s]; f.cap(lerp(J['fore.' + s], h, .85), p, .052 * u, .060 * u, 'hand.' + s, tint=B, k=.03, d=('lump', .025, 8))
        for i in range(8): a = i * .82 + x; e = V(math.cos(a), math.sin(a), 0); z = -.02 - .022 * i; at = h + (p - h) * (.25 + .16 * i) + e * .05 * u; shroom(f, at + e * .022 * u, e + V(0, 0, .75), g.uniform(.040, .066) * u, 'hand.' + s, np.array(A) * g.uniform(.8, 1.1), stem=at - e * .02 * u, gill=16)
        for i in range(1, 5): b0, t0 = J[f'f{i}.{s}'], J[f't{i}.{s}']; f.chain([b0, lerp(b0, t0, .5) + V(0, 0, .0), t0 + V(0, 0, -.05)], [.022, .018, .012], [f'f{i}.{s}'] * 2, tint=(.55, .50, .42), k=.01); shroom(f, t0 + V(0, 0, -.06), (x * .2, -.4, .8), .034 * u, f'f{i}.{s}', A, gill=12)
    for p, e, bn in ((ch + V(.09, -.135, .03) * u, V(.3, -1, .5), 'chest'), (ch + V(.03, -.15, -.05) * u, V(0, -1, .6), 'chest'), (hp + V(-.11, -.12, .06) * u, V(-.5, -1, .5), 'hips'), (J['arm.R'] + V(-.03, -.02, .045) * u, V(-.5, -.2, 1), 'clav.R'), (J['arm.R'] + V(-.07, .0, -.02) * u, V(-1, -.2, .8), 'arm.R'), (J['shin.L'] + V(.02, -.075, .02) * u, V(.2, -1, .5), 'shin.L'), (J['shin.L'] + V(.05, -.06, -.06) * u, V(.6, -1, .5), 'shin.L'), (ch + V(-.05, .15, .08) * u, V(-.2, .8, 1), 'chest'), (ch + V(.07, .16, .02) * u, V(.3, 1, .8), 'chest'), (n + V(-.09, .06, -.02) * u, V(-.4, .4, 1), 'chest')):
        for k in range(2): j = g.normal(0, .035, 3) * u * k; shroom(f, p + j + unit(e) * .025 * u, e, g.uniform(.046, .072) * u * (1 - .3 * k), bn, np.array(A) * g.uniform(.8, 1.1), stem=p + j - unit(e) * .03 * u, gill=16)
    for x in (1, -1): b.chain([n + V(x * .09, .09, -.05) * u, n + V(x * .105, -.01, .0) * u, n + V(x * .10, -.12, -.10) * u, ch + V(x * .10, -.165, -.02) * u], [.018] * 4, 'chest', tint=(.24, .20, .15))
    ring(b, hp + V(0, .006, .05) * u, (0, 0, 1), .178 * u, .015 * u, 'hips', tint=(.22, .18, .14))
    def pn(m, v):
        k = np.ones((len(v), 3))
        if m.get('part') != 'fungus': return k
        best = np.full(len(v), 9.)
        for at, up, R in c.caps:                                                           # growth rings, pale edge, dark gills
            w = v - at; t = w @ up; rho = np.sqrt(np.maximum(0, (w * w).sum(1) - t * t)) / R; near = np.abs(rho - .6) + np.abs(t / R); in_ = (rho < 1.2) & (np.abs(t) < .55 * R) & (near < best); best[in_] = near[in_]; z = t / R + .16 * rho ** 2; band = .5 + .5 * np.sin(rho * 15 + 1.2 * noise(v, 5, 3)); top = np.outer(.80 + .30 * band, V(1, .86, .70)) + np.clip(rho - .75, 0, .3)[:, None] * 1.5
            k[in_] = np.where((z > .01)[:, None], top, V(.42, .32, .24))[in_]
        return k
    paint(c, pn); paint(c, lambda m, v: 1 - np.clip(fbm(v * V(1, 1, .6), 1.7, 12) * 2.6 - .1, 0, 1)[:, None] * V(.42, .44, .42) if m.get('part') == 'suit' else np.ones((len(v), 1))); grime(c, .35, .4, .5, 1., 8); return c.finish()

def cracks(c, part, starts, n=8, step=.045, w=.013, tint=SICK, dim=.8, branch=.35):
    """Thin dim lines of light that crawl over the finished surface; the skin beside them is darker."""
    from mathutils.bvhtree import BVHTree
    old = c._docards
    def go():
        m = next(x for x in c.meshes if x.get('part') == part); bv = BVHTree.FromPolygons(m['v'].tolist(), m['f'].tolist()); g = c.rng; todo = [(np.asarray(p, 'f8'), np.asarray(d, 'f8'), n, 1.) for p, d in starts]; path = []
        while todo:
            p, d, k, s = todo.pop(); V_, N_, W_, C_ = [], [], [], []; r = bv.find_nearest(Vector(p)); 
            for i in range(k + 1):
                q, no, fi, _ = bv.find_nearest(Vector(p)); q, no = np.array(q), np.array(no); vi = m['f'][fi]; d = unit(d - no * (d @ no)); t = i / k; hw = w * s * (.25 + math.sin(3.1416 * min(1, .12 + t * .88)) * .75) * g.uniform(.6, 1.3); sd = np.cross(no, d); V_ += [q + no * .004 + sd * hw, q + no * .004 - sd * hw]; N_ += [no, no]; W_ += [m['w'][vi[0]]] * 2; C_ += [np.asarray(tint) * dim * g.uniform(.45, 1.) * (1 - .75 * t)] * 2; path.append(q)
                if i > 1 and g.random() < branch and k > 3: todo.append((q, d + sd * g.choice([-1, 1]) * 1.1, k // 2, s * .7))
                d = unit(d + sd * g.normal(0, .55)); p = q + d * step
            F = []; [F.extend([(2 * i, 2 * i + 1, 2 * i + 2), (2 * i + 1, 2 * i + 3, 2 * i + 2)]) for i in range(k)]; F = np.array(F); v = np.array(V_); a = np.cross(v[F[0, 1]] - v[F[0, 0]], v[F[0, 2]] - v[F[0, 0]]) @ N_[0]; c.mesh(v, F if a > 0 else F[:, ::-1], np.array(W_), 'glow', np.array(C_), n=np.array(N_))
        path = np.array(path); D = np.min(np.linalg.norm(m['v'][:, None] - path[None], axis=2), 1); m['col'] = m['col'] * (1 - .62 * np.exp(-(D / .045) ** 2))[:, None]; old()
    c._docards = go

def ash_deer():
    c = Creature('factory-ash-deer', 3.2, 6400, seed=315); t = (.54, .53, .52); H = 1.98; J = quadruped(c, H, length=1.02, legs=.66, neck=.44, neckup=52, headlen=.37, tail=.10, tailup=-60, girth=.92, thin=.74, foot='hoof', mat='skin', tint=t, ribs=0, k=.045); q = c.parts[0]; q.cell = .0160; o = dict(tint=t); C, HP, M, h, nn = J['chest'], J['hips'], J['spine'], J['head'], J['nose']
    q.chain([HP + V(0, .24, .10), HP + V(0, .37, .0), HP + V(0, .40, -.17), HP + V(0, .37, -.33)], [.055, .050, .042, .016], 'hips', k=.05, tint=t, d=('lump', .012, 9))
    ribcage(q, J, H, .92, .74, t, r=.010); T = beasthead(c, 'deer', h, nn, q, tint=t, ears=1.1, earlen=1.35, eyes=(.80, .82, .62), eyesize=1.05); L = c.J['skL']
    for x, s in ((1, 'L'), (-1, 'R')):
        q.ell(C + V(x * .17, -.07, -.04), (.08, .17, .30), 'fleg0.' + s, k=.07, **o); q.cap(C + V(x * .13, .04, .24), C + V(x * .19, -.14, -.22), .06, .05, 'chest', k=.04, **o); q.ell(HP + V(x * .15, .04, -.14), (.085, .21, .29), 'hleg0.' + s, k=.07, **o); q.cap(HP + V(x * .13, -.05, .15), HP + V(x * .10, .20, .02), .045, .04, 'hips', k=.04, **o)
        q.cap(T(x * .085, .20, -.10), T(x * .05, .55, -.07), .055 * L, .035 * L, 'head', k=.03, **o); q.chain([C + V(x * .10, -.28, .02), lerp(C, h, .45) + V(x * .07, -.13, 0), T(x * .07, .10, -.12)], [.045, .03, .025], ['neck', 'neck2'], k=.05, **o)
        for b in ('fleg1.', 'hleg1.'): z = c.bones[b + s]['t']; q.ell(z, (.050, .055, .065), b + s, k=.03, **o)
    [P.update(mat='skin') for P in q.P if P['mat'] in ('wetskin', 'bone')]; [P.update(f=(lambda f0: lambda p: (lambda r_: (r_[0] + .028, r_[1]))(f0(p)))(P['f'])) for P in q.P if P['bone'] in ('neck', 'neck2')]
    a = c.part('antler', 'skin', .0125, .42, k=.012); g = c.rng                                         # soft, hanging, like wet roots
    for x in (1, -1):
        b = T(x * .07, .17, .10); k = 1. if x > 0 else .84; A = spline([b, b + V(x * .12, .07, .30) * k, b + V(x * .36, .10, .54) * k, b + V(x * .64, .0, .50) * k, b + V(x * .80, -.10, .20) * k, b + V(x * .80, -.14, -.12) * k], 3); a.chain(A, np.linspace(.050, .013, len(A)), 'head', tint=(.52, .47, .43), d=('lump', .010, 9))
        for j in (2, 4, 5, 7, 8, 10, 12):
            p = A[j]; d = V(x * g.uniform(.1, .4), -g.uniform(.15, .4), g.uniform(.0, .25)); ln = g.uniform(.24, .46) * k; a.chain(spline([p, p + d * ln, p + d * ln * 1.5 + V(0, 0, -.35 * ln), p + d * ln * 1.6 + V(g.normal(0, .04), 0, -1.15 * ln)], 3), [.024 - .0008 * j, .0100], 'head', tint=(.52, .47, .43), d=('lump', .006, 11))
    def pn(m, v): d = np.clip(fbm(v, 2.6, 5) * 2.2, 0, 1)[:, None]; lg = np.clip(1 - v[:, 2] / 1.0, 0, 1)[:, None]; f = np.clip(fbm(v, 7, 8) * 2.5 - .3, 0, 1)[:, None]; return (1 - .35 * d) * (1 - .5 * lg) * (1 + .25 * f)
    paint(c, pn); W = lambda *p: np.array(p)
    cracks(c, 'body', [(C + W(.4, .0, .10), (0, .4, -1)), (C + W(.4, .30, -.05), (0, 1, -.4)), (M + W(.4, .10, .05), (0, 1, .2)), (HP + W(.4, .05, .0), (0, .1, -1)), (C + W(-.4, .05, .05), (0, .5, -1)), (M + W(-.4, .0, .0), (0, 1, -.2)), (HP + W(-.4, .0, -.05), (0, .3, -1)), (C + W(0, -.5, -.05), (.2, 0, -1)), (lerp(C, h, .6) + W(.3, -.1, 0), (0, .3, -1)), (lerp(C, h, .55) + W(-.3, -.1, 0), (0, .2, -1)), (C + W(.1, -.5, .2), (-.3, 0, -1))], n=9, step=.055, w=.008, dim=.42)
    return c.finish()
