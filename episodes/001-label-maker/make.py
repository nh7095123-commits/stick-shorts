"""Stick-figure Short: original story, drawn in code. Usage: make.py preview | render"""
import sys, os, math, subprocess, json, re
from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample, for smooth lines
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE + '/out'
os.makedirs(OUT, exist_ok=True)
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
INK, PAPER, RED = (28, 28, 32), (251, 247, 238), (226, 61, 52)
ORANGE, BLUE, YEL, WHITE = (245, 146, 30), (52, 120, 220), (255, 214, 64), (255, 255, 255)
GROUND = 1240
SAFE = (204, 1716)  # rows still on screen when a 9:16 video fills a 1:1.4 screen (iPhone Duo); keep words and faces inside
TITLE = 'MY ROOMMATE LABELS EVERYTHING'
# 1-2 short lines shown huge in the first 1.8 s: the scroll-stopper. Every episode needs one.
HOOK = []

# scenes -> segments of (spoken text, caption text)
SCENES = [
    [('My roommate Dave labels everything in our fridge.',) * 2,
     ('Milk, Dave.', 'Milk: Dave.'), ('Eggs, Dave.', 'Eggs: Dave.'),
     ('One single grape. Dave.', 'One single grape: Dave.')],
    [('So I bought a label maker too.',) * 2],
    [('Next morning, the fridge said Dave.',) * 2, ('The couch said Dave.',) * 2,
     ('The why fie said Dave.', 'The wifi said Dave.'), ('The cat said Dave.',) * 2],
    [('He walked in,',) * 2, ('stared for a full minute,',) * 2,
     ('and said,', 'and said:'), ('Okay. Fair.', '"Okay. Fair."', 0.7)],
    [('We share the milk now.',) * 2, ('The cat is still named Dave.',) * 2],
    [('Petty works.',) * 2, ("But only if it's funny.",) * 2],
]
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 0.9


# ---------- voice ----------
def synth():
    """Timing from the recorded narration: one [start_ms, end_ms] per script word, cuts placed in the pauses."""
    words = json.load(open(HERE + '/voice/words.json'))
    assert len(words) == sum(len(c.split()) for segs in SCENES for _, c, *_ in segs), 'words.json does not match the script'
    err = subprocess.run(['ffmpeg', '-i', VOICE, '-af', 'silencedetect=noise=-38dB:d=0.12', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    sil = list(zip(*[[float(v) for v in re.findall(rf'silence_{k}: ([0-9.]+)', err)] for k in ('start', 'end')]))
    w, scenes = iter(words), []
    for segs in SCENES:
        scenes.append([dict(cap=cap, words=[tuple(v / 1000 + LEAD_IN for v in next(w)) for _ in cap.split()]) for _, cap, *_ in segs])
    cuts = [0.0]
    for prev, nxt in zip(scenes, scenes[1:]):
        a, b = prev[-1]['words'][-1][1] - LEAD_IN, nxt[0]['words'][0][0] - LEAD_IN
        cand = [(e - st, st, e) for st, e in sil if e > a - 0.3 and st < b + 0.1]
        if cand:  # the transcript's word times are coarse; the real pause is the better guide
            _, st, e = max(cand); c = e - min(0.22, (e - st) / 2)
            first = nxt[0]['words'][0]; nxt[0]['words'][0] = (min(first[0], e + LEAD_IN), first[1])
        else:
            c = (a + b) / 2
        cuts.append(round((c + LEAD_IN) * FPS) / FPS)
    cuts.append(math.ceil((scenes[-1][-1]['words'][-1][1] + TAIL) * FPS) / FPS)
    timing = []
    for row, c0, c1 in zip(scenes, cuts, cuts[1:]):
        for sg in row:
            sg['words'] = [(a - c0, b - c0) for a, b in sg['words']]
            sg['t0'], sg['t1'], sg['last'] = sg['words'][0][0], sg['words'][-1][1], sg['words'][-1][0]
        timing.append(dict(segs=row, frames=round((c1 - c0) * FPS), dur=c1 - c0, start=c0))
    return timing


# ---------- drawing helpers (coordinates in 1080x1920 space) ----------
_fonts = {}
def font(size):
    k = int(round(size * S))
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT, k)
    return _fonts[k]

def P(v): return int(round(v * S))

def line(d, pts, w=12, col=INK):
    pts = [(P(x), P(y)) for x, y in pts]
    d.line(pts, fill=col, width=P(w), joint='curve')
    r = P(w) / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)

