"""Makes assets/env/*.glb, index.json and art/ENV.md. y up, units of the game, foot on y = 0.
1) blender -b --factory-startup -P art/env_scan.py -- <npz dir> 0   (and 1)     2) python art/env.py <npz dir>"""
import numpy as np, json, os, sys, io, struct, math, glob
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); OUT = H + '/../assets/env/'; ART = H + '/../../find-proof-art/'
os.makedirs(OUT, exist_ok=True); INDEX = {}; DOC = {}
# ---------- glb writer ----------
def webp(im, q=82):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=4); return b.getvalue()
def glb(name, parts, collide, doc, hide=0):
    """parts: [dict(mat, p, n, t, uv, c, tex, nor, cut)]"""
    blob = bytearray(); bv = []; acc = []; mats = []; imgs = []; texs = []; prims = []; cache = {}
    def view(b, target=None):
        while len(blob) % 4: blob.append(0)
        d = dict(buffer=0, byteOffset=len(blob), byteLength=len(b)); blob.extend(b)
        if target: d['target'] = target
        bv.append(d); return len(bv) - 1
    def A(a, typ, ct, target, norm=False, mm=False):
        d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        acc.append(d); return len(acc) - 1
    def T(b, clamp=0):
        if id(b) not in cache:
            imgs.append(dict(bufferView=view(b), mimeType='image/webp')); texs.append(dict(sampler=clamp, extensions=dict(EXT_texture_webp=dict(source=len(imgs) - 1)))); cache[id(b)] = len(texs) - 1
        return dict(index=cache[id(b)])
    lo = np.full(3, 1e9); hi = -lo; tris = 0; rad = 0
    for q in parts:
        p = q['p'].astype('<f4'); n = q['n'] / np.maximum(np.linalg.norm(q['n'], axis=1, keepdims=True), 1e-6); t = q['t'].reshape(-1)
        lo = np.minimum(lo, p.min(0)); hi = np.maximum(hi, p.max(0)); tris += len(t) // 3
        a = dict(POSITION=A(p, 'VEC3', 5126, 34962, mm=True), NORMAL=A(n.astype('<f4'), 'VEC3', 5126, 34962))
        if q.get('uv') is not None: a['TEXCOORD_0'] = A(q['uv'].astype('<f4'), 'VEC2', 5126, 34962)
        if q.get('c') is not None:
            c = np.clip(q['c'], 0, 1); c = np.concatenate([c, np.ones((len(c), 1))], 1); a['COLOR_0'] = A((c * 255).astype('u1'), 'VEC4', 5121, 34962, norm=True)
        ix = A(t.astype('<u2' if len(p) < 65535 else '<u4'), 'SCALAR', 5123 if len(p) < 65535 else 5125, 34963)
        m = dict(name=q['mat'], pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=q.get('rough', .92)))
        if q.get('base'): m['pbrMetallicRoughness']['baseColorFactor'] = [*q['base'], 1]
        if q.get('tex'): m['pbrMetallicRoughness']['baseColorTexture'] = T(q['tex'], int(q['mat'].startswith('foliage')))
        if q.get('arm'): m['pbrMetallicRoughness'].update(metallicRoughnessTexture=T(q['arm']), metallicFactor=1, roughnessFactor=1)
        if q.get('nor'): m['normalTexture'] = T(q['nor'])
        if q.get('cut'): m.update(alphaMode='MASK', alphaCutoff=.38, doubleSided=bool(q.get('ds')))
        mats.append(m); prims.append(dict(attributes=a, indices=ix, material=len(mats) - 1))
    g = dict(asset=dict(version='2.0', generator='find-proof env.py'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=name, mesh=0)], meshes=[dict(name=name, primitives=prims)], materials=mats, accessors=acc, bufferViews=bv)
    if imgs: g.update(images=imgs, textures=texs, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497), dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], extensionsUsed=['EXT_texture_webp'])
    while len(blob) % 4: blob.append(0)
    g['buffers'] = [dict(byteLength=len(blob))]; j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    b = struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)
    open(OUT + name + '.glb', 'wb').write(b)
    s = hi - lo; r = max(abs(lo[[0, 2]]).max(), hi[[0, 2]].max())
    if collide is True: collide = round(float(max(s[0], s[2]) * .42), 2)
    INDEX[name] = dict(r=round(float(r), 2), h=round(float(hi[1]), 2), tris=int(tris), collide=float(collide or 0)); 
    DOC[name] = f"{name} | {s[0]:.1f} x {s[1]:.1f} x {s[2]:.1f} | {tris} | {collide or 0} | {len(b)//1024} KB | {doc}"
# ---------- card textures made from photo scans of twigs and leaves ----------
S = 512
def rgba(d, a):
    im = Image.open(ART + 'twig/' + d).convert('RGB'); al = np.array(Image.open(ART + 'twig/' + a)); al = al if al.ndim == 2 else al[..., 0]
    al = (al / 257).astype('u1') if al.dtype == np.uint16 or al.max() > 255 else al.astype('u1')
    im.putalpha(Image.fromarray(al)); return im
def finish(im, bright=1.0):
    a = np.array(im).astype('f'); al = a[..., 3:] / 255; acc = a[..., :3] * al; w = al.copy()
    for s in (2, 6, 20, 60):   # bleed colour under the transparent part
        bl = np.array(Image.merge('RGBA', [Image.fromarray(np.clip(x, 0, 255).astype('u1')) for x in (*np.moveaxis(acc, 2, 0), w[..., 0] * 255)]).filter(ImageFilter.GaussianBlur(s))).astype('f')
        k = (1 - np.clip(w * 4, 0, 1)); acc += bl[..., :3] * k; w += bl[..., 3:] / 255 * k
    rgb = acc / np.maximum(w, 1e-3) * bright; rgb = rgb * .68 + rgb.mean(2, keepdims=True) * .32
    return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), a[..., 3:]], 2).astype('u1'))
