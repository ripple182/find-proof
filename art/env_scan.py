"""Blender part of art/env.py: loads Poly Haven models, reduces them, dumps arrays for env.py.
blender -b --factory-startup -P art/env_scan.py -- <out dir> <part 0|1>      ENV_LIST=art/env_list_x.py takes another list"""
import bpy, sys, os, random, numpy as np, json
from mathutils import Matrix
out, part = sys.argv[-2], int(sys.argv[-1]); H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, '..', '..', 'find-proof-art', 'model')
exec(open(os.environ.get('ENV_LIST') or os.path.join(H, 'env_list.py')).read())
for i, (name, model, nodes, scale, tris, opt) in enumerate(SCANS):
    if i % 2 != part: continue
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(f'{SRC}/{model}/{model}.gltf'))
        obs = [o for o in bpy.data.objects if o.type == 'MESH' and (not nodes or any(o.name.startswith(n) for n in nodes))]
        if not obs: print('NONE', name, [o.name for o in bpy.data.objects]); continue
        random.seed(name); k = 0
        for o in obs:
            o.data = o.data.copy(); M = o.matrix_world.copy(); o.parent = None
            if opt.get('ring') and len(obs) > 1:   # loose set: put the pieces side by side in a clump
                M.translation = (0, 0, M.translation.z * 0); a = k * 2.4; r = opt['ring'] * (k ** .5); k += 1
                M = Matrix.Translation((r * np.cos(a), r * np.sin(a), 0)) @ Matrix.Rotation(random.random() * 6.28, 4, 'Z') @ M
            elif opt.get('center'): M.translation = (0, 0, 0)
            o.matrix_world = M
        for o in bpy.data.objects: o.select_set(o in obs)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if len(obs) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; me = o.data
        n0 = sum(len(p.vertices) - 2 for p in me.polygons)
        if n0 > tris:
            if not opt.get('leafy'):
                bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
            m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n0; m.use_collapse_triangulate = True
        else: o.modifiers.new('t', 'TRIANGULATE')
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
        L = len(me.loops); vi = np.empty(L, 'i'); me.loops.foreach_get('vertex_index', vi)
        co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]
        no = np.empty(L * 3, 'f'); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
        uv = np.empty(L * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        T = len(me.loop_triangles); t = np.empty(T * 3, 'i'); me.loop_triangles.foreach_get('loops', t); mi = np.empty(T, 'i'); me.loop_triangles.foreach_get('material_index', mi)
        mats = []
        for m in o.data.materials:
            d = {}
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image: d[bpy.path.basename(n.image.filepath) or n.image.name] = 1
            mats.append([m.name, list(d)])
        np.savez(f'{out}/{name}.npz', co=co, no=no, uv=uv, t=t.reshape(-1, 3), mi=mi, meta=json.dumps(dict(model=model, mats=mats, scale=scale, opt=opt)))
        print('OK', name, n0, T, co.max(0) - co.min(0))
    except Exception as e: print('FAIL', name, repr(e))
