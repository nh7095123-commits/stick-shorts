"""The Stop I Never Added, Part 1 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 1, ['MY GPS KEEPS', 'SENDING ME HERE'], 'FOLLOW FOR PART 2', 1000
SCENES = [
    [('creeped out', 'I bought a used car last month,'), ('creeped out', 'and every night, driving home,'),
     ('creeped out', 'the GPS adds a stop I never typed in.'), ('creeped out', '14 Alder Lane.')],
    [('playfully annoyed', 'I delete it.'), ('playfully annoyed', "The next night, it's back.")],
    [('nervous', 'Last night, it spoke.'), ('nervous', '"You missed your stop."')],
    [('dramatic whisper', "So I checked the car's trip history."), ('dramatic whisper', 'The last owner drove to Alder Lane every single night'),
     ('dramatic whisper', 'at 9:40'), ('dramatic whisper', 'for six years.')],
    [('determined', 'Tonight, at 9:40, I went.')],
    [('creeped out', 'Alder Lane was a dead end in the woods.'), ('creeped out', 'One house,'), ('creeped out', 'porch light on.')],
    [('gasps', 'And before I even turned off the engine,'), ('gasps', 'the front door opened.')],
]
ONE, TOP, BOT = (26, 60, 1054, 1860), (26, 60, 1054, 1000), (26, 1026, 1054, 1860)
NIGHT = (6, 10, 36, 150)
MAP_BG, ROAD, ROUTE, ORANGE, WARM = (18, 30, 54), (52, 70, 104), (70, 170, 255), (255, 150, 40), (255, 214, 120)
HAIR, CAR = (88, 52, 36), (190, 60, 60)

def panels(i, t, T):
    if i == 0: return [(TOP, 'speed', (14, 18, 34), (22, 28, 48)), (BOT, 'street', (540, 1500), NIGHT, 1.1)]
    if i in (1, 3): return [(ONE, 'speed', (14, 18, 34), (22, 28, 48))]
    if i == 2: return [(TOP, 'speed', (14, 18, 34), (22, 28, 48)), (BOT, 'speed', (40, 26, 46), (56, 38, 64))]
    if i == 4: return [(ONE, 'street', (540, 1300), NIGHT, 1.15)]
    if i == 5: return [(ONE, 'neighbor_night', (520, 1000), (6, 10, 36, 60), 1.05)]
    return [(TOP, 'his_door_night', (540, 760), (6, 10, 36, 40), 1.1), (BOT, 'speed', (14, 18, 34), (22, 28, 48))]

def pops(i, T):
    g = T['segs']
    return [lambda: [0.1, g[2]['words'][2][0], g[3]['t0']],
            lambda: [g[0]['words'][1][0], g[1]['words'][3][0]],
            lambda: [g[0]['words'][3][0], g[1]['t0']],
            lambda: [g[0]['words'][5][0], g[2]['words'][1][0], g[3]['words'][1][0]],
            lambda: [g[0]['words'][2][0]],
            lambda: [g[0]['words'][4][0], g[1]['t0'], g[2]['t0']],
            lambda: [g[1]['words'][3][0]]][i]()

def sfx(i, T):
    g = T['segs']
    if i == 0: return [(0.1, 'beep'), (g[3]['t0'], 'beep')]
    if i == 1: return [(g[1]['words'][3][0], 'beep')]
    if i == 2: return [(g[1]['t0'] - 0.2, 'beep')]
    if i == 4: return [(0.2, 'whoosh')]
    if i == 6: return [(g[1]['words'][3][0], 'creak')]
    return []

# ---------- props ----------
def gps(d, x0, y0, x1, y1, t, banner=None, bcol=ORANGE, pin=1.0, k_banner=1.0):
    """The car's GPS screen: dark map, glowing route to a red pin; an optional banner at the top."""
    rrect(d, x0 - 24, y0 - 24, x1 + 24, y1 + 24, r=36, fill=(40, 42, 50), w=8)  # dash bezel
    rrect(d, x0, y0, x1, y1, r=16, fill=MAP_BG, w=0, outline=None)
    w, h = x1 - x0, y1 - y0
    for k in range(1, 6): line(d, [(x0 + w * k / 6, y0 + 4), (x0 + w * k / 6 + 40, y1 - 4)], 12, ROAD)
    for k in range(1, 5): line(d, [(x0 + 4, y0 + h * k / 5), (x1 - 4, y0 + h * k / 5 - 30)], 12, ROAD)
    car_xy, pin_xy = (x0 + w * 0.25, y0 + h * 0.8), (x0 + w * 0.74, y0 + h * 0.32)
    if pin > 0.05:
        mid = (x0 + w * 0.3, y0 + h * 0.4)
        line(d, [car_xy, mid, pin_xy], 16, ROUTE)
        px, py = pin_xy; s = pin
        c.poly(d, [(px - 30 * s, py - 60 * s), (px + 30 * s, py - 60 * s), (px, py)], RED, 6)
        circ(d, px, py - 66 * s, 34 * s, fill=RED, w=6); circ(d, px, py - 66 * s, 12 * s, fill=WHITE, outline=None, w=0)
        if int(t * 3) % 2 == 0: circ(d, px, py, 30 * s, fill=None, outline=(255, 80, 80), w=5)
    cx, cy = car_xy
    c.poly(d, [(cx, cy - 34), (cx + 24, cy + 24), (cx, cy + 12), (cx - 24, cy + 24)], WHITE, 5)
    if banner and k_banner > 0.05:
        flash = 1 if int(t * 4) % 2 == 0 else 0.8
        rrect(d, x0 + 20, y0 + 20, x1 - 20, y0 + 20 + 120 * k_banner, r=14, fill=tuple(int(v * flash) for v in bcol), w=6)
        for j, l in enumerate(banner):
            ctext(d, (x0 + x1) / 2, y0 + 52 + j * 52, l, 44 * k_banner, INK if bcol != RED else WHITE)

