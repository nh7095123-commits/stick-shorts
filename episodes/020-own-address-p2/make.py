"""The 911 Call From My Own Address, Part 2 (comic style, adult thriller). Usage: make.py preview | render [--force]"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, text, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.15, 1.4
PART, HOOK, END_CARD, END_Y = 2, ['SOMEONE LIVED', 'IN MY WALLS'], 'FOLLOW FOR PART 3', 1060
HOOK_Y = 560
SCENES = [
    [('serious', 'A 911 call came from my house'), ('serious', 'while I was at work.'), ('creeped out', 'Police found a hidden crawlspace behind my closet.')],
    [('dramatic whisper', 'A sleeping bag.'), ('nervous', 'My spare key.'), ('creeped out', 'Photos of me sleeping.'), ('scared', 'Hundreds of them.')],
    [('dramatic whisper', 'And an old toy tape recorder.'), ('nervous', 'The officer pressed play.')],
    [('dramatic whisper', 'A little girl whispered,'), ('dramatic whisper', '"There\'s a man in the closet."'), ('gasps', 'That was my voice.')],
    [('shocked', 'I recorded that when I was seven.'), ('nervous', "In my parents' house."), ('creeped out', 'Four hundred miles away.')],
    [('dramatic whisper', 'Whoever lives in my walls...'), ('creeped out', 'used to live in theirs.')],
]
ONE = (26, 60, 1054, 1860)
TOP, BOT = (26, 60, 1054, 950), (26, 970, 1054, 1860)
ADDR = '22 WREN ST'
COP = dict(skin=(196, 140, 104), hair='buzz', hair_col=(40, 30, 26), shirt=(40, 58, 110), top='shirt', pants=(30, 36, 60), mustache=True)
CAR = (238, 238, 242)
NIGHT = (10, 14, 40, 110)

def panels(i, t, T):
    return [[(ONE, 'mia_room_night', (420, 960), NIGHT)],
            [(ONE, 'basement', (540, 1000), (4, 4, 10, 200), 1.3)],
            [(ONE, 'mia_room_night', (300, 1100), NIGHT, 1.3)],
            [(ONE, 'mia_room_night', (420, 960), NIGHT, 1.2)],
            [(TOP, 'boy_room_day', (420, 900), (20, 30, 70, 120)), (BOT, 'speed', (30, 26, 34), (40, 34, 44))],
            [(TOP, 'boy_room_day', (420, 900), (10, 14, 40, 150)), (BOT, 'mia_room_night', (420, 960), NIGHT)]][i]

def pops(i, T):
    g = T['segs']
    return [lambda: [g[1]['t0'], g[2]['words'][3][0]],
            lambda: [g[0]['t0'], g[1]['t0'], g[2]['t0'], g[3]['t0']],
            lambda: [g[0]['words'][4][0], g[1]['words'][2][0] + 0.1],
            lambda: [g[1]['t0'], g[2]['t0']],
            lambda: [g[0]['words'][6][0], g[1]['t0'], g[2]['t0']],
            lambda: [g[0]['words'][3][0], g[1]['t0']]][i]()

def sfx(i, T):
    pp = pops(i, T)
    return {2: lambda: [(pp[1], 'beep')], 5: lambda: [(pp[0], 'creak')]}.get(i, list)()

# ---------- props ----------
def headset(d, p, s=1.0):
    """Dispatcher headset on a figure (p = what girl() returned): band over the head, ear cup, boom mic."""
    hx, hy = p['head']; top = p['top']
    d.arc([P(hx - 80 * s), P(top - 6 * s), P(hx + 80 * s), P(hy + 70 * s)], 190, 350, fill=INK, width=P(12 * s))
    rrect(d, hx - 96 * s, hy - 26 * s, hx - 66 * s, hy + 30 * s, r=10, fill=(50, 50, 60), w=5 * s)
    line(d, [(hx - 80 * s, hy + 20 * s), (hx - 50 * s, hy + 62 * s), (hx - 10 * s, hy + 70 * s)], 7 * s, INK)
    circ(d, hx - 6 * s, hy + 70 * s, 9 * s, fill=(50, 50, 60), w=4 * s)

def monitor(d, x0, y0, x1, y1, t, state, k=1.0):
    """The dispatch screen: an incoming call card. state: 'ring' | 'home' | 'dead'."""
    if k <= 0.05: return
    cx = (x0 + x1) / 2
    rrect(d, cx - 40, y1, cx + 40, y1 + 70, r=6, fill=(60, 60, 70), w=6)
    rrect(d, cx - 120, y1 + 60, cx + 120, y1 + 86, r=8, fill=(60, 60, 70), w=6)
    rrect(d, x0, y0, x1, y1, r=18, fill=(30, 32, 40), w=9)
    rrect(d, x0 + 22, y0 + 22, x1 - 22, y1 - 22, r=8, fill=(14, 30, 48), w=4)
    w = x1 - x0
    if state == 'dead':
        ctext(d, cx, y0 + 80, 'CALL ENDED', 46, (150, 160, 170))
        ctext(d, cx, y0 + 170, 'CALLER: ' + ADDR, 34, (150, 160, 170))
        line(d, [(x0 + 50, y1 - 90), (x1 - 50, y1 - 90)], 8, (80, 220, 120))
        return
    flash = int(t * 4) % 2 == 0
    rrect(d, x0 + 40, y0 + 42, x1 - 40, y0 + 118, r=10, fill=RED if flash else (150, 30, 30), w=4)
    ctext(d, cx, y0 + 80, 'INCOMING 911', 46, WHITE)
    ctext(d, cx, y0 + 165, '03:12 AM', 40, (150, 200, 230))
    ctext(d, cx, y0 + 225, 'CALLER:', 32, (150, 160, 170))
    ctext(d, cx, y0 + 275, ADDR, 46, YEL)
    # a little waveform: someone is on the line
    for j in range(14):
        h = 10 + 26 * abs(math.sin(t * 9 + j * 0.9))
        xx = x0 + 60 + j * (w - 120) / 13
        line(d, [(xx, y1 - 66 - h * 0.8), (xx, y1 - 66 + h * 0.8)], 8, (80, 220, 120))

def light_bar(d, x, y, t):
    on = int(t * 5) % 2
    rrect(d, x - 70, y - 22, x, y + 4, r=8, fill=RED if on else (110, 30, 30), w=5)
    rrect(d, x, y - 22, x + 70, y + 4, r=8, fill=(60, 90, 220) if not on else (30, 40, 100), w=5)

def police_car(d, x, y, t, s=1.0):
    """Patrol car, side view, nose to the left; (x, y) is where the wheels touch the ground."""
    k = s
    c.poly(d, [(x + 260 * k, y - 60 * k), (x + 250 * k, y - 150 * k), (x + 120 * k, y - 160 * k), (x + 60 * k, y - 250 * k),
               (x - 110 * k, y - 250 * k), (x - 180 * k, y - 160 * k), (x - 270 * k, y - 140 * k), (x - 270 * k, y - 60 * k)], CAR, 7)
    c.poly(d, [(x - 270 * k, y - 120 * k), (x + 255 * k, y - 120 * k), (x + 258 * k, y - 85 * k), (x - 270 * k, y - 85 * k)], (30, 40, 80), 0)
    c.poly(d, [(x + 40 * k, y - 230 * k), (x - 30 * k, y - 230 * k), (x - 30 * k, y - 165 * k), (x + 95 * k, y - 165 * k)], (150, 180, 210), 5)
    c.poly(d, [(x - 55 * k, y - 230 * k), (x - 100 * k, y - 230 * k), (x - 150 * k, y - 165 * k), (x - 55 * k, y - 165 * k)], (150, 180, 210), 5)
    light_bar(d, x, y - 262 * k, t)
    for wx in (x + 160 * k, x - 170 * k): circ(d, wx, y - 40 * k, 48 * k, fill=(26, 26, 30), w=6); circ(d, wx, y - 40 * k, 18 * k, fill=(150, 150, 160), w=3)

def cap(d, p, s=1.0):
    """Police cap on a guy() (p = what guy() returned)."""
    hx, top = p['head'][0], p['top']
    c.poly(d, [(hx - 82 * s, top + 34 * s), (hx - 70 * s, top - 26 * s), (hx + 70 * s, top - 26 * s), (hx + 82 * s, top + 34 * s)], (30, 40, 80), 6 * s)
    rrect(d, hx - 96 * s, top + 26 * s, hx + 96 * s, top + 46 * s, r=8, fill=(20, 22, 30), w=5 * s)
    circ(d, hx, top + 4 * s, 14 * s, fill=YEL, w=4 * s)

def flashlight(d, hx, hy, tx, ty, k=1.0):
    """Torch at the hand (hx, hy) with a soft beam to (tx, ty). Draw it before the figure so the beam stays behind faces."""
    if k <= 0.05: return
    a = math.atan2(ty - hy, tx - hx); n = (-math.sin(a), math.cos(a))
    c.poly(d, [(hx + n[0] * 10, hy + n[1] * 10), (tx + n[0] * 150 * k, ty + n[1] * 150 * k), (tx - n[0] * 150 * k, ty - n[1] * 150 * k),
               (hx - n[0] * 10, hy - n[1] * 10)], (255, 246, 190, 120), 0)

def torch(d, hx, hy, ang):
    a = math.radians(ang)
    line(d, [(hx - 20 * math.cos(a), hy - 20 * math.sin(a)), (hx + 40 * math.cos(a), hy + 40 * math.sin(a))], 22, INK)
    line(d, [(hx - 18 * math.cos(a), hy - 18 * math.sin(a)), (hx + 38 * math.cos(a), hy + 38 * math.sin(a))], 12, (70, 70, 80))

def closet(d, x0, y0, x1, y1, open_k, hole=False, t=0):
    """A bedroom closet: frame, the door swinging open to the left, hanging clothes; hole = a dark gap in the back wall."""
    rrect(d, x0 - 24, y0 - 24, x1 + 24, y1, r=4, fill=(236, 232, 222), w=7)
    rrect(d, x0, y0, x1, y1, r=2, fill=(26, 24, 30), w=6)
    if open_k > 0.05:
        line(d, [(x0 + 20, y0 + 70), (x1 - 20, y0 + 70)], 10, (150, 150, 160))
        cols = [(180, 70, 80), (70, 110, 170), (210, 190, 120), (90, 140, 100), (150, 100, 160)]
        for j, col in enumerate(cols):
            cx = x0 + 60 + j * (x1 - x0 - 120) / 4 + (60 if hole and j >= 2 else 0) - (20 if hole and j < 2 else 0)
            line(d, [(cx, y0 + 70), (cx, y0 + 100)], 5, (150, 150, 160))
            c.poly(d, [(cx - 34, y0 + 100), (cx + 34, y0 + 100), (cx + 44, y0 + 330), (cx - 44, y0 + 330)], col, 5)
        if hole:  # a ragged opening low in the back wall, darker than the dark
            pts = [(x0 + 70 + 140 * (0.5 + 0.5 * math.cos(math.radians(a))) + 8 * math.sin(a * 0.31),
                    y1 - 210 + 130 * math.sin(math.radians(a)) + 6 * math.cos(a * 0.7)) for a in range(0, 360, 20)]
            c.poly(d, pts, (6, 6, 8), 5, outline=(90, 80, 70))
            # the corner of a sleeping bag just inside
            c.poly(d, [(x0 + 120, y1 - 120), (x0 + 230, y1 - 150), (x0 + 250, y1 - 110), (x0 + 140, y1 - 92)], (90, 120, 80), 4)
    # the door, hinged on the left, swinging toward us
    dw = (x1 - x0) * (1 - 0.82 * open_k)
    c.poly(d, [(x0, y0), (x0 + dw, y0 + 30 * open_k), (x0 + dw, y1 - 30 * open_k), (x0, y1)], (244, 240, 232), 6)
    circ(d, x0 + dw - 26 * (1 - open_k) - 10, (y0 + y1) / 2, 9, fill=(200, 180, 120), w=4)

def radio(d, hx, hy):
    rrect(d, hx - 18, hy - 56, hx + 18, hy + 20, r=8, fill=(40, 40, 46), w=5)
    line(d, [(hx + 8, hy - 56), (hx + 8, hy - 86)], 6, INK)

from PIL import Image, ImageDraw
_scratch = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
def hand(x, y, kw):
    """Where a guy()'s right hand lands, without drawing him (so a beam can go behind him)."""
    return c.guy(_scratch, x, y, **kw)['rh']


