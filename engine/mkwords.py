"""mkwords.py EPDIR: write voice/words.json from make.py SCENES text + timings in /tmp/times.py (transcript start/end pairs)."""
import sys, json, importlib.util, os
ep = os.path.abspath(sys.argv[1]); name = os.path.basename(ep)
sp = importlib.util.spec_from_file_location('m', ep + '/make.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
toks = [w for sc in m.SCENES for _, txt in sc for w in txt.split()]
ns = {}; exec(open('/tmp/times.py').read(), ns); st, en = ns['T'][name], ns['E'][name]
assert len(toks) == len(st), (name, len(toks), len(st))
json.dump([[w, s, e] for w, s, e in zip(toks, st, en)], open(ep + '/voice/words.json', 'w'))
print(name, len(toks), 'ok')