def put(canvas, sp, x, y, ang, size, tint):
    """paste sprite with its foot at x, y; ang 0 = up, + = to the left; size = height in pixels"""
    k = size / sp.height; sp = sp.resize((max(2, int(sp.width * k)), max(2, int(size))), Image.LANCZOS); R = int(size * 1.5)
    c = Image.new('RGBA', (2 * R, 2 * R)); c.paste(sp, (R - sp.width // 2, R - sp.height)); c = c.rotate(ang, Image.BICUBIC)
    a = np.array(c).astype('f'); a[..., :3] *= tint; c = Image.fromarray(np.clip(a, 0, 255).astype('u1')); canvas.alpha_composite(c, (0, 0)) if False else canvas.paste(Image.alpha_composite(canvas.crop((int(x) - R, int(y) - R, int(x) + R, int(y) + R)), c), (int(x) - R, int(y) - R))
def make_cards():
    rn = np.random.default_rng(5); C = {}; k = 1024 / 590
    fir = rgba('fir_tree_01/twig_diff.png', 'fir_tree_01/twig_alpha.png'); F = [fir.crop([int(v * k) for v in b]) for b in ((183, 238, 376, 458), (378, 268, 562, 490), (388, 25, 552, 218), (115, 28, 248, 185))]
    pin = rgba('pine_tree_01/twig_diff.png', 'pine_tree_01/twig_alpha.png'); P1 = pin.crop([int(v * k) for v in (20, 22, 130, 262)]); q = np.array(P1); q[int(165 * k):, :int(28 * k), 3] = 0; q[int(140 * k):, int(80 * k):, 3] = 0; P1 = Image.fromarray(q)
    def stem(im, pts, w0, w1, col):
        d = ImageDraw.Draw(im)
        for i in range(len(pts) - 1): d.line([tuple(pts[i]), tuple(pts[i + 1])], fill=(*[int(c * rn.uniform(.8, 1.2)) for c in col], 255), width=max(2, int(w0 + (w1 - w0) * i / len(pts))))
    def bough(sprites, n, size, spread, tint, side):
        im = Image.new('RGBA', (S * 2, S * 2)); O = S // 2
        pts = [(S + 26 * math.sin(i * .5), O + S - i * S / 14.5) for i in range(11)]; stem(im, pts, 11, 3, (58, 46, 36))
        for i in range(n):
            f = (i + .5) / n; s = -1 if i % 2 else 1; q = pts[min(10, int(f * 10.9))]; L = side * (1 - f * .72) * rn.uniform(.75, 1.1); a = math.radians(spread * (1 - f * .45)) * s
            e = (q[0] - math.sin(a) * L, q[1] - math.cos(a) * L); stem(im, [q, ((q[0] + e[0]) / 2, (q[1] + e[1]) / 2 + 4), e], 5, 2, (52, 42, 32))
            for j in range(3): u = (j + .4) / 2.6; put(im, sprites[rn.integers(len(sprites))], q[0] + (e[0] - q[0]) * u, q[1] + (e[1] - q[1]) * u, math.degrees(a) * rn.uniform(.5, 1.1) + rn.uniform(-14, 14), size * rn.uniform(.8, 1.15) * (1 - f * .3), np.array([*tint, 1.])[:3] * rn.uniform(.65, 1.1))
        for j in range(3): put(im, sprites[0], *pts[-1 - j], rn.uniform(-20, 20), size * .9, np.array(tint))
        return im.crop((O, O, O + S, O + S))
    fb = bough(F, 15, 150, 62, (.92, .95, .9), 165); C['fir'] = webp(finish(fb))
    C['pine'] = webp(finish(bough([P1], 13, 170, 52, (.85, .92, .8), 150), 1.35))
    a = np.array(fb).astype('f'); al = a[..., 3] / 255   # snow: lies on the dense parts, not on the thin ends
    den = np.array(Image.fromarray((al * 255).astype('u1')).filter(ImageFilter.GaussianBlur(7))) / 255; nz = np.array(Image.fromarray(rn.integers(0, 255, (40, 40), 'u1')).resize((S, S), Image.BICUBIC)) / 255
    fine = np.array(Image.fromarray(rn.integers(0, 255, (S, S), 'u1')).filter(ImageFilter.GaussianBlur(1))) / 255
    m = np.clip((den * .55 + nz * .5 + (fine - .5) * 2.6 - .5) * 3, 0, .95); a[..., :3] = a[..., :3] * (1 - m[..., None]) + (np.array([205, 214, 226]) * (.72 + .5 * fine[..., None] * .8)) * m[..., None]; a[..., 3] = np.maximum(a[..., 3], m * 255 * (den > .62))
    C['firsnow'] = webp(finish(Image.fromarray(np.clip(a, 0, 255).astype('u1')), 1.2))
    lv = rgba('island_tree_01/leaves_diff.png', 'island_tree_01/leaves_alpha.png'); L = []
    for b in ((8, 12, 87, 235), (97, 12, 200, 232), (212, 18, 287, 212), (305, 28, 384, 212), (10, 370, 108, 575), (128, 340, 210, 585)):
        sp = lv.crop([int(v * k) for v in b]); q = np.array(sp); h, w = q.shape[:2]; y = np.linspace(0, 1, h)[:, None]; x = np.abs(np.linspace(-1, 1, w))[None]   # cut round oak lobes
        q[..., 3] = np.where(x < (.52 + .42 * np.abs(np.sin(y * 13 + .5))) * np.clip(np.minimum(y * 7 + .2, 1.5 - y * .9), 0, 1) , q[..., 3], 0); L.append(Image.fromarray(q))
    def leaves(tints, n=78):
        im = Image.new('RGBA', (S * 2, S * 2)); O = S // 2; tips = []
        def br(x, y, a, l, d):
            e = (x - math.sin(a) * l, y - math.cos(a) * l); stem(im, [(x, y), e], 2 + d * 2, 1 + d * 2, (50, 42, 34)); tips.append((*e, a)); tips.append(((x + e[0]) / 2, (y + e[1]) / 2, a))
            if d:
                for s in (-.75, .05, .7): br(*e, a + s + rn.uniform(-.25, .25), l * rn.uniform(.62, .85), d - 1)
        br(S, O + S, 0, 145, 3)
        tips = [t for t in tips if O + 45 < t[0] < O + S - 45 and O + 45 < t[1] < O + S - 60]
        for i in range(n * 2): x, y, a = tips[rn.integers(len(tips))]; put(im, L[rn.integers(len(L))], x + rn.uniform(-8, 8), y + rn.uniform(-8, 8), math.degrees(a) + rn.uniform(-80, 80), rn.uniform(48, 74), np.array(tints[rn.integers(len(tints))]) * rn.uniform(.6, 1.1))
        return webp(finish(im.crop((O, O, O + S, O + S)), 1.75))
    C['oak'] = leaves([(.95, .62, .75), (.8, .66, .7), (.75, .75, .7), (1.05, .6, .6)]); C['mangrove'] = leaves([(.6, .72, .7), (.55, .62, .6), (.75, .68, .6)])
    def blades(cols, n, w, bend, hang=False):
        K = 2; im = Image.new('RGBA', (S * K, S * K)); d = ImageDraw.Draw(im)
        for i in range(n):
            u0 = rn.uniform(-.5, .5); x = (.5 + u0 * abs(u0) * 1.7 if hang else .5 + u0 * .42) * S * K; h = (rn.uniform(.12, .97) * (1 - 1.1 * abs(x / S / K - .5)) if hang else rn.uniform(.45, .97)) * S * K; b = (rn.normal() * bend + (0 if hang else u0 * .4)) * S * K; c = np.array(cols[rn.integers(len(cols))]) * rn.uniform(.55, 1.15); ww = w * K * rn.uniform(.6, 1.2); l = []; r = []
            for j in range(9): f = j / 8; q = x + b * f * f; u = ww * (1 - f) ** .6; l.append((q - u, S * K - h * f)); r.append((q + u, S * K - h * f))
            for j in range(8): d.polygon([l[j], r[j], r[j + 1], l[j + 1]], fill=(*[int(min(255, v * (.8 if hang else .45 + .6 * j / 8))) for v in c], 255)); d.line([((l[j][0] + r[j][0]) / 2, l[j][1]), ((l[j + 1][0] + r[j + 1][0]) / 2, l[j + 1][1])], fill=(*[int(min(255, v * (1.05 if hang else .6 + .7 * j / 8))) for v in c], 255), width=K)
        im = im.resize((S, S), Image.LANCZOS); return webp(finish(im))
    C['grass'] = blades([(96, 100, 58), (120, 108, 68), (74, 84, 46), (140, 122, 82)], 120, 3.2, .16); C['grassdry'] = blades([(150, 128, 86), (124, 104, 66), (168, 148, 104)], 120, 2.8, .2)
    C['moss'] = blades([(104, 110, 84), (84, 92, 68), (126, 126, 98)], 130, 2.4, .04, True); C['straw'] = blades([(176, 146, 88), (150, 122, 70), (196, 168, 108)], 90, 2.2, .22)
    def leafstrip(c0, c1):   # long leaf with fibres: foot at the bottom, whole width of the picture
        w, h = 128, 512; f = np.array(Image.fromarray(rn.integers(0, 255, (6, w), 'u1')).resize((w, h), Image.BICUBIC)) / 255; g = np.array(Image.fromarray(rn.integers(0, 255, (24, 8), 'u1')).resize((w, h), Image.BICUBIC)) / 255
        t = np.clip(g * 1.3 - .2, 0, 1)[..., None]; c = (np.array(c0) * (1 - t) + np.array(c1) * t) * (.62 + .6 * f[..., None]); x = np.abs(np.linspace(-1, 1, w))[None]; c *= (1 + .35 * (x < .07))[..., None]
        y = np.linspace(1, 0, h)[:, None]; e = np.array(Image.fromarray(rn.integers(0, 255, (60, 2), 'u1')).resize((w, h), Image.BICUBIC)) / 255; al = (x < (1 - y ** 2.4) * (.88 + .12 * e) * np.minimum(1, .3 + y * 5)) * 255
        return webp(finish(Image.fromarray(np.concatenate([np.clip(c, 0, 255), al[..., None]], 2).astype('u1'))))
    C['cornleaf'] = leafstrip((158, 134, 88), (104, 92, 52)); C['reedleaf'] = leafstrip((92, 96, 54), (128, 112, 66))
    return C
# ---------- mesh building ----------
class Mesh:
    def __init__(s): s.d = {}
    def add(s, mat, p, n, t, uv, c):
        e = s.d.setdefault(mat, [[], [], [], [], [], 0]); e[0].append(p); e[1].append(n); e[2].append(np.asarray(t).reshape(-1, 3) + e[5]); e[3].append(uv); e[4].append(c); e[5] += len(p)
    def parts(s, tex={}):
        r = []
        for m, e in s.d.items():
            q = dict(mat=m, p=np.concatenate(e[0]), n=np.concatenate(e[1]), t=np.concatenate(e[2]), uv=np.concatenate(e[3]), c=np.concatenate(e[4]))
            if m in tex: q.update(tex=tex[m], cut=True)
            r.append(q)
        return r
def nrm(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)
def tube(M, mat, pts, rad, sides, rn, rough=0., col=(1, 1, 1), flare=0., cap=False, lobes=5, vs=.28):
    pts = np.asarray(pts, float); N = len(pts); T = np.gradient(pts, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    a = np.linspace(0, 2 * np.pi, sides + 1); u = nrm(np.cross(T[0], [0, 0, 1] if abs(T[0][2]) < .9 else [1, 0, 0])); P = []; Nn = []; UV = []; C = []; L = 0; ph = rn.uniform(0, 6, 4); jit = rn.uniform(-1, 1, sides); jit = np.append(jit, jit[0])
    for i in range(N):
        u = nrm(u - T[i] * u.dot(T[i])); v = np.cross(T[i], u); r = rad[i]; k = 1 + rough * (.6 * np.sin(3 * a + ph[0] + i * .25) + .5 * np.sin(7 * a + ph[1] - i * .2) + .7 * jit * np.cos(i * .55))
        if flare: h = max(0, pts[i][1] - pts[0][1]); k = k + flare * math.exp(-h * 1.5) * (.45 + .75 * np.maximum(0, np.cos(lobes * a + ph[2])) ** 1.5 + .3 * np.sin(2 * a + ph[3]))
        d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v; P.append(pts[i] + d * (r * k)[:, None]); Nn.append(d)
        if i: L += np.linalg.norm(pts[i] - pts[i - 1])
        UV.append(np.stack([a / 6.2832 * max(1, round(rad[0] * 6.28 * vs)), np.full(sides + 1, L * vs)], 1)); C.append(np.outer(np.clip(.72 + .35 * (k - 1) / max(rough + .001, .05), .5, 1.05), col))
    P = np.concatenate(P); w = sides + 1; q = np.arange((N - 1) * w).reshape(N - 1, w)[:, :-1].reshape(-1); t = np.concatenate([np.stack([q, q + 1, q + w], 1), np.stack([q + 1, q + w + 1, q + w], 1)])
    fn = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); n = np.zeros_like(P)
    for j in range(3): np.add.at(n, t[:, j], fn)
    g = n.reshape(N, w, 3); s = g[:, 0] + g[:, -1]; g[:, 0] = s; g[:, -1] = s; Nn = np.concatenate(Nn)
    if (n * Nn).sum() < 0: t = t[:, ::-1]; n = -n
    M.add(mat, P, n, t, np.concatenate(UV), np.concatenate(C))
    if cap:
        for i, s in ((0, -1), (N - 1, 1)):
            ring = P[i * w:i * w + w]; p = np.concatenate([[pts[i]], ring]); t = [[0, j + 1, j + 2] for j in range(sides)]; nn = np.tile(T[i] * s, (len(p), 1))
            if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), T[i] * s) < 0: t = [x[::-1] for x in t]
            M.add(mat, p, nn, t, np.concatenate([[[.5, .5]], np.stack([.5 + .5 * np.cos(a), .5 + .5 * np.sin(a)], 1)]), np.tile(np.array(col) * .75, (len(p), 1)))