def recorder(d, cx, cy, s, t, playing=False, k=1.0):
    """A child's toy tape recorder: pink plastic, a handle, a window with two reels, chunky buttons. Returns the PLAY button centre."""
    if k <= 0.05: return (cx, cy)
    s = s * (0.6 + 0.4 * k)
    w, h = 260 * s, 150 * s
    d.arc([P(cx - 150 * s), P(cy - h - 90 * s), P(cx + 150 * s), P(cy - h + 70 * s)], 190, 350, fill=INK, width=P(16 * s))
    d.arc([P(cx - 150 * s), P(cy - h - 90 * s), P(cx + 150 * s), P(cy - h + 70 * s)], 192, 348, fill=(240, 200, 60), width=P(8 * s))
    rrect(d, cx - w, cy - h, cx + w, cy + h, r=36 * s, fill=(236, 112, 150), w=9 * s)
    rrect(d, cx - 150 * s, cy - 110 * s, cx + 150 * s, cy + 10 * s, r=14 * s, fill=(40, 34, 44), w=6 * s)
    for rx in (-75, 75):
        X = cx + rx * s; Y = cy - 50 * s
        circ(d, X, Y, 40 * s, fill=(230, 226, 214), w=5 * s); circ(d, X, Y, 12 * s, fill=(60, 60, 70), w=3 * s)
        a0 = (t * 6 if playing else 0.3)
        for j in range(3):
            a = a0 + j * 2.094
            line(d, [(X + 14 * s * math.cos(a), Y + 14 * s * math.sin(a)), (X + 34 * s * math.cos(a), Y + 34 * s * math.sin(a))], 5 * s, (60, 60, 70))
    line(d, [(cx - 75 * s, cy - 10 * s), (cx + 75 * s, cy - 10 * s)], 6 * s, (120, 80, 60))
    for j in range(5):  # speaker grille
        for q in range(3): circ(d, cx + 170 * s + q * 22 * s, cy - 90 * s + j * 24 * s, 5 * s, fill=(160, 60, 90), outline=None, w=0)
    cols = [(220, 60, 60), (240, 240, 240), (80, 190, 110), (240, 200, 60)]
    for j, col in enumerate(cols):
        bx = cx - 150 * s + j * 90 * s
        down = playing and j == 2
        rrect(d, bx - 34 * s, cy + 40 * s + (10 * s if down else 0), bx + 34 * s, cy + 100 * s, r=10 * s, fill=col, w=5 * s)
    bx = cx - 150 * s + 2 * 90 * s
    c.poly(d, [(bx - 10 * s, cy + 56 * s + (10 * s if playing else 0)), (bx - 10 * s, cy + 86 * s), (bx + 14 * s, cy + 71 * s + (5 * s if playing else 0))], WHITE, 3 * s)
    return (bx, cy + 70 * s)

