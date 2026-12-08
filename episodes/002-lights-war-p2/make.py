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
            _, st, e = max(cand); c = max(a, e - min(0.22, (e - st) / 2))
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
PART = int(HERE.rsplit('-p', 1)[1])  # folder name ends in -p1, -p2 or -p3
NIGHT, SNOW, DAY = (30, 34, 66), (236, 240, 248), (150, 205, 245)
GREEN, PURPLE, BROWN = (60, 168, 96), (150, 100, 200), (176, 112, 64)
BULBS = [RED, YEL, (90, 210, 120), (90, 160, 255)]
BASE = GROUND - 46
import random
_r = random.Random(7)
STARS = [(_r.randint(30, 1050), _r.randint(430, 1000)) for _ in range(30)]


def sky(d, col, stars=True, ground=SNOW):
    d.rectangle([0, 0, W * S, H * S], fill=col)
    if stars:
        for x, y in STARS: circ(d, x, y, 4, fill=(235, 235, 200), outline=None, w=0)
    d.rectangle([0, P(BASE), W * S, H * S], fill=ground)
    line(d, [(-20, BASE), (W + 20, BASE)], 10)
    SH[0] = dark(ground, 0.84)


def house(d, cx, wall, roof, lit=True, w=330, h=250):
    x0, x1, top = cx - w / 2, cx + w / 2, BASE - h
    rrect(d, x0, top, x1, BASE, r=6, fill=wall)
    d.polygon([(P(x0 - 30), P(top)), (P(cx), P(top - 150)), (P(x1 + 30), P(top))], fill=roof, outline=INK, width=P(10))
    rrect(d, cx - 40, BASE - 130, cx + 40, BASE, r=6, fill=dark(wall, 0.7))
    rrect(d, x0 + 30, top + 40, x0 + 120, top + 120, r=6, fill=(255, 220, 120) if lit else (60, 64, 90))
    return top


def bulbs(d, x0, x1, y, t, on=1.0, sag=34, n=9):
    pts = [(x0 + (x1 - x0) * k / (n - 1), y + sag * math.sin(math.pi * k / (n - 1))) for k in range(n)]
    line(d, pts, 5)
    for k, (x, yy) in enumerate(pts):
        col = BULBS[(k + int(t * 4)) % 4] if on else (70, 70, 80)
        circ(d, x, yy + 16, 13, fill=col, w=5)


def roof_lights(d, cx, top, t, on=1.0, w=330):
    bulbs(d, cx - w / 2 - 20, cx, top - 140, t, on, sag=-60, n=6)
    bulbs(d, cx, cx + w / 2 + 20, top - 140, t, on, sag=-60, n=6)
    bulbs(d, cx - w / 2, cx + w / 2, top + 6, t, on)


def snowman(d, x, k=1.0, s=1.0, sing=False, t=0):
    if k <= 0.05: return
    s *= k
    for r, y in ((70, 70), (52, 182), (40, 268)):
        circ(d, x, BASE - y * s, r * s, fill=WHITE, w=9 * s)
    hy = BASE - 268 * s
    for sx in (-14, 14): circ(d, x + sx * s, hy - 6 * s, 6 * s, fill=INK, outline=None, w=0)
    d.polygon([(P(x), P(hy + 4 * s)), (P(x + 34 * s), P(hy + 10 * s)), (P(x), P(hy + 14 * s))], fill=ORANGE)
    if sing: circ(d, x, hy + 24 * s, (8 + 3 * math.sin(t * 9)) * s, fill=INK, outline=None, w=0)
    else: d.arc([P(x - 14 * s), P(hy + 10 * s), P(x + 14 * s), P(hy + 28 * s)], 20, 160, fill=INK, width=P(5 * s))
    rrect(d, x - 34 * s, hy - 70 * s, x + 34 * s, hy - 34 * s, r=4, fill=INK, outline=None, w=0)
    line(d, [(x - 50 * s, hy - 34 * s), (x + 50 * s, hy - 34 * s)], 9 * s)


