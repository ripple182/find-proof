import sys, os, traceback, importlib
A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A, A + '/creatures']; sys.dont_write_bytecode = True
z, *fs = sys.argv[sys.argv.index('--') + 1:]
m = importlib.import_module(z)
for f in fs:
    try: getattr(m, f)()
    except Exception: print('ERR', z, f); print('Trace', traceback.format_exc(), flush=True)
