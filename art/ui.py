"""Makes the menu textures in assets/ui/ from Poly Haven photos (CC0): python art/ui.py
Sources: misty_pines (HDRI, tonemapped jpg), brown_leather, dark_wooden_planks, leather_white, green_metal_rust."""
import os, urllib.request
import numpy as np
from PIL import Image
from fetch import fetch, OUT
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__)); UI = os.path.join(HERE, '..', 'assets', 'ui'); os.makedirs(UI, exist_ok=True)
rng = np.random.default_rng(5)
def tex(id, n=512): fetch('tex', id); return np.asarray(Image.open(f'{OUT}/tex/{id}/diff.jpg').convert('RGB').resize((n, n), Image.LANCZOS), np.float32) / 255
def save(a, name, q=78): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f'{UI}/{name}.webp', quality=q, method=6)
def cloud(n, k, seed):   # noise that tiles: a band of low frequencies
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; d = np.hypot(*np.meshgrid(f, f)); s = np.fft.fft2(r.normal(size=(n, n))) * np.exp(-(d / k) ** 2)
    a = np.fft.ifft2(s).real; return (a - a.mean()) / a.std()
lum = lambda a: a @ np.array([.3, .59, .11], np.float32)
def grade(a, dark, light, gain=1.0):   # photo detail between two colours
    l = lum(a); l = np.clip((l - np.percentile(l, 1)) / (np.percentile(l, 99) - np.percentile(l, 1)), 0, 1)[..., None] ** gain
    return np.array(dark) * (1 - l) + np.array(light) * l

# paper: grain of a photo, fibres, damp stains and foxing
g = lum(tex('leather_white')); g = (g - g.mean()) / g.std(); n = 512
p = np.array([.80, .735, .60]) * (1 + .018 * g + .035 * cloud(n, 4, 1) + .02 * cloud(n, 60, 2))[..., None]
st = np.clip(cloud(n, 5, 3) - .9, 0, 1)[..., None]; p *= 1 - st * np.array([.035, .06, .1])
fox = np.clip(cloud(n, 34, 4) - 2.5, 0, 1)[..., None]; p *= 1 - fox * np.array([.2, .34, .5]); save(p, 'paper')
save(tex('brown_leather') * np.array([.55, .5, .47]) * (1 + .05 * cloud(n, 5, 6))[..., None], 'leather')
save(tex('dark_wooden_planks') * np.array([.56, .47, .39]), 'wood')
save(grade(tex('green_metal_rust'), (.20, .13, .05), (.66, .52, .28), 1.1) * (1 + .1 * cloud(n, 6, 8))[..., None], 'brass')
a = np.full((160, 160, 4), 0, np.uint8); v = rng.normal(size=(160, 160)); a[..., :3] = (v > 0)[..., None] * 255; a[..., 3] = np.clip(np.abs(v) * 26, 0, 90); Image.fromarray(a).save(f'{UI}/grain.webp', quality=30)

# title: a flat view cut out of the misty pines panorama, graded to night
src = f'{OUT}/hdri/misty_pines.jpg'
if not os.path.exists(src):
    os.makedirs(os.path.dirname(src), exist_ok=True); open(src, 'wb').write(urllib.request.urlopen(urllib.request.Request('https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/misty_pines.jpg', headers={'User-Agent': 'Mozilla/5.0'})).read())
pan = np.asarray(Image.open(src).convert('RGB').resize((6144, 3072), Image.LANCZOS)); W, H, yaw, pitch, fov = 1600, 1000, -.62, .13, 1.25
x, y = np.meshgrid((np.arange(W) + .5 - W / 2), (H / 2 - np.arange(H) - .5)); z = np.full_like(x, W / 2 / np.tan(fov / 2)); c, s = np.cos(pitch), np.sin(pitch); y, z = y * c + z * s, z * c - y * s
lon = np.arctan2(x, z) + yaw; lat = np.arctan2(y, np.hypot(x, z)); u = ((lon / (2 * np.pi) + .5) % 1 * 6144).astype(int) % 6144; w = np.clip((.5 - lat / np.pi) * 3072, 0, 3071).astype(int)
im = Image.fromarray(pan[w, u])
a = np.asarray(im, np.float32) / 255; l = lum(a)[..., None]; a = l * .82 + a * .18; a = a ** 1.9
yy, xx = np.mgrid[0:H, 0:W]; glow = np.exp(-(((xx - 900) / 620) ** 2 + ((yy - 430) / 340) ** 2))[..., None]
a = a * np.array([.40, .53, .60]) * (.22 + .95 * glow); a *= np.clip(1.15 - (yy / H) ** 3, 0, 1)[..., None]; a += np.array([.012, .017, .02]) + rng.normal(size=(H, W, 1)) * .006
save(a, 'title', 72)
for f in sorted(os.listdir(UI)): print(f, os.path.getsize(f'{UI}/{f}') // 1024, 'KB')
