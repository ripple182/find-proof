"""Extra models of the carnival. 1) env_scan.py with ENV_LIST=art/env_list_carnival.py into ../find-proof-art/npz-carnival   2) python art/env_carnival.py
Font of the painted signs: Rye (OFL) in ../find-proof-art/font (only the painted picture ships)."""
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import env
NPZ = env.ART + 'npz-carnival'; R = env.H + '/../'
rn = np.random.default_rng(7)

# ---------- painted boards: one atlas. js/zones/carnival.js holds the same boxes in ART
S = 2048
def noise(n, seed, s=S):
    g = np.random.default_rng(seed).integers(0, 255, (n, n), 'u1'); return np.asarray(Image.fromarray(g).resize((s, s), Image.BICUBIC), 'f') / 255
def fbm(seed): return noise(6, seed) * .4 + noise(24, seed + 1) * .28 + noise(90, seed + 2) * .2 + noise(400, seed + 3) * .12
def photo(f, px):
    a = Image.open(R + f).convert('RGB').resize((px, px), Image.LANCZOS); a = np.asarray(a, 'f') / 255; k = S // px + 1; return np.tile(a, (k, k, 1))[:S, :S]
RED, CREAM, TEAL, GOLD, DARK, BLUE = (108, 30, 24), (176, 158, 120), (42, 78, 76), (142, 104, 42), (30, 24, 22), (28, 36, 50)
im = Image.new('RGB', (S, S), DARK); d = ImageDraw.Draw(im); PL = []      # PL: plank lines (vertical?, box, width)
def text(box, s, col, shadow=DARK, face='Rye', fill=.86, dy=0):
    x, y, w, h = box; z = int(h * .82); f = lambda q: ImageFont.truetype(f'{env.ART}font/{"Rye-Regular" if face == "Rye" else "Sancreek-Regular"}.ttf', q)
    while True:
        F = f(z); a = F.getbbox(s)
        if (a[2] - a[0] < w * fill and a[3] - a[1] < h * .66) or z < 20: break
        z -= 4
    X = x + (w - a[2] - a[0]) / 2; Y = y + (h - a[3] - a[1]) / 2 + dy
    for k in range(int(z * .055), 0, -1): d.text((X + k, Y + k), s, font=F, fill=shadow)
    d.text((X, Y), s, font=F, fill=col)
