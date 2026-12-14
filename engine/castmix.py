"""castmix.py EPDIR CLIP.wav[:phone] ...
Give each quoted line its own character voice. The quotes in SCENES ("... ") are found in order and the narrator's
reading of each is replaced by the matching clip (":phone" = landline band-pass). Clips are level-matched to the narration.
Reads the narration from voice/full_narr.wav + words_narr.json (made from *_orig on first run), writes
voice/full_orig.wav + words_orig.json for tighten.py, which must run next."""
import sys, os, json, wave, shutil, subprocess, importlib.util
import numpy as np

SR = 44100
def load(path, af=None):
    tmp = '/tmp/_cm.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', str(SR), '-sample_fmt', 's16'] + (['-af', af] if af else []) + [tmp], check=True)
    with wave.open(tmp) as f: return np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32)

def trim(x, thr=0.02):
    on = np.nonzero(np.abs(x) > thr * np.abs(x).max())[0]
    return x[max(0, on[0] - 400):on[-1] + 1200]

def rms(x): return float(np.sqrt(np.mean(x[np.abs(x) > 0.05 * np.abs(x).max()] ** 2)))

ep = os.path.abspath(sys.argv[1]); v = ep + '/voice'
if not os.path.exists(v + '/full_narr.wav'):
    shutil.copy(v + '/full_orig.wav', v + '/full_narr.wav'); shutil.copy(v + '/words_orig.json', v + '/words_narr.json')
narr, words = load(v + '/full_narr.wav'), json.load(open(v + '/words_narr.json'))
sp = importlib.util.spec_from_file_location('m', ep + '/make.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
toks = [w for sc in m.SCENES for _, txt in sc for w in txt.split()]
assert len(toks) == len(words)

spans, a = [], None  # [first, last] token index of each quote
for k, t in enumerate(toks):
    if a is None and t.startswith('"'): a = k
    if a is not None and t.rstrip('.,!?').endswith('"') and (k > a or t.count('"') == 2): spans.append((a, k)); a = None
clips = sys.argv[2:]
assert len(spans) == len(clips), f'{len(spans)} quotes in the script, {len(clips)} clips given'

ms = lambda x: int(x * SR / 1000)
level = rms(narr)
orig = [list(w) for w in words]  # narration timeline, never changed
out, gap, pos, deltas = [], ms(120), 0, [(0, 0.0)]  # deltas: (old ms from which it applies, ms to add)
inquote = set()
for (a, b), spec in zip(spans, clips):
    path, _, fx = spec.partition(':')
    clip = trim(load(path, 'highpass=f=320,lowpass=f=3400,volume=1.6' if fx == 'phone' else None))
    clip *= level / rms(clip)
    cut0, cut1 = ms(orig[a][1]) - ms(40), ms(orig[b][2]) + ms(60)
    out.append(narr[pos:cut0]); pos = cut1
    off = (sum(len(x) for x in out) + gap) / SR * 1000  # where the clip starts, in ms
    out += [np.zeros(gap, np.float32), clip, np.zeros(gap, np.float32)]
    dur = len(clip) / SR * 1000
    lens = [len(t) + 2 for t in toks[a:b + 1]]; acc = 0
    for j, L in zip(range(a, b + 1), lens):  # words spread over the clip by length
        words[j] = [toks[j], off + dur * acc / sum(lens), off + dur * (acc + L) / sum(lens)]; acc += L; inquote.add(j)
    deltas.append((cut1 / SR * 1000, (sum(len(x) for x in out) - cut1) / SR * 1000))
for j, w in enumerate(orig):
    if j in inquote: continue
    d = [dl for st, dl in deltas if st <= w[1]][-1]
    words[j] = [toks[j], w[1] + d, w[2] + d]
out.append(narr[pos:])
mix = np.clip(np.concatenate(out), -32768, 32767).astype(np.int16)
with wave.open(v + '/full_orig.wav', 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(mix.tobytes())
res = [[t, round(w[1]), round(w[2])] for t, w in zip(toks, words)]
assert all(r[1] <= r[2] for r in res) and all(x[1] <= y[1] for x, y in zip(res, res[1:])), 'timings out of order'
json.dump(res, open(v + '/words_orig.json', 'w'))
print(f'{os.path.basename(ep)}: {len(spans)} lines recast, {len(mix) / SR:.1f}s')
