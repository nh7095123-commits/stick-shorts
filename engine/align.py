"""align.py EPDIR: write voice/words.json (one [word, start_ms, end_ms] per caption word of SCENES) from
voice/transcript.txt (lines "word start_ms end_ms"). Matches words by spelling, so the transcript may split,
join or mishear a few words; unmatched caption words share the time between their matched neighbours."""
import sys, os, re, json, difflib, importlib.util

def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower())

def align(toks, tx):
    sm = difflib.SequenceMatcher(None, [norm(t) for t in toks], [norm(w) for w, _, _ in tx], autojunk=False)
    out = [None] * len(toks)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): out[a + k] = [toks[a + k], tx[b + k][1], tx[b + k][2]]
    i = 0
    while i < len(toks):  # fill each run of unmatched words evenly between its neighbours
        if out[i]: i += 1; continue
        j = i
        while j < len(toks) and not out[j]: j += 1
        t0 = out[i - 1][2] if i else tx[0][1]
        t1 = out[j][1] if j < len(toks) else tx[-1][2]
        step = max(0, t1 - t0) / (j - i)
        for k in range(i, j): out[k] = [toks[k], round(t0 + (k - i) * step), round(t0 + (k - i + 1) * step)]
        i = j
    return out

if __name__ == '__main__':
    ep = os.path.abspath(sys.argv[1])
    sp = importlib.util.spec_from_file_location('m', ep + '/make.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    toks = [w for sc in m.SCENES for _, txt in sc for w in txt.split()]
    tx = [(l.split()[0], int(l.split()[1]), int(l.split()[2])) for l in open(ep + '/voice/transcript.txt') if l.strip()]
    out = align(toks, tx)
    miss = sum(1 for t, o in zip(toks, out) if norm(t) not in [norm(w) for w, _, _ in tx])
    assert len(out) == len(toks) and all(o[1] <= o[2] for o in out)
    json.dump(out, open(ep + '/voice/words.json', 'w'))
    print(os.path.basename(ep), len(toks), 'words,', miss, 'not in transcript')