def card(M, mat, foot, d, side, L, W, seg=1, droop=0., nb=None, col=1., c0=None):
    d = nrm(d); side = nrm(np.asarray(side) - d * np.dot(side, d)); P = []; UV = []
    for i in range(seg + 1):
        f = i / seg; q = np.asarray(foot) + d * L * f + np.array([0, -droop * L * f * f, 0]); P += [q - side * W / 2, q + side * W / 2]; UV += [[0, 1 - f], [1, 1 - f]]
    P = np.array(P); n = np.tile(nrm(np.cross(side, d)), (len(P), 1)); n = n * (1 if n[0][1] >= 0 else -1)
    if nb is not None: q = P - nb; n = n * .35 + q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6) + np.array([0, .1, 0])
    t = [x for i in range(seg) for x in ([2 * i, 2 * i + 1, 2 * i + 2], [2 * i + 1, 2 * i + 3, 2 * i + 2])]; b = [x[::-1] for x in t]
    if nb is None:   # single leaves and blades: each side has its own normal
        k = len(P); P = np.concatenate([P, P]); t0 = np.cross(P[t[0][1]] - P[t[0][0]], P[t[0][2]] - P[t[0][0]]); tg = np.gradient(P[:k:2], axis=0); f = np.cross(side, tg); f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9); f = np.repeat(f * (1 if f[0] @ t0 > 0 else -1), 2, 0); n = np.concatenate([f + [0, .2, 0], -f + [0, .2, 0]]); UV = UV + UV; b = [[j + k for j in x] for x in b]
    t = t + b   # crowns: both sides with the same normal, no black backs
    M.add(mat, P, n, t, np.array(UV, float), np.full((len(P), 3), col) if np.isscalar(col) else np.tile(col, (len(P), 1)))
def path(p, d, L, n, rn, wob, up=0.):
    pts = [np.asarray(p, float)]; d = nrm(d)
    for i in range(n): d = nrm(d + rn.normal(0, wob, 3) + np.array([0, up, 0])); pts.append(pts[-1] + d * L / n)
    return np.array(pts), d
