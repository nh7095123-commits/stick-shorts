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
TITLE = 'MY ROOMMATE LABELS EVERYTHING · PART 3'
# 1-2 short lines shown huge in the first 1.8 s: the scroll-stopper. Every episode needs one.
HOOK = ['I CAUGHT HIM', 'AT 2AM']
GREEN = (92, 172, 104)  # the narrator's favourite hoodie

# scenes -> segments of (spoken text, caption text)
SCENES = [
    [('So I caught Dave at two a.m.,', 'So I caught Dave at 2 A.M.,'), ('holding my hoodie.',) * 2],
    [('I said,',) * 2, ('Dave, what is wrong with you?',) * 2],
    [('He said, I found it on the couch.',) * 2, ("Someone's been taking my stuff too.",) * 2],
    [("I didn't believe him.",) * 2],
    [('Then we heard it.',) * 2, ('A click.',) * 2],
    [('Then the sound',) * 2, ('of a label printing.',) * 2],
    [('We followed it to the couch',) * 2, ('and looked under.',) * 2],
    [('There was everything.',) * 2, ('My headphones.',) * 2, ('His socks.',) * 2, ('Half a sandwich.',) * 2],
    [('And the cat,',) * 2, ('asleep on my label maker.',) * 2],
    [('The screen still said:',) * 2, ("Dave's now.", '"Dave\'s now."')],
    [('I typed that.',) * 2, ('Last week.',) * 2, ('As a joke on Dave.',) * 2],
    [('So now I owe Dave an apology.',) * 2, ('And the cat owes me a hoodie.',) * 2],
]
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # long tail: the comment card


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

def sign(d, x, y, txt, k=1, size=48, col=WHITE, txt_col=INK):
    if k <= 0.05: return
    w, h = tw(txt, size * k) / 2 + 36 * k, size * k * 0.85
    rrect(d, x - w, y - h, x + w, y + h, r=22 * k, fill=col, w=9 * k)
    text(d, x, y, txt, size * k, txt_col)

def glow(d, x, y, r, col, base):
    for k in range(6, 0, -1):
        c = tuple(int(a + (b - a) * (1 - k / 6)) for a, b in zip(base, col))
        circ(d, x, y, r * k / 6, fill=c, outline=None, w=0)

def eyes(d, x, y, look=0, s=1.0, col=WHITE):
    for sx in (-14, 14):
        circ(d, x + sx * s, y, 11 * s, fill=col, outline=None, w=0)
        circ(d, x + sx * s + look * 4 * s, y, 5 * s, fill=INK, outline=None, w=0)


# ---------- props (from part 2) ----------
NIGHT_WALL, NIGHT_FLOOR = (40, 48, 86), (66, 60, 92)

def night_room(d, lamp_x=None):
    d.rectangle([0, 0, W * S, H * S], fill=NIGHT_WALL)
    d.rectangle([0, P(GROUND - 46), W * S, H * S], fill=NIGHT_FLOOR)
    line(d, [(-20, GROUND - 46), (W + 20, GROUND - 46)], 10)
    rrect(d, 70, 440, 300, 690, r=18, fill=(22, 28, 58))  # window, moon outside
    circ(d, 230, 510, 34, fill=(236, 232, 200), outline=None, w=0)
    line(d, [(185, 446), (185, 684)], 8); line(d, [(76, 565), (294, 565)], 8)
    if lamp_x is not None: glow(d, lamp_x, 840, 300, (150, 130, 110), NIGHT_WALL)
    SH[0] = dark(NIGHT_FLOOR, 0.75)

def nightstand(d, x, lamp=True):
    rrect(d, x - 110, GROUND - 230, x + 110, GROUND - 40, r=12, fill=(120, 86, 64), w=9)
    line(d, [(x - 40, GROUND - 140), (x + 40, GROUND - 140)], 7)
    if lamp:
        line(d, [(x - 60, GROUND - 236), (x - 60, GROUND - 330)], 9)
        d.polygon([(P(x - 110), P(GROUND - 320)), (P(x - 10), P(GROUND - 320)), (P(x - 35), P(GROUND - 410)), (P(x - 85), P(GROUND - 410))],
                  fill=(255, 226, 150), outline=INK, width=P(8))
    return GROUND - 236  # top surface

