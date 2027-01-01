"""Shared photo materials -> assets/mat/<name>_{d,n}.webp (512), grounds -> assets/ground/<id>_{d,n}.webp (1024), card atlas -> assets/mat/cards{,_n}.webp
_d = colour, evened out to a mean of about 0.72 so that vertex colour sets the tint. _n = normal x, normal y, roughness.
python art/mats.py mat|cards|ground [ids]"""
import sys, os, json, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFilter
from concurrent.futures import ThreadPoolExecutor
import fetch
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
MAT = dict(bark='bark_brown_02', moss='mossy_rock', skin='leather_white', leather='brown_leather', cloth='poly_wool_herringbone', sack='hessian_230', mud='brown_mud_03', stone='rock_face_03', ice='marble_rock_01', snow='snow_02', straw='thatch_roof_angled', wood='moss_wood', metal='rusty_metal_02', leaves='forest_leaves_03', bone='white_plaster_rough_01', paint='green_metal_rust', concrete='concrete_floor_damaged_01')
SAT = dict(moss=.6, leaves=.55, metal=.6, ice=0, mud=.4, straw=.6, bark=.5, wood=.12, paint=.05, concrete=.35)
GROUND = ['forest_leaves_02', 'forest_ground_04', 'forest_floor', 'brown_mud_leaves_01', 'mud_forest', 'brown_mud_03', 'snow_02', 'snow_field_aerial', 'dry_mud_field_001', 'forest_leaves_03', 'rock_ground', 'stony_dirt_path']
def op(p, n): return Image.open(p).convert('RGB').resize((n, n), Image.LANCZOS)
def load(id, n):
    d = fetch.fetch('tex', id, '1k'); g = lambda k: (glob.glob(f'{d}/{k}.*') or [None])[0]
    col = np.asarray(op(g('diff'), n), np.float32) / 255; nor = np.asarray(op(g('nor'), n), np.float32) / 255
    if g('rough'): ro = np.asarray(op(g('rough'), n), np.float32)[..., 0] / 255
    elif g('arm'): ro = np.asarray(op(g('arm'), n), np.float32)[..., 1] / 255
    else: ro = np.full((n, n), .85, np.float32)
    return col, nor, ro
def even(c, sat, mean=.72, con=1.0):
    n = c.shape[0]; l = c @ np.array([.3, .59, .11], np.float32)
    F = np.fft.fft2(l); f = np.fft.fftfreq(n) * n; k = np.exp(-(f[:, None] ** 2 + f[None] ** 2) / (2 * 2.5 ** 2)); low = np.fft.ifft2(F * k).real
    m = c.mean((0, 1)); c = l[..., None] + (c - l[..., None]) * sat
    return np.clip(mean + (c - low[..., None]) * con * mean / max(.2, l.mean()) * .8, .04, 1)
def save(dirn, name, c, nor, ro):
    os.makedirs(f'{R}/assets/{dirn}', exist_ok=True)
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f'{R}/assets/{dirn}/{name}_d.webp', quality=80, method=6)
    Image.fromarray((np.clip(np.dstack([nor[..., 0], nor[..., 1], ro]), 0, 1) * 255).astype(np.uint8)).save(f'{R}/assets/{dirn}/{name}_n.webp', quality=86, method=6); print(name, flush=True)
def nrm(h, s):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * s
    z = 1 / np.sqrt(gx * gx + gy * gy + 1); return np.dstack([-gx * z * .5 + .5, -gy * z * .5 + .5, z * .5 + .5])
def fft_noise(n, sx, sy, seed):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n
    k = np.exp(-(f[:, None] ** 2 / (2 * sy ** 2) + f[None] ** 2 / (2 * sx ** 2))); h = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * k).real; return (h - h.mean()) / h.std()
def cells(n, cnt, seed, sq=1.0):
    r = np.random.default_rng(seed); p = r.random((cnt, 2)); g = (np.arange(n) + .5) / n; d1 = np.full((n, n), 9., np.float32); d2 = d1.copy()
    for x, y in p:
        dx = np.abs(g - x); dx = np.minimum(dx, 1 - dx); dy = np.abs(g - y); dy = np.minimum(dy, 1 - dy); d = np.sqrt(dx[None] ** 2 + (dy[:, None] * sq) ** 2)
        d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return d1, d2