def broad(seed, h, r, leaf=None, far=False, dead=False, low=.36, base=None, moss=False, leafn=1.):
    """old broad tree: thick crooked trunk, heavy limbs, three orders of branches"""
    rn = np.random.default_rng(seed); M = Mesh(); y0 = base or 0; n = 5 if far else 12; H0 = h * low; tips = []; cen = np.array([0, h * .66, 0])
    tr, d = path([0, y0 - .25, 0], [rn.normal(0, .08), 1, rn.normal(0, .08)], H0 + .25, n, rn, .07 if not far else .04, .05); rr = r * np.linspace(1, .74, n + 1); tr = np.concatenate([tr, [tr[-1] + d * r * .3, tr[-1] + d * r * .5]]); rr = np.concatenate([rr, [r * .6, r * .2]])
    tube(M, 'bark', tr, rr, 7 if far else 16, rn, .02 if far else .07, flare=0 if base else .95)
    def limb(p, d, L, r, o):
        k = (3 if o == 0 else 2) if far else (7 if o == 0 else 4 if o == 1 else 3); pts, e = path(p, d, L, k, rn, (.2, .24, .28)[min(o, 2)], (.1, .04, .0)[min(o, 2)]); rad = r * np.linspace(1, .42 if o < 2 else .15, k + 1)
        tube(M, 'bark', pts, rad, (4 if o == 0 else 3) if far else (9, 6, 4, 3)[o], rn, .05 if o < 2 else 0)
        if o >= (1 if far else 2): tips.append((pts[-1], e)); tips.append((pts[len(pts) // 2], e)); o == 1 and not far and tips.append((pts[-1], e))
        if o >= (1 if far else 3 if dead else 2): return
        m = (5, 4, 3)[min(o, 2)] if not far else 4
        for i in range(m):
            f = .35 + .65 * (i + rn.uniform(0, .8)) / m; q = pts[min(k, max(1, int(f * k + .5)))]; s = nrm(np.cross(e, rn.normal(size=3))); limb(q - e * .02, e * rn.uniform(.35, .8) + s * rn.uniform(.6, 1.1) + [0, .12, 0], L * rn.uniform(.45, .68), rad[min(k, int(f * k + .5))] * rn.uniform(.5, .72), o + 1)
    m = int(rn.integers(4, 6)); a0 = rn.uniform(0, 6)
    for i in range(m):
        a = a0 + i * 6.283 / m + rn.uniform(-.35, .35); up = rn.uniform(.8, 1.7) if i else 2.4; limb(tr[-3] - [0, rn.uniform(.1, .22) * H0 * (i > 0), 0], [math.cos(a), up, math.sin(a)], (h - H0) * rn.uniform(.55, .72), r * (rn.uniform(.4, .56) if i else .7), 0)
    if dead and not far:   # broken lower limbs
        for i in range(3): a = rn.uniform(0, 6.3); limb(tr[int(rn.integers(4, 9))], [math.cos(a), .35, math.sin(a)], rn.uniform(.9, 2.2), r * .2, 3)
    if leaf:
        lf = tips if not far else tips
        for p, e in lf:
            for j in range(2 if far or rn.random() < .45 else 3):
                z = rn.uniform(2.6, 3.6) if far else rn.uniform(1.5, 2.3); dd = nrm(e + rn.normal(0, .55, 3)); card(M, 'foliage_' + leaf, p - dd * z * .25, dd, rn.normal(size=3), z, z, nb=cen, col=rn.uniform(.6, 1))
    if moss:
        for p, e in tips[::3 if far else 2]: z = rn.uniform(1.2, 3.); a = rn.uniform(0, 3.14); card(M, 'foliage_moss', p + [0, .1, 0], [rn.normal(0, .04), -1, rn.normal(0, .04)], [math.cos(a), 0, math.sin(a)], z, z * .6, col=rn.uniform(.55, .95))
    return M
def conifer(seed, h, r, leaf, far=False, low=.5, spread=3.6, dens=1., droop=.25):
    rn = np.random.default_rng(seed); M = Mesh(); n = 4 if far else 15; pts, d = path([0, -.25, 0], [rn.normal(0, .02), 1, rn.normal(0, .02)], h, n, rn, .012, .03); rad = r * np.linspace(1, .1, n + 1) ** .85
    ys = None
    if not far: ex = np.array([pts[0] + (pts[1] - pts[0]) * f for f in (0, .16, .34, .6)]); rad = np.concatenate([[rad[0]] * 3 + [rad[0] * .98], rad[1:]]); pts = np.concatenate([ex, pts[1:]])
    tube(M, 'bark', pts, rad, 5 if far else 12, rn, .015 if far else .06, flare=.0 if far else .7, lobes=4)
    at = lambda y: np.array([np.interp(y, pts[:, 1], pts[:, 0]), y, np.interp(y, pts[:, 1], pts[:, 2])]); ra = lambda y: np.interp(y, pts[:, 1], rad)
    if not far:
        for i in range(int(14 * min(1, low * 2))):   # dead stubs and thin dry branches below the crown
            y = rn.uniform(.1 * h, low * h + 1); a = rn.uniform(0, 6.283); L = rn.uniform(.3, 2.4) * (.5 + y / h); q, e = path(at(y), [math.cos(a), rn.uniform(-.25, .3), math.sin(a)], L, 5, rn, .27, -.03); tube(M, 'bark', q, np.linspace(.05, .008, 6) * (.7 + L * .25), 4, rn, col=(.8, .8, .8))
    y = low * h; a = rn.uniform(0, 6)
    while y < h - .3:
        f = (y - low * h) / (h - low * h); L = spread * (min(1, .55 + f * 3.) * (1 - f) ** .75 + .1) * rn.uniform(.7, 1.12)
        for i in range(4 if far else max(3, int(rn.integers(3, 6) * dens))):
            a += 2.4 + rn.uniform(-.4, .4); dd = np.array([math.cos(a), rn.uniform(-.1, .28) + f * .75, math.sin(a)]); p = at(y + rn.uniform(-.35, .35)); s = [-math.sin(a), rn.uniform(-.35, .35), math.cos(a)]; c = rn.uniform(.5, .95) * (.75 + .25 * f)
            if not far and L > 1: q, e = path(p, dd, L * .6, 2, rn, .03, -.05); tube(M, 'bark', q, [.07 * r / .5, .045, .015], 3, rn, col=(.8, .8, .8))
            card(M, 'foliage_' + leaf, p + nrm(dd) * L * .12, dd, s, L, L * (.95 if far else .8), 1 if far else 2, droop, nb=at(y) - [0, .2, 0], col=c)
            if not far and L > 1.4: card(M, 'foliage_' + leaf, p + nrm(dd) * L * .3, dd + np.array([0, -.28, 0]), np.array([0, 1, 0]) + np.array(s) * .5, L * .7, L * .6, 1, droop * .6, nb=at(y) - [0, .2, 0], col=c * .85)
        y += (.8 if far else .62) * (1 - .45 * f) / max(.6, dens)
    for i in range(2): card(M, 'foliage_' + leaf, at(h - 1.6), [0, 1, 0], [math.cos(i * 1.57), 0, math.sin(i * 1.57)], 1.9, 1.2, nb=at(h - 2), col=.9)
    return M
def rbox(M, mat, c, s, rn, col=1., jit=.02, rot=0., tilt=0., seg=1, bev=.12):
    """worn box: rounded edges, crooked corners"""
    s = np.asarray(s, float) / 2; ax = int(np.argmax(s)); g = [np.array([-1, -1 + bev, 1 - bev, 1]) for _ in range(3)]; b = min(s) * bev * 1.6
    V = []; Nn = []; T = []; Q = []
    for k in range(3):
        for sg in (-1, 1):
            u, v = [(1, 2), (2, 0), (0, 1)][k]; o = len(V)
            for i in (0, 1, 2, 3):
                for j in (0, 1, 2, 3):
                    p = np.zeros(3); p[k] = sg * s[k]; p[u] = [-s[u], -s[u] + b, s[u] - b, s[u]][i]; p[v] = [-s[v], -s[v] + b, s[v] - b, s[v]][j]; n = np.zeros(3); n[k] = sg; ei = (i == 0) * -1 + (i == 3); ej = (j == 0) * -1 + (j == 3); n[u] = ei; n[v] = ej
                    if ei or ej: p -= n * b * .3
                    V.append(p); Nn.append(n); w_ = [z for z in (u, v) if z != ax]; Q.append([p[w_[0]], p[ax] if k != ax else p[w_[-1]]])
            for i in range(3):
                for j in range(3): a = o + i * 4 + j; q = [a, a + 4, a + 1, a + 1, a + 4, a + 5]; T += q if sg > 0 else q[::-1]
    V = np.array(V); Nn = np.array(Nn); J = rn.normal(0, jit, (2, 2, 2, 3)); w = (V / s + 1) / 2; off = sum(((w[:, 0] if i else 1 - w[:, 0]) * (w[:, 1] if j else 1 - w[:, 1]) * (w[:, 2] if k else 1 - w[:, 2]))[:, None] * J[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)); V = V + off
    ca, sa = math.cos(tilt), math.sin(tilt); R = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]); ca, sa = math.cos(rot), math.sin(rot); R = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]) @ R
    uv = np.array(Q) * .35 + rn.uniform(0, 1, 2); edge = (np.abs(Nn).sum(1) > 1.5) * .16; k = rn.uniform(.78, 1.05) * col
    M.add(mat, V @ R.T + np.asarray(c), Nn @ R.T, np.array(T), uv, np.repeat((k * (1 - edge))[:, None], 3, 1))