def circ(d, x, y, r, fill=None, outline=INK, w=12):
    d.ellipse([P(x - r), P(y - r), P(x + r), P(y + r)], fill=fill, outline=outline, width=P(w))

def rrect(d, x0, y0, x1, y1, r=20, fill=None, outline=INK, w=10):
    d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], radius=P(r), fill=fill, outline=outline, width=P(w))

def text(d, x, y, s, size, col=INK, anchor='mm'):
    d.text((P(x), P(y)), s, font=font(size), fill=col, anchor=anchor)

def tw(s, size): return font(size).getlength(s) / S

def pop(t, t0, dur=0.28):
    """0 before t0, overshoots, settles at 1."""
    if t < t0: return 0
    u = min(1, (t - t0) / dur) - 1
    c = 2.6
    return 1 + (c + 1) * u ** 3 + c * u ** 2

def label(d, cx, cy, k=1, size=40, txt='DAVE'):
    if k <= 0.05: return
    w, h = tw(txt, size * k) / 2 + 16 * k, size * k * 0.72
    rrect(d, cx - w, cy - h, cx + w, cy + h, r=12 * k, fill=WHITE, outline=RED, w=6 * k)
    text(d, cx, cy, txt, size * k, RED)

SH = [(0, 0, 0)]  # shadow colour for the current scene

def dark(c, k=0.8): return tuple(int(v * k) for v in c)

def rays(d, c1, c2, t, cx=540, cy=820):
    d.rectangle([0, 0, W * S, H * S], fill=c1)
    for n in range(0, 12, 2):
        a0, a1 = (math.radians(n * 30 + t * 9 + k) for k in (0, 30))
        d.polygon([(P(cx), P(cy))] + [(P(cx + 2600 * math.cos(a)), P(cy + 2600 * math.sin(a))) for a in (a0, a1)], fill=c2)
    SH[0] = dark(c1, 0.82)

def room(d, wall, floor, kind):
    d.rectangle([0, 0, W * S, H * S], fill=wall)
    d.rectangle([0, P(GROUND - 46), W * S, H * S], fill=floor)
    for y in (GROUND + 150, GROUND + 420): line(d, [(-20, y), (W + 20, y)], 5, dark(floor, 0.9))
    line(d, [(-20, GROUND - 46), (W + 20, GROUND - 46)], 10)
    SH[0] = dark(floor, 0.8)
    # window
    rrect(d, 70, 440, 300, 690, r=18, fill=(170, 216, 246))
    line(d, [(185, 446), (185, 684)], 8); line(d, [(76, 565), (294, 565)], 8)
    if kind == 'kitchen':
        circ(d, 965, 520, 62, fill=WHITE, w=9)
        line(d, [(965, 520), (965, 482)], 7); line(d, [(965, 520), (990, 532)], 7)
    else:
        rrect(d, 420, 430, 640, 600, r=10, fill=WHITE, w=9)
        d.polygon([(P(440), P(585)), (P(510), P(490)), (P(560), P(545)), (P(590), P(515)), (P(622), P(585))], fill=(120, 190, 140))
        circ(d, 590, 472, 16, fill=YEL, outline=None, w=0)