def reindeer(d, x, s=1.0, glow=False, k=1.0, face=-1):
    if k <= 0.05: return
    s *= k
    c = (255, 230, 120) if glow else (200, 150, 100)
    if glow: circ(d, x, BASE - 190 * s, 230 * s, fill=(70, 70, 110), outline=None, w=0)
    for dx in (-80, -40, 40, 80): line(d, [(x + dx * s, BASE - 120 * s), (x + dx * s, BASE)], 11 * s)
    d.ellipse([P(x - 120 * s), P(BASE - 210 * s), P(x + 120 * s), P(BASE - 100 * s)], fill=c, outline=INK, width=P(10 * s))
    nx = x + face * 100 * s
    line(d, [(nx, BASE - 180 * s), (nx + face * 30 * s, BASE - 290 * s)], 14 * s)
    hx, hy = nx + face * 44 * s, BASE - 310 * s
    circ(d, hx, hy, 40 * s, fill=c, w=9 * s)
    circ(d, hx + face * 40 * s, hy + 6 * s, 12 * s, fill=RED, outline=None, w=0)
    circ(d, hx + face * 8 * s, hy - 8 * s, 6 * s, fill=INK, outline=None, w=0)
    for sx in (-1, 1):
        line(d, [(hx + sx * 16 * s, hy - 34 * s), (hx + sx * 40 * s, hy - 100 * s), (hx + sx * 70 * s, hy - 120 * s)], 8 * s)
        line(d, [(hx + sx * 34 * s, hy - 80 * s), (hx + sx * 64 * s, hy - 82 * s)], 8 * s)


def gingerbread(d, x, s=1.0, k=1.0):
    if k <= 0.05: return
    s *= k
    c = BROWN
    for dx in (-30, 30): line(d, [(x, BASE - 110 * s), (x + dx * 2 * s, BASE)], 34 * s, c)
    for dx in (-1, 1): line(d, [(x, BASE - 190 * s), (x + dx * 110 * s, BASE - 220 * s)], 34 * s, c)
    d.ellipse([P(x - 60 * s), P(BASE - 250 * s), P(x + 60 * s), P(BASE - 90 * s)], fill=c)
    circ(d, x, BASE - 300 * s, 56 * s, fill=c, outline=None, w=0)
    for sx in (-20, 20): circ(d, x + sx * s, BASE - 310 * s, 7 * s, fill=WHITE, outline=None, w=0)
    for y in (150, 190, 230): circ(d, x, BASE - y * s, 8 * s, fill=WHITE, outline=None, w=0)


def notes(d, x, y, t, n=3, col=YEL):
    for k in range(n):
        u = (t * 0.6 + k / n) % 1
        nx, ny = x + 60 * math.sin(u * 6 + k) + k * 50, y - 260 * u
        circ(d, nx, ny, 16, fill=col, w=6)
        line(d, [(nx + 14, ny), (nx + 14, ny - 60), (nx + 40, ny - 46)], 6)


def sign(d, x, y, txt, k=1, size=48, col=WHITE, txt_col=INK):
    if k <= 0.05: return
    w = tw(txt, size * k) / 2 + 30 * k
    rrect(d, x - w, y - size * k * 0.8, x + w, y + size * k * 0.8, r=14 * k, fill=col, w=8 * k)
    text(d, x, y, txt, size * k, txt_col)


def bubble_lines(d, cx, cy, lines, k, size=46):
    if k <= 0.05: return
    w = max(tw(s, size * k) for s in lines) / 2 + 40 * k
    h = (len(lines) * size * 1.25 * k) / 2 + 30 * k
    d.polygon([(P(cx + 30 * k), P(cy + h - 6)), (P(cx + 70 * k), P(cy + h + 60 * k)), (P(cx - 20 * k), P(cy + h - 6))], fill=WHITE, outline=INK, width=P(9))
    rrect(d, cx - w, cy - h, cx + w, cy + h, r=40 * k, fill=WHITE, w=9)
    d.polygon([(P(cx + 22 * k), P(cy + h - 12)), (P(cx + 60 * k), P(cy + h + 40 * k)), (P(cx - 12 * k), P(cy + h - 12))], fill=WHITE)
    for j, s in enumerate(lines):
        text(d, cx, cy + (j - (len(lines) - 1) / 2) * size * 1.25 * k, s, size * k)


def end_card(d, txt, k):
    if k <= 0.05: return
    sign(d, 540, 560, txt, k, 72, RED, WHITE)