def finger(d, x, y, press):
    """A hand reaching up from the bottom right, finger pressing at (x, y)."""
    y += 12 * press
    rrect(d, x - 26, y, x + 26, y + 150, r=26, fill=WHITE, w=7)
    rrect(d, x - 70, y + 120, x + 90, y + 400, r=60, fill=WHITE, w=7)

def mia_car(d, x, y, t, f, drive=True, turn=0):
    """Her used red car side-on, Mia at the wheel (long brown hair, bangs, pink clip); x = centre, y = road line."""
    b = math.sin(t * 30) * 3 if drive else 0
    rrect(d, x - 260, y - 150 + b, x + 260, y - 40 + b, r=40, fill=CAR, w=8)
    c.poly(d, [(x - 150, y - 146 + b), (x - 90, y - 250 + b), (x + 110, y - 250 + b), (x + 180, y - 146 + b)], CAR, 8)
    c.poly(d, [(x - 10, y - 152 + b), (x - 10, y - 232 + b), (x + 104, y - 232 + b), (x + 152, y - 152 + b)], (110, 140, 170), 6)
    hx, hy = x + 60 - 6 * turn, y - 196 + b
    c.poly(d, [(hx - 38, hy - 10), (hx - 44, hy + 44), (hx + 30, hy + 44), (hx + 36, hy - 10)], HAIR, 5)
    circ(d, hx, hy, 34, fill=WHITE, w=6)
    d.chord([P(hx - 36), P(hy - 38), P(hx + 36), P(hy + 6)], 180, 360, fill=HAIR, outline=INK, width=P(5))
    circ(d, hx - 22, hy - 22, 8, fill=(240, 90, 140), w=3)
    ex = hx + 8 + 6 * turn
    big = f in ('o', 'scared')
    for sx in (-12, 12): circ(d, ex + sx, hy + 6, 6 if big else 4, fill=INK, outline=None, w=0)
    if big: circ(d, ex, hy + 22, 7, fill=(200, 60, 70), w=3)
    else: line(d, [(ex - 8, hy + 22), (ex + 8, hy + 20)], 4)
    for wx in (x - 160, x + 160):
        circ(d, wx, y - 36 + b, 52, fill=(40, 40, 48), w=8); circ(d, wx, y - 36 + b, 20, fill=(190, 190, 200), w=5)
    circ(d, x + 250, y - 110 + b, 18, fill=(255, 240, 150), w=5)
    c.poly(d, [(x + 266, y - 124 + b), (x + 560, y - 200), (x + 560, y - 20), (x + 266, y - 96 + b)], (255, 240, 150, 90), 0, None)
    if drive:
        for j in range(3):
            yy = y - 210 + j * 70
            line(d, [(x - 300 - 40 * j, yy), (x - 460 - 60 * j, yy)], 10, (230, 230, 240))

