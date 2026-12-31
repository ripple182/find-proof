"""Models of the Abandoned Waste Factory (assets/env/f_*.glb).
1) python art/env_factory.py prep     recoloured copies of three Poly Haven models (own warning sign, dull yellow and green paint, rust)
2) ENV_LIST=art/env_list_factory.py blender -b --factory-startup -P art/env_scan.py -- ../find-proof-art/npz-factory 0   (and 1)
3) python art/env_factory.py ../find-proof-art/npz-factory"""
import sys, os, shutil, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import env
from PIL import Image, ImageDraw, ImageFilter, ImageFont
rn = np.random.default_rng(12); MOD = env.ART + 'model/'
def noise(w, h, n, oct=4):
    a = np.zeros((h, w), 'f'); k = 1; s = 0
    for _ in range(oct): a += np.array(Image.fromarray(rn.integers(0, 255, (n, n), 'u1')).resize((w, h), Image.BICUBIC)).astype('f') / 255 * k; s += k; k *= .55; n *= 2
    return a / s
def trefoil(d, x, y, R, col, a0=90):
    """three blades and a dot: the old plain sign"""
    for k in range(3): a = a0 + 60 + k * 120; d.pieslice([x - R, y - R, x + R, y + R], a - 30, a + 30, fill=col)
    return lambda bg: (d.ellipse([x - R * .3, y - R * .3, x + R * .3, y + R * .3], fill=bg), d.ellipse([x - R * .2, y - R * .2, x + R * .2, y + R * .2], fill=col))
def copy(src, dst):
    d = MOD + dst; shutil.rmtree(d, ignore_errors=True); shutil.copytree(MOD + src, d); os.rename(f'{d}/{src}.gltf', f'{d}/{dst}.gltf'); return d + '/textures/'
def rust_over(a, amount, n=9):
    h, w = a.shape[:2]; r = np.array(Image.open(env.H + '/../assets/mat/metal_d.webp').convert('RGB').resize((w, h))).astype('f'); r = r / r.mean() * np.array([84, 58, 42]); m = np.clip((noise(w, h, n, 6) - (1 - amount)) * 9, 0, 1)[..., None]
    return a * (1 - m) + r * m
def prep():
    t = copy('Barrel_01', 'f_drum_src') + 'Barrel_01_explosive_diff_1k.jpg'; im = Image.open(t).convert('RGB'); a = np.array(im).astype('f'); W = a.shape[0]; k = W / 500
    red = np.clip((a[..., 0] - np.maximum(a[..., 1], a[..., 2]) - 40) / 60, 0, 1)[..., None]; L = (a[..., :1] / 165) ** .8; yel = L * np.array([142, 116, 58]); a = a * (1 - red) + yel * red
    for y0 in (66, 296):   # own sign on the place of the old one
        S = int(70 * k); s = Image.new('RGBA', (S * 2, S * 2)); d = ImageDraw.Draw(s); P = [(S + S * .62 * math.cos(math.radians(q)), S * 1.08 + S * .62 * math.sin(math.radians(q))) for q in (-90, 30, 150)]
        d.polygon(P, fill=(22, 20, 17, 255)); Q = [(S + (x - S) * .84, S * 1.08 + (y - S * 1.08) * .84) for x, y in P]; d.polygon(Q, fill=(158, 130, 52, 255)); trefoil(d, S, S * 1.08, S * .25, (22, 20, 17, 255))((158, 130, 52, 255)); s = s.rotate(-90, Image.BICUBIC); s = np.array(s.resize((S, S), Image.LANCZOS)).astype('f')
        x, y = int(124 * k) - S // 2, int(y0 * k) - S // 2; m = s[..., 3:] / 255 * np.clip((noise(S, S, 10) - .3) * 6, .25, 1)[..., None]; sub = a[y:y + S, x:x + S]; pad = Image.fromarray(np.uint8(np.ones((S, S)) * 0)); dd = ImageDraw.Draw(pad); dd.rectangle([S * .12, S * .08, S * .9, S * .92], fill=255); cl = np.array(pad.filter(ImageFilter.GaussianBlur(3))).astype('f')[..., None] / 255; sub[:] = sub * (1 - cl) + a[y:y + S, x + S:x + S * 2] * cl; sub[:] = sub * (1 - m) + s[..., :3] * m
    Image.fromarray(np.uint8(np.clip(rust_over(a, .47), 0, 255))).save(t, quality=92)
    t = copy('barrel_03', 'f_drum_b_src') + 'barrel_03_diff_1k.jpg'; a = np.array(Image.open(t).convert('RGB')).astype('f'); blue = np.clip((a[..., 2] - a[..., 0] - 15) / 40, 0, 1)[..., None]; a = a * (1 - blue) + (a.mean(2, keepdims=True) / 92) * np.array([72, 80, 62]) * blue; Image.fromarray(np.uint8(np.clip(rust_over(a, .56, 7), 0, 255))).save(t, quality=92)
    t = copy('utility_box_01', 'f_box_src') + 'utility_box_01_diff_1k.jpg'; a = np.array(Image.open(t).convert('RGB')).astype('f'); blue = np.clip((a[..., 2] - a[..., 0] - 12) / 30, 0, 1)[..., None]; a = a * (1 - blue) + (a.mean(2, keepdims=True) / 120) * np.array([98, 106, 84]) * blue; Image.fromarray(np.uint8(np.clip(rust_over(a, .42, 6), 0, 255))).save(t, quality=92)