def fig(d, x, y, s=1, la=-18, ra=18, ll=-6, rl=6, shirt=BLUE, lean=0, face='smile', look=0, t=0):
    """Round-headed character, feet at (x, y). Angles: degrees from straight down, + = right."""
    leg, body, arm, hr, w = 118 * s, 150 * s, 122 * s, 84 * s, 12 * s
    hip = (x + lean * 0.3, y - leg)
    neck = (hip[0] + lean, hip[1] - body)
    def end(p, a, l):
        a = math.radians(a)
        return (p[0] + l * math.sin(a), p[1] + l * math.cos(a))
    d.ellipse([P(x - 96 * s), P(y - 14 * s), P(x + 96 * s), P(y + 16 * s)], fill=SH[0])
    for sx, ang in ((-26, ll), (26, rl)):
        p0 = (hip[0] + sx * s, hip[1]); p1 = end(p0, ang, leg)
        line(d, [p0, p1, (p1[0] + (20 if sx > 0 else -20) * s, p1[1])], w)
    quad = [(neck[0] - 50 * s, neck[1] + 4 * s), (neck[0] + 50 * s, neck[1] + 4 * s), (hip[0] + 60 * s, hip[1] + 14 * s), (hip[0] - 60 * s, hip[1] + 14 * s)]
    d.polygon([(P(px), P(py)) for px, py in quad], fill=shirt)
    line(d, quad + [quad[0]], w)
    hands = []
    for sx, ang in ((-46, la), (46, ra)):
        p0 = (neck[0] + sx * s, neck[1] + 34 * s); p1 = end(p0, ang, arm)
        line(d, [p0, p1], w); circ(d, p1[0], p1[1], 13 * s, fill=WHITE, w=7 * s); hands.append(p1)
    hx, hy = neck[0] + lean * 0.4, neck[1] - hr * 0.8
    circ(d, hx, hy, hr, fill=WHITE, w=w)
    ex = look * 12 * s
    for sx in (-28, 28):
        if t % 2.9 < 0.12: line(d, [(hx + sx * s + ex - 9 * s, hy - 4 * s), (hx + sx * s + ex + 9 * s, hy - 4 * s)], 6 * s)
        else: circ(d, hx + sx * s + ex, hy - 4 * s, 9 * s, fill=INK, outline=None, w=0)
        if face == 'smug':
            line(d, [(hx + sx * s + ex - (14 if sx < 0 else -14) * s, hy - 34 * s), (hx + sx * s + ex + (14 if sx < 0 else -14) * s, hy - 24 * s)], 7 * s)
    mx, my = hx + ex, hy + 26 * s
    if face in ('smile', 'smug'): d.arc([P(mx - 22 * s), P(my - 20 * s), P(mx + 22 * s), P(my + 14 * s)], 20, 160, fill=INK, width=P(7 * s))
    elif face == 'big': d.pieslice([P(mx - 26 * s), P(my - 26 * s), P(mx + 26 * s), P(my + 22 * s)], 0, 180, fill=INK)
    elif face == 'flat': line(d, [(mx - 18 * s, my + 2 * s), (mx + 18 * s, my + 2 * s)], 7 * s)
    elif face == 'o': circ(d, mx, my + 2 * s, 11 * s, fill=INK, outline=None, w=0)
    return dict(lh=hands[0], rh=hands[1], head=(hx, hy), top=hy - hr)

def fridge_open(d):
    rrect(d, 400, 540, 800, GROUND, r=26, fill=WHITE)
    rrect(d, 800, 540, 856, GROUND, r=18, fill=(232, 232, 232))
    for y in (800, 980, 1130): line(d, [(424, y), (776, y)], 7, (150, 150, 150))
    # milk
    d.polygon([(P(470), P(690)), (P(510), P(645)), (P(550), P(690))], fill=WHITE, outline=INK, width=P(8))
    rrect(d, 470, 690, 550, 797, r=4, fill=WHITE, w=8)
    # eggs
    for i in range(4): circ(d, 500 + i * 50, 925, 24, fill=WHITE, w=7)
    rrect(d, 468, 925, 682, 977, r=10, fill=(214, 200, 176), w=8)
    # grape
    circ(d, 500, 1106, 20, fill=(140, 82, 190), w=7)
    line(d, [(500, 1086), (508, 1072)], 6)