def waves(d, x, y, k, t):
    for j in range(3):
        r = 50 + 40 * j + 10 * math.sin(t * 10 - j)
        d.arc([P(x - r * k), P(y - r * k), P(x + r * k), P(y + r * k)], -50, 50, fill=YEL, width=P(10))

def history(d, x0, y0, x1, y1, t, scroll):
    """Trip history: every row 14 ALDER LN at 9:40 PM, scrolling up through six years."""
    rrect(d, x0 - 24, y0 - 24, x1 + 24, y1 + 24, r=36, fill=(40, 42, 50), w=8)
    rrect(d, x0, y0, x1, y1, r=16, fill=(236, 240, 246), w=0, outline=None)
    rh = 96; n = int((y1 - y0 - 100) / rh)
    off = (scroll * 2190) % 1
    base = int(scroll * 2190)
    for j in range(n):
        yy = y0 + 110 + j * rh - off * rh
        idx = base + j
        yr = 2026 - idx // 365; day = 365 - idx % 365
        ctext(d, x0 + 30, yy + 30, f'{yr}  DAY {day:03d}', 34, (90, 96, 110), anchor='lm')
        ctext(d, x0 + 30, yy + 70, '14 ALDER LN', 40, INK, anchor='lm')
        ctext(d, x1 - 30, yy + 70, '9:40 PM', 40, RED, anchor='rm')
        line(d, [(x0 + 10, yy + rh - 4), (x1 - 10, yy + rh - 4)], 3, (190, 196, 206))
    rrect(d, x0, y1 - 20, x1, y1, r=8, fill=(236, 240, 246), w=0, outline=None)
    rrect(d, x0, y0, x1, y0 + 100, r=16, fill=(30, 60, 110), w=0, outline=None)  # header last, so rows scroll under it
    ctext(d, (x0 + x1) / 2, y0 + 50, 'TRIP HISTORY', 50, WHITE)

def dead_end(d, x, y, k):
    if k <= 0.05: return
    line(d, [(x, y + 60 * k), (x, y + 300 * k)], 16 * k, (120, 120, 130))
    c.poly(d, [(x, y - 110 * k), (x + 110 * k, y), (x, y + 110 * k), (x - 110 * k, y)], YEL, 8 * k)
    ctext(d, x, y - 24 * k, 'DEAD', 40 * k, INK); ctext(d, x, y + 26 * k, 'END', 40 * k, INK)

def trees(d, xs, y, col=(12, 26, 22)):
    for x in xs:
        c.poly(d, [(x - 110, y), (x, y - 420), (x + 110, y)], col, 6)

