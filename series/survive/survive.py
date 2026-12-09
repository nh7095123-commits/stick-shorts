"""Could You Survive? engine: a wide illustrated panel on a blurred backdrop, 2-3 word captions with one highlighted
word, a header and a badge (day, hour, floor...), tip cards, and our cast as "you".
An episode sets: HERE, YOU, SCENES, BADGES, SRC, END (follow text), then calls run(sys.modules[__name__]).
SCENES: (start, 'pic', bg, draw, tint) or (start, 'tip', title, [lines], bad) or (start, 'end', [title lines], follow).
draw(d, M, s, u, t, ep): M maps a picture point to the panel, s = character scale, u = time in this scene.
"""
import sys, os, math, json, random, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'engine'))
import comic as c
from comic import P, S, pop, INK, WHITE, RED, YEL

W, H, FPS = 1080, 1920, 30
WIDE = os.path.join(ROOT, 'assets', 'wide')
PY0, PH, CAP_Y = 640, 608, 548
HI, CREAM = (96, 150, 255), (246, 241, 230)
STOP = {'the', 'and', 'you', 'your', 'you\'re', 'is', 'are', 'a', 'an', 'to', 'of', 'in', 'on', 'it', 'it\'s', 'for', 'from',
        'that', 'this', 'with', 'but', 'so', 'if', 'at', 'was', 'were', 'has', 'have', 'then', 'just', 'than', 'about', 'every'}

def load(ep):
    ep.WORDS = json.load(open(ep.HERE + '/voice/words.json'))
    ep.VOICE = ep.HERE + '/voice/full.wav'
    ep.DUR = ep.WORDS[-1][2] / 1000 + 2.4

def at(ep, word, after=0, k=0.0):
    """Start time of the first `word` at or after word index `after`, shifted by k seconds."""
    i = next(j for j in range(after, len(ep.WORDS)) if ep.WORDS[j][0].strip('.,?!:').lower() == word)
    return max(0.0, ep.WORDS[i][1] / 1000 + k)

_cache = {}
def wide(name, tint=None):
    k = (name, tint)
    if k not in _cache:
        im = Image.open(f'{WIDE}/{name}.png').convert('RGB')
        if tint: im = Image.alpha_composite(im.convert('RGBA'), Image.new('RGBA', im.size, tint)).convert('RGB')
        bd = im.resize((int(H * im.width / im.height), H)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(28))
        _cache[k] = (im, ImageEnhance.Brightness(bd).enhance(0.55))
    return _cache[k]

def chunks(ep):
    """Caption groups of up to 3 words, broken after punctuation and pauses; the longest non-filler word is highlighted."""
    out, cur, W_ = [], [], ep.WORDS
    for k, w in enumerate(W_):
        cur.append(k)
        if len(cur) == 3 or w[0][-1] in '.,?!:' or (k + 1 < len(W_) and W_[k + 1][1] - w[2] > 350):
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for g in out:
        keys = [k for k in g if W_[k][0].strip('.,?!:').lower() not in STOP]
        res.append((g, max(keys, key=lambda k: len(W_[k][0])) if keys else None))
    return res

def caption(d, ep, t):
    g = next((g for g in ep.CH if ep.WORDS[g[0][0]][1] / 1000 - 0.05 <= t < ep.WORDS[g[0][-1]][2] / 1000 + 0.35), None)
    if not g: return
    words, hi = g
    k = min(1, pop(t, ep.WORDS[words[0]][1] / 1000 - 0.05, 0.18)); size = 76 * k
    texts = [ep.WORDS[i][0].upper() for i in words]
    widths = [c.tw(s, size) for s in texts]; gap = 22 * k
    x = W / 2 - (sum(widths) + gap * (len(texts) - 1)) / 2
    for i, s, w_ in zip(words, texts, widths):
        d.text((P(x), P(CAP_Y)), s, font=c.font(size), fill=HI if i == hi else WHITE, anchor='lm', stroke_width=P(7 * k), stroke_fill=INK)
        x += w_ + gap

