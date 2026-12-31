"""Downloads CC0 sources from Poly Haven into ../find-proof-art (not in git). Cached.
python art/fetch.py tex forest_ground_04 1k     -> tex/<id>/{diff,nor,arm or rough/ao,disp}.jpg
python art/fetch.py model root_cluster_01 1k    -> model/<id>/<id>.gltf (+ bin, textures)
python art/fetch.py hdri dikhololo_night 1k     -> hdri/<id>.hdr
python art/fetch.py list textures bark          -> ids whose name, tags or categories match"""
import json, os, sys, urllib.request
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'find-proof-art'))
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
def save(u, p):
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True); b = get(u); open(p + '.part', 'wb').write(b); os.replace(p + '.part', p)
    return p
def fetch(kind, id, res='1k'):
    f = json.loads(get('https://api.polyhaven.com/files/' + id))
    if kind == 'hdri': return save(f['hdri'][res]['hdr']['url'], f'{OUT}/hdri/{id}.hdr')
    if kind == 'tex':
        names = {'Diffuse': 'diff', 'diffuse': 'diff', 'col': 'diff', 'nor_gl': 'nor', 'arm': 'arm', 'Rough': 'rough', 'AO': 'ao', 'Displacement': 'disp', 'Translucent': 'trans', 'Mask': 'mask', 'Alpha': 'alpha'}
        for k, n in names.items():
            if k in f and res in f[k]:
                q = f[k][res].get('jpg') or f[k][res].get('png'); save(q['url'], f'{OUT}/tex/{id}/{n}.' + q['url'].rsplit('.', 1)[1])
        return f'{OUT}/tex/{id}'
    g = f['gltf'][res]['gltf']; d = f'{OUT}/model/{id}'
    for rel, q in g['include'].items(): save(q['url'], f'{d}/{rel}')
    return save(g['url'], f'{d}/{id}.gltf')
if __name__ == '__main__':
    k, a = sys.argv[1], sys.argv[2:]
    if k == 'list':
        d = json.loads(get('https://api.polyhaven.com/assets?t=' + a[0])); print('\n'.join(i + '  ' + ' '.join(v['categories'] + v['tags'])[:110] for i, v in d.items() if a[1] in i + ' '.join(v['categories'] + v['tags'])))
    else: print(fetch(k, *a))