def fridge_small(d, cx, cy):
    rrect(d, cx - 95, cy - 170, cx + 95, cy + 170, r=20, fill=WHITE)
    line(d, [(cx - 95, cy - 50), (cx + 95, cy - 50)], 8)
    line(d, [(cx + 62, cy - 130), (cx + 62, cy - 80)], 9); line(d, [(cx + 62, cy - 20), (cx + 62, cy + 60)], 9)

def couch(d, cx, cy):
    rrect(d, cx - 150, cy - 110, cx + 150, cy + 40, r=30, fill=(190, 214, 240))
    rrect(d, cx - 190, cy - 40, cx - 130, cy + 110, r=24, fill=(190, 214, 240))
    rrect(d, cx + 130, cy - 40, cx + 190, cy + 110, r=24, fill=(190, 214, 240))
    rrect(d, cx - 135, cy + 20, cx + 135, cy + 110, r=20, fill=(210, 228, 246))

def router(d, cx, cy, t):
    line(d, [(cx - 70, cy + 40), (cx - 95, cy - 60)], 10); line(d, [(cx + 70, cy + 40), (cx + 95, cy - 60)], 10)
    rrect(d, cx - 130, cy + 30, cx + 130, cy + 110, r=18, fill=(60, 62, 70))
    for i in range(3): circ(d, cx - 80 + i * 40, cy + 70, 8, fill=(120, 230, 140), outline=None, w=0)
    n = 1 + int(t * 3) % 3
    for i in range(n):
        r = 45 + i * 38
        d.arc([P(cx - r), P(cy - 80 - r), P(cx + r), P(cy - 80 + r)], 225, 315, fill=INK, width=P(10))

def cat(d, x, y, t, tag=1.0):
    """Cat sitting with feet at (x, y)."""
    sw = math.sin(t * 4) * 22
    d.ellipse([P(x - 120), P(y - 14), P(x + 100), P(y + 16)], fill=SH[0])
    line(d, [(x - 80, y - 30), (x - 135, y - 60), (x - 150 + sw, y - 130)], 13)
    d.ellipse([P(x - 95), P(y - 130), P(x + 75), P(y)], fill=(244, 196, 120), outline=INK, width=P(11))
    hx, hy = x + 62, y - 150
    for sgn in (-1, 1):
        d.polygon([(P(hx + sgn * 44), P(hy - 20)), (P(hx + sgn * 40), P(hy - 78)), (P(hx + sgn * 6), P(hy - 44))],
                  fill=(244, 196, 120), outline=INK, width=P(9))
    circ(d, hx, hy, 52, fill=(244, 196, 120), w=11)
    for sgn in (-1, 1):
        line(d, [(hx + sgn * 30, hy + 10), (hx + sgn * 78, hy + 2)], 4); line(d, [(hx + sgn * 30, hy + 20), (hx + sgn * 76, hy + 28)], 4)
    label(d, x - 10, y - 62, tag, 30)

def glass(d, x, y):
    rrect(d, x - 22, y - 34, x + 22, y + 34, r=6, fill=WHITE, w=7)

def label_maker(d, x, y):
    rrect(d, x - 46, y - 30, x + 46, y + 30, r=10, fill=BLUE, w=8)
    rrect(d, x - 30, y - 16, x + 10, y + 2, r=4, fill=(200, 235, 255), w=4)

def bubble(d, cx, cy, s, k, size=64):
    if k <= 0.05: return
    w, h = tw(s, size * k) / 2 + 40 * k, 70 * k
    d.polygon([(P(cx - 60 * k), P(cy + h - 6)), (P(cx - 110 * k), P(cy + h + 70 * k)), (P(cx - 5 * k), P(cy + h - 6))], fill=WHITE, outline=INK, width=P(9))
    rrect(d, cx - w, cy - h, cx + w, cy + h, r=44 * k, fill=WHITE, w=9)
    d.polygon([(P(cx - 52 * k), P(cy + h - 12)), (P(cx - 98 * k), P(cy + h + 50 * k)), (P(cx - 14 * k), P(cy + h - 12))], fill=WHITE)
    text(d, cx, cy, s, size * k)