def scans(npz):
    """Poly Haven models from the npz files of env_scan.py"""
    DOCS = dict(rock_a='mossy rock', rock_b='flat mossy rock', rock_c='round mossy rock', rocks_small='three small mossy stones', boulder_a='bare boulder; pines, fields', boulder_b='tall bare boulder', stump_a='old rotten stump', stump_b='second stump', log_a='thick fallen trunk', log_b='thin fallen trunk', roots_a='big root cluster, beside oaks', roots_b='flat pine roots, on the ground', root_c='one root, on the ground', branches_dry='dry branches', fern_a='fern', fern_b='smaller fern', shrub_a='low shrub', shrub_b='bush', nettle='nettles', weed='flat weeds', sorrel='low ground plants', lantern_old='wooden lantern, for tables and posts', shelf='big worn shelf; lodge', shelf_small='small shelf with drawers; lodge', table='table with drawers; lodge', stove='iron stove; lodge', camera_old='old camera, enlarged; counter', oil_lamp='oil lamp; lodge')
    imgc = {}
    TINT = dict(namaqualand_boulder_04=(.85, .75, .76, .74), boulder_01=(.4, .85, .85, .85), root_cluster_01=(.72, .62, .56, .5), pine_roots=(.3, 1, 1, 1), fern_02=(.45, .72, .72, .6), shrub_sorrel_01=(.5, .75, .75, .7), shrub_03=(.35, .85, .85, .8), shrub_02=(.35, .8, .8, .75), nettle_plant=(.3, .85, .85, .8), painted_wooden_chair_01=(.3, .5, .39, .28), WoodenTable_03=(.35, .66, .56, .45), wooden_bookshelf_worn=(.2, .6, .48, .36), wooden_display_shelves_01=(.2, .75, .66, .55), wine_barrel_01=(.35, .8, .75, .7), barrel_stove=(.4, .7, .66, .62))   # less colour, then multiply: old, damp, muted
    BIG = ('namaqualand_boulder_04', 'root_cluster_01', 'dead_tree_trunk_02')
    def tint(model, im):
        g, *c = TINT.get(model, (.2, .95, .95, .95)); a = np.array(im).astype('f'); a = (a * (1 - g) + a.mean(2, keepdims=True) * g) * c; return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
    def img(model, f, size, alpha=None, q=80, tone=True):
        k = (model, f, size)
        if k not in imgc:
            im = Image.open(f'{ART}model/{model}/textures/{f}').convert('RGB').resize((size, size), Image.LANCZOS)
            if tone: im = tint(model, im)
            if alpha: a = np.array(Image.open(f'{ART}model/{model}/textures/{alpha}')); a = a[..., -1] if a.ndim == 3 else a; a = (a // 257).astype('u1') if a.max() > 255 else a.astype('u1'); im.putalpha(Image.fromarray(a).resize((size, size))); im = finish(im)
            imgc[k] = webp(im, q)
        return imgc[k]
    for f in sorted(glob.glob(npz + '/*.npz')):
        name = os.path.basename(f)[:-4]; z = np.load(f); m = json.loads(str(z['meta'])); o = m['opt']; model = m['model']; p = z['co'] * m['scale']; n = z['no']; leafy = o.get('leafy'); size = 1024 if model in BIG else o.get('tex', 512)
        p = p[:, [0, 2, 1]] * [1, 1, -1]; n = n[:, [0, 2, 1]] * [1, 1, -1]; lo, hi = p.min(0), p.max(0); p = p - [(lo[0] + hi[0]) / 2, lo[1] + (hi[1] - lo[1]) * o.get('sink', 0), (lo[2] + hi[2]) / 2]; uv = z['uv'] * [1, -1] + [0, 1]; parts = []; files = os.listdir(f'{ART}model/{model}/textures')
        if leafy: n = n * .2 + [0, 1, 0]
        for mi, (mn, tx) in enumerate(m['mats']):
            T_ = z['t'][z['mi'] == mi]
            if not len(T_) or 'flame' in mn: continue
            raw = np.concatenate([p[T_.ravel()], n[T_.ravel()], uv[T_.ravel()]], 1); _, ix, inv = np.unique(np.round(raw, 4), axis=0, return_index=True, return_inverse=True); raw = raw[ix]; g = lambda *k: next((t for t in tx if any(s in t for s in k)), None); d = g('_diff', '_col'); al = None
            if leafy: al = next((q for q in files if 'alpha' in q), None); 
            y = raw[:, 1]; H_ = max(.1, y.max()); c = np.repeat((.55 + .45 * np.clip(y / (H_ * .35), 0, 1))[:, None], 3, 1)
            q = dict(mat='scan_' + model, p=raw[:, :3], n=raw[:, 3:6], uv=raw[:, 6:], t=inv.reshape(-1, 3), c=c, cut=bool(leafy)); q['ds'] = 0
            if leafy: q['t'] = np.concatenate([q['t'], q['t'][:, ::-1]])
            if 'glass' in mn or not d: q.update(mat='ice', base=[.25, .22, .18], rough=.2)   # old glass: the game's ice material
            else:
                q['tex'] = img(model, d, size, None) if not leafy or not (al or d.endswith('.png')) else img(model, d, size, al or d)
                nr = g('_nor'); arm = g('_arm', '_rough', '_metal')
                if nr and not leafy: q['nor'] = img(model, nr, min(size, 512), None, 78, False)
                if o.get('metal') and arm: q['arm'] = img(model, arm, 256, None, 80, False)
            parts.append(q)
        doc = DOCS.get(name, name.replace('_', ' ')); small = leafy or name in ('roots_b', 'root_c', 'branches_dry', 'spade', 'oil_lamp', 'camera_old', 'lantern_old', 'suitcase', 'bucket'); glb(name, parts, 0 if small else True, doc)
        if name in ('rock_a', 'rock_b', 'rock_c', 'boulder_a', 'stump_a', 'log_a'):   # snow lies on what looks up
            q = parts[0]; P0 = q['p']; _, ix, iv = np.unique(np.round(P0, 3), axis=0, return_index=True, return_inverse=True); iv = iv.ravel(); P_ = P0[ix]; T_ = iv[q['t']]; fn = np.cross(P_[T_[:, 1]] - P_[T_[:, 0]], P_[T_[:, 2]] - P_[T_[:, 0]]); N_ = np.zeros_like(P_); [np.add.at(N_, T_[:, j], fn) for j in range(3)]; N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-9)
            for _ in range(2): A_ = N_.copy(); [np.add.at(A_, T_[:, j], N_[T_[:, (j + 1) % 3]]) for j in range(3)]; N_ = A_ / np.maximum(np.linalg.norm(A_, axis=1, keepdims=True), 1e-9)
            w = np.clip((N_[:, 1] - .3 + .12 * np.sin(P_[:, 0] * 5 + P_[:, 2] * 3)) * 2.6, 0, 1) * np.clip(P_[:, 1] * 5, 0, 1); T_ = T_[w[T_].max(1) > .02]; u, inv = np.unique(T_, return_inverse=True); w = w[u][:, None]
            s = dict(mat='snow', p=P_[u] + (np.array([0, 1, 0]) * .8 + N_[u] * .4) * .13 * w - N_[u] * .05 * (1 - w), n=N_[u] * .7 + [0, .4, 0], t=inv.reshape(-1, 3), uv=P_[u][:, [0, 2]] * .4, c=np.ones((len(u), 3))); glb(name + '_snow', parts + [s], True, doc + ', snow on top; frost')
