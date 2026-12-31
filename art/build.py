"""python art/build.py <zone> [id or function name ...] [--sheet]   builds assets/creatures/*.glb, 4 Blenders side by side"""
import subprocess, sys, os, time, re
from concurrent.futures import ThreadPoolExecutor
A = os.path.dirname(os.path.abspath(__file__)); B = os.environ.get('BLENDER', 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe')
def names(z): t = open(f'{A}/creatures/{z}.py', encoding='utf8').read(); m = re.search(r'^LIST\s*=\s*\[(.*?)\]', t, re.S | re.M); return re.findall(r'\w+', re.sub(r'#.*', '', m[1]))
import tempfile, contextlib
@contextlib.contextmanager
def slot(most=6):   # at most 6 Blenders on this PC, whoever starts them; a lock older than 2 minutes is a dead one
    d = os.path.join(tempfile.gettempdir(), 'find-proof-slots'); os.makedirs(d, exist_ok=True); mine = None
    while not mine:
        for i in range(most):
            f = os.path.join(d, str(i))
            try:
                if os.path.isdir(f) and time.time() - os.path.getmtime(f) > 120: os.rmdir(f)
                os.mkdir(f); mine = f; break
            except OSError: pass
        else: time.sleep(.3)
    try: yield
    finally:
        with contextlib.suppress(OSError): os.rmdir(mine)
def run(z, fs):
    with slot(): return go(z, fs)
def go(z, fs): return subprocess.run([B, '-b', '--factory-startup', '-P', f'{A}/run.py', '--', z, *fs], capture_output=True, text=True, encoding='utf8', errors='replace').stdout
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; z = a[0]; al = names(z); w = [x.replace(z + '-', '', 1).replace('-', '_') for x in a[1:]] or al; bad = [x for x in w if x not in al]; bad and print('not in LIST:', bad); w = [x for x in w if x in al]; t = time.time(); n = min(8, len(w))
    with ThreadPoolExecutor(3) as ex:
        for o in ex.map(lambda i: run(z, w[i::n]), range(n)): print('\n'.join(l for l in o.splitlines() if l.startswith(('OK', 'ERR', 'Trace', '  File', '    ')) or 'Error' in l), flush=True)
    print(f'{len(w)} creatures in {time.time() - t:.0f} s')
    if '--sheet' in sys.argv: subprocess.run(['node', 'tools/shot.mjs', f"creature.html?ids={','.join(z + '-' + x.replace('_', '-') for x in w[:15])}&w=1600&h=1000&wait=6000", f'shots/{z}-sheet.png'], cwd=os.path.dirname(A)); print(f'shots/{z}-sheet.png')