def eyes(d, x, y, look=0, s=1.0):
    for sx in (-14, 14):
        circ(d, x + sx * s, y, 11 * s, fill=WHITE, outline=None, w=0)
        circ(d, x + sx * s + look * 4 * s, y, 5 * s, fill=INK, outline=None, w=0)


def glow(d, x, y, r, col, base=(24, 24, 36)):
    for k in range(6, 0, -1):
        rr = r * k / 6
        c = tuple(int(a + (b - a) * (1 - k / 6)) for a, b in zip(base, col))
        circ(d, x, y, rr, fill=c, outline=None, w=0)


SCENES_BY_PART = {
    1: [
        [("My new neighbor Greg put up so many Christmas lights, my bedroom glows at three in the morning.",) * 2],
        [("I asked nicely if he could turn them off at midnight.",) * 2, ('He said,', 'He said:'),
         ("festive spirit doesn't have a bedtime.", '"Festive spirit doesn\'t have a bedtime."')],
        [("Okay, Greg.",) * 2],
        [("That weekend, I bought one inflatable snowman.",) * 2, ("Just one.",) * 2,
         ("But I put it right in front of his driveway camera.",) * 2],
        [("He sent me a photo of it with three question marks.",) * 2, ("I sent back a photo of my bedroom, glowing.",) * 2],
        [("The next morning, there were two new inflatables in his yard.",) * 2, ("And they were pointed at my house.",) * 2],
    ],
    2: [
        [("So my neighbor Greg and I were in a Christmas lights war.",) * 2],
        [("By Wednesday, Greg had a twelve-foot glowing reindeer.",) * 2],
        [("By Thursday, I had a snowman choir that sang every hour.",) * 2],
        [("The whole street started taking sides.",) * 2, ("Mrs. Patel brought hot chocolate to my yard.",) * 2,
         ("The kid across the street drew us a scoreboard.",) * 2],
        [("Greg added a light show synced to music.",) * 2, ("I added a fog machine.",) * 2],
        [("Then on Friday night, every light on the block flickered...",) * 2, ("and went out.",) * 2,
         ("The whole street went dark.",) * 2, ("And everyone turned and looked at us.",) * 2],
    ],
    3: [
        [("So Greg and I had blown the power on the entire street.",) * 2,
         ("We stood in the dark while the whole block stared at us.",) * 2],
        [("Then Mrs. Patel lit a candle.",) * 2, ("The kid brought out a flashlight.",) * 2, ("Somebody started singing.",) * 2],
        [("And for the first time all week, the street was quiet...",) * 2, ("and kind of beautiful.",) * 2],
        [("Greg looked at me and said:",) * 2, ('"Midnight?"',) * 2, ("I said:",) * 2, ('"Midnight."',) * 2],
        [("Now his lights go off at twelve,",) * 2, ("my snowmen only sing at noon,",) * 2, ("and the scoreboard says it's a tie.",) * 2],
        [("The snowman choir lives in his garage now, though.",) * 2, ("He asked to keep it.",) * 2],
    ],
}


def pops(i, T):
    """Moments something pops on screen; also where the pop sound goes."""
    g = T['segs']
    P1 = [lambda: [], lambda: [g[2]['t0']], lambda: [], lambda: [g[0]['last'], g[1]['last']],
          lambda: [g[0]['last'], g[1]['last']], lambda: [g[0]['last'], g[1]['t1'] + 0.1]]
    P2 = [lambda: [0.3], lambda: [g[0]['last'] - 0.6], lambda: [g[0]['words'][5][0]], lambda: [g[1]['t0'], g[2]['last']],
          lambda: [g[1]['last']], lambda: [g[3]['t0'], g[3]['t1'] + 0.1]]
    P3 = [lambda: [g[1]['t0']], lambda: [g[0]['last'], g[1]['last']], lambda: [], lambda: [g[1]['t0'], g[3]['t0']],
          lambda: [g[2]['last']], lambda: [g[1]['t1'] + 0.1]]
    return {1: P1, 2: P2, 3: P3}[PART][i]()