def fur(n=512):
    """locks of hair that hang down (v), wrapped"""
    im = Image.new('L', (n, n), 40); d = ImageDraw.Draw(im); r = random.Random(3)
    for i in range(9000):
        x, y, L = r.random() * n, r.random() * n, r.uniform(40, 95); lean = math.sin(x / n * 6.283 * 3 + math.sin(y / n * 6.283 * 2)) * 14; v = int(40 + i / 9000 * 130 + r.random() * 70)
        pts = [(x + lean * (t / 6) ** 2 + math.sin(t + x) * 1.2, y + L * t / 6) for t in range(7)]
        for ox in (-n, 0, n):
            for oy in (-n, 0): d.line([(a + ox, b + oy) for a, b in pts], fill=v, width=1 if i % 3 else 2)
    h = np.asarray(im.filter(ImageFilter.GaussianBlur(.6)), np.float32) / 255; return np.dstack([h] * 3) * 1.0 + .12, nrm(h, 2.2), .62 + .3 * (1 - h)
def feather(n=512):
    H = np.zeros((n, n), np.float32); C = H.copy(); Y, X = np.mgrid[0:n, 0:n].astype(np.float32); r = random.Random(5); w, st = n / 8, n / 8
    for row in range(8, -3, -1):
        for c in range(-1, 9):
            cx = (c + (row % 2) * .5) * w + r.uniform(-4, 4); cy = row * st; dx = (X - cx); dy = (Y - cy) / (st * 2.1)
            wd = w * .62 * np.sqrt(np.clip(1 - np.clip(dy, 0, 1) ** 3.2, 0, 1)); m = (np.abs(dx) < wd) & (dy > 0) & (dy < 1)
            h = .35 + dy * .5 - (dx / (w * .62)) ** 2 * .25 + .05 * np.sin((np.abs(dx) * 1.0 + (Y - cy) * -.9) * 1.1) + .12 * np.exp(-dx ** 2 / 3); k = r.uniform(.75, 1.1)
            H = np.where(m, h, H); C = np.where(m, (.45 + h * .5) * k, C)
    return np.dstack([C] * 3), nrm(H, 5), .5 + .25 * (1 - H)