def waves(d, x, y, t, k=1.0, col=WHITE):
    """Sound arcs coming out of a speaker to the right of (x, y)."""
    if k <= 0.05: return
    for j in range(3):
        r = 40 + j * 36 + 10 * math.sin(t * 8 + j)
        d.arc([P(x - r), P(y - r), P(x + r), P(y + r)], -40, 40, fill=col, width=P(8))

def sleeping_bag(d, x, y, k=1.0):
    if k <= 0.05: return
    s = 0.5 + 0.5 * k
    c.poly(d, [(x - 260 * s, y - 40 * s), (x + 240 * s, y - 70 * s), (x + 270 * s, y + 30 * s), (x - 250 * s, y + 60 * s)], (90, 120, 80), 7)
    for j in range(4): line(d, [(x - 140 * s + j * 100 * s, y - 50 * s), (x - 130 * s + j * 100 * s, y + 50 * s)], 4, (60, 90, 56))
    c.poly(d, [(x - 250 * s, y - 40 * s), (x - 150 * s, y - 52 * s), (x - 140 * s, y + 52 * s), (x - 240 * s, y + 60 * s)], (240, 236, 222), 6)

def key(d, x, y, k=1.0, z=1.0):
    if k <= 0.05: return
    s = (0.5 + 0.5 * k) * z
    circ(d, x, y, 34 * s, fill=(230, 190, 70), w=7); circ(d, x, y, 12 * s, fill=(20, 20, 26), w=4)
    line(d, [(x + 34 * s, y), (x + 150 * s, y)], 18 * s, INK); line(d, [(x + 34 * s, y), (x + 148 * s, y)], 9 * s, (230, 190, 70))
    for tx in (100, 130): line(d, [(x + tx * s, y + 9 * s), (x + tx * s, y + 34 * s)], 12 * s, INK); line(d, [(x + tx * s, y + 9 * s), (x + tx * s, y + 30 * s)], 5 * s, (230, 190, 70))
    line(d, [(x - 30 * s, y - 20 * s), (x - 70 * s, y - 70 * s)], 4, (200, 200, 200))
    rrect(d, x - 150 * s, y - 110 * s, x - 40 * s, y - 60 * s, r=8, fill=WHITE, w=5)
    ctext(d, x - 95 * s, y - 85 * s, 'SPARE', 26 * s, INK)