def scene(d, i, t, T):
    g, pp = T['segs'], pops(i, T)
    bob = math.sin(t * 5) * 4
    getattr(sys.modules[__name__], f'p{PART}s{i}')(d, t, g, pp, bob)


# --- part 1 ---
def p1s0(d, t, g, pp, bob):
    c = BULBS[int(t * 4) % 4]
    d.rectangle([0, 0, W * S, H * S], fill=tuple(int(a * 0.8 + b * 0.2) for a, b in zip((34, 32, 58), c)))
    rrect(d, 600, 480, 960, 860, r=10, fill=c, w=12)
    line(d, [(780, 486), (780, 854)], 10); line(d, [(606, 670), (954, 670)], 10)
    rrect(d, 90, 1000, 820, 1180, r=24, fill=(120, 140, 200), w=10)
    rrect(d, 110, 920, 290, 1010, r=30, fill=WHITE, w=9)
    circ(d, 200, 900, 70, fill=WHITE, w=11)
    for sx in (-24, 24): circ(d, 200 + sx, 890, 14, fill=WHITE, w=5); circ(d, 200 + sx, 890, 6, fill=INK, outline=None, w=0)
    line(d, [(184, 932), (216, 932)], 6)
    rrect(d, 120, 1040, 820, 1200, r=24, fill=(90, 110, 180), w=10)
    rrect(d, 860, 1060, 1010, 1200, r=8, fill=(110, 80, 60), w=9)
    rrect(d, 880, 990, 990, 1060, r=8, fill=INK, outline=None, w=0)
    text(d, 935, 1025, '3:00', 40, RED)


def p1s1(d, t, g, pp, bob):
    sky(d, NIGHT)
    house(d, 240, (220, 200, 170), (150, 70, 60), lit=False)
    top = house(d, 820, (200, 220, 200), (80, 110, 90))
    roof_lights(d, 820, top, t)
    a = fig(d, 420, GROUND, shirt=BLUE, la=-20, ra=30 + bob, look=1, face='smile', t=t)
    b = fig(d, 640, GROUND, shirt=GREEN, la=-30, ra=24, look=-1, face='smug', lean=-bob, t=t + 1)
    bubble_lines(d, 640, b['top'] - 170, ['Festive spirit', "doesn't have", 'a bedtime.'], pop(t, pp[0]))


def p1s2(d, t, g, pp, bob):
    rays(d, (88, 92, 150), (100, 104, 166), t)
    fig(d, 540, GROUND, s=1.3, shirt=BLUE, la=-6, ra=6, face='flat', t=t + 2)
    text(d, 540, 520, 'OKAY, GREG.', 96, WHITE)


def p1s3(d, t, g, pp, bob):
    sky(d, NIGHT)
    top = house(d, 840, (200, 220, 200), (80, 110, 90))
    roof_lights(d, 840, top, t)
    line(d, [(560, BASE), (560, 760)], 10)
    rrect(d, 520, 720, 600, 770, r=8, fill=(70, 70, 80), w=8)
    circ(d, 524, 745, 12, fill=RED, outline=None, w=0)
    k = min(1.05, pop(t, pp[0], 0.6))
    snowman(d, 400, k, 1.25, t=t)
    fig(d, 150, GROUND, s=0.9, shirt=BLUE, la=-20, ra=160 if t > g[1]['t0'] else 30, look=1, face='smug', t=t)
    sign(d, 400, BASE - 420, 'JUST ONE.', pop(t, pp[1]), 40)


def phone(d):
    rrect(d, 250, 430, 830, 1330, r=60, fill=(30, 30, 40), w=12)
    rrect(d, 280, 470, 800, 1290, r=36, fill=(245, 245, 250), outline=None, w=0)
    text(d, 540, 520, 'Greg (next door)', 36, INK)
    line(d, [(300, 560), (780, 560)], 4, (200, 200, 210))