# ---------- scenes ----------
KITCHEN = ((253, 226, 190), (224, 172, 112))
LIVING = ((203, 232, 216), (208, 162, 112))

def pops(i, T):
    """Moments something pops on screen; also where the pop sound goes."""
    g = T['segs']
    if i == 0: return [g[k]['last'] for k in (1, 2, 3)]
    if i == 1: return [0.9 + 0.32 * j for j in range(3)]
    if i == 2: return [g[k]['last'] for k in range(4)]
    if i == 3: return [g[3]['t0']]
    if i == 4: return [g[1]['last']]
    return [g[0]['t0'], g[1]['t0']]

def scene(d, i, t, T):
    g, pp = T['segs'], pops(i, T)
    bob = math.sin(t * 5) * 4
    if i == 0:
        room(d, *KITCHEN, 'kitchen'); fridge_open(d)
        spots = [(610, 745, 36), (575, 952, 32), (600, 1104, 30)]
        jab = max(math.exp(-((t - tt) / 0.12) ** 2) for tt in pp)
        f = fig(d, 200, GROUND, shirt=BLUE, la=-20 + bob, ra=88 + jab * 12 + math.sin(t * 7) * 4, lean=8 + jab * 20,
                look=1, face='big' if jab > 0.3 else 'smile', t=t)
        if t < pp[0]: label(d, f['rh'][0] + 34, f['rh'][1], 1, 26)
        for (x, y, sz), tt in zip(spots, pp): label(d, x, y, pop(t, tt), sz)
    elif i == 1:
        rays(d, (104, 88, 208), (120, 104, 226), t)
        up = pop(t, 0.2, 0.4)
        f = fig(d, 340, GROUND, s=1.3, shirt=ORANGE, la=-40 - bob, ra=30 + 88 * min(up, 1.1), lean=bob * 0.6, face='smug', look=0.6, t=t + 1)
        hx, hy = f['rh'][0] + 40, f['rh'][1] - 10
        n = sum(t >= tt for tt in pp)
        if n:
            rrect(d, hx + 30, hy - 22, hx + 44 + n * 104, hy + 22, r=6, fill=WHITE, outline=RED, w=5)
            for j in range(n): text(d, hx + 92 + j * 104, hy, 'DAVE', 30, RED)
        label_maker(d, hx, hy)
    elif i == 2:
        d.rectangle([0, 0, W * S, H * S], fill=(38, 40, 60))
        cells = [(300, 670), (780, 670), (300, 1080), (780, 1080)]
        tints = [(190, 232, 210), (250, 200, 214), (255, 226, 130), (176, 218, 248)]
        for k, (cx, cy) in enumerate(cells):
            a = pop(t, g[k]['t0'] - 0.08)
            if a <= 0.05: continue
            rrect(d, cx - 215 * a, cy - 190 * a, cx + 215 * a, cy + 190 * a, r=36, fill=tints[k], w=10)
            if a < 0.9: continue
            lab = pop(t, pp[k])
            if k == 0: fridge_small(d, cx, cy); label(d, cx - 15, cy + 50, lab, 44)
            if k == 1: couch(d, cx, cy + 20); label(d, cx, cy - 30, lab, 44)
            if k == 2: router(d, cx, cy - 30, t); label(d, cx, cy + 135, lab, 44)
            if k == 3: SH[0] = dark(tints[3], 0.85); cat(d, cx, cy + 125, t, tag=lab * 1.5)
    elif i == 3:
        room(d, *LIVING, 'living')
        couch(d, 800, GROUND - 116); label(d, 800, GROUND - 160, 1, 38)
        walk = min(1, t / max(g[0]['t1'], 0.1))
        x = -90 + 420 * walk
        sw = math.sin(t * 14) * 24 if walk < 1 else 0
        said = t >= pp[0]
        f = fig(d, x, GROUND, shirt=BLUE, la=-8 - sw, ra=8 + sw, ll=-6 + sw, rl=6 - sw, lean=bob * 0.3 if walk == 1 else 6,
                look=1, face='smile' if walk < 1 else ('o' if said and t < pp[0] + 0.9 else 'flat'), t=t)
        hx, top = f['head'][0], f['top']
        t2 = g[1]['t0']
        if t2 <= t < pp[0]:
            n = min(3, int((t - t2) / ((g[1]['t1'] - t2) / 3)) + 1)
            for j in range(n): circ(d, hx - 50 + j * 50, top - 46, 14, fill=INK, outline=None, w=0)
        bubble(d, hx + 200, top - 110, 'Okay. Fair.', pop(t, pp[0]))
    elif i == 4:
        room(d, *LIVING, 'living')
        k = min(1, pop(t, 0.15, 0.4))
        a = fig(d, 290, GROUND, shirt=ORANGE, la=-22, ra=44 + 84 * k, lean=bob, look=1, face='big', t=t)
        b = fig(d, 670, GROUND, shirt=BLUE, la=-44 - 84 * k, ra=22, lean=-bob, look=-1, face='big', t=t + 1.3)
        glass(d, a['rh'][0] + 6, a['rh'][1] - 30); glass(d, b['lh'][0] - 6, b['lh'][1] - 30)
        if k >= 1:
            for ang in (-120, -90, -60):
                r0, r1 = 60, 95 + math.sin(t * 10) * 10
                ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                line(d, [(480 + ca * r0, a['rh'][1] - 40 + sa * r0), (480 + ca * r1, a['rh'][1] - 40 + sa * r1)], 7, RED)
        if t >= g[1]['t0'] - 0.1: cat(d, 915, GROUND, t, tag=1.2 * pop(t, pp[0]))
    elif i == 5:
        rays(d, (150, 205, 245), (166, 214, 250), t, cy=700)
        k1, k2 = pop(t, pp[0]), pop(t, pp[1])
        if k1 > 0.05: text(d, 540, 640, 'PETTY WORKS.', 104 * k1)
        if k2 > 0.05:
            w = tw("(only if it's funny)", 58 * k2) / 2 + 34 * k2
            rrect(d, 540 - w, 790 - 52 * k2, 540 + w, 790 + 52 * k2, r=30 * k2, fill=RED, outline=None, w=0)
            text(d, 540, 790, "(only if it's funny)", 58 * k2, WHITE)
        cat(d, 545, GROUND, t, tag=1.3)


