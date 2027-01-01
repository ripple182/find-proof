"""Models of The Rooms Below (assets/env/r_*.glb), all from Poly Haven (CC0).
1) python art/env_rooms.py prep     recoloured copies: dark varnish on the chair, dusty rose sofa, a clock without numbers or hands
2) ENV_LIST=art/env_list_rooms.py blender -b --factory-startup -P art/env_scan.py -- ../find-proof-art/npz-rooms 0   (and 1)
3) python art/env_rooms.py ../find-proof-art/npz-rooms"""
import sys, os, shutil, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import env
from PIL import Image, ImageFilter
rn = np.random.default_rng(55); MOD = env.ART + 'model/'
def noise(w, h, n, oct=4):
    a = np.zeros((h, w), 'f'); k = 1; s = 0
    for _ in range(oct): a += np.array(Image.fromarray(rn.integers(0, 255, (n, n), 'u1')).resize((w, h), Image.BICUBIC)).astype('f') / 255 * k; s += k; k *= .55; n *= 2
    return a / s
def copy(src, dst):
    d = MOD + dst; shutil.rmtree(d, ignore_errors=True); shutil.copytree(MOD + src, d); os.rename(f'{d}/{src}.gltf', f'{d}/{dst}.gltf'); return f'{d}/textures/{src}_diff_1k.jpg'
def edit(p, f): a = np.array(Image.open(p).convert('RGB')).astype('f'); Image.fromarray(np.uint8(np.clip(f(a), 0, 255))).save(p, quality=92)
def prep():
    def chair(a): L = a.mean(2, keepdims=True) / 150; n = noise(a.shape[1], a.shape[0], 12)[..., None]; return (L ** 1.2) * np.array([92, 62, 42]) * (.6 + .8 * n)
    edit(copy('painted_wooden_chair_02', 'r_chair_src'), chair)
    def sofa(a): g = a.mean(2, keepdims=True); pale = np.clip((g - 95) / 45, 0, 1); n = noise(a.shape[1], a.shape[0], 7, 5)[..., None]; return a * (1 - pale) * .8 + pale * (g / 190) * np.array([134, 96, 88]) * (.55 + .8 * n)
    edit(copy('Sofa_01', 'r_sofa_src'), sofa)
    def clock(a):   # plain old enamel over the ring of numbers and over the moon scale
        h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w] / h; r = np.hypot(x - .2843, y - .3586); m = np.clip((r - .0455) * 400, 0, 1) * np.clip((.0815 - r) * 400, 0, 1); q = np.hypot(x - .2843, y - .275); m = np.maximum(m, np.clip((q - .035) * 300, 0, 1) * np.clip((.074 - q) * 300, 0, 1) * (y < .281))[..., None]; n = noise(w, h, 14, 5)[..., None]; return a * (1 - m) + np.array([104, 96, 76]) * (.5 + .7 * n) * m
    edit(copy('vintage_grandfather_clock_01', 'r_clock_src'), clock)
if __name__ == '__main__':
    if sys.argv[1] == 'prep': prep()
    else: env.scans(sys.argv[1]); env.save_extra('rooms')
