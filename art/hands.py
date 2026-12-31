# Makes assets/env/hand_l.glb and hand_r.glb from the CC0 Blender Studio Human Base Meshes (Hand - Realistic).
# blender -b --factory-startup -P art/hands.py -- <human_base_meshes_bundle.blend> <out folder>
# Result (three.js axes, metres x 3.8): wrist at 0, fingers to -z. Left: palm down, thumb to +x. Right: palm to -x, thumb up.
import bpy, sys, numpy as np
from mathutils import Matrix, Vector, noise as N
src, out = sys.argv[-2:]; S = 3.8
with bpy.data.libraries.load(src) as (a, b): b.objects = ['Hand  - Realistic']
o = b.objects[0]; bpy.context.scene.collection.objects.link(o); me = o.data
fs = np.zeros(len(me.polygons), 'i4'); me.attributes['.sculpt_face_set'].data.foreach_get('value', fs)
for m in o.modifiers:
    if m.type == 'MULTIRES': m.levels = 1; print('LEVELS', m.total_levels)
V0 = np.array([v.co[:] for v in me.vertices]); P0 = [list(p.vertices) for p in me.polygons]
dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg).to_mesh()
V = np.array([v.co[:] for v in ev.vertices]); F = [list(p.vertices) for p in ev.polygons]; print('EVAL', len(V), len(F))
# --- segments and joints from the face sets
sets = {int(k): sorted({v for i in np.where(fs == k)[0] for v in P0[i]}) for k in np.unique(fs)}
palm = max(sets, key=lambda k: len(sets[k])); touch = {k: sum(bool(set(sets[k]) & set(sets[j])) for j in sets if j != k) for k in sets}; nail = max((k for k in sets if k != palm), key=lambda k: touch[k]); segs = {k: set(v) for k, v in sets.items() if k not in (palm, nail)}; nailV = V0[sets[nail]]; print('SETS', {k: (len(v), V0[list(v)].mean(0).round(3).tolist()) for k, v in sets.items()})
chains = []
for k in [k for k in segs if segs[k] & set(sets[palm])]:
    c, prev = [k], set(sets[palm]); joints = [V0[list(segs[k] & prev)].mean(0)]
    while True:
        nx = [j for j in segs if j not in c and segs[j] & segs[c[-1]] and not any(segs[j] & set(sets[palm]) for _ in [0])]
        if not nx: break
        joints.append(V0[list(segs[nx[0]] & segs[c[-1]])].mean(0)); c.append(nx[0])
    tipv = V0[list(segs[c[-1]])]; d = tipv - joints[-1]; tip = tipv[np.argmax((d ** 2).sum(1))]; chains.append((c, joints, tip))
