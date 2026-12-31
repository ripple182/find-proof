"""python art/heights.py <zone>   writes the real height and width of every built model into assets/creatures/<zone>.json"""
import json, struct, sys, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'creatures')
for z in sys.argv[1:]:
    p = f'{R}/{z}.json'; L = json.load(open(p, encoding='utf8'))
    for a in L:
        f = f"{R}/{a['id']}.glb"
        if not os.path.exists(f): print('missing', a['id']); continue
        b = open(f, 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); A = [j['accessors'][q['attributes']['POSITION']] for m in j['meshes'] for q in m['primitives']]
        h = round(max(q['max'][1] for q in A), 2); w = round(max(q['max'][0] for q in A) - min(q['min'][0] for q in A), 2)
        if abs(h - a['height']) > .25 * a['height']: print(a['id'], 'planned', a['height'], 'is', h)
        a['height'], a['wide'] = {'carnival-slack-puppet': 2.9}.get(a['id'], h), w      # its strings go up to 3.8
    open(p, 'w', encoding='utf8', newline='\n').write('[\n' + ',\n'.join(json.dumps(a, ensure_ascii=False) for a in L) + '\n]\n')