def save_extra(zone):
    """After glb(...) and scans(...) calls of art/env_<zone>.py: adds the new files to index.json and writes art/ENV-<zone>.md. Old entries stay."""
    import time
    lock = OUT + '.lock'
    for _ in range(200):
        try: os.mkdir(lock); break
        except OSError: time.sleep(.05)
    try:
        d = json.load(open(OUT + 'index.json')); d.update(INDEX); json.dump(d, open(OUT + 'index.json', 'w'), separators=(',', ':'))
    finally: os.rmdir(lock)
    p = f'{H}/ENV-{zone}.md'; old = {l.split(' | ')[0]: l for l in open(p, encoding='utf8').read().splitlines() if ' | ' in l and not l.startswith('name |')} if os.path.exists(p) else {}; old.update(DOC)
    open(p, 'w', newline='\n', encoding='utf8').write(f'# Extra models of {zone} (art/env_{zone}.py; format as in ENV.md)\nname | size x, y, z | triangles | collider | file | use\n' + '\n'.join(old.values()) + '\n'); print(len(INDEX), 'files added to index.json')
def main(npz):
    C = make_cards(); fol = {'foliage_' + k: v for k, v in C.items()}
    if '--cards' in sys.argv:
        for k, v in C.items(): open(npz + '/card_' + k + '.webp', 'wb').write(v)
    def P(M): return M.parts(fol)
    # trees: near and _far
    def tree(name, f, col, doc):
        n, q = P(f(False)), P(f(True)); glb(name, n, col, doc); size = lambda z: (max(x['p'][:, 1].max() for x in z), max(np.abs(x['p'][:, [0, 2]]).max() for x in z)); (h, r), (H_, R_) = size(n), size(q)
        for x in q: x['p'] = x['p'] * [r / R_, h / H_, r / R_]   # same height and width as the near one
        glb(name + '_far', q, 0, 'far version, beyond about 35 units')
    tree('oak_a', lambda F: broad(11, 17, .95, 'oak', F), 1.2, 'old oak, brown leaves; woods')
    tree('oak_b', lambda F: broad(23, 21, 1.15, 'oak', F, low=.33), 1.45, 'biggest oak, landmark; woods')
    tree('oak_c', lambda F: broad(37, 14.5, .6, 'oak', F, low=.42), .8, 'younger oak, fills gaps; woods')
    tree('pine_a', lambda F: conifer(3, 26, .55, 'pine', F, .5, 3.9), .75, 'tall bare trunk, crown on top; pines')
    tree('pine_b', lambda F: conifer(8, 23, .45, 'pine', F, .58, 3.3), .65, 'thinner pine, higher crown; pines')
    tree('pine_c', lambda F: conifer(15, 20, .5, 'fir', F, .2, 4.0), .7, 'dark spruce, branches low; pines, woods edge')
    tree('snowpine_a', lambda F: conifer(21, 21, .5, 'firsnow', F, .12, 4.4, droop=.4), .75, 'snow-loaded spruce; frost')
    tree('snowpine_b', lambda F: conifer(29, 15, .36, 'firsnow', F, .08, 3.4, droop=.42), .6, 'smaller snowy spruce; frost')
    tree('dead_a', lambda F: broad(41, 15, .7, None, F, dead=True, low=.34), .9, 'dead bare tree; all zones')
    tree('dead_b', lambda F: broad(57, 18, .55, None, F, dead=True, low=.45), .7, 'tall dead tree; all zones')
    def mang(seed, h, r, F):
        rn = np.random.default_rng(seed); M = broad(seed, h, r, 'mangrove', F, base=2.6, low=.36, moss=True)
        for i in range(6 if F else 12):
            a = i * 6.283 / (6 if F else 12) + rn.uniform(-.25, .25); R = rn.uniform(1.5, 3.3); y = rn.uniform(2.3, 3.9); f = np.linspace(0, 1, 4 if F else 9)[:, None]; o = np.array([math.cos(a), 0, math.sin(a)]); pts = o * (R * f ** .8 + r * .3) + np.array([0, 1, 0]) * (y * (1 - f ** 2.3) - .3 * f); pts[1:-1] += rn.normal(0, .05, pts[1:-1].shape); tube(M, 'bark', pts, r * np.linspace(.42, .13, len(pts)) * rn.uniform(.7, 1.1), 4 if F else 7, rn, .05, col=(.8, .8, .78))
        return M
    tree('mangrove_a', lambda F: mang(61, 15, .55, F), 1.7, 'on stilt roots, hanging moss; swamp'); tree('mangrove_b', lambda F: mang(77, 13, .45, F), 1.5, 'smaller mangrove; swamp')
    # plants
    rn = np.random.default_rng(9)
    def tuft(tex, n, R, z, seed):
        rn = np.random.default_rng(seed); M = Mesh()
        for i in range(n): a = i * 2.4; q = R * math.sqrt(i / n); s = z * rn.uniform(.7, 1.15); b = rn.uniform(0, 3.14); card(M, 'foliage_' + tex, [q * math.cos(a), -.05, q * math.sin(a)], [rn.normal(0, .15), 1, rn.normal(0, .15)], [math.cos(b), 0, math.sin(b)], s, s * 1.2, nb=np.array([0, -1.5, 0]), col=rn.uniform(.65, 1))
        return M
    glb('grass_a', P(tuft('grass', 7, .5, 1.1, 1)), 0, 'grass clump, instance hundreds; woods, swamp, fields'); glb('grass_b', P(tuft('grassdry', 7, .6, 1.5, 2)), 0, 'tall dry grass; fields, pines, frost'); glb('grass_low', P(tuft('grass', 4, .45, .6, 3)), 0, 'low cheap grass, 8 triangles')
    def stalks(n, R, h, leaf, nl, L, W, seed, head):
        rn = np.random.default_rng(seed); M = Mesh()
        for i in range(n):
            a = i * 2.4 + rn.uniform(-.3, .3); q = R * math.sqrt((i + .3) / n); p = np.array([q * math.cos(a), -.08, q * math.sin(a)]); hh = h * rn.uniform(.78, 1.08); pts, d = path(p, [rn.normal(0, .07), 1, rn.normal(0, .07)], hh, 4, rn, .035); tube(M, 'straw', pts, np.linspace(.042, .02, 5) * (1 if head == 'corn' else .5), 5 if head == 'corn' else 3, rn, col=(.62, .56, .4))
            for j in range(nl):
                f = .15 + .8 * j / nl; b = j * 3.0 + rn.uniform(-.5, .5) + i; o = np.array([math.cos(b), 0, math.sin(b)]); y = np.array([np.interp(f, np.linspace(0, 1, 5), pts[:, k]) for k in range(3)]); card(M, 'foliage_' + leaf, y, o * rn.uniform(.5, .8) + [0, rn.uniform(.7, 1.2), 0], np.cross(o, [0, 1, 0]) + rn.normal(0, .2, 3), L * rn.uniform(.7, 1.15), W, 4, rn.uniform(.5, 1.), col=rn.uniform(.6, 1))
            if head == 'corn' and i % 2 == 0: b = rn.uniform(0, 6); q = pts[2]; o = np.array([math.cos(b), 1.6, math.sin(b)]); e = nrm(o); tube(M, 'straw', [q, q + e * .12, q + e * .3, q + e * .5], [.03, .085, .08, .015], 6, rn, .08, col=(.85, .75, .5))
            if head == 'corn': card(M, 'foliage_straw', pts[-1] - [0, .1, 0], d, rn.normal(size=3), .55, .3, col=.7); card(M, 'foliage_straw', pts[-1] - [0, .22, 0], d, rn.normal(size=3), .55, .24, col=.6)
            if head == 'cat' and i % 2 == 0: e = nrm(d); q = pts[-1]; tube(M, 'fur', [q, q + e * .03, q + e * .4, q + e * .44], [.02, .048, .05, .01], 6, rn, col=(.36, .24, .15))
        return M
    glb('corn_a', P(stalks(5, .8, 3.7, 'cornleaf', 9, 1.75, .25, 5, 'corn')), 0, 'clump of 5 dry corn stalks, set about 1.4 apart; fields'); glb('corn_b', P(stalks(4, .7, 3.2, 'cornleaf', 8, 1.6, .24, 6, 'corn')), 0, 'second corn clump; fields')
    glb('reeds_a', P(stalks(11, .7, 2.9, 'reedleaf', 3, 1.7, .1, 7, 'cat')), 0, 'cattail reeds; swamp'); glb('reeds_b', P(stalks(8, .5, 2.1, 'reedleaf', 3, 1.4, .09, 8, 'cat')), 0, 'low reeds; swamp')
    glb('moss_hang', P(tuft('moss', 0, 1, 1, 1)) if 0 else P((lambda M: [card(M, 'foliage_moss', [0, 0, 0], [0, -1, 0], [math.cos(a), 0, math.sin(a)], 2.2, 1.2) for a in (0, 1.2, 2.3)] and M)(Mesh())), 0, 'hanging moss, origin at the top: hang it under branches')
    # farm
    def bale(round_):
        rn = np.random.default_rng(4); M = Mesh()
        if round_:
            x = np.array([-1, -.97, -.85, 0, .85, .97, 1]) * .95; tube(M, 'straw', [[v, 1.2, 0] for v in x], np.array([1.02, 1.14, 1.2, 1.22, 1.2, 1.14, 1.02]), 22, rn, .012, col=(1, .95, .8), cap=True)
        else: rbox(M, 'straw', [0, .5, 0], [2.1, 1., 1.05], rn, .9, .03)
        for i in range(26): 
            a = rn.uniform(0, 6.28); p = [rn.uniform(-.9, .9), 1.2 + 1.17 * math.cos(a), 1.17 * math.sin(a)] if round_ else [rn.uniform(-1, 1), rn.choice([.06, .95]), rn.choice([-.5, .5])]; o = np.array([0, math.cos(a), math.sin(a)]) if round_ else np.array([rn.normal(0, .5), .3, np.sign(p[2])]); card(M, 'foliage_straw', p, o + rn.normal(0, .5, 3), rn.normal(size=3), .4, .5, col=rn.uniform(.6, 1))
        return M
    glb('hay_round', P(bale(True)), 1.15, 'big round bale; fields'); glb('hay_box', P(bale(False)), .95, 'small square bale, can be stacked (1.0 high); fields')
    def fence(broken):
        rn = np.random.default_rng(12 + broken); M = Mesh()
        for x in (-2, 2): rbox(M, 'wood', [x, .95, 0], [.24, 2.3, .22], rn, .7, .03, rn.uniform(-.2, .2), rn.normal(0, .05))
        for i, y in enumerate((.65, 1.2, 1.75)):
            if broken and i == 1: rbox(M, 'wood', [-1.2, y - .1, .14], [1.8, .2, .07], rn, .85, .03, 0, -.12)
            elif broken and i == 2: rbox(M, 'wood', [.1, .95, .16], [4.1, .2, .07], rn, .8, .03, 0, -.42)
            else: rbox(M, 'wood', [0, y, .14], [4.3, .21, .07], rn, .9, .035, 0, rn.normal(0, .015))
        return M
    glb('fence_a', P(fence(0)), 0, 'fence piece along x, 4 units between posts'); glb('fence_b', P(fence(1)), 0, 'broken fence piece, same length')
    def blocks(M, a0, a1, R, y0, y1, rn, bh=.32):
        y = y0; r = 0
        while y < y1: 
            a = a0 + (r % 2) * .16
            while a < a1: w = rn.uniform(.34, .6); da = w / R; rbox(M, 'stone', [math.cos(a) * R, y + bh / 2, math.sin(a) * R], [w * .98, bh * .98, .34], rn, .8, .03, math.pi / 2 - a, 0, bev=.3); a += da
            y += bh; r += 1
    rn = np.random.default_rng(31); M = Mesh(); blocks(M, 0, 6.0, 1.05, -.1, 1.2, rn); [rbox(M, 'wood', [x, 1.7, 0], [.18, 3.4, .18], rn, .75) for x in (-1.15, 1.15)]; tube(M, 'wood', [[-1.3, 2.9, 0], [0, 2.88, 0], [1.3, 2.9, 0]], [.09, .1, .09], 8, rn, .05, cap=True); tube(M, 'black', [[0, .5, 0], [0, .52, 0]], [.95, .95], 14, rn, cap=True); [rbox(M, 'wood', [0, 3.35 - .0, z], [3., .06, 1.1], rn, .7) for z in (-.0,)]; glb('well', P(M), 1.35, 'stone well, black inside; fields')
    # snow and swamp
    def mound(R, h, seed, mat, col=(1, 1, 1)):
        rn = np.random.default_rng(seed); M = Mesh(); f = np.linspace(0, 1, 9); a = np.linspace(0, 6.283, 25); ph = rn.uniform(0, 6, 4); P_ = []; 
        for u in f: k = 1 + .16 * np.sin(2 * a + ph[0]) + .1 * np.sin(3 * a + ph[1]) + .05 * np.sin(7 * a + ph[2]) * u; P_.append(np.stack([np.cos(a) * u * R * k * 1.2, h * (np.cos(u * 3.1416) * .5 + .5) * (1 + .1 * np.sin(5 * a + ph[3]) * u) - .1 * u, np.sin(a) * u * R * k], 1))
        p = np.concatenate(P_); w = 25; q = np.arange(8 * w).reshape(8, w)[:, :-1].reshape(-1); t = np.concatenate([np.stack([q, q + 1, q + w], 1), np.stack([q + 1, q + w + 1, q + w], 1)]); n = np.zeros_like(p); fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); [np.add.at(n, t[:, j], fn) for j in range(3)]
        if n[:, 1].sum() < 0: t = t[:, ::-1]; n = -n
        n[:w] = [0, 1, 0]; g = n.reshape(9, w, 3); s = g[:, 0] + g[:, -1]; g[:, 0] = s; g[:, -1] = s; M.add(mat, p, n, t, p[:, [0, 2]] * .3, np.tile(np.array(col, float), (len(p), 1))); return M
    glb('snow_mound_a', P(mound(2.2, .7, 3, 'snow')), 0, 'low snow drift; frost'); glb('snow_mound_b', P(mound(1.2, .5, 6, 'snow')), 0, 'small drift; frost'); glb('mud_mound', P(mound(1.6, .4, 8, 'mud')), 0, 'wet mud hump; swamp')
    rn = np.random.default_rng(44); M = Mesh()
    for i in range(9): x = -1.2 + i * .3; l = rn.uniform(.35, 1.2); tube(M, 'ice', [[x, .02, 0], [x + .01, -l * .4, .01], [x, -l, 0]], [.09, .05, .004], 6, rn, .08)
    glb('icicles', P(M), 0, 'row of icicles 2.5 wide, origin at the top; frost, eaves')
    rn = np.random.default_rng(45); M = Mesh(); [rbox(M, 'wood', [0, .62 + rn.normal(0, .015), -1.9 + i * .33], [2.3 + rn.uniform(-.15, .15), .08, .3], rn, .8, .025) for i in range(12) if i != 7]; [tube(M, 'bark', [[x, -1.2, z], [x, .85, z]], [.13, .12], 8, rn, .06, cap=True) for x in (-1.05, 1.05) for z in (-1.7, 1.7)]; [rbox(M, 'wood', [x, .5, 0], [.12, .16, 3.9], rn, .7) for x in (-.9, .9)]
    glb('pier', P(M), 0, 'old plank walkway 2.3 wide, 4 long along z, top at 0.66, posts go 1.2 below; swamp')
    # lodge
    def ring_log(M, x0, x1, y, z, r, rn): n = 6; tube(M, 'wood', [[x0 + (x1 - x0) * i / n, y + rn.normal(0, .008), z + rn.normal(0, .01)] for i in range(n + 1)], r * rn.uniform(.94, 1.04, n + 1), 10, rn, .02, col=np.array([.82, .74, .62]) * rn.uniform(.8, 1.05), cap=True)
    rn = np.random.default_rng(51); M = Mesh(); [ring_log(M, -2.98, 2.98, .27 + i * .52, 0, .29, rn) for i in range(9)]; glb('logwall', P(M), 0, 'log wall piece 6 wide (x), 4.8 high, 0.6 thick; lodge, set every 6')
    rn = np.random.default_rng(52); M = Mesh(); [ring_log(M, -.98, .98, .27 + i * .52, 0, .29, rn) for i in range(9)]; glb('logwall_short', P(M), 0, 'same, 2 wide, beside doors and windows; lodge')
    rn = np.random.default_rng(53); M = Mesh(); tube(M, 'wood', [[0, -.1, 0], [0, 2.4, 0], [0, 4.9, 0]], [.36, .34, .33], 12, rn, .03, col=(.7, .62, .52), cap=True); glb('logpost', P(M), .4, 'corner post 4.9 high; lodge')
    rn = np.random.default_rng(54); M = Mesh()
    for i in range(10): c = rn.uniform(-1.2, 1.2); z = -1.8 + i * .4; rbox(M, 'wood', [(-2 + c) / 2, -.05, z], [2 + c - .02, .1, .385], rn, .82, .004); rbox(M, 'wood', [(2 + c) / 2, -.05, z], [2 - c - .02, .1, .385], rn, .82, .004)
    glb('floor', P(M), 0, 'plank floor 4 x 4, top at y = 0, planks along x; lodge')
    rn = np.random.default_rng(55); M = Mesh(); [rbox(M, 'wood', [0, 1.78, -.42 + i * .42], [5.2, .13, .41], rn, .95, .008) for i in range(3)]; [rbox(M, 'wood', [-2.25 + i * .5, .86, .45], [.48, 1.68, .08], rn, .75, .008) for i in range(10)]; [rbox(M, 'wood', [x, .86, 0], [.1, 1.68, .9], rn, .7) for x in (-2.45, 2.45)]; rbox(M, 'wood', [0, .12, .5], [5.05, .24, .06], rn, .55); glb('counter', P(M), 0, "Bob's counter 5.2 wide, 1.85 high, front to +z; lodge")
    rn = np.random.default_rng(56); M = Mesh()
    for r in range(15):
        y = r * .34; W = 1.9 if y < 2.7 else 1.25; x = -W - (r % 2) * .2
        while x < W:
            w = rn.uniform(.45, .8); e = min(x + w, W); b = max(x, -W)
            if e - b > .1 and not (y < 1.95 and e > -.95 and b < .95): rbox(M, 'stone', [(b + e) / 2, y + .17, rn.normal(0, .03)], [e - b - .02, .33, 1.2], rn, .8, .02, bev=.3)
            elif e - b > .1 and b < -.95: rbox(M, 'stone', [(b - .95) / 2, y + .17, 0], [-.95 - b, .33, 1.2], rn, .8, .02, bev=.3)
            elif e - b > .1 and e > .95: rbox(M, 'stone', [(e + .95) / 2, y + .17, 0], [e - .95, .33, 1.2], rn, .8, .02, bev=.3)
            x = e if e > b else x + w
    rbox(M, 'black', [0, 1., -.35], [2., 2., .1], rn, .5); rbox(M, 'wood', [0, 2.25, .15], [4.3, .24, 1.5], rn, .7, .02); rbox(M, 'stone', [0, .02, .75], [3.4, .16, .8], rn, .6, .02)
    for i in range(3): tube(M, 'bark', [[-.6, .25 + (i == 2) * .24, -.05 + i * .13 - (i == 2) * .2], [.6, .27 + (i == 2) * .22, .05 + i * .1 - (i == 2) * .2]], [.13, .12], 8, rn, .05, col=(.4, .36, .34), cap=True)
    glb('fireplace', P(M), 1.9, 'stone fireplace with chimney 5.1 high, front to +z, put the fire light at (0, 0.6, 0.2); lodge')
    scans(npz)
    json.dump(INDEX, open(OUT + 'index.json', 'w'), separators=(',', ':'))
    tot = sum(os.path.getsize(f) for f in glob.glob(OUT + '*.glb')) / 1e6
    open(H + '/ENV.md', 'w', newline='\n').write(f"""# assets/env/: {len(INDEX)} files, {tot:.1f} MB (made by art/env_scan.py, then art/env.py)
y up, foot on y = 0, one mesh per file with 1-3 materials: instance the primitives (each tree is 2 draws, mangroves 3).
Untextured materials with a BIBLE name (`bark wood stone straw snow ice mud fur black`) get the shared photo material; they have UVs (about 0.3 repeats per unit) and vertex colour (tint x shade). `foliage_*` are alpha-cut cards with their own photo texture (MASK; both sides are modelled with the same normal, so keep material.side = FrontSide; normals point out of the crown): keep the map, let them sway in the shader. `scan_*` are Poly Haven scans with own WebP colour and normal map: leave them as they are. `collide` = radius around the centre (0 = walk through, or put your own box). index.json: name -> r, h, tris, collide.
Every tree has `<name>_far` (use beyond about 35 units; same trunk place, height and width; the oaks', dead trees' and mangroves' branches differ, so swap in the fog).

name | size x, y, z | triangles | collider | file | use
""" + '\n'.join(DOC[k] for k in DOC) + '\n\nSources, all Poly Haven, CC0: models ' + ', '.join(sorted({json.loads(str(np.load(f)['meta']))['model'] for f in glob.glob(npz + '/*.npz')})) + '; twig and leaf photos of fir_tree_01, pine_tree_01, island_tree_01. Everything else is made by art/env.py.\n')
    print(len(INDEX), 'files', round(tot, 1), 'MB')
if __name__ == '__main__': main(sys.argv[1])