chains.sort(key=lambda c: -c[1][0][0]); print('CHAINS', [(c[0], [j.round(3).tolist() for j in c[1]], c[2].round(3).tolist()) for c in chains])   # thumb first (+x), then index .. pinky
# palm side: fingers curl a little towards it
bow = np.mean([c[2][1] - c[1][0][1] for c in chains[1:]]) ; dors = np.mean([nailV[np.argsort(np.linalg.norm(nailV - V0[list(segs[c[0][-1]])].mean(0), axis=1))[:9]].mean(0)[1] - V0[list(segs[c[0][-1]])].mean(0)[1] for c in chains[1:]]); n = np.array([0, -np.sign(dors), 0.]); print('NAIL', nail, dors); print('PALM', n, bow)
def rot(p, c, ax, deg): R = np.array(Matrix.Rotation(np.radians(deg), 3, Vector(ax))); return (p - c) @ R.T + c
def pose(curl, thumb):
    W = V.copy()
    seg = np.full(len(V), -1); t = np.zeros((len(V), 3)); best = np.full(len(V), 9.)
    for fi, (c, J, tip) in enumerate(chains):   # nearest bone; the palm keeps what is behind the knuckle
        pts = J + [tip]
        for i in range(len(J)):
            a, b_ = pts[i], pts[i + 1]; u = np.clip(((V - a) @ (b_ - a)) / ((b_ - a) @ (b_ - a)), 0, 1); d = np.linalg.norm(V - a - u[:, None] * (b_ - a), axis=1); m = d < best; best[m] = d[m]; seg[m] = fi
    for fi, (c, J, tip) in enumerate(chains):
        pts = [np.array(p) for p in J + [tip]]; angs = thumb if fi == 0 else curl[fi - 1]; me_ = seg == fi; q = V[me_].copy(); d0 = [(pts[i + 1] - pts[i]) / np.linalg.norm(pts[i + 1] - pts[i]) for i in range(len(J))]
        rest = q.copy(); cur = [p.copy() for p in pts]
        for i, ang in enumerate(angs[:len(J)]):
            prevd = d0[i - 1] if i else (d0[0] if fi else d0[0]); mid = d0[i] + prevd; mid /= np.linalg.norm(mid); s = (rest - pts[i]) @ mid; w = np.clip(s / .014 + .5, 0, 1); w = w * w * (3 - 2 * w)
            if isinstance(ang, tuple): ax, dg_ = np.array(ang[0], 'f8'), ang[1]
            else: dcur = cur[i + 1] - cur[i]; ax = np.cross(dcur, n); dg_ = ang; ax /= np.linalg.norm(ax)
            r = rot(q, cur[i], ax, dg_); h = rot(q, cur[i], ax, dg_ * .5); q = np.where(w[:, None] < .5, q + (h - q) * w[:, None] * 2, h + (r - h) * (w[:, None] * 2 - 1))
            for j in range(i + 1, len(cur)): cur[j] = rot(cur[j], cur[i], ax, dg_)
        W[me_] = q
    return W, seg
def shade(W, F, seg):
    nv = np.zeros_like(W); nb = [set() for _ in W]
    for f in F:
        a, b_, c, d = (f + f[:1])[:4]; k = np.cross(W[c] - W[a], W[d] - W[b_]); 
        for v in f: nv[v] += k
        for x, y in zip(f, f[1:] + f[:1]): nb[x].add(y); nb[y].add(x)
    nv /= np.linalg.norm(nv, axis=1)[:, None] + 1e-12; cur = np.array([((W[list(s)].mean(0) - W[i]) @ nv[i]) / (np.linalg.norm(W[list(s)] - W[i], axis=1).mean() + 1e-9) for i, s in enumerate(nb)])
    for _ in range(2): cur = np.array([.5 * cur[i] + .5 * cur[list(s)].mean() for i, s in enumerate(nb)])
    base = np.array([.80, .56, .43]); red = np.array([.74, .40, .31]); C = np.tile(base, (len(W), 1))
    for fi, (c, J, tip) in enumerate(chains):
        for j, p in enumerate(J + [tip]):
            w = np.exp(-(np.linalg.norm(V - p, axis=1) / .011) ** 2) * (.55 if j < 3 else .4); C += (red - C) * w[:, None]
    dn = np.min(np.linalg.norm(V[:, None] - nailV[None], axis=2), axis=1); C += (np.array([.88, .66, .55]) - C) * (np.clip(1 - dn / .003, 0, 1) * .7)[:, None]
    C *= np.clip(1 - 2.6 * np.clip(cur, 0, 1), .35, 1)[:, None]; C *= np.array([1 + .13 * N.noise(Vector(v * 60)) + .08 * N.noise(Vector(v * 190)) for v in V])[:, None]; return np.clip(C, 0, 1)