def font(s):
    for f in ('bahnschrift.ttf', 'arialbd.ttf'):
        try:
            F = ImageFont.truetype('C:/Windows/Fonts/' + f, s)
            if f[0] == 'b': F.set_variation_by_axes([700, 75])
            return F
        except OSError: pass
def plate(w, h, draw, bg):
    """old enamel sign: scratches, faded paint, rust from the holes and the rim"""
    im = Image.new('RGB', (w, h), bg); draw(ImageDraw.Draw(im)); im = im.filter(ImageFilter.GaussianBlur(.6)); a = np.array(im).astype('f'); n = noise(w, h, 7, 5)[..., None]; a = a * (.62 + .5 * n); y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 30.
    m = np.clip((noise(w, h, 9, 6) + .28 * np.exp(-e * 1.6) - .60) * 10, 0, 1)
    for hx, hy in ((.07, .1), (.93, .1), (.07, .9), (.93, .9)): r = np.hypot(x - hx * w, y - hy * h); m = np.maximum(m, np.clip(1.5 - r / 7, 0, 1)); run = np.clip(1 - np.abs(x - hx * w) / (5 + noise(w, h, 20)[0] * 9), 0, 1) * (y > hy * h) * np.clip(1 - (y - hy * h) / (h * .4), 0, 1); m = np.maximum(m, run * .7)
    m = m[..., None]; r = np.array([78, 50, 34]) * (.5 + noise(w, h, 40, 3)[..., None]); return Image.fromarray(np.uint8(np.clip((a * (1 - m) + r * m) * .82, 0, 255)))
def sign(name, W, H, im, doc):
    """bent plate, front +z, centre at the origin"""
    N = 6; P = []; U = []; C = []; T = []
    for z, s in ((.035, 1), (0., -1)):
        o = len(P)
        for j in range(N + 1):
            for i in range(N + 1):
                u, v = i / N, j / N; b = .10 * max(0, u + v - 1.55) ** 1.0 * 1.6 + .02 * math.sin(u * 5 + v * 3); P.append([(u - .5) * W, (v - .5) * H, z + b]); U.append([u, 1 - v] if s > 0 else [.03, .5]); C.append([1, 1, 1] if s > 0 else [.45, .4, .36])
        for j in range(N):
            for i in range(N): q = o + j * (N + 1) + i; t = [[q, q + 1, q + N + 1], [q + 1, q + N + 2, q + N + 1]]; T += t if s > 0 else [x[::-1] for x in t]
    P = np.array(P); T = np.array(T); n = np.zeros_like(P); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for j in range(3): np.add.at(n, T[:, j], f)
    env.glb(name, [dict(mat='scan_sign', p=P, n=n, t=T, uv=np.array(U, float), c=np.array(C), tex=env.webp(im, 84), rough=.8)], 0, doc)
def flat(name, W, H, im, doc, y0=0.):
    """one card with holes in the picture, both sides"""
    P = np.array([[-W / 2, y0, 0], [W / 2, y0, 0], [W / 2, y0 + H, 0], [-W / 2, y0 + H, 0]] * 2, float); n = np.array([[0, 0, 1]] * 4 + [[0, 0, -1]] * 4, float); uv = np.array([[0, 1], [1, 1], [1, 0], [0, 0]] * 2, float); T = np.array([[0, 1, 2], [0, 2, 3], [6, 5, 4], [7, 6, 4]])
    env.glb(name, [dict(mat='scan_card', p=P, n=n, t=T, uv=uv, c=np.ones((8, 3)), tex=env.webp(im, 86), cut=True, rough=.85)], 0, doc)