def headphones(d, x, y, k=1.0):
    if k <= 0.05: return
    d.arc([P(x - 60 * k), P(y - 70 * k), P(x + 60 * k), P(y + 50 * k)], 180, 360, fill=INK, width=P(12 * k))
    for sx in (-1, 1): rrect(d, x + sx * 60 * k - 20 * k, y - 20 * k, x + sx * 60 * k + 20 * k, y + 30 * k, r=12 * k, fill=RED, w=8 * k)

def poof(d, x, y, t, t0, r=90):
    u = (t - t0) / 0.5
    if not 0 <= u < 1: return
    for a in range(0, 360, 45):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        line(d, [(x + ca * r * (0.4 + u), y + sa * r * (0.4 + u)), (x + ca * r * (0.7 + u), y + sa * r * (0.7 + u))], 8 * (1 - u) + 2, WHITE)

def hoodie(d, x, y, k=1.0, col=GREEN):
    """Hoodie hanging flat, top of the hood at (x, y)."""
    if k <= 0.05: return
    circ(d, x, y + 50 * k, 48 * k, fill=col, w=9 * k)
    circ(d, x, y + 58 * k, 26 * k, fill=dark(col, 0.6), outline=None, w=0)
    for sx in (-1, 1):
        d.polygon([(P(x + sx * 80 * k), P(y + 100 * k)), (P(x + sx * 150 * k), P(y + 230 * k)), (P(x + sx * 115 * k), P(y + 250 * k)), (P(x + sx * 70 * k), P(y + 160 * k))],
                  fill=col, outline=INK, width=P(8 * k))
    rrect(d, x - 85 * k, y + 90 * k, x + 85 * k, y + 280 * k, r=24 * k, fill=col, w=9 * k)
    rrect(d, x - 50 * k, y + 200 * k, x + 50 * k, y + 250 * k, r=14 * k, fill=dark(col, 0.85), w=6 * k)
    for sx in (-14, 14): line(d, [(x + sx * k, y + 100 * k), (x + sx * k, y + 150 * k)], 5 * k, WHITE)

def outlet(d, x, y, cable=True):
    rrect(d, x - 60, y - 80, x + 60, y + 80, r=14, fill=(236, 236, 230), w=8)
    for yy in (-36, 36):
        line(d, [(x - 16, y + yy - 12), (x - 16, y + yy + 2)], 7); line(d, [(x + 16, y + yy - 12), (x + 16, y + yy + 2)], 7)
    if cable:
        rrect(d, x - 34, y + 8, x + 34, y + 70, r=10, fill=WHITE, w=7)
        line(d, [(x, y + 70), (x + 10, y + 120), (x + 120, y + 130), (x + 200, y + 90)], 9)
        rrect(d, x + 190, y + 60, x + 260, y + 110, r=8, fill=(60, 62, 70), w=6)

def clock(d, x, y, s, k=1.0):
    rrect(d, x - 110 * k, y - 56 * k, x + 110 * k, y + 56 * k, r=16 * k, fill=(20, 20, 26), w=8 * k)
    text(d, x, y, s, 64 * k, RED)

def bowl(d, x, y):
    d.chord([P(x - 60), P(y - 50), P(x + 60), P(y + 50)], 0, 180, fill=WHITE, outline=INK, width=P(8))
    line(d, [(x - 60, y), (x + 60, y)], 8)
    line(d, [(x + 20, y - 4), (x + 70, y - 70)], 8, (150, 150, 150))

def notes(d, x, y, t, n=3):
    for j in range(n):
        u = (t * 0.8 + j / n) % 1
        nx, ny = x + math.sin(u * 6 + j) * 30 + j * 30, y - u * 160
        circ(d, nx, ny, 12, fill=INK, outline=None, w=0); line(d, [(nx + 10, ny), (nx + 10, ny - 44)], 6)