def border(box, col, w=10, gap=16):
    x, y, a, b = box; d.rounded_rectangle((x + gap, y + gap, x + a - gap, y + b - gap), 26, outline=col, width=w); d.rounded_rectangle((x + gap * 2 + w, y + gap * 2 + w, x + a - gap * 2 - w, y + b - gap * 2 - w), 14, outline=col, width=max(2, w // 3))
def scroll(x, y, r, a0, turn, col, w):
    p = []
    for i in range(70): t = i / 69; q = r * (1 - t) ** 1.15; p.append((x + math.cos(a0 + turn * t * 9.5) * q, y + math.sin(a0 + turn * t * 9.5) * q))
    for i in range(69): k = w * (1 - i / 69 * .75); d.line([p[i], p[i + 1]], fill=col, width=max(2, int(k))); d.ellipse((p[i][0] - k / 2, p[i][1] - k / 2, p[i][0] + k / 2, p[i][1] + k / 2), fill=col)
def leaf(x, y, a, L, col): d.polygon([(x + math.cos(a + s) * L * k, y + math.sin(a + s) * L * k) for s, k in ((0, 0), (.45, .45), (.22, .8), (0, 1), (-.22, .8), (-.45, .45))], fill=col)
def rays(box, cx, cy, n, cols):
    x, y, w, h = box; t = Image.new('RGB', (w, h), cols[0]); q = ImageDraw.Draw(t); L = w + h
    for i in range(n): a, b = i / n * 6.2832, (i + 1) / n * 6.2832; q.polygon([(cx, cy), (cx + math.cos(a) * L, cy + math.sin(a) * L), (cx + math.cos(b) * L, cy + math.sin(b) * L)], fill=cols[i % len(cols)])
    im.paste(t, (x, y))
def star(x, y, r, col, a0=-1.571, n=5): d.polygon([(x + math.cos(a0 + i * math.pi / n) * (r if i % 2 == 0 else r * .42), y + math.sin(a0 + i * math.pi / n) * (r if i % 2 == 0 else r * .42)) for i in range(2 * n)], fill=col)
ART = dict(carnival=(0, 0, 2048, 360), tickets=(0, 360, 900, 240), games=(900, 360, 700, 240), prizes=(1600, 360, 448, 240), maze=(0, 600, 1400, 260), popcorn=(1400, 600, 648, 260), wonders=(0, 860, 1200, 300), rings=(1200, 860, 848, 300),
           sun=(0, 1160, 640, 640), dia=(640, 1160, 640, 640), scroll=(1280, 1160, 768, 320), moon=(1280, 1480, 768, 320), frieze=(0, 1800, 2048, 248))
def bg(n, col): x, y, w, h = ART[n]; d.rectangle((x, y, x + w, y + h), fill=col); return ART[n]
b = bg('dia', CREAM)
for i in range(-1, 6):
    for j in range(-1, 5): x, y = 640 + i * 128, 1160 + j * 214; d.polygon([(x + 64, y), (x + 128, y + 107), (x + 64, y + 214), (x, y + 107)], fill=[RED, TEAL, DARK][(i + j * 2) % 3]); 
for i in range(6):
    for j in range(7): d.ellipse((640 + i * 128 - 9 + (j % 2) * 64, 1160 + j * 107 - 9, 640 + i * 128 + 9 + (j % 2) * 64, 1160 + j * 107 + 9), fill=GOLD)
b = bg('carnival', RED); border(b, GOLD, 14, 18); text(b, 'CARNIVAL', CREAM); [star(k, 180, 62, GOLD) for k in (150, 1898)]
b = bg('tickets', CREAM); border(b, RED, 10); text(b, 'TICKETS', RED, (70, 58, 44))
b = bg('games', TEAL); border(b, CREAM, 8); text(b, 'GAMES', CREAM)
b = bg('prizes', RED); border(b, CREAM, 7, 12); text(b, 'PRIZES', CREAM, fill=.8)
b = bg('maze', BLUE); border(b, GOLD, 10); text(b, 'MIRROR MAZE', CREAM, face='S')
b = bg('popcorn', CREAM); [d.rectangle((x, b[1], x + 40, b[1] + b[3]), fill=RED) for x in range(1400, 2048, 81)]; d.rounded_rectangle((1440, 660, 2008, 800), 30, fill=CREAM, outline=GOLD, width=8); text((1440, 655, 568, 150), 'POPCORN', RED, (70, 58, 44))
b = bg('wonders', TEAL); border(b, GOLD, 12); text((190, 860, 820, 300), 'WONDERS', GOLD); [scroll(x, 1010, 92, a, s, CREAM, 17) for x, a, s in ((128, 0, -1), (1072, 3.14, 1))]
b = bg('rings', GOLD); border(b, RED, 10); text(b, 'RING TOSS', RED, (60, 40, 24))
b = ART['sun']; rays(b, 320, 700, 44, [RED, CREAM]); d.ellipse((150, 1690, 490, 2030), fill=GOLD); d.arc((130, 1670, 510, 2050), 180, 360, fill=DARK, width=8)
b = bg('scroll', CREAM); border(b, RED, 9, 10)
for s in (-1, 1):
    X = 1664 + s * 215; scroll(X, 1340, 92, 0 if s < 0 else 3.14, -s, RED, 22); scroll(X + s * 70, 1262, 50, 1.5, s, TEAL, 14); [leaf(X - s * 40 + q * 22 * s, 1400 - q * 34, -1.57 + s * (.3 + q * .3), 74, TEAL) for q in range(4)]
d.ellipse((1560, 1210, 1768, 1430), fill=BLUE, outline=GOLD, width=16); star(1664, 1320, 70, CREAM, n=8)
b = bg('moon', BLUE); d.ellipse((1560, 1530, 1770, 1740), fill=CREAM); d.ellipse((1610, 1515, 1800, 1705), fill=BLUE); [star(1300 + rn.uniform(0, 720), 1500 + rn.uniform(0, 210), rn.uniform(9, 24), GOLD) for _ in range(34)]
d.polygon([(1280, 1800), (1280, 1755)] + [(1280 + i * 48, 1752 - abs(math.sin(i * 1.3)) * 42) for i in range(17)] + [(2048, 1800)], fill=TEAL); border(b, GOLD, 9, 10)
b = bg('frieze', RED); d.rectangle((0, 1800, S, 1826), fill=GOLD); d.rectangle((0, 2020, S, S), fill=GOLD)
for i in range(16): x = i * 128 + 64; d.pieslice((x - 60, 1770, x + 60, 1936), 0, 180, fill=CREAM); d.pieslice((x - 40, 1776, x + 40, 1902), 0, 180, fill=TEAL); star(x, 1970, 30, GOLD)
col = np.asarray(im, 'f') / 255
# old boards below, paint that dried, cracked and came off
wood = photo('assets/mat/wood_d.webp', 512); wood = np.rot90(wood).copy(); pt = photo('assets/mat/paint_d.webp', 512); lum = lambda a: a.mean(2)
f1, f2 = fbm(11), fbm(40); plank = np.ones((S, S), 'f')
for n, (x, y, w, h) in ART.items():
    k = max(1, round(h / 105)); 
    for i in range(k): Y = y + round(i * h / k); plank[max(0, Y - 2):Y + 3, x:x + w] *= .25; plank[Y + 3:Y + 9, x:x + w] *= .72; plank[Y:y + round((i + 1) * h / k), x:x + w] *= rn.uniform(.82, 1.05)
    yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / 60.; f1[y:y + h, x:x + w] += np.clip(1 - e, 0, 1) * .17 + (yy / h) ** 3 * .1
crack = np.asarray(Image.fromarray(np.random.default_rng(3).integers(0, 255, (128, 512), 'u1')).resize((S, S), Image.BICUBIC), 'f') / 255
off = np.clip((f1 * .62 + crack * .2 + (1 - lum(wood) / lum(wood).mean() * .5) * .34 - .67) * 14, 0, 1)      # 1 = bare wood
g = col.mean(2, keepdims=True); col = col * .86 + g * .14
paint = col * 1.18 * (.62 + .75 * (pt / pt.mean()) * .5) * (.74 + .5 * f2[..., None]); bare = wood / wood.mean() * np.array([.2, .165, .13])
a = paint * (1 - off[..., None]) + bare * off[..., None]; edge = np.clip(np.abs(np.gradient(off)[0]) + np.abs(np.gradient(off)[1]), 0, .5); a *= (1 - edge * .7)[..., None]
drip = np.asarray(Image.fromarray(np.random.default_rng(9).integers(0, 255, (5, 260), 'u1')).resize((S, S), Image.BICUBIC), 'f') / 255; a *= (1 - np.clip(drip - .55, 0, 1) * .85)[..., None]; a *= plank[..., None]
A = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1'))
hh = np.asarray(Image.fromarray(((1 - off) * 120 + lum(wood) / lum(wood).max() * 90 * (.35 + off * .65) + (plank > .5) * 45).clip(0, 255).astype('u1')).resize((1024, 1024), Image.LANCZOS), 'f') / 255
gy, gx = np.gradient(hh); N = np.dstack([-gx * 3.2, gy * 3.2, np.ones_like(gx)]); N /= np.linalg.norm(N, axis=2, keepdims=True); N = Image.fromarray(((N * .5 + .5) * 255).astype('u1'))
if '--art' in sys.argv: A.save(sys.argv[-1]); sys.exit()
quad = dict(mat='scan_c_paint', p=np.array([[-1, 0, 0], [1, 0, 0], [1, 1, 0], [-1, 1, 0]], float), n=np.tile([0., 0, 1], (4, 1)), uv=np.array([[0, .176], [1, .176], [1, 0], [0, 0]]), t=np.array([[0, 1, 2], [0, 2, 3]]), c=None, tex=env.webp(A, 80), nor=env.webp(N, 76))
env.glb('c_paint', [quad], 0, 'atlas of painted boards: use its material with the boxes ART in js/zones/carnival.js')

# ---------- scans, except the horse
import glob, shutil, tempfile
t = tempfile.mkdtemp(); [shutil.copy(f, t) for f in glob.glob(NPZ + '/*.npz') if 'horse' not in f]; env.scans(t); shutil.rmtree(t)

# ---------- carousel horse: the scanned statue without its base, tipped forward into a gallop, on a pole, with a saddle
z = np.load(NPZ + '/c_horse_raw.npz'); p = z['co'][:, [0, 2, 1]] * [1, 1, -1]; n = z['no'][:, [0, 2, 1]] * [1, 1, -1]; T = z['t'][z['mi'] == 0]; T = T[p[T][:, :, 1].min(1) > .0205]
raw = np.concatenate([p, n], 1)[T.ravel()]; _, ix, inv = np.unique(np.round(raw, 5), axis=0, return_index=True, return_inverse=True); p, n = raw[ix][:, :3], raw[ix][:, 3:]; T = inv.reshape(-1, 3)
a = .60; M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); Y = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)      # looks to -x before, to +z after
Q = Y @ M; p = p @ Q.T; n = n @ Q.T; k = 3.7 / np.ptp(p[:, 2]); p *= k; p -= [(p[:, 0].min() + p[:, 0].max()) / 2, p[:, 1].min(), (p[:, 2].min() + p[:, 2].max()) / 2]; 
H = p[:, 1].max(); shade = np.clip(.62 + .3 * p[:, 1] / H, 0, 1) * (1 - .3 * np.clip(-n[:, 1], 0, 1)); f = np.sin(p[:, 0] * 9) * np.sin(p[:, 1] * 7 + 2) * np.sin(p[:, 2] * 8 + 1); shade *= 1 - .16 * (f > .22)
c = shade[:, None] * np.array([.74, .66, .5]); hoof = p[:, 1] < .28; c[hoof] = np.array([.16, .12, .09])
print('horse', p.min(0).round(2), p.max(0).round(2))
top = lambda z0: p[(np.abs(p[:, 2] - z0) < .18) & (np.abs(p[:, 0] - np.median(p[:, 0])) < .3)][:, 1].max(); print('back', [(zz, round(float(top(zz)), 2)) for zz in np.arange(-1.4, 1.5, .2)])
parts = [dict(mat='paint', p=p, n=n, t=T, uv=p[:, [2, 1]] * .4, c=c)]
def shell(z0, dz, y0, y1, off, colr):      # skin of the horse between two planes, a little thicker, with straight edges
    v = p[T]; sel = ((np.abs(v[..., 2] - z0) < dz) & (v[..., 1] > y0) & (v[..., 1] < y1)).any(1); u, iv = np.unique(T[sel], return_inverse=True); q = p[u] + n[u] * off
    q[:, 2] = np.clip(q[:, 2], z0 - dz, z0 + dz); q[:, 1] = np.clip(q[:, 1], y0, y1 + off); parts.append(dict(mat='paint', p=q, n=n[u], t=iv.reshape(-1, 3), uv=None, c=np.tile(colr, (len(u), 1)) * shade[u][:, None]))