def proc(name):
    n = 512
    if name == 'fur': return fur()
    if name == 'feather': return feather()
    if name == 'scales':
        a, b = cells(n, 420, 7, .7); e = np.clip((b - a) * 40, 0, 1); h = e ** .6 + fft_noise(n, 40, 40, 1) * .04; return np.dstack([.35 + h * .5] * 3), nrm(h, 3.5), .55 - .25 * e
    if name == 'rubber':
        cr = np.exp(-np.abs(fft_noise(n, 4, 10, 21)) * 7) * (fft_noise(n, 5, 5, 27) > .3) + .5 * np.exp(-np.abs(fft_noise(n, 12, 5, 22)) * 9) * (fft_noise(n, 5, 5, 28) > .3); gr = fft_noise(n, 120, 120, 23); du = fft_noise(n, 5, 5, 24); h = -cr * .8 + gr * .03
        return np.dstack([.66 + du * .06 + cr * .05 + gr * .02] * 3), nrm(h, 2.0), np.clip(.42 + du * .09 + cr * .22, .2, .9)
    if name == 'porcelain':
        a, b = cells(n, 150, 31); a2, b2 = cells(n, 900, 32); w = fft_noise(n, 9, 9, 33) * .004; e = lambda q, p: 1 - np.clip((q / np.maximum(1e-4, np.abs(np.gradient(q)[0]) + np.abs(np.gradient(q)[1]))) / p, 0, 1); k = e(b - a, 1.6); k2 = e(b2 - a2, .9) * (fft_noise(n, 4, 4, 34) > .1); st = fft_noise(n, 4, 6, 35).clip(0, 2)
        c = .82 - k * .3 - k2 * .13; return np.dstack([c - st * .05, c - st * .075, c - st * .11]), nrm(-k - k2 * .3, 1.6), np.clip(.17 + k * .5 + st * .12, .08, .9)
    if name == 'paper':   # old striped wallpaper: pairs of stripes, a small sprig between them, seams that lift, damp that ran down
        Y, X = np.mgrid[0:n, 0:n].astype(np.float32) / n; u = X * 8 % 1; wide = ((u > .08) & (u < .46)).astype(np.float32); thin = ((np.abs(u - .54) < .018) | (np.abs(u - .0) < .012)).astype(np.float32)
        sx, sy = (u - .77) * 1.0, ((Y * 8 + np.floor(X * 8) % 2 * .5) % 1 - .5); stem = np.exp(-((sx - .03 * np.sin(sy * 9)) / .012) ** 2) * (np.abs(sy) < .3); leaf = sum(np.exp(-(((sx - s * .07) * .8 + (sy - y) * s * .5) / .03) ** 2 - (((sy - y) * .8 - (sx - s * .07) * s * .5) / .065) ** 2) for s, y in ((1, -.15), (-1, 0), (1, .15), (-1, -.27), (-1, .26))); sprig = np.clip(stem + leaf, 0, 1)
        gr = fft_noise(n, 110, 110, 41); run = fft_noise(n, 14, 2, 42).clip(0, 3); fade = fft_noise(n, 4, 4, 43); seam = np.exp(-(np.abs(X - .5) * n / 1.4) ** 2); wr = np.exp(-np.abs(fft_noise(n, 5, 9, 44)) * 16) * (fft_noise(n, 4, 4, 45) > .5); worn = np.clip((fft_noise(n, 24, 24, 46) - 1.1) * 2, 0, 1)
        k = 1 - .55 * worn; c = .8 - wide * .2 * k - thin * .3 * k - sprig * .3 * k + gr * .018 + fade * .025 - seam * .22 - wr * .16; h = gr * .05 + seam * .5 - wr * .6 + sprig * .08 + fft_noise(n, 9, 7, 47) * .12
        return np.dstack([c - run * .03, c - run * .045, c - run * .07]), nrm(h, 2.2), np.clip(.84 + gr * .03 - run * .05, .4, 1)
    if name == 'carpet':   # short worn pile with a faint woven lattice
        Y, X = np.mgrid[0:n, 0:n].astype(np.float32) / n; p = fft_noise(n, 150, 150, 51); q = fft_noise(n, 60, 60, 52); l = np.minimum(np.abs((X * 4 + Y * 4) % 1 - .5), np.abs((X * 4 - Y * 4) % 1 - .5)); lat = np.exp(-(l / .05) ** 2); dot = np.exp(-((((X * 4) % 1 - .5) ** 2 + ((Y * 4) % 1 - .5) ** 2) / .004)); bald = np.clip(fft_noise(n, 5, 5, 53) - .9, 0, 1); blot = fft_noise(n, 4, 4, 54)
        c = .68 + p * .07 + q * .05 - (lat * .17 + dot * .2) * (1 - bald) + bald * .08 + blot * .03; h = p * .5 + q * .35 - bald * .3
        return np.dstack([c, c * .985, c * .96]), nrm(h, 1.6), np.clip(.95 + p * .02, .7, 1)
    a, b = cells(n, 900, 9); e = np.clip((b - a) * 55, 0, 1) ** .5; w = -np.exp(-np.abs(fft_noise(n, 3, 9, 4)) * 9); v = np.exp(-np.abs(fft_noise(n, 5, 5, 8)) * 10)
    blot = fft_noise(n, 9, 9, 2); h = e * .35 + w * .5 + fft_noise(n, 90, 90, 3) * .05
    if name == 'skin': c = np.dstack([.72 + blot * .05 + w * .16 + e * .06 - v * .07, .70 + blot * .035 + w * .18 + e * .06 - v * .08, .69 + blot * .02 + w * .18 + e * .06 - v * .02]); return c, nrm(h, 2.6), .56 + blot * .06 - e * .08
    c = np.dstack([.62 + blot * .08 - v * .16, .62 + blot * .08 - v * .15, .62 + blot * .07 - v * .1]) + (h * .1)[..., None]; return c, nrm(e * .5 + fft_noise(n, 25, 25, 6) * .12, 2.5), np.clip(.2 + blot * .07 + (1 - e) * .1, .08, .5)