# ---------- props (new for part 3) ----------
LIT_WALL, LIT_FLOOR = (250, 228, 160), (190, 150, 110)  # the hallway with the light on

def lit_hall(d):
    d.rectangle([0, 0, W * S, H * S], fill=LIT_WALL)
    d.rectangle([0, P(GROUND - 46), W * S, H * S], fill=LIT_FLOOR)
    line(d, [(-20, GROUND - 46), (W + 20, GROUND - 46)], 10); SH[0] = (160, 124, 90)
    glow(d, 540, 480, 220, (255, 250, 220), LIT_WALL); circ(d, 540, 470, 26, fill=WHITE, w=7)
    rrect(d, 150, 700, 210, 790, r=8, fill=WHITE, w=6); line(d, [(180, 730), (180, 755)], 8)

def say(d, cx, cy, s, k, size=60):
    """Speech bubble that always fits inside the frame."""
    bubble(d, cx, cy, s, k, min(size, size * 820 / tw(s, size)))

def sock(d, x, y, k=1.0, col=BLUE):
    if k <= 0.05: return
    pts = [(x - 30, y - 90), (x + 30, y - 90), (x + 30, y + 10), (x + 90, y + 30), (x + 90, y + 70), (x - 30, y + 70)]
    d.polygon([(P(x + (px - x) * k), P(y + (py - y) * k)) for px, py in pts], fill=col, outline=INK, width=P(8 * k))
    line(d, [(x - 30 * k, y - 60 * k), (x + 30 * k, y - 60 * k)], 6 * k, WHITE)

def sandwich(d, x, y, k=1.0):
    if k <= 0.05: return
    def tri(dy, col):
        d.polygon([(P(x - 80 * k), P(y + 50 * k + dy)), (P(x + 80 * k), P(y + 50 * k + dy)), (P(x - 80 * k), P(y - 70 * k + dy))],
                  fill=col, outline=INK, width=P(8 * k))
    tri(8 * k, (240, 210, 150)); line(d, [(x - 80 * k, y + 40 * k), (x + 70 * k, y + 40 * k)], 10 * k, (110, 180, 90)); tri(-14 * k, (250, 226, 170))

def big_label_maker(d, x, y, k=1.0, screen="DAVE'S NOW", cursor=True, t=0):
    rrect(d, x - 300 * k, y - 170 * k, x + 300 * k, y + 170 * k, r=50 * k, fill=BLUE, w=12 * k)
    rrect(d, x - 240 * k, y - 120 * k, x + 240 * k, y + 10 * k, r=16 * k, fill=(200, 235, 255), w=9 * k)
    text(d, x - 10 * k, y - 55 * k, screen + ('_' if cursor and t % 0.8 < 0.4 else ' '), 52 * k, INK)
    for j in range(5): rrect(d, x - 230 * k + j * 96 * k, y + 50 * k, x - 160 * k + j * 96 * k, y + 120 * k, r=12 * k, fill=WHITE, w=7 * k)

def sleeping_cat(d, x, y, t):
    """Cat curled up asleep, bottom at (x, y)."""
    br = 1 + 0.04 * math.sin(t * 3)  # breathing
    d.ellipse([P(x - 170 * br), P(y - 140 * br), P(x + 170 * br), P(y)], fill=(244, 196, 120), outline=INK, width=P(11))
    line(d, [(x - 150, y - 30), (x - 40, y + 10), (x + 120, y - 10)], 14)  # tail wrapped round
    hx, hy = x + 110, y - 90
    for sgn in (-1, 1):
        d.polygon([(P(hx + sgn * 44), P(hy - 20)), (P(hx + sgn * 40), P(hy - 78)), (P(hx + sgn * 6), P(hy - 44))],
                  fill=(244, 196, 120), outline=INK, width=P(9))
    circ(d, hx, hy, 56, fill=(244, 196, 120), w=11)
    for sx in (-20, 20): d.arc([P(hx + sx - 14), P(hy - 14), P(hx + sx + 14), P(hy + 10)], 20, 160, fill=INK, width=P(6))
    for j in range(3):
        u = (t * 0.6 + j / 3) % 1
        text(d, hx + 90 + u * 80, hy - 90 - u * 160, 'z', (40 + 30 * u), (90, 90, 110))