def own():
    K = (24, 22, 19); Y = (168, 138, 58); Wt = (176, 170, 152); R = (128, 42, 32)
    def tx(d, s, x, y, size, col): d.text((x, y), s, font=font(size), fill=col, anchor='mm')
    def a(d): d.rectangle([14, 14, 370, 498], outline=K, width=8); trefoil(d, 192, 190, 128, K)(Y); tx(d, 'KEEP OUT', 192, 410, 84, K)
    sign('f_sign_a', 1.35, 1.8, plate(384, 512, a, Y), 'yellow plate: trefoil, KEEP OUT; centre at the origin, front +z')
    def b(d): d.rectangle([0, 0, 512, 150], fill=R); tx(d, 'DANGER', 256, 78, 130, Wt); tx(d, 'WASTE STORAGE', 256, 218, 72, K); tx(d, 'NO ENTRY', 256, 310, 72, K)
    sign('f_sign_b', 2.2, 1.65, plate(512, 384, b, Wt), 'white plate: DANGER, WASTE STORAGE, NO ENTRY; centre at the origin, front +z')
    def c(d): d.rectangle([12, 12, 756, 244], outline=Wt, width=6); tx(d, 'WASTE PLANT', 384, 92, 118, Wt); tx(d, 'ALL VISITORS STOP AT THE GATE', 384, 196, 52, Wt)
    sign('f_sign_c', 6.0, 2.0, plate(768, 256, c, (52, 62, 50)), 'big green board of the gate; centre at the origin, front +z')
    # painted letters on walls, half gone
    def worn(w, h, draw, col):
        m = Image.new('L', (w, h)); draw(ImageDraw.Draw(m)); al = np.array(m.filter(ImageFilter.GaussianBlur(1))).astype('f') / 255 * np.clip((noise(w, h, 8, 6) - .36) * 6, 0, 1); rgb = np.ones((h, w, 3)) * col * (.7 + .5 * noise(w, h, 20)[..., None]); return Image.fromarray(np.uint8(np.clip(np.concatenate([rgb, al[..., None] * 255], 2), 0, 255)))
    flat('f_paint_hall', 9, 3, worn(768, 256, lambda d: d.text((384, 128), 'HALL 2', font=font(250), fill=255, anchor='mm'), (120, 112, 90)), 'worn painted letters HALL 2, 9 wide; 0.03 in front of a wall')
    flat('f_paint_mark', 4.4, 4.4, worn(384, 384, lambda d: trefoil(d, 192, 192, 185, 255)(0), (118, 96, 40)), 'worn painted trefoil, 4.4 wide')
    # chain-link: the wires thicken with distance on purpose, so the net does not vanish in the small mip levels
    def net(torn):
        S = 512; im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); c = S / 21
        for i in range(-22, 44): d.line([(i * c, 0), (i * c + S, S)], fill=255, width=3); d.line([(i * c, S), (i * c + S, 0)], fill=230, width=2)
        a_ = np.array(im.filter(ImageFilter.GaussianBlur(.7))).astype('f'); y, x = np.mgrid[0:S, 0:S]; a_ = np.maximum(a_, 40)
        if torn: hole = np.hypot((x - 330) / 1.0, (y - 400) / 1.35) + 40 * noise(S, S, 12, 2) - 20; a_[hole < 130] = 0; edge = (hole > 130) & (hole < 136); a_[edge] = a_[edge] * .8
        n = noise(S, S, 6, 5)[..., None]; r = np.clip((n - .5) * 6, 0, 1); rgb = (np.array([84, 85, 80]) * (1 - r) + np.array([66, 46, 34]) * r) * (.6 + .5 * noise(S, S, 60, 2)[..., None]); return Image.fromarray(np.uint8(np.clip(np.concatenate([rgb, a_[..., None]], 2), 0, 255)))
    flat('f_net', 4.9, 4.0, net(0), 'chain-link net 4.9 wide, 4 high, no posts: set every 5', .08); flat('f_net_torn', 4.9, 4.0, net(1), 'same net with a big hole', .08)
if __name__ == '__main__':
    if sys.argv[1] == 'prep': prep()
    else: env.scans(sys.argv[1]); own(); env.save_extra('factory')