def mat(name):
    if name in ('fur', 'feather', 'scales', 'skin', 'wetskin', 'rubber', 'porcelain', 'paper', 'carpet'): c, nn, ro = proc(name); return save('mat', name, even(c, 1, .7, .8), nn, ro)
    c, nn, ro = load(MAT[name], 512)
    if name == 'ice': ro = ro * .3 + .04; c = c * .45 + .4
    if name == 'mud': ro = ro * .55
    if name == 'bone':
        k = np.exp(-np.abs(fft_noise(512, 4, 8, 12)) * 22); s = fft_noise(512, 6, 6, 5) * .05; c = c * (1 - k[..., None] * .45) + np.dstack([s, s * .7, s * .2]); nn = nn * .5 + nrm(-k, 1.5) * .5; ro = ro * .7
    save('mat', name, even(c, SAT.get(name, .45)), nn, ro)
def ground(id): c, nn, ro = load(id, 1024); save('ground', id, c, nn, ro)
# ---- cards: 3x3 cells in 1024 (order = kit.py CARDS); root of the strand is at the top of the cell (v=1), tip at the bottom
CARDS = ['hair', 'fur', 'feather', 'moss', 'leaf', 'straw', 'rag', 'needle', 'twig']
def cards():
    S = 512; A = Image.new('RGBA', (1536, 1536), (90, 90, 90, 0)); r = random.Random(11)
    def g(v, k=1.0): v = int(max(20, min(255, v))); return (v, int(v * k), int(v * k * k), 255)
    def strand(d, x, y, L, w, v, lean=0, wob=6, k=.98, n=14):
        ph = r.random() * 6; p = [(x + lean * (t / n) ** 1.6 + math.sin(ph + t * .5) * wob * t / n, y + L * t / n) for t in range(n + 1)]
        for t in range(n): d.line([p[t], p[t + 1]], fill=g(v * (.72 + .4 * t / n), k), width=max(1, round(w * (1 - t / n * .85))))
        return p
    def leaf(d, x, y, a, L, W, v, k=.93, lob=0):
        n = 14; L1, L2 = [], []; ca, sa = math.cos(a), math.sin(a)
        for t in range(n + 1):
            u = t / n; w = W * math.sin(math.pi * u ** .8) * (1 + (.45 * math.sin(u * 22) if lob else 0)) + .5
            L1.append((x + ca * L * u - sa * w, y + sa * L * u + ca * w)); L2.append((x + ca * L * u + sa * w, y + sa * L * u - ca * w))
        d.polygon(L1 + L2[::-1], fill=g(v, k)); m = [((a1 + a2) / 2, (b1 + b2) / 2) for (a1, b1), (a2, b2) in zip(L1, L2)]; d.polygon(L1 + m[::-1], fill=g(v * .84, k)); d.line(m, fill=g(v * 1.25, k), width=2)
        for t in range(2, n - 1, 2): d.line([m[t], L1[min(n, t + 2)]], fill=g(v * 1.05, k), width=1); d.line([m[t], L2[min(n, t + 2)]], fill=g(v * 1.1, k), width=1)
    for i, name in enumerate(CARDS):
        im = Image.new('RGBA', (S, S), (110, 105, 98, 0)); d = ImageDraw.Draw(im); C = S / 2
        if name in ('hair', 'fur', 'moss', 'straw', 'grass', 'reed'):
            N, lw = dict(hair=(150, 3), fur=(260, 4), moss=(190, 4), straw=(60, 7), grass=(46, 11), reed=(14, 20))[name]
            for q in range(N):
                u = r.gauss(0, .36); u = max(-1, min(1, u)); L = S * r.uniform(.5, .97) * (1 - .35 * abs(u))
                p = strand(d, C + u * S * .36, 2, L, lw * r.uniform(.6, 1.2), 90 + 130 * q / N + r.uniform(-20, 20), u * S * (.1 if name != 'grass' else .28) + r.uniform(-14, 14), 10 if name in ('hair', 'moss') else 4)
                if name == 'moss':
                    for a, b in p[3::1]: d.line([(a, b), (a + r.uniform(-16, 16), b + r.uniform(6, 22))], fill=g(100 + 110 * q / N), width=2)
        elif name == 'feather':
            for t in range(0, 440, 2):
                u = t / 440; w = S * .2 * math.sin(math.pi * min(1, u * .86 + .1)) ** .6
                for s in (-1, 1):
                    if r.random() < .04: continue
                    d.line([(C, 20 + t), (C + s * w * .6, 20 + t + 22), (C + s * w, 20 + t + 48)], fill=g(130 + 40 * math.sin(t * .4) + (25 if s > 0 else 0) + r.uniform(-14, 14)), width=2)
            d.line([(C, 0), (C, 480)], fill=g(215), width=5)
        elif name in ('leaf', 'oakleaves'):
            if name == 'leaf': leaf(d, C, 6, math.pi / 2, S * .95, S * .27, 165)
            else:
                strand(d, C, 0, S * .8, 9, 95, 20)
                for q in range(46): t = r.random(); leaf(d, C + r.uniform(-60, 60) * t, 30 + t * S * .7, r.uniform(-.6, 3.7), r.uniform(70, 130), r.uniform(16, 26), r.uniform(100, 200), .93, 1)
        elif name == 'corn':
            for q in range(6): leaf(d, C + r.uniform(-20, 20), 4, math.pi / 2 + r.uniform(-.3, .3), S * r.uniform(.7, .95), S * r.uniform(.05, .1), r.uniform(130, 200))
        elif name == 'rag':
            top = [(x, 0) for x in range(30, S - 29, 8)]; bot = [(x, S * (.74 + .1 * math.sin(x * .03)) + r.uniform(-60, 60) * (1 if (x // 8) % 3 else 1.6)) for x in range(30, S - 29, 8)]; d.polygon(top + bot[::-1], fill=g(150))
            for x in range(30, S - 30, 4): d.line([(x, 0), (x + r.uniform(-4, 4), S)], fill=g(150 + 34 * math.sin(x * .045) + r.uniform(-22, 22)), width=2)
            for y in range(0, S, 5): d.line([(0, y), (S, y + r.uniform(-3, 3))], fill=g(148 + r.uniform(-24, 24))[:3] + (255,), width=1)
            m = Image.new('L', (S, S), 0); dm = ImageDraw.Draw(m); dm.polygon(top + bot[::-1], fill=255)
            for q in range(7): x, y = r.uniform(80, 430), r.uniform(150, 400); dm.ellipse([x, y, x + r.uniform(8, 40), y + r.uniform(20, 80)], fill=0)
            for x, y in bot: dm.line([(x, y - 10), (x + r.uniform(-8, 8), y + r.uniform(10, 50))], fill=255, width=2)
            im.putalpha(m)
        elif name in ('needle', 'pine', 'fern'):
            def spray(x, y, a, L, nl, v):
                ca, sa = math.cos(a), math.sin(a); d.line([(x, y), (x + ca * L, y + sa * L)], fill=g(85), width=5)
                for t in range(int(L / 3.2)):
                    u = t * 3.2 / L; px, py = x + ca * L * u, y + sa * L * u
                    for s in (-1, 1): b = a + s * r.uniform(.45, .95); l = nl * (1 - .55 * u) * r.uniform(.7, 1.1); d.line([(px, py), (px + math.cos(b) * l, py + math.sin(b) * l)], fill=g(v + r.uniform(-45, 45)), width=3)
            if name == 'needle': spray(C, 0, math.pi / 2, S * .93, 110, 150)
            elif name == 'pine':
                for q in range(13): t = q / 13; s = 1 if q % 2 else -1; spray(C, 10 + t * S * .72, math.pi / 2 - s * r.uniform(.6, 1.0), S * .42 * (1 - .45 * t), 46, 110 + 70 * r.random())
                spray(C, 0, math.pi / 2, S * .95, 50, 150)
            else:
                d.line([(C, 0), (C, S * .97)], fill=g(110), width=5)
                for q in range(38):
                    t = q / 38; w = S * .43 * math.sin(math.pi * (t * .85 + .13)) ** .8
                    for s in (-1, 1): leaf(d, C, 8 + t * S * .93, math.pi / 2 - s * 1.15, w, 7, 130 + 50 * r.random())
        elif name == 'twig':
            def br(x, y, a, L, w):
                if w < 1.2: return
                for t in range(6): nx, ny = x + math.cos(a) * L / 6, y + math.sin(a) * L / 6; d.line([(x, y), (nx, ny)], fill=g(95 + r.uniform(-15, 50)), width=round(w)); x, y = nx, ny; a += r.uniform(-.2, .2)
                for s in (-1, 1): br(x, y, a + s * r.uniform(.25, .7), L * r.uniform(.55, .8), w * .66)
            br(C, 0, math.pi / 2, 170, 14)
        else:
            for q in range(14): a = q / 14 * 6.283; d.line([(C, C), (C + math.cos(a) * 250, C + math.sin(a) * 250)], fill=g(190), width=2)
            for k in range(1, 12): d.line([(C + math.cos(q / 14 * 6.283) * k * 21 * r.uniform(.92, 1.05), C + math.sin(q / 14 * 6.283) * k * 21) for q in range(15)], fill=g(180), width=1)
        A.paste(im, (i % 3 * S, i // 3 * S))
    a = np.asarray(A.resize((1024, 1024), Image.LANCZOS), np.float32) / 255; rgb = a[..., :3]; al = a[..., 3:]
    bl = Image.fromarray((np.dstack([rgb * al, al]) * 255).astype(np.uint8), 'RGBA'); f = np.dstack([rgb * al, al]); acc = f.copy()
    for s in (2, 5, 12): b = np.dstack([np.asarray(Image.fromarray((f[..., c] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), np.float32) / 255 for c in range(4)]); acc += b * (1 - np.clip(acc[..., 3:], 0, 1))
    rgb = np.where(al > .5, rgb, np.clip(acc[..., :3] / np.maximum(acc[..., 3:], .02), .15, 1)); l = rgb.mean(2)
    Image.fromarray((np.dstack([rgb, al]) * 255).astype(np.uint8), 'RGBA').save(f'{R}/assets/mat/cards.webp', quality=84, exact=True, method=6)
    nn = nrm(l, 2.5); Image.fromarray((np.dstack([nn[..., 0], nn[..., 1], .85 - l * .25]) * 255).astype(np.uint8)).save(f'{R}/assets/mat/cards_n.webp', quality=82, method=6)
    json.dump({'grid': 3, 'cells': {c: [i % 3, i // 3] for i, c in enumerate(CARDS)}, 'note': 'cell [col,row] from the top left; glTF uv (v down): u=(col+0..1)/3, v=(row+0..1)/3, root of the strand at the smaller v (tip)'}, open(f'{R}/assets/mat/cards.json', 'w'), indent=1); print('cards')
if __name__ == '__main__':
    k, ids = sys.argv[1], sys.argv[2:]; os.makedirs(f'{R}/assets/mat', exist_ok=True)
    if k == 'cards': cards()
    else:
        def t(i):
            try: (mat if k == 'mat' else ground)(i)
            except Exception as e: print('FAILED', i, repr(e), flush=True)
        with ThreadPoolExecutor(8) as p: list(p.map(t, ids or (GROUND if k == 'ground' else [*{**MAT, **dict.fromkeys(['wetskin', 'fur', 'feather', 'scales', 'rubber', 'porcelain', 'paper', 'carpet'])}])))