def hooded_cat(d, x, y, t):
    cat(d, x, y, t, tag=0)
    hx, hy = x + 62, y - 150  # cat() head centre
    d.pieslice([P(hx - 70), P(hy - 80), P(hx + 70), P(hy + 60)], 180, 360, fill=GREEN, outline=INK, width=P(10))  # hood up
    d.chord([P(x - 95), P(y - 130), P(x + 75), P(y)], 200, 340, fill=GREEN, outline=INK, width=P(10))  # hoodie on the body

def press(d, x, y, k):
    if k <= 0.05: return
    for a in range(0, 360, 40):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        line(d, [(x + ca * 70 * k, y + sa * 70 * k), (x + ca * 110 * k, y + sa * 110 * k)], 9, YEL)


# ---------- scenes ----------
DAVES = "DAVE'S NOW"
LIVING = ((200, 214, 236), (150, 140, 170))

def pops(i, T):
    """Moments something pops on screen; also where the pop sound goes."""
    g = T['segs']
    if i == 0: return [g[1]['words'][2][0]]
    if i == 1: return [g[1]['t0']]
    if i == 2: return [g[0]['t0'] + 0.2, g[1]['t0']]
    if i == 3: return [g[0]['words'][2][0]]
    if i == 4: return [g[1]['words'][1][0]]
    if i == 5: return [g[1]['words'][3][0]]
    if i == 6: return [g[1]['t0']]
    if i == 7: return [g[0]['words'][2][0], g[1]['words'][1][0], g[2]['words'][1][0], g[3]['words'][2][0]]
    if i == 8: return [g[0]['words'][2][0]]
    if i == 9: return [g[1]['t0']]
    if i == 10: return [g[0]['t0'], g[2]['words'][3][0]]
    return [g[0]['words'][6][0], g[1]['words'][2][0], g[1]['t1'] + 0.3]