def chunks(cap):
    words, out, cur = cap.split(), [], []
    for w in words:
        if cur and (len(cur) == 3 or len(' '.join(cur + [w])) > 17):
            out.append(' '.join(cur)); cur = []
        cur.append(w)
    return out + [' '.join(cur)]

def caption(d, t, T):
    for sg in T['segs']:
        n = 0
        for c in chunks(sg['cap']):
            a = sg['words'][n][0]; n += len(c.split())
            b = sg['words'][n][0] if n < len(sg['words']) else sg['t1'] + 0.25
            if a - 0.05 <= t < b:
                w = tw(c, 70) / 2 + 36
                rrect(d, 540 - w, 1385, 540 + w, 1505, r=30, fill=YEL, w=8)
                text(d, 540, 1445, c, 70)
                return

def frame(i, t, T):
    im = Image.new('RGB', (W * S, H * S), PAPER)
    scene(ImageDraw.Draw(im), i, t, T)
    z = 1 + 0.035 * t / T['dur'] + 0.06 * max(0, 1 - t / 0.2) ** 2  # slow push-in, small punch on each cut
    w, h = W * S / z, H * S / z
    im = im.resize((W * S, H * S), Image.BILINEAR, box=(W * S / 2 - w / 2, H * S * 0.47 - h * 0.47, W * S / 2 + w / 2, H * S * 0.47 + h * 0.53))
    d = ImageDraw.Draw(im)
    w = tw(TITLE, 46) / 2 + 40
    rrect(d, 540 - w, 300, 540 + w, 400, r=50, fill=WHITE, w=8)  # inside SAFE: survives a 1:1.4 crop (iPhone Duo) and the top app bar
    text(d, 540, 350, TITLE, 46, INK)
    caption(d, t, T)
    if i == 0 and t < 1.8 and HOOK:
        k = pop(t, -0.25, 0.25) * min(1, (1.8 - t) / 0.25) * (1 + 0.03 * math.sin(t * 18))
        if k > 0.05:
            size = 84 * k
            w = max(tw(l, size) for l in HOOK) / 2 + 40 * k
            h = len(HOOK) * size * 0.62 + 30 * k
            rrect(d, 540 - w, 780 - h, 540 + w, 780 + h, r=36 * k, fill=RED, w=10 * k)
            for j, l in enumerate(HOOK): text(d, 540, 780 + (j - (len(HOOK) - 1) / 2) * size * 1.15, l, size, WHITE)
    return im.reduce(S)