def p1s4(d, t, g, pp, bob):
    rays(d, (70, 74, 120), (82, 86, 136), t)
    phone(d)
    k1, k2 = pop(t, pp[0]), pop(t, pp[1])
    if k1 > 0.05:
        rrect(d, 310, 600, 310 + 260 * k1, 600 + 240 * k1, r=20, fill=NIGHT, w=6)
        if k1 > 0.9:
            circ(d, 440, 760, 40, fill=WHITE, w=5); circ(d, 440, 700, 28, fill=WHITE, w=5)
        rrect(d, 310, 860, 310 + 150 * k1, 930, r=30, fill=(225, 225, 232), outline=None, w=0)
        text(d, 310 + 75 * k1, 895, '???', 40 * k1)
    if k2 > 0.05:
        rrect(d, 770 - 260 * k2, 970, 770, 970 + 240 * k2, r=20, fill=BULBS[int(t * 4) % 4], w=6)
        if k2 > 0.9:
            rrect(d, 560, 1020, 720, 1160, r=6, fill=YEL, w=6)
            line(d, [(640, 1024), (640, 1156)], 6); line(d, [(564, 1090), (716, 1090)], 6)


def p1s5(d, t, g, pp, bob):
    sky(d, DAY, stars=False)
    house(d, 200, (220, 200, 170), (150, 70, 60), lit=False, w=300)
    house(d, 860, (200, 220, 200), (80, 110, 90), lit=False, w=300)
    reindeer(d, 610, 0.8, k=min(1, pop(t, pp[0] - 0.4)), face=-1)
    gingerbread(d, 800, 1.0, k=min(1, pop(t, pp[0] - 0.1)))
    fig(d, 360, GROUND, s=0.85, shirt=BLUE, la=-10, ra=10, look=1, face='o' if t > pp[0] else 'smile', t=t)
    end_card(d, 'PART 2 SOON', pop(t, pp[1]))


# --- part 2 ---
def p2s0(d, t, g, pp, bob):
    sky(d, NIGHT)
    for cx, wall, roof in ((230, (220, 200, 170), (150, 70, 60)), (850, (200, 220, 200), (80, 110, 90))):
        top = house(d, cx, wall, roof, w=300)
        roof_lights(d, cx, top, t + cx, w=300)
    fig(d, 400, GROUND, shirt=BLUE, la=-30, ra=40, look=1, face='smug', t=t)
    fig(d, 680, GROUND, shirt=GREEN, la=-40, ra=30, look=-1, face='smug', t=t + 1)
    sign(d, 540, 560, 'VS', pop(t, pp[0]), 90, RED, WHITE)


def p2s1(d, t, g, pp, bob):
    sky(d, NIGHT)
    k = min(1, pop(t, pp[0], 0.5))
    reindeer(d, 470, 1.6, glow=True, k=k, face=1)
    fig(d, 880, GROUND, shirt=GREEN, la=-150, ra=20, look=-1, face='smug', t=t)
    sign(d, 470, 480, '12 FT', k, 54, YEL)


def p2s2(d, t, g, pp, bob):
    sky(d, NIGHT)
    k = min(1, pop(t, pp[0], 0.5))
    for j, x in enumerate((200, 420, 640)):
        snowman(d, x, k, 1.0, sing=True, t=t + j)
        if k >= 1: notes(d, x - 30, BASE - 330, t + j * 0.3, 1)
    fig(d, 880, GROUND, shirt=BLUE, la=-140, ra=20, look=-1, face='big', t=t)


def p2s3(d, t, g, pp, bob):
    sky(d, NIGHT)
    house(d, 230, (220, 200, 170), (150, 70, 60), w=300)
    house(d, 850, (200, 220, 200), (80, 110, 90), w=300)
    fig(d, 420, GROUND, s=0.9, shirt=BLUE, la=-20, ra=20, look=1, face='smile', t=t)
    fig(d, 660, GROUND, s=0.9, shirt=GREEN, la=-20, ra=20, look=-1, face='smug', t=t + 1)
    if t >= pp[0] - 0.05:
        a = fig(d, 150, GROUND, s=0.85, shirt=PURPLE, la=-20, ra=110, look=1, face='smile', t=t + 2)
        rrect(d, a['rh'][0] - 22, a['rh'][1] - 60, a['rh'][0] + 22, a['rh'][1], r=6, fill=(140, 90, 60), w=7)
    if t >= pp[1] - 0.3:
        k = fig(d, 920, GROUND, s=0.62, shirt=YEL, la=-150, ra=150, look=-1, face='big', t=t)
        sign(d, 920, k['top'] - 70, 'GREG 3 | ME 3', pop(t, pp[1]), 34)