SZ = float(os.environ.get('SZ', -.12)); yb = top(SZ); X0 = float(np.median(p[np.abs(p[:, 2] - SZ) < .2][:, 0]))
shell(SZ, .5, yb - .6, 9, .03, np.array([.42, .09, .07])); shell(SZ + .04, .3, yb - .3, 9, .07, np.array([.40, .27, .10])); shell(SZ + .1, .06, 0, yb - .3, .035, np.array([.4, .27, .1]))
M_ = env.Mesh(); env.tube(M_, 'paint', [[X0, -2.2, SZ], [X0, 1.5, SZ], [X0, 5.2, SZ]], [.055] * 3, 8, rn, 0, (.42, .30, .12))
def ring(y0, r): env.tube(M_, 'paint', [[X0, y0 - .06, SZ], [X0, y0, SZ], [X0, y0 + .06, SZ]], [r * .7, r, r * .7], 8, rn, 0, (.42, .30, .12))
ring(yb + .12, .13); ring(yb + .9, .1); parts += M_.parts()
m = {}      # one part per material
for q in parts: m.setdefault(q['mat'], []).append(q)
out = []
for mat, L in m.items():
    o = 0; tt = []
    for q in L: tt.append(np.asarray(q['t']) + o); o += len(q['p'])
    out.append(dict(mat=mat, p=np.concatenate([q['p'] for q in L]) - [X0, 0, SZ], n=np.concatenate([q['n'] for q in L]), t=np.concatenate(tt), uv=None, c=np.concatenate([q['c'] for q in L])))
env.glb('c_horse', out, 0, 'carousel horse on its pole, looks to +z, lowest hoof at y = 0, pole from -2.2 to 5.2')
env.save_extra('carnival')