# ---------- output ----------
def preview(timing, picks):
    ims = [frame(i, timing[i]['dur'] * u, timing[i]) for i, u in picks]
    for im in ims:  # blue lines: what an iPhone Duo shows when the app fills the screen
        dd = ImageDraw.Draw(im)
        for y in SAFE: dd.line([(0, y), (W, y)], fill=(0, 140, 255), width=6)
    ims = [im.reduce(3) for im in ims]
    sheet = Image.new('RGB', (360 * len(ims), 640))
    for k, im in enumerate(ims): sheet.paste(im, (360 * k, 0))
    sheet.save(f'{OUT}/preview.png')

def render(timing):
    parts = []
    for i, T in enumerate(timing):
        tmp, dst = f'{OUT}/s{i}.tmp.mp4', f'{OUT}/s{i}.mp4'
        if os.path.exists(dst) and '--force' not in sys.argv: parts.append(dst); continue
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                              '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for n in range(T['frames']): p.stdin.write(frame(i, n / FPS, T).tobytes())
        p.stdin.close()
        assert p.wait() == 0
        os.replace(tmp, dst); parts.append(dst); print('scene', i, T['frames'], 'frames', flush=True)
    open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy', f'{OUT}/video.mp4'], check=True)
    # voice track: each segment delayed to its place on the full timeline
    pw = f'{OUT}/pop.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i',
                    "aevalsrc='0.3*sin(2*PI*(420+2600*t)*t)*exp(-30*t)':d=0.16:s=44100", '-ac', '2', pw], check=True)
    ins, n = ['-i', VOICE], 1
    filt = [f"[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=3dB,adelay={int(LEAD_IN * 1000)}:all=1[a0]"]
    for i, T in enumerate(timing):
        for tp in pops(i, T):
            ins += ['-i', pw]
            filt.append(f"[{n + 1}:a]adelay={int((T['start'] + tp) * 1000)}:all=1[a{n}]"); n += 1
    off = timing[-1]['start'] + timing[-1]['dur']
    fc = ';'.join(filt) + ';' + ''.join(f'[a{k}]' for k in range(n)) + f'amix=inputs={n}:normalize=0,apad=whole_dur={off}[a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{OUT}/video.mp4', *ins, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-t', str(off), '-movflags', '+faststart', f'{HERE}/short.mp4'], check=True)
    print('total', off, 's')


if __name__ == '__main__':
    timing = synth()
    # self-check: every scene has room for its voice, and the whole thing stays a Short
    assert all(T['segs'][-1]['t1'] <= T['dur'] for T in timing)
    total = sum(T['dur'] for T in timing)
    assert total < 60, total
    print('scene seconds:', [round(T['dur'], 2) for T in timing], 'total', round(total, 2))
    if sys.argv[1] == 'preview':
        preview(timing, [(0, .3), (0, .85), (1, .8), (2, .5), (2, .95), (3, .4), (3, .85), (4, .8), (5, .6)])
    else:
        render(timing)