def sleeve(end, el, seed, c0=(.27, .27, .2)):   # wrinkled jacket sleeve from beyond the wrist to the elbow, thick cuff
    vs, fc, col = [], [], []; n_, m_ = 40, 30; d = el - end; L = np.linalg.norm(d); d /= L; u = np.cross(d, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(d, u)
    prof = [(-.0, .036), (-.004, .042), (.002, .0455), (.03, .046), (.034, .0425)] + [(.036 + (L - .036) * (i / m_) ** 1.1, .0425 + .017 * (i / m_)) for i in range(1, m_ + 1)]
    prof = [(.03, .034)] + prof
    for i, (s, r) in enumerate(prof):
        for j in range(n_):
            a = j / n_ * 2 * np.pi; k = 0 if i < 6 else min(1, (i - 5) / 4); q = np.array([np.cos(a), np.sin(a), 0]); sag = s + .012 * np.sin(a + seed) * k
            f = N.noise(Vector((q[0] * 1.3 + seed, q[1] * 1.3, sag * 62))) * .0075 + N.noise(Vector((q[0] * 2.4, q[1] * 2.4 + seed, sag * 120))) * .003; rr = r * (1 + .06 * np.cos(2 * a)) + f * k + (N.noise(Vector((q[0] * 3, q[1] * 3, s * 60 + seed))) * .0012)
            vs.append(end + d * s + (u * q[0] + w * q[1]) * rr); sh = np.clip(.8 + f * 55 * k, .35, 1.15) * (.25 if i == 0 else .6 if i in (1, 5) else 1) * (1 + .18 * N.noise(Vector((q[0] * 2, q[1] * 2, s * 25 + seed)))); wear = 1.35 if i in (2, 3) else 1; col.append(np.array(c0) * sh * wear)
    for i in range(len(prof) - 1):
        for j in range(n_): a, b_ = i * n_ + j, i * n_ + (j + 1) % n_; fc.append([a, b_, b_ + n_, a + n_])
    return np.array(vs), fc, np.clip(np.array(col), 0, 1)
wrist = np.array([V0[sets[palm]][:, 0].mean() * 0 + 0, 0, .035]); ring = V[V[:, 2] > .02]; wrist = np.array([ring[:, 0].mean(), ring[:, 1].mean(), .03]); print('WRIST', wrist)
def make(name, W, seg, mapf, elbow, seed, keep=3000):
    C = shade(W, F, seg); T = mapf(W - wrist) * S; end = mapf(np.array([[0, 0, .012]]))[0]; sv, sf, sc = sleeve(end, np.array(elbow), seed); sv = sv * S
    flip = np.linalg.det(mapf(np.eye(3))) < 0
    obs = []
    for vv, ff, cc, mat, k in ((T, [f[::-1] for f in F] if flip else F, C, 'skin', keep), (sv, sf, sc, 'cloth', 0)):
        bv = np.stack([vv[:, 0], -vv[:, 2], vv[:, 1]], 1); m = bpy.data.meshes.new(mat); m.from_pydata(bv.tolist(), [], ff); a = m.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[cc, np.ones(len(cc))].ravel().astype('f4'))
        m.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat)); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); ob = bpy.data.objects.new(name + '_' + mat, m); bpy.context.scene.collection.objects.link(ob); obs.append(ob)
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
        tris = sum(len(p.vertices) - 2 for p in m.polygons)
        if k and tris > k: d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = k / tris; bpy.ops.object.modifier_apply(modifier='d')
        print(name, mat, sum(len(p.vertices) - 2 for p in ob.data.polygons), np.array([v.co[:] for v in ob.data.vertices]).min(0).round(2), np.array([v.co[:] for v in ob.data.vertices]).max(0).round(2))
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in obs]
    bpy.ops.export_scene.gltf(filepath=out + '/' + name + '.glb', use_selection=True, export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_materials='EXPORT', export_animations=False)
sg = n[1]   # palm normal sign in the source
# source: fingers -z, thumb +x, palm sg*y  ->  left: fingers -z, palm -y, thumb +x ; right: fingers -z, palm -x, thumb +y
L_ = lambda p: np.stack([p[:, 0], -sg * p[:, 1], p[:, 2]], 1); R_ = lambda p: np.stack([-sg * p[:, 1], p[:, 0], p[:, 2]], 1)
W, seg = pose([(62, 88, 52), (66, 90, 54), (70, 90, 55), (74, 88, 52)], [12, 32, 38]); make('hand_l', W, seg, L_, (-.10, -.17, .27), 1.7)
W, seg = pose([(20, 26, 20), (30, 48, 34), (34, 52, 36), (38, 54, 36)], [24, 12, 10]); make('hand_r', W, seg, R_, (.11, -.17, .25), 5.1)
