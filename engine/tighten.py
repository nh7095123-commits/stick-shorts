"""tighten.py EPDIR [--gap 180] [--tempo 1.15]
Fast-pace a voiceover: cap every pause between words at --gap ms, then speed the speech up by --tempo
(pitch kept). Rewrites voice/full.wav and voice/words.json; the originals are kept as *_orig and are
always the input, so re-running with new settings never compounds."""
import sys, os, json, wave, subprocess, argparse
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument('ep'); ap.add_argument('--gap', type=int, default=180); ap.add_argument('--tempo', type=float, default=1.15)
a = ap.parse_args()
v = os.path.join(a.ep, 'voice')
wav, wj = v + '/full.wav', v + '/words.json'
if not os.path.exists(v + '/full_orig.wav'): os.rename(wav, v + '/full_orig.wav'); os.rename(wj, v + '/words_orig.json')

raw = v + '/_pcm.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v + '/full_orig.wav', '-ac', '1', '-ar', '44100', '-sample_fmt', 's16', raw], check=True)
with wave.open(raw) as f: sr = f.getframerate(); pcm = np.frombuffer(f.readframes(f.getnframes()), np.int16)
words = json.load(open(v + '/words_orig.json'))
ms = lambda x: int(x * sr / 1000)

# keep [0, w0.start) trimmed to 60 ms, every word, and each pause capped at gap (half after, half before)
pad = a.gap // 2
keep, out_words, cur = [], [], 0
start = max(0, words[0][1] - 60); keep.append((start, words[0][1])); cur = words[0][1] - start
for k, (w, s, e) in enumerate(words):
    if k:
        g = s - words[k - 1][2]
        if g > a.gap: keep += [(words[k - 1][2], words[k - 1][2] + pad), (s - pad, s)]; cur += a.gap
        else: keep.append((words[k - 1][2], s)); cur += max(0, g)
    keep.append((s, e)); out_words.append([w, cur, cur + (e - s)]); cur += e - s
keep.append((words[-1][2], min(len(pcm) * 1000 // sr, words[-1][2] + 250)))
cut = np.concatenate([pcm[ms(x0):ms(x1)] for x0, x1 in keep if x1 > x0])
with wave.open(raw, 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(cut.tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'atempo={a.tempo}', wav], check=True)
os.remove(raw)
out = [[w, round(s / a.tempo), round(e / a.tempo)] for w, s, e in out_words]
assert len(out) == len(words) and all(x[1] <= x[2] for x in out)
json.dump(out, open(wj, 'w'))
print(f"{os.path.basename(os.path.abspath(a.ep))}: {words[-1][2]/1000:.1f}s -> {out[-1][2]/1000:.1f}s voice, {len(out)/(out[-1][2]/1000):.2f} words/s")