def card_bg(im):
    im.paste(Image.new('RGB', (W, H), CREAM)); d = ImageDraw.Draw(im)
    for y in range(0, H, 26):
        for x in range((y // 26 % 2) * 13, W, 26): d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(232, 225, 210))

def card(d, ep, sc, u):
    k = min(1, pop(u, 0, 0.3)); cx, top = 540, 790  # below the caption row
    if sc[1] == 'tip':
        _, _, title, lines, bad = sc
        green = (40, 150, 90)
        c.rrect(d, 80, top - 60, 1000, top + 470, r=30, fill=WHITE, w=8)
        c.rrect(d, 300, top - 100, 780, top - 20, r=12, fill=RED if bad else green, w=6)
        c.ctext(d, cx, top - 60, 'REAL FACT' if title.startswith('TRUE STORY') else 'SURVIVAL TIP', 46, WHITE)
        c.ctext(d, cx, top + 50, title, 56 * k * min(1, 860 / max(1, c.ctw(title, 56))), RED if bad else (30, 120, 70))
        for j, l in enumerate(lines):
            kk = min(1, pop(u, 0.3 + j * 0.35, 0.25))
            if kk > 0.05: c.text(d, cx, top + 160 + j * 92, l, 44 * kk, INK)
        c.circ(d, 940, top - 60, 44 * k, fill=YEL, w=6); c.ctext(d, 940, top - 60, '!' if bad else '+', 56 * k, INK)
    elif sc[1] == 'do':  # the action list: it's happening now, here's what you do; each step pops in as it's said
        _, _, title, steps = sc
        c.ctext(d, cx, top - 30, title, 60 * k, RED)
        for j, (ts, line_) in enumerate(steps):
            kk = min(1, pop(u, ts - sc[0], 0.25))
            if kk <= 0.05: continue
            y = top + 90 + j * 150
            c.rrect(d, 70, y - 62, 1010, y + 62, r=24, fill=WHITE, w=7)
            c.circ(d, 140, y, 44 * kk, fill=RED, w=6); c.ctext(d, 140, y, str(j + 1), 52 * kk, WHITE)
            for i, l in enumerate(c.wrap(line_, 44, 760, c.tw)): c.text(d, 210, y - 22 * (len(c.wrap(line_, 44, 760, c.tw)) - 1) + i * 46, l, 44 * kk, INK, 'lm')
    else:  # end card
        _, _, lines, follow = sc
        for j, l in enumerate(lines): c.ctext(d, cx, top + 40 + j * 110, l, 92 * k, (INK, RED)[j % 2])
        c.text(d, cx, top + 60 + len(lines) * 110, 'Tell me in the comments', 46, INK)
        c.sign(d, cx, top + 190 + len(lines) * 110, follow, min(1, pop(u, 0.8)), 58)

def pic(ep, sc, u, dur, t):
    _, _, name, draw, tint = sc
    src, bd = wide(name, tint)
    z = 1.0 + 0.06 * u / dur  # slow push-in
    cw, ch = src.width / z, src.height / z; x0, y0 = (src.width - cw) / 2, (src.height - ch) / 2
    im = src.resize((W, PH), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)).convert('RGBA')
    sc_ = W / cw
    M = lambda x, y: ((x - x0) * sc_, (y - y0) * sc_)
    lay = Image.new('RGBA', (W * S, PH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    draw(d, M, 0.5 * sc_ / (W / src.width), u, t, ep)
    im.alpha_composite(lay.reduce(S))
    return im, bd

def frame(ep, t):
    k = max(j for j, s in enumerate(ep.SCENES) if s[0] <= t)
    sc = ep.SCENES[k]; t0 = sc[0]; t1 = ep.SCENES[k + 1][0] if k + 1 < len(ep.SCENES) else ep.DUR; u = t - t0
    im = Image.new('RGB', (W, H), CREAM)
    if sc[1] == 'pic':
        p, bd = pic(ep, sc, u, t1 - t0, t)
        im.paste(bd); e = min(1, u / 0.25)
        im.paste(p.convert('RGB'), (0, int(PY0 + (1 - e) * 40)))
        ImageDraw.Draw(im).rectangle([0, PY0, W - 1, PY0 + PH], outline=INK, width=8)
    else:
        card_bg(im)
    ov = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if sc[1] != 'pic': card(d, ep, sc, u)
    c.caption_box(d, 52, 232, [ep.HEADER], 44)
    tb, txt = max((b for b in ep.BADGES if b[0] <= t + 0.05), key=lambda b: b[0])
    kd = min(1.15, pop(t, tb, 0.3)) if tb > 0 else 1
    bw = c.ctw(txt, 40) + 50
    by = 232 if c.ctw(ep.HEADER, 44) + 40 + bw < W - 140 else 312  # drops a row when the header is long
    c.rrect(d, W - 60 - bw * kd, by, W - 60, by + 64, r=10, fill=RED, w=6)
    c.ctext(d, W - 60 - bw * kd / 2, by + 32, txt, 40 * kd, WHITE)
    caption(d, ep, t)
    im = im.convert('RGBA'); im.alpha_composite(ov.reduce(S))
    return im.convert('RGB')

def render(ep):
    os.makedirs(ep.HERE + '/out', exist_ok=True)
    tmp, n = ep.HERE + '/out/video.tmp.mp4', math.ceil(ep.DUR * FPS)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(ep, i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
    pw = ep.HERE + '/out/pop.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', "aevalsrc='0.3*sin(2*PI*(420+2600*t)*t)*exp(-30*t)':d=0.16:s=44100", '-ac', '2', pw], check=True)
    pops = [s[0] for s in ep.SCENES if s[1] != 'pic'] + [b[0] for b in ep.BADGES if b[0] > 0]
    ins = ['-i', ep.VOICE] + sum([['-i', pw] for _ in pops], [])
    filt = ['[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=3dB[a0]'] + [f'[{j + 2}:a]adelay={int(tp * 1000)}:all=1[a{j + 1}]' for j, tp in enumerate(pops)]
    fc = ';'.join(filt) + ';' + ''.join(f'[a{j}]' for j in range(len(pops) + 1)) + f'amix=inputs={len(pops) + 1}:normalize=0,apad=whole_dur={ep.DUR}[a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, *ins, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '160k', '-t', str(ep.DUR), '-movflags', '+faststart', f'{ep.HERE}/{ep.TITLE}.mp4'], check=True)

def run(ep):
    ep.HEADER = getattr(ep, 'HEADER', 'COULD YOU SURVIVE?')
    ep.CH = chunks(ep)
    assert [s[0] for s in ep.SCENES] == sorted(s[0] for s in ep.SCENES), 'scenes out of order'
    if sys.argv[1] == 'preview':
        ts = [ep.SCENES[k][0] + 0.8 * ((ep.SCENES[k + 1][0] if k + 1 < len(ep.SCENES) else ep.DUR) - ep.SCENES[k][0]) for k in range(len(ep.SCENES))]
        ims = [frame(ep, t).reduce(4) for t in ts]
        sheet = Image.new('RGB', (270 * len(ims), 480))
        for k, im in enumerate(ims): sheet.paste(im, (270 * k, 0))
        sheet.save(ep.HERE + '/out_preview.png')
    else:
        render(ep)

def snow(d, t, n=90, w=W, h=PH):
    rnd = random.Random(7)
    for _ in range(n):
        x = (rnd.random() * w * 1.3 + t * (260 + rnd.random() * 200)) % (w * 1.2) - 60
        y = (rnd.random() * h + t * (90 + rnd.random() * 60)) % h; r = 2 + rnd.random() * 4
        d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=(255, 255, 255, 200))

def walk(u, t0, t1):
    """Walking progress 0..1 between t0 and t1, and the leg swing: legs stop the moment the walk ends."""
    k = min(1, max(0, (u - t0) / (t1 - t0)))
    return k, (math.sin(u * 9) * 16 if 0 < k < 1 else 0)