def photo(d, x, y, sk, s=1.0):
    """A small instant photo of her asleep (pillow, her brown hair, closed eyes, blue blanket); sk skews it a little."""
    w, h = 90 * s, 110 * s
    corners = [(x - w + sk, y - h), (x + w + sk, y - h + sk * 0.4), (x + w - sk, y + h), (x - w - sk, y + h - sk * 0.4)]
    c.poly(d, corners, (250, 248, 240), 5)
    iw, ih = 74 * s, 74 * s; cy = y - 20 * s
    c.poly(d, [(x - iw + sk * 0.8, cy - ih), (x + iw + sk * 0.8, cy - ih), (x + iw - sk * 0.8, cy + ih), (x - iw - sk * 0.8, cy + ih)], (26, 36, 70), 3)
    rrect(d, x - 52 * s, cy - 40 * s, x + 20 * s, cy - 4 * s, r=10, fill=(236, 236, 240), w=3)
    circ(d, x - 18 * s, cy - 26 * s, 22 * s, fill=WHITE, w=3)
    d.chord([P(x - 40 * s), P(cy - 48 * s), P(x + 4 * s), P(cy - 10 * s)], 180, 360, fill=(110, 70, 50))
    line(d, [(x - 28 * s, cy - 24 * s), (x - 20 * s, cy - 22 * s)], 3, INK); line(d, [(x - 14 * s, cy - 24 * s), (x - 6 * s, cy - 22 * s)], 3, INK)
    c.poly(d, [(x - 60 * s, cy - 4 * s), (x + 60 * s, cy - 10 * s), (x + 64 * s, cy + 56 * s), (x - 64 * s, cy + 56 * s)], (60, 100, 170), 3)
    circ(d, x + sk * 0.5, y - h + 8, 9 * s, fill=RED, w=3)  # the pin