def p2s4(d, t, g, pp, bob):
    flash = BULBS[int(t * 6) % 4]
    sky(d, NIGHT)
    for k in range(4):
        a = math.radians(-120 + 25 * k + 20 * math.sin(t * 3 + k))
        d.polygon([(P(840), P(BASE - 300)), (P(840 + 1400 * math.cos(a) - 60), P(BASE - 300 + 1400 * math.sin(a))),
                   (P(840 + 1400 * math.cos(a) + 60), P(BASE - 300 + 1400 * math.sin(a)))], fill=dark(BULBS[(k + int(t * 6)) % 4], 0.55))
    top = house(d, 840, (200, 220, 200), (80, 110, 90), w=300)
    roof_lights(d, 840, top, t * 2, w=300)
    notes(d, 760, BASE - 480, t, 3, flash)
    fig(d, 560, GROUND, s=0.9, shirt=GREEN, la=-150, ra=150, look=1, face='big', t=t)
    k = pop(t, pp[0])
    if k > 0.05:
        for j in range(7):
            u = (t * 0.3 + j / 7) % 1
            circ(d, 60 + j * 60 + 40 * math.sin(t + j), BASE - 40 - 380 * u, (70 + 50 * u) * min(k, 1), fill=(200, 204, 220), outline=None, w=0)
        fig(d, 200, GROUND, s=0.9, shirt=BLUE, la=-150, ra=40, look=1, face='smug', t=t)


def p2s5(d, t, g, pp, bob):
    out = t >= g[1]['last'] + 0.15
    flick = g[0]['last'] - 0.2 <= t < g[1]['last'] + 0.15 and int(t * 14) % 3 == 0
    if out or flick:
        d.rectangle([0, 0, W * S, H * S], fill=(14, 14, 22))
        if t >= pp[0]:
            for j, (x, y) in enumerate(((120, 700), (300, 560), (900, 640), (760, 520), (160, 1000), (950, 1060), (540, 450))):
                eyes(d, x, y, look=1 if x < 540 else -1)
            eyes(d, 470, 1020, 0, 1.2); eyes(d, 610, 1020, 0, 1.2)
        end_card(d, 'PART 3 SOON', pop(t, pp[1]))
        return
    sky(d, NIGHT)
    for cx, wall, roof in ((230, (220, 200, 170), (150, 70, 60)), (850, (200, 220, 200), (80, 110, 90))):
        top = house(d, cx, wall, roof, w=300)
        roof_lights(d, cx, top, t + cx, w=300)
    reindeer(d, 620, 0.7, glow=True, face=-1)
    snowman(d, 420, 1, 0.8, sing=True, t=t)


# --- part 3 ---
def p3s0(d, t, g, pp, bob):
    d.rectangle([0, 0, W * S, H * S], fill=(14, 14, 22))
    for x in (440, 640):
        circ(d, x, 880, 84, fill=(40, 40, 56), outline=None, w=0)
        eyes(d, x, 876, 0, 1.3)
    line(d, [(712, 812), (718, 834)], 8, (120, 170, 255))
    if t >= pp[0]:
        for j, (x, y) in enumerate(((120, 700), (260, 540), (900, 640), (800, 500), (140, 1060), (960, 1080), (540, 440))):
            eyes(d, x, y, look=1 if x < 540 else -1)


def p3s1(d, t, g, pp, bob):
    d.rectangle([0, 0, W * S, H * S], fill=(14, 14, 22))
    if t >= pp[0] - 0.1:
        glow(d, 260, 900, 320, (255, 190, 110))
        a = fig(d, 260, GROUND, s=0.9, shirt=PURPLE, la=-20, ra=120, look=1, face='smile', t=t)
        rrect(d, a['rh'][0] - 10, a['rh'][1] - 70, a['rh'][0] + 10, a['rh'][1], r=4, fill=WHITE, w=5)
        circ(d, a['rh'][0], a['rh'][1] - 84, 12 + 2 * math.sin(t * 12), fill=YEL, outline=None, w=0)
    if t >= pp[1] - 0.1:
        k = fig(d, 820, GROUND, s=0.62, shirt=YEL, la=-20, ra=130, look=-1, face='big', t=t)
        hx, hy = k['rh']
        d.polygon([(P(hx), P(hy)), (P(hx - 400), P(hy - 420)), (P(hx - 140), P(hy - 520))], fill=(80, 80, 60))
        rrect(d, hx - 16, hy - 16, hx + 16, hy + 16, r=4, fill=(70, 70, 80), w=6)
    if t >= g[2]['t0']:
        notes(d, 480, 760, t, 4, YEL)