# ---------- scenes ----------
def scene(d, i, t, T):
    g, pp, f = T['segs'], pops(i, T), face(T, t)
    if i == 0:
        # frame one: she's driving, and the GPS below flashes a stop she never added
        b_text = ['NEW STOP ADDED'] if t < pp[2] else ['ADDING STOP:', '14 ALDER LN']
        gps(d, 140, 400, 940, 950, t, banner=b_text, pin=min(1, pop(t, pp[0], 0.4)), k_banner=min(1, pop(t, pp[0])))
        if t > pp[1]: ctext(d, 870, 700, '?', 120 * min(1, pop(t, pp[1])), RED, stroke=4, sc=WHITE)
        mia_car(d, 500 + 40 * math.sin(t * 0.8), 1660, t, f)
    elif i == 1:
        deleted = pp[0] < t < pp[1]
        back = t >= pp[1]
        gps(d, 110, 430, 970, 1250, t, banner=['STOP REMOVED'] if deleted else (['ADDING STOP:', '14 ALDER LN'] if back else ['14 ALDER LN']),
            bcol=(120, 200, 120) if deleted else ORANGE, pin=0 if deleted else min(1, pop(t, pp[1], 0.4)) if back else 1)
        if not back:
            rrect(d, 640, 1110, 940, 1210, r=14, fill=RED, w=6); ctext(d, 790, 1160, 'DELETE', 46, WHITE)
            finger(d, 790, 1170, 1 if abs(t - pp[0]) < 0.25 else 0)
        else:
            sign(d, 540, 1360, 'NEXT NIGHT', min(1, pop(t, pp[1])), 62, INK, YEL)
            c.cast(d, 'mia', 250, 1700, s=1.0, la=-150, ra=-150, look=1, face=f, t=t)
    elif i == 2:
        speaking = t > pp[1]
        gps(d, 140, 330, 940, 860, t, banner=['14 ALDER LN'], pin=1)
        if speaking:
            waves(d, 900, 600, min(1, pop(t, pp[1])), t)
            sign(d, 540, 920, 'YOU MISSED YOUR STOP.', min(1, pop(t, pp[1])), 54, (20, 30, 60), (130, 200, 255))
        c.cast(d, 'mia', 540, 2080, s=2.3, la=-20, ra=20, look=-1, face='scared' if speaking else f, t=t)
    elif i == 3:
        history(d, 110, 420, 970, 1300, t, scroll=0 if t < pp[0] else min(1, (t - pp[0]) / max(1, T['dur'] - pp[0])))
        sign(d, 540, 1440, '9:40 PM. EVERY NIGHT.', min(1, pop(t, pp[1])), 54, INK, YEL)
        if t > pp[2]: starburst(d, 540, 1600, min(1, pop(t, pp[2])) * 0.9, '6 YEARS')
    elif i == 4:
        mia_car(d, 540, 1560, t, f)
        sign(d, 540, 700, '9:40 PM', min(1, pop(t, pp[0])), 90, INK, (255, 80, 80))
    elif i == 5:
        # the lone house in the trees; DEAD END sign; porch light pulses on
        trees(d, (90, 980), 1500)
        dead_end(d, 200, 1050, min(1, pop(t, pp[0])))
        if t > pp[2]:
            hx, hy = c.MAP[0](520, 1010)  # wall lamp beside the lower window
            k = min(1, pop(t, pp[2], 0.5)) * (0.9 + 0.1 * math.sin(t * 8))
            for j in range(4): circ(d, hx, hy, (200 - 40 * j) * k, fill=(255, 200, 80, 90), outline=None, w=0)
            rrect(d, hx - 22, hy - 34, hx + 22, hy + 30, r=8, fill=(255, 236, 150), w=6)
            starburst(d, 830, 760, min(1, pop(t, pp[2])) * 0.7, 'CLICK')
        mia_car(d, 640, 1720, t, f, drive=False, turn=-1)
    else:
        # top: the front door swings open, light pours out (nobody seen yet); bottom: Mia frozen at the wheel
        k = min(1, max(0, (t - pp[0]) / 0.8))
        if k > 0:
            x0, y0 = c.MAP[0](450, 120); x1, y1 = c.MAP[0](950, 1190)  # the door in his_door_night
            d.rectangle([P(x0), P(y0), P(x0 + (x1 - x0) * k), P(y1)], fill=WARM + (230,))
            c.poly(d, [(x0, y1), (x0 + (x1 - x0) * k, y1), (x0 + (x1 - x0) * k + 260 * k, 1000), (x0 - 200 * k, 1000)], WARM + (120,), 0, None)
        mia_car(d, 540, 1720, t, f, drive=False, turn=-1)
        if k > 0: starburst(d, 840, 1250, min(1, pop(t, pp[0])) * 0.8, 'CREAK!')

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .02), (0, .9), (1, .3), (1, .9), (2, .9), (3, .9), (4, .6), (5, .9), (6, .5), (6, .97)])