def scene(d, i, t, T):
    g, pp = T['segs'], pops(i, T)
    bob = math.sin(t * 5) * 4
    if i == 0:  # caught: the narrator storms in, Dave frozen with the hoodie
        lit_hall(d)
        x = 230 - 160 * max(0, 1 - t / 0.5)
        fig(d, x, GROUND, shirt=ORANGE, la=-20 + bob, ra=-95, lean=8, look=1, face='big', t=t)
        b = fig(d, 700, GROUND, shirt=BLUE, la=-30, ra=130, look=-1, face='o', t=0.5)
        hx, hy = b['rh']
        hoodie(d, hx, hy - 10, 0.85 * (1 + 0.15 * (pop(t, pp[0]) if t >= pp[0] else 0)))
        if t >= pp[0]:
            r = 170 + 8 * math.sin(t * 10)
            d.ellipse([P(hx - r), P(hy + 120 - r), P(hx + r), P(hy + 120 + r)], outline=RED, width=P(10))
    elif i == 1:  # close on the narrator, shouting
        lit_hall(d)
        shake = math.sin(t * 40) * 6 if t >= pp[0] else 0
        fig(d, 360 + shake, GROUND + 160, s=1.45, shirt=ORANGE, la=-150 + bob * 3, ra=150 - bob * 3, look=1, face='big', t=t)
        say(d, 600, 560, 'WHAT IS WRONG WITH YOU?!', pop(t, pp[0]), 60)
    elif i == 2:  # Dave: he found it on the couch, and his stuff is gone too
        d.rectangle([0, 0, W * S, H * S], fill=LIT_WALL); d.rectangle([0, P(GROUND - 46), W * S, H * S], fill=LIT_FLOOR)
        line(d, [(-20, GROUND - 46), (W + 20, GROUND - 46)], 10); SH[0] = (160, 124, 90)
        couch(d, 820, GROUND - 120)
        b = fig(d, 420, GROUND, shirt=BLUE, la=-150 + bob, ra=-100, lean=-4, look=1, face='o', t=t)  # points at the couch
        hoodie(d, b['lh'][0], b['lh'][1] - 20, 0.6)
        if t < pp[1]: say(d, 560, 560, 'I FOUND IT ON THE COUCH', pop(t, pp[0]), 56)
        else:
            say(d, 560, 560, 'MY STUFF IS GONE TOO!', pop(t, pp[1]), 56)
            label(d, 440, GROUND - 40, pop(t, pp[1] + 0.2), 34, 'NO SOCKS')  # bare feet
    elif i == 3:  # the narrator doesn't buy it
        lit_hall(d)
        a = fig(d, 300, GROUND, shirt=ORANGE, la=48, ra=-48, look=1, face='smug', t=t)
        b = fig(d, 780, GROUND, shirt=BLUE, la=-30, ra=30, look=-1, face='flat', t=t + 1)
        for j in range(2):  # Dave sweats
            u = (t * 1.2 + j / 2) % 1
            circ(d, b['head'][0] + 95, b['head'][1] - 40 + u * 120, 12, fill=(120, 190, 250), w=5)
        sign(d, a['head'][0] + 20, a['top'] - 90, 'SURE.', pop(t, pp[0]), 64, WHITE)
    elif i == 4:  # dark living room: a click
        night_room(d, lamp_x=None); couch(d, 700, GROUND - 120)
        eyes(d, 200, 860, 1, 1.4); eyes(d, 330, 860, 1, 1.4)
        k = pop(t, pp[0])
        if k > 0.05:
            text(d, 700, 900 + math.sin(t * 30) * 4, 'CLICK', 120 * k, YEL)
            press(d, 700, 900, k)
    elif i == 5:  # a label prints itself from under the couch
        night_room(d, lamp_x=None); couch(d, 700, GROUND - 120)
        eyes(d, 200, 860, 1, 1.4); eyes(d, 330, 860, 1, 1.4)
        n = max(0, t - 0.15) * 260
        if n > 0:  # a white strip sliding out from under the couch
            x0 = 540 - min(n, 380)
            rrect(d, x0, GROUND - 30, 540, GROUND + 10, r=6, fill=WHITE, w=5)
        if t >= pp[0]:
            for j, s in enumerate(('B', 'Z', 'Z', 'Z', 'T')):
                text(d, 470 + j * 60, 1000 + math.sin(t * 25 + j) * 10, s, 80, (200, 200, 230))
    elif i == 6:  # both crawl to the couch and look under
        night_room(d, lamp_x=None)
        couch(d, 540, GROUND - 200)
        d.rectangle([P(370), P(GROUND - 90), P(710), P(GROUND - 40)], fill=(10, 10, 18))  # the gap under it
        fig(d, 200, GROUND + 40, shirt=ORANGE, la=-60, ra=-130, lean=60 + bob, look=1, face='o', t=t)
        fig(d, 880, GROUND + 40, shirt=BLUE, la=130, ra=60, lean=-60 - bob, look=-1, face='o', t=t + 0.7)
        k = pop(t, pp[0])
        if k > 0.05:  # flashlight beam into the gap
            d.polygon([(P(330), P(GROUND - 230)), (P(560), P(GROUND - 90)), (P(560), P(GROUND - 40))], fill=(255, 236, 150))
            text(d, 540, 700, '?', 130 * k, YEL)
    elif i == 7:  # under the couch: the whole stash, labelled
        d.rectangle([0, 0, W * S, H * S], fill=(26, 26, 40))
        d.rectangle([0, 0, W * S, P(470)], fill=(190, 214, 240)); line(d, [(-20, 470), (W + 20, 470)], 12)  # couch bottom
        for k in range(6): line(d, [(80 + k * 190, 470), (60 + k * 190, 520)], 10)  # fringe
        glow(d, 540, 900, 520, (120, 110, 80), (26, 26, 40))
        items = [(headphones, 300, 760), (sock, 780, 760), (sandwich, 540, 1100)]
        stash_t0 = pp[0]
        if t >= stash_t0: label(d, 540, 600, pop(t, stash_t0), 54, 'THE STASH')
        for (fn, x, y), tp in zip(items, pp[1:]):
            k = pop(t, tp)
            if k <= 0.05: continue
            fn(d, x, y, k)
            label(d, x, y + 140 * k if fn is not sandwich else y + 120 * k, k, 30, DAVES)
    elif i == 8:  # the cat, asleep on the label maker
        night_room(d, lamp_x=540)
        k = pop(t, pp[0])
        big_label_maker(d, 540, GROUND - 120, 0.8, screen='', cursor=False)
        if k > 0.05: sleeping_cat(d, 540, GROUND - 210 + 30 * (1 - k), t)
        if t >= pp[0]: label(d, 300, 600, pop(t, pp[0] + 0.3), 50, 'DAVE?')  # the cat is the other Dave
    elif i == 9:  # close on the screen
        d.rectangle([0, 0, W * S, H * S], fill=(30, 32, 52))
        z = 1 + 0.25 * pop(t, pp[0]) if t >= pp[0] else 1
        big_label_maker(d, 540, 880, 1.25 * z, screen=DAVES, t=t)
    elif i == 10:  # flashback: last week, the narrator typing it as a joke
        d.rectangle([0, 0, W * S, H * S], fill=(236, 214, 176))
        d.rectangle([0, P(GROUND - 46), W * S, H * S], fill=(206, 176, 132))
        line(d, [(-20, GROUND - 46), (W + 20, GROUND - 46)], 10); SH[0] = (180, 150, 110)
        sign(d, 540, 520, 'LAST WEEK', pop(t, pp[0]), 56, YEL)
        a = fig(d, 330, GROUND, shirt=ORANGE, la=-10, ra=-60, look=1, face='smug', t=t)
        label_maker(d, a['rh'][0] + 40, a['rh'][1] - 10)
        b = fig(d, 800, GROUND, shirt=BLUE, la=-20 + bob, ra=20 - bob, look=1, face='smile', t=t + 1)
        notes(d, b['head'][0] + 60, b['top'] - 20, t)
        k = pop(t, pp[1])
        if k > 0.05: label(d, a['head'][0] + 160, a['top'] - 60, k, 46, DAVES)
    else:  # payoff: apology to Dave, the cat in the narrator's hoodie
        room(d, *LIVING, 'living')
        a = fig(d, 230, GROUND, shirt=ORANGE, la=-30, ra=-60 + bob, look=1, face='flat', t=t)
        fig(d, 560, GROUND, shirt=BLUE, la=-20, ra=20, look=-1, face='smug', t=t + 1)
        k = pop(t, pp[0])
        if k > 0.05 and t < pp[2]: say(d, 420, 570, 'SORRY, DAVE.', k, 60)
        if t >= pp[1]: hooded_cat(d, 880, GROUND, t)
        else: cat(d, 880, GROUND, t, tag=1)
        sign(d, 540, 560, 'WHO OWES WHO', pop(t, pp[2]), 76, RED, WHITE)
        k = pop(t, pp[2] + 0.15)
        if k > 0.05:
            sign(d, 540, 700, 'AN APOLOGY?', k, 76, RED, WHITE)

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
    ts = min(46, 46 * 900 / tw(TITLE, 46))  # fit the pill inside the frame
    w = tw(TITLE, ts) / 2 + 40
    rrect(d, 540 - w, 300, 540 + w, 400, r=50, fill=WHITE, w=8)  # inside SAFE: survives a 1:1.4 crop (iPhone Duo) and the top app bar
    text(d, 540, 350, TITLE, ts, INK)
    caption(d, t, T)
    if i == 0 and t < 1.8 and HOOK:
        k = pop(t, -0.25, 0.25) * min(1, (1.8 - t) / 0.25) * (1 + 0.03 * math.sin(t * 18))
        if k > 0.05:
            size = 84 * k * min(1, 940 / max(tw(l, 84) + 80 for l in HOOK))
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
        preview(timing, [(0, .1), (0, .8), (1, .7), (2, .4), (2, .9), (3, .7), (4, .8), (5, .8), (6, .8), (7, .95), (8, .8), (9, .8), (10, .8), (11, .5), (11, .99)])
    else:
        render(timing)