def p3s2(d, t, g, pp, bob):
    sky(d, (22, 26, 52), ground=(52, 58, 92))
    house(d, 230, (110, 100, 90), (80, 40, 40), lit=False, w=300)
    house(d, 850, (100, 110, 100), (40, 60, 50), lit=False, w=300)
    for j in range(9):
        x = 80 + j * 115
        glow(d, x, BASE + 50, 54, (255, 200, 120), (52, 58, 92))
        rrect(d, x - 9, BASE + 30, x + 9, BASE + 76, r=3, fill=WHITE, w=4)
        circ(d, x, BASE + 18, 9 + 2 * math.sin(t * 10 + j), fill=YEL, outline=None, w=0)
    for j in range(40):
        x, y = (j * 137) % 1080, (j * 251 + t * 90) % 900 + 380
        circ(d, x, y, 5, fill=WHITE, outline=None, w=0)


def p3s3(d, t, g, pp, bob):
    d.rectangle([0, 0, W * S, H * S], fill=(26, 24, 34))
    glow(d, 540, 960, 520, (230, 170, 110))
    shake = min(1, pop(t, pp[1], 0.5))
    a = fig(d, 380, GROUND, shirt=BLUE, la=-20, ra=24 + 66 * shake, look=1, face='smile' if shake else 'flat', t=t)
    b = fig(d, 700, GROUND, shirt=GREEN, la=-24 - 66 * shake, ra=20, look=-1, face='smile', t=t + 1)
    bubble_lines(d, 760, b['top'] - 150, ['Midnight?'], pop(t, pp[0]), 54)
    bubble_lines(d, 330, a['top'] - 150, ['Midnight.'], pop(t, pp[1]), 54)


def p3s4(d, t, g, pp, bob):
    sky(d, DAY, stars=False)
    top = house(d, 850, (200, 220, 200), (80, 110, 90), lit=False, w=300)
    circ(d, 850, top - 60, 50, fill=WHITE, w=8)
    line(d, [(850, top - 60), (850, top - 100)], 7)
    sign(d, 850, top - 240, 'OFF AT 12', 1, 36)
    snowman(d, 180, 1, 0.8)
    snowman(d, 360, 1, 0.8)
    sign(d, 270, 640, 'NOON ONLY', 1 if t >= g[1]['t0'] else 0, 36, YEL)
    k = fig(d, 590, GROUND, s=0.62, shirt=YEL, la=-150, ra=150, face='big', t=t)
    sign(d, 590, k['top'] - 70, "IT'S A TIE", pop(t, pp[0]), 40, RED, WHITE)


def p3s5(d, t, g, pp, bob):
    sky(d, NIGHT)
    rrect(d, 120, 560, 960, BASE, r=10, fill=(200, 220, 200), w=12)
    rrect(d, 180, 680, 900, BASE, r=6, fill=(60, 64, 80), w=10)
    for j, x in enumerate((300, 480, 660)):
        snowman(d, x, 1, 0.85, sing=True, t=t + j)
    notes(d, 420, 900, t, 3)
    fig(d, 820, GROUND, s=0.9, shirt=GREEN, la=-110, ra=20, look=-1, face='smile', t=t)
    end_card(d, 'NEW STORY TOMORROW', pop(t, pp[0]))


SCENES = SCENES_BY_PART[PART]
TITLE = f'CHRISTMAS LIGHTS WAR · PART {PART}'
# 1-2 short lines shown huge in the first 1.8 s: the scroll-stopper. Every episode needs one.
HOOK = {1: ["MY NEIGHBOR'S LIGHTS", 'RUINED MY SLEEP'], 2: ['IT GOT OUT', 'OF HAND'],
        3: ['WE BLEW THE POWER', 'ON THE WHOLE STREET']}[PART]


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