PHOTOS = [(200 + (j % 4) * 228 + random.Random(j).uniform(-16, 16), 470 + (j // 4) * 255 + random.Random(j + 9).uniform(-14, 14),
           random.Random(j + 3).uniform(-14, 14)) for j in range(12)]

def kid_closet(d, x0, y0, x1, y1, gap, eyes=0.0, t=0):
    """The closet in her childhood room: plain white, door ajar by `gap` (0..1); eyes = faint eyes in the dark."""
    rrect(d, x0 - 18, y0 - 18, x1 + 18, y1, r=4, fill=(236, 230, 214), w=6)
    rrect(d, x0, y0, x1, y1, r=2, fill=(14, 12, 18), w=5)
    if eyes > 0.05:
        ey = y0 + (y1 - y0) * 0.33; ex = x0 + 34
        for dx in (0, 34):
            d.ellipse([P(ex + dx - 9), P(ey - 5 * eyes), P(ex + dx + 9), P(ey + 5 * eyes)], fill=(235, 235, 210))
    dw = (x1 - x0) * (1 - gap)
    c.poly(d, [(x1 - dw, y0), (x1, y0), (x1, y1), (x1 - dw, y1)], (246, 242, 232), 5)
    for yy0, yy1 in ((0.06, 0.46), (0.54, 0.94)):  # raised door panels
        rrect(d, x1 - dw + 24, y0 + (y1 - y0) * yy0, x1 - 22, y0 + (y1 - y0) * yy1, r=6, fill=(236, 230, 218), w=4)
    circ(d, x1 - dw + 14, (y0 + y1) / 2, 8, fill=(200, 180, 120), w=3)

def miles_map(d, t, k):
    """Bottom panel of the flashback: two little houses joined by a dashed road, 400 MILES."""
    for hx, col, lab in ((210, (110, 150, 200), 'PARENTS'), (870, (236, 232, 222), 'ME')):
        c.poly(d, [(hx - 90, 1500), (hx - 90, 1380), (hx, 1300), (hx + 90, 1380), (hx + 90, 1500)], col, 7)
        rrect(d, hx - 22, 1430, hx + 22, 1500, r=4, fill=(90, 60, 50), w=5)
        ctext(d, hx, 1560, lab, 40, WHITE)
    n = int(14 * k)
    for j in range(n):
        x = 320 + j * 34
        line(d, [(x, 1440 - 60 * math.sin(j / 13 * math.pi)), (x + 18, 1440 - 60 * math.sin((j + 0.5) / 13 * math.pi))], 9, YEL)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # frame one: her open closet, clothes pushed aside, a hole low in the back wall; the officer's torch already on it
        closet(d, 580, 760, 980, 1640, 1, hole=True, t=t)
        kw = dict(s=1.25, la=-20, ra=55, look=1, face='worried', t=t, **COP)
        h = hand(420, 1800, kw)
        flashlight(d, h[0] + 30, h[1] - 10, 750, 1440, 1)
        p = c.guy(d, 420, 1800, **kw)
        cap(d, p, 1.25); torch(d, p['rh'][0], p['rh'][1], 10)
        c.cast(d, 'mia', 150, 1830, s=1.15, la=-150, ra=-30, look=1, face=f, t=t)
        if t > pp[0]: sign(d, 540, 540, 'NOBODY HOME', min(1, pop(t, pp[0])), 50, (40, 44, 60), WHITE)
        if t > pp[1]: sign(d, 540, 660, 'HIDDEN CRAWLSPACE', min(1, pop(t, pp[1])), 56, RED, WHITE)
    elif i == 1:
        # inside the crawlspace, by torchlight: the bag, her spare key, then a wall of photos of her asleep
        for j in range(6):  # torchlight: a soft pool, brighter in the middle
            r = 1 - j * 0.15
            d.ellipse([P(540 - 470 * r), P(1060 - 700 * r), P(540 + 470 * r), P(1060 + 700 * r)], fill=(255, 236, 180, 14))
        if t > pp[2]:
            n = 4 if t < pp[3] else 12
            for j, (x, y, sk) in enumerate(PHOTOS[:n]):
                kk = min(1, pop(t, (pp[2] if j < 4 else pp[3]) + 0.06 * (j % 4)))
                if kk > 0.05: photo(d, x, y, sk, 1.05 * (0.6 + 0.4 * kk))
        sleeping_bag(d, 470, 1610, min(1, pop(t, pp[0] - 0.1)))
        if t > pp[1]: key(d, 640, 1390, min(1, pop(t, pp[1])), 1.7)
        if t > pp[3]: sign(d, 540, 1120, 'HUNDREDS', min(1, pop(t, pp[3])), 76, RED, WHITE)
    elif i == 2:
        # the officer crouches over the toy tape recorder and presses PLAY
        playing = t > pp[1]
        kw = dict(s=1.3, la=-20, ra=35, look=1, face='worried', t=t, **COP)
        h = hand(330, 1760, kw)
        recorder(d, h[0] + 250, h[1] + 70, 1.0, t, playing, min(1, pop(t, pp[0] - 0.05)) if t > pp[0] - 0.05 else 0)
        p = c.guy(d, 330, 1760, **kw); cap(d, p, 1.3)
        if t > pp[0]: sign(d, 600, 640, 'A TOY TAPE RECORDER', min(1, pop(t, pp[0])), 50, (40, 44, 60), WHITE)
        if playing: starburst(d, 830, 1060, min(1, pop(t, pp[1])), 'CLICK!')
    elif i == 3:
        # the whisper comes out of the little speaker; then she knows the voice
        mine = t > pp[1]
        recorder(d, 790, 1480, 0.8, t, True)
        waves(d, 960, 1420, t, 1)
        c.cast(d, 'mia', 300, 1830, s=1.45, la=-150 if mine else -20, ra=-30 if mine else 20, look=1, face=f, t=t)
        if t > pp[0] and not mine:
            k = min(1, pop(t, pp[0]))
            sign(d, 600, 560, '"THERE\'S A MAN', k, 56, WHITE, INK)
            sign(d, 600, 680, 'IN THE CLOSET."', k, 56, WHITE, INK)
        if mine: sign(d, 620, 620, 'MY VOICE', min(1, pop(t, pp[1])), 80, RED, WHITE)
    elif i == 4:
        # flashback: seven-year-old her in pyjamas in her childhood room, holding the same pink recorder; then the miles between
        kid = c.girl(d, 300, 900, s=0.8, la=-30, ra=35, look=1, face='worried', t=t, pj=True)
        recorder(d, kid['rh'][0] + 70, kid['rh'][1] + 10, 0.22, t, False)
        kid_closet(d, 700, 360, 940, 880, 0.2)
        if t > pp[0]: sign(d, 300, 430, 'AGE 7', min(1, pop(t, pp[0])), 56, YEL, INK)
        if t > pp[1]: sign(d, 600, 1190, "MY PARENTS' HOUSE", min(1, pop(t, pp[1])), 50, (40, 44, 60), WHITE)
        miles_map(d, t, min(1, max(0, (t - pp[1]) / 0.8)) if t > pp[1] else 0)
        if t > pp[2]: sign(d, 540, 1640, '400 MILES AWAY', min(1, pop(t, pp[2])), 56, RED, WHITE)
    else:
        # top: the childhood closet, ajar, something in the dark; bottom: her closet's hole, and her staring at it
        e = 0 if t < pp[0] else min(1, (t - pp[0]) / 0.5)
        kid_closet(d, 640, 330, 900, 880, 0.35 * e + 0.05, eyes=e, t=t)
        c.girl(d, 280, 900, s=0.8, la=-30, ra=30, look=1, face='scared', t=t, pj=True)
        closet(d, 600, 1180, 980, 1840, 1, hole=True, t=t)
        c.cast(d, 'mia', 300, 1830, s=1.15, la=-150, ra=-30, look=1, face=f, t=t)
        if t > pp[1] and t < T['segs'][-1]['t1'] + 0.3:
            sign(d, 540, 1060, 'USED TO LIVE IN THEIRS', min(1, pop(t, pp[1])), 48, RED, WHITE)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, 0.0), (0, .07), (0, .6), (0, .95), (1, .3), (1, .95), (2, .5), (2, .95), (3, .5), (3, .95), (4, .5), (4, .95), (5, .5), (5, .99)])
