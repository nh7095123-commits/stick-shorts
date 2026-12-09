"""The Night Shift at My Desk, Part 2 (comic style). Usage: make.py preview | render [--force]"""
import sys, os, math, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine'))
import comic as c
from comic import P, pop, circ, rrect, line, ctext, starburst, sign, face, INK, WHITE, RED, YEL

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('p1', HERE + '/../005-night-shift-p1/make.py'); p1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(p1)
monitor, desk, laptop = p1.monitor, p1.desk, p1.laptop  # same desk, monitor and laptop as part 1

VOICE, LEAD_IN, TAIL = HERE + '/voice/full.wav', 0.3, 2.4  # tail: the FOLLOW card
PART, HOOK, END_CARD, END_Y = 2, ['MY CURSOR WAS', 'MOVING BY ITSELF'], 'FOLLOW FOR PART 3', 640
SCENES = [
    [('dramatic', 'So someone was logged into my work computer'), ('dramatic', 'at 11:52 P.M.')],
    [('determined', 'I drove to the office.')],
    [('determined', 'The whole floor was dark,'), ('determined', 'except one screen.'), ('determined', 'Mine.')],
    [('creeped out', 'The chair was empty,'), ('creeped out', 'but the cursor was moving.'), ('creeped out', 'Typing.'), ('creeped out', 'All by itself.')],
    [('dramatic whisper', 'Then I heard it.'), ('dramatic whisper', 'Clack, clack, clack.'), ('dramatic whisper', 'Coming from the supply closet.')],
    [('nervous', 'There was a light under the door,'), ('nervous', 'and it smelled like soup.')],
    [('gasps', 'I opened it.'), ('gasps', 'Inside was a tiny desk,'), ('gasps', 'a kettle, a little lamp,'), ('gasps', 'and a laptop,'),
     ('gasps', 'controlling my computer.')],
    [('dramatic', 'A chair swiveled around.'), ('dramatic', 'An old man in a cardigan'), ('dramatic', 'looked at me over his glasses and said,'),
     ('serious', '"You\'re late."'), ('serious', '"Your report is due Friday."')],
]
ONE = (26, 60, 1054, 1860)
NIGHT = (8, 12, 40, 170)
WARM, WALL, SHELF = (255, 196, 110), (92, 70, 66), (120, 86, 60)

def panels(i, t, T):
    if i == 0: return [(ONE, 'bedroom', (520, 900), (10, 10, 40, 80))]
    if i == 1: return [(ONE, 'street', (540, 1000))]
    if i == 2: return [(ONE, 'office', (540, 900), NIGHT)]
    if i == 3: return [(ONE, 'speed', (22, 26, 48), (32, 38, 66))]
    if i == 4: return [(ONE, 'office', (900, 700), NIGHT, 1.6)]
    if i == 5: return [(ONE, 'speed', (26, 22, 40), (36, 30, 54))]
    if i == 7 and t >= T['segs'][3]['t0'] - 0.15: return [(ONE, 'speed', (90, 60, 40), (110, 76, 50))]  # close-up on Walt
    return [(ONE, 'speed', WALL, WALL)]  # the closet, drawn in scene()

def pops(i, T):
    g = T['segs']
    return [lambda: [g[0]['t0'], g[1]['words'][1][0]],
            lambda: [g[0]['t0']],
            lambda: [g[1]['words'][1][0], g[2]['t0']],
            lambda: [g[1]['words'][2][0], g[2]['t0']],
            lambda: [g[1]['words'][0][0], g[1]['words'][1][0], g[1]['words'][2][0]],
            lambda: [g[0]['words'][3][0], g[1]['words'][3][0]],
            lambda: [g[0]['words'][1][0], g[1]['words'][3][0], g[2]['words'][1][0], g[2]['words'][4][0], g[3]['words'][2][0]],
            lambda: [g[0]['words'][2][0], g[1]['words'][1][0], g[3]['t0'], g[4]['words'][4][0]]][i]()

# ---------- props ----------
def keys(d, x, y, t):
    """A car-key ring jingling in her hand."""
    a = math.sin(t * 16) * 0.4
    circ(d, x, y, 18, fill=None, w=6)
    for j, col in enumerate(((200, 200, 210), (250, 200, 60))):
        ang = a + 0.5 + j * 0.7
        ex, ey = x + 54 * math.sin(ang), y + 54 * math.cos(ang)
        line(d, [(x + 14 * math.sin(ang), y + 14 * math.cos(ang)), (ex, ey)], 14, INK); line(d, [(x + 14 * math.sin(ang), y + 14 * math.cos(ang)), (ex, ey)], 7, col)

def car(d, x, y, t, f):
    """Her little teal car, Priya at the wheel; x = centre, y = road line."""
    b = math.sin(t * 30) * 3
    rrect(d, x - 260, y - 150 + b, x + 260, y - 40 + b, r=40, fill=(30, 150, 140), w=8)
    c.poly(d, [(x - 150, y - 146 + b), (x - 90, y - 250 + b), (x + 110, y - 250 + b), (x + 180, y - 146 + b)], (30, 150, 140), 8)
    c.poly(d, [(x - 10, y - 152 + b), (x - 10, y - 232 + b), (x + 104, y - 232 + b), (x + 152, y - 152 + b)], (170, 210, 230), 6)
    # her head in the front window: ponytail, glasses, determined brows
    hx, hy = x + 60, y - 196 + b
    d.ellipse([P(hx - 56), P(hy - 20), P(hx - 22), P(hy + 30)], fill=(30, 24, 30), outline=INK, width=P(5))
    circ(d, hx, hy, 34, fill=(214, 160, 120), w=6)
    d.chord([P(hx - 36), P(hy - 38), P(hx + 36), P(hy + 20)], 180, 360, fill=(30, 24, 30), outline=INK, width=P(5))
    for sx in (-12, 12): circ(d, hx + sx + 6, hy + 4, 9, fill=None, w=3)
    for sx in (-1, 1): line(d, [(hx + 6 + sx * 18, hy - 12 + (4 if sx < 0 else 0)), (hx + 6 + sx * 4, hy - 8 + (0 if sx < 0 else 4))], 4)
    for wx in (x - 160, x + 160):
        circ(d, wx, y - 36 + b, 52, fill=(40, 40, 48), w=8); circ(d, wx, y - 36 + b, 20, fill=(190, 190, 200), w=5)
    circ(d, x + 250, y - 110 + b, 18, fill=(255, 240, 150), w=5)  # headlight
    c.poly(d, [(x + 266, y - 124 + b), (x + 520, y - 190), (x + 520, y - 30), (x + 266, y - 96 + b)], (255, 240, 150, 90), 0, None)
    for j in range(3):  # speed lines behind
        yy = y - 210 + j * 70
        line(d, [(x - 300 - 40 * j, yy), (x - 460 - 60 * j, yy)], 10, (230, 230, 240))

def chair(d, x, y, s=1.0, turn=1.0, tall=False):
    """Office swivel chair seen from behind/front; turn scales the back's width (a swivel)."""
    bw = 120 * s * max(0.12, abs(turn)); bh = (250 if tall else 190) * s
    line(d, [(x, y - 40 * s), (x, y - 140 * s)], 16 * s, (60, 64, 78))
    for a in (-1, -0.4, 0.4, 1):
        line(d, [(x, y - 40 * s), (x + a * 100 * s, y - 10 * s)], 12 * s, (60, 64, 78)); circ(d, x + a * 100 * s, y - 4 * s, 11 * s, fill=INK, w=0, outline=None)
    rrect(d, x - 110 * s, y - 175 * s, x + 110 * s, y - 135 * s, r=14 * s, fill=(50, 54, 70), w=7 * s)
    rrect(d, x - bw, y - 160 * s - bh, x + bw, y - 160 * s, r=36 * s, fill=(50, 54, 70), w=7 * s)

def cursor(d, x, y, k=1.0):
    pts = [(0, 0), (0, 60), (16, 46), (28, 72), (40, 66), (28, 42), (48, 42)]
    c.poly(d, [(x + px * k, y + py * k) for px, py in pts], WHITE, 5)

def door(d, x0, y0, x1, y1, light=0.0, open_=0.0):
    """The supply-closet door: plate on it, warm light spilling from the gap underneath; open_ swings it away."""
    if light > 0.05:  # glow on the floor, behind everything
        for j in range(4):
            r = (1 - j / 4)
            c.poly(d, [(x0 + 20, y1), (x1 - 20, y1), (x1 + 120 * r, y1 + 60 + 40 * r), (x0 - 120 * r, y1 + 60 + 40 * r)], WARM + (int(60 * light),), 0, None)
    if open_ > 0:
        rrect(d, x0, y0, x1, y1, r=6, fill=WARM, w=8)
        w = (x1 - x0) * (1 - open_)
        c.poly(d, [(x0, y0), (x0 + w, y0 + 40 * open_), (x0 + w, y1 - 40 * open_), (x0, y1)], (150, 104, 70), 8)
        return
    rrect(d, x0, y0, x1, y1, r=6, fill=(150, 104, 70), w=8)
    rrect(d, x0 + 40, y0 + 40, x1 - 40, (y0 + y1) / 2 - 20, r=6, fill=None, outline=(110, 74, 50), w=6)
    rrect(d, x0 + 40, (y0 + y1) / 2 + 20, x1 - 40, y1 - 60, r=6, fill=None, outline=(110, 74, 50), w=6)
    circ(d, x1 - 50, (y0 + y1) / 2 + 10, 16, fill=YEL, w=5)
    cx = (x0 + x1) / 2
    rrect(d, cx - 150, y0 + 70, cx + 150, y0 + 150, r=6, fill=(230, 230, 236), w=5)
    ctext(d, cx, y0 + 110, 'SUPPLY CLOSET', 36, INK)
    if light > 0.05: rrect(d, x0 + 8, y1 - 14, x1 - 8, y1 + 4, r=3, fill=(255, 230, 150), w=0, outline=None)

def closet(d):
    """Inside the closet: warm back wall, shelves of boxes on both sides."""
    rrect(d, 200, 60, 880, 1500, r=0, fill=(150, 110, 84), w=0, outline=None)
    c.poly(d, [(26, 1860), (200, 1500), (880, 1500), (1054, 1860)], (90, 74, 70), 0, None)
    for side in (-1, 1):
        x_in, x_out = (200, 26) if side < 0 else (880, 1054)
        c.poly(d, [(x_in, 60), (x_out, 60), (x_out, 1860), (x_in, 1500)], (70, 52, 50), 0, None)
        for j, yy in enumerate((380, 720, 1060, 1380)):
            y_out = yy + (yy - 60) * 0.16
            c.poly(d, [(x_in, yy), (x_out, y_out), (x_out, y_out + 26), (x_in, yy + 18)], SHELF, 5)
            for k in range(3):  # boxes and binders
                u0, u1 = 0.12 + k * 0.28, 0.32 + k * 0.28
                bx0, bx1 = x_in + (x_out - x_in) * u0, x_in + (x_out - x_in) * u1
                h = 110 + 30 * ((j + k) % 3)
                col = [(230, 220, 196), (60, 120, 170), (200, 140, 70)][(j + k) % 3]
                c.poly(d, [(bx0, yy - h + (bx0 - x_in) * 0.05 * side), (bx1, yy - h + (bx1 - x_in) * 0.05 * side), (bx1, yy + (bx1 - x_in) * 0.16 * side * side * 0 + (y_out - yy) * u1), (bx0, yy + (y_out - yy) * u0)], col, 5)

def lamp(d, x, y, k, on):
    if k <= 0.05: return
    if on:
        for j in range(3): circ(d, x + 45 * k, y - 110 * k, (70 - 20 * j) * k, fill=WARM + (70,), outline=None, w=0)
    line(d, [(x, y), (x, y - 120 * k)], 12 * k, INK); line(d, [(x, y - 120 * k), (x + 40 * k, y - 150 * k)], 12 * k, INK)
    c.poly(d, [(x + 10 * k, y - 190 * k), (x + 80 * k, y - 190 * k), (x + 100 * k, y - 120 * k), (x - 10 * k, y - 120 * k)], (240, 140, 60), 6)
    rrect(d, x - 40 * k, y - 10 * k, x + 40 * k, y + 8 * k, r=6, fill=INK, w=0, outline=None)

def kettle(d, x, y, k, t):
    if k <= 0.05: return
    for j in range(3):  # steam
        yy = y - 170 * k - ((t * 70 + j * 40) % 120)
        line(d, [(x - 10 + 14 * math.sin(yy / 18), yy), (x - 10 + 14 * math.sin((yy - 30) / 18), yy - 30)], 8, (240, 240, 245))
    d.ellipse([P(x - 70 * k), P(y - 120 * k), P(x + 70 * k), P(y)], fill=(210, 70, 60), outline=INK, width=P(7))
    line(d, [(x + 60 * k, y - 70 * k), (x + 110 * k, y - 120 * k)], 16 * k, INK)
    d.arc([P(x - 50 * k), P(y - 170 * k), P(x + 50 * k), P(y - 70 * k)], 180, 360, fill=INK, width=P(10 * k))

def walt_laptop(d, x, y, k, t):
    """His laptop: a remote-control window showing her screen."""
    if k <= 0.05: return
    w, h = 150 * k, 190 * k
    rrect(d, x - w, y - h, x + w, y, r=10, fill=(50, 54, 66), w=7)
    rrect(d, x - w + 12, y - h + 12, x + w - 12, y - 12, r=4, fill=(30, 150, 140), w=0, outline=None)
    ctext(d, x, y - h + 40 * k, 'REMOTE', 30 * k, WHITE)
    ctext(d, x, y - h + 80 * k, "PRIYA'S PC", 30 * k, YEL)
    rrect(d, x - w + 30, y - h + 104 * k, x + w - 30, y - 24, r=3, fill=(248, 250, 252), w=0, outline=None)
    for r in range(3): line(d, [(x - w + 44, y - h + (122 + r * 18) * k), (x - w + 44 + (60 + 70 * ((r + int(t * 3)) % 3)) * k, y - h + (122 + r * 18) * k)], 6 * k, (70, 80, 96))
    c.poly(d, [(x - w - 30, y), (x + w + 30, y), (x + w + 50, y + 26), (x - w - 50, y + 26)], (170, 174, 186), 6)
    line(d, [(x + w + 20, y + 20), (x + w + 34, y + 140), (x + w + 30, y + 320)], 8, (40, 40, 48))  # cable off to her desk

def tiny_desk(d, x0, x1, y):
    for lx in (x0 + 20, x1 - 46): rrect(d, lx, y + 20, lx + 26, y + 240, r=4, fill=(150, 98, 60), w=6)
    rrect(d, x0, y, x1, y + 34, r=6, fill=(214, 150, 92), w=7)

def soup(d, x, y):
    d.chord([P(x - 46), P(y - 40), P(x + 46), P(y + 40)], 0, 180, fill=WHITE, outline=INK, width=P(6))
    line(d, [(x - 46, y), (x + 46, y)], 6)

def closet_props(d, t, pp, show_chair=True, walt=None, swivel=1.0):
    """The closet set: desk, lamp, kettle, laptop and the chair (back to us, or turned with Walt in it)."""
    k_desk, k_kettle, k_lamp, k_lap = (min(1, pop(t, x)) if x is not None else 1 for x in pp)
    if walt is not None:
        chair(d, 560, 1500, s=1.25, turn=1, tall=True)
        walt()
    elif show_chair:
        chair(d, 560, 1500, s=1.25, turn=swivel, tall=True)
    if k_desk > 0.05: tiny_desk(d, 560 - 420 * k_desk, 560 + 420 * k_desk, 1330)
    lamp(d, 170, 1328, k_lamp, True)
    kettle(d, 350, 1328, k_kettle, t)
    walt_laptop(d, 830, 1328, k_lap, t)

def walt_sitting(d, t, s=1.3, x=560, y=1560, face_='flat', la=-30, ra=30):
    """Walt behind the tiny desk (legs hidden by it)."""
    return c.cast(d, 'walt', x, y, s=s, la=la, ra=ra, look=-1, face=face_, t=t)

def scene(d, i, t, T):
    g, pp, f, M = T['segs'], pops(i, T), face(T, t), c.MAP
    if i == 0:
        # she springs up off the bed, keys already in hand
        up = min(1, t / 0.6)
        laptop(d, 430, 1180, 970, 1470, True, t)
        p = c.cast(d, 'priya', 250 + 60 * up, 1700 - 40 * (1 - up) * math.sin(up * 3.14), s=1.15, la=-115 + 15 * math.sin(t * 6), ra=20,
                   lean=10 * up, look=1, face=f, t=t, pj=True)
        keys(d, p['lh'][0], p['lh'][1] - 10, t)  # left hand up, away from her face
        sign(d, 770, 1000, '11:52 PM', min(1, pop(t, pp[1])), 74, INK, (255, 80, 80))
    elif i == 1:
        x = -300 + (t / max(0.5, T['dur'])) * 1500
        car(d, x, 1640, t, f)
        starburst(d, 780, 1020, min(1, pop(t, pp[0] + 0.2)) * 0.8, 'VROOM!')
    elif i == 2:
        # the dark floor; only her monitor glows
        k_glow = min(1, pop(t, pp[0], 0.5))
        if k_glow > 0.05:
            for j in range(4): circ(d, 780, 1150, (420 - 80 * j) * k_glow, fill=(170, 220, 255, 26), outline=None, w=0)
        desk(d)
        monitor(d, 560, 1010, 1000, 1290, filled=1, green=1, t=t)
        p = c.cast(d, 'priya', 180 + min(1, t / 1.5) * 60, 1700, s=1.1, la=-20, ra=-60, ll=-6 + math.sin(t * 12) * 8 * (t < 1.5),
                   rl=6 - math.sin(t * 12) * 8 * (t < 1.5), look=1, face=f, t=t)
        if t > pp[1]:  # a red arrow: MINE
            k = min(1, pop(t, pp[1]))
            sign(d, 780, 860, 'MINE.', k, 70)
            c.poly(d, [(760, 920 + 10 * k), (800, 920 + 10 * k), (780, 990 * k + 0 * (1 - k))], RED, 5)
    elif i == 3:
        # close-up: the cursor moves and types on her screen, her chair empty and still
        prog = min(1, max(0, (t - g[1]['t0']) / max(0.3, g[3]['t1'] - g[1]['t0'])))
        typed = ('Q4 REPORT - DRAFT 3', min(1, max(0, (t - pp[1]) / 2.5))) if t >= pp[1] - 0.05 else ('', 0)
        monitor(d, 60, 360, 1020, 1100, stand=False, filled=1, green=1, typed=typed, t=t)
        cx = 300 + 420 * prog + 40 * math.sin(t * 5) * (t > g[1]['t0'])
        cy = 560 + 200 * prog + 30 * math.cos(t * 7) * (t > g[1]['t0'])
        if t >= g[0]['t0'] - 0.1: cursor(d, cx, cy, 1.2)
        chair(d, 560, 1640, s=1.15, turn=0.95 + 0.05 * math.sin(t * 2))
        c.cast(d, 'priya', 150, 1700, s=0.9, la=-150, ra=-140, look=1, face=f, t=t)  # hands up by her face
        if t > pp[1]: starburst(d, 860, 1250, min(1, pop(t, pp[1])) * 0.75, 'TAP TAP')
    elif i == 4:
        # the closet door on the dark office's far wall; CLACK, CLACK, CLACK
        x0, y0 = M[0](992, 330); x1, y1 = M[0](1072, 845)
        rrect(d, x0 + 4, y0 + 70, x1 - 4, y0 + 120, r=4, fill=(230, 230, 236), w=4)
        ctext(d, (x0 + x1) / 2, y0 + 95, 'SUPPLY', 24, INK)
        for j, (bx, by) in enumerate(((700, 560), (640, 820), (720, 1080))):
            starburst(d, bx, by, min(1, pop(t, pp[j])) * 0.7, 'CLACK')
        p = c.cast(d, 'priya', 240, 1700, s=1.15, la=-150, ra=20, look=1, face=f, t=t, lean=-14)  # hand to mouth, leaning back
    elif i == 5:
        door(d, 300, 300, 880, 1580, light=min(1, pop(t, pp[0], 0.5)))
        if t > pp[1]:  # the soup smell curling out under the door
            rise = min(1, (t - pp[1]) / 0.8)
            for j, sx in enumerate((470, 590, 710)):  # three wavy smell lines rising from the gap
                pts = [(sx + 22 * math.sin(t * 4 + j + u * 7), 1570 - 240 * u * rise) for u in [v / 10 for v in range(11)]]
                line(d, pts, 10, (245, 225, 160))
            starburst(d, 760, 1100, min(1, pop(t, pp[1])) * 0.7, 'SOUP?')
        c.cast(d, 'priya', 190, 1700, s=1.1, la=-130, ra=20, look=1, face=f, t=t)  # hand up, sniffing
    elif i == 6:
        k_open = min(1, max(0, (t - pp[0]) / 0.45))
        if k_open < 1:  # the door swings open first
            closet(d); closet_props(d, t, [None] * 4, show_chair=False)
            d.rectangle([P(26), P(60), P(1054), P(1860)], fill=(30, 26, 40))
            door(d, 300, 300, 880, 1580, light=1, open_=k_open)
        else:
            closet(d)
            closet_props(d, t, [pp[1], pp[2], pp[3], pp[4]])
            starburst(d, 830, 760, min(1, pop(t, pp[4])) * 0.65, 'REMOTE!')
        c.cast(d, 'priya', 150, 1720, s=1.1, la=-150, ra=-150, look=1, face=f, t=t)  # hands up: gasp
    else:
        close = t >= g[3]['t0'] - 0.15
        if not close:
            closet(d)
            sw = min(1, max(0, (t - pp[0]) / 0.6))
            if sw < 0.5:
                closet_props(d, t, [None] * 4, swivel=1 - 2 * sw)
            else:
                closet_props(d, t, [None] * 4, walt=lambda: walt_sitting(d, t, face_='flat' if t > pp[1] else 'smile'))
            starburst(d, 860, 640, min(1, pop(t, pp[0])) * 0.7, 'CREAK')
            c.cast(d, 'priya', 150, 1720, s=1.1, la=-20, ra=-150, look=1, face=f, t=t)
        else:
            # close-up: Walt, over his glasses, holding up the deadline
            friday = t > pp[3]
            p = c.cast(d, 'walt', 470, 1820, s=1.75, la=-20, ra=130 if friday else 10, look=1, face='flat', t=t)
            rrect(d, 26, 1640, 1054, 1860, r=0, fill=(214, 150, 92), w=8)  # his desk edge
            line(d, [(26, 1700), (1054, 1700)], 5, (170, 112, 66))
            soup(d, 220, 1600)
            if friday:
                k = min(1, pop(t, pp[3]))
                hx, hy = 830, 1120  # pinned beside his head, never over it
                rrect(d, hx - 110 * k, hy - 200 * k, hx + 110 * k, hy + 10 * k, r=10, fill=WHITE, w=7)
                rrect(d, hx - 110 * k, hy - 200 * k, hx + 110 * k, hy - 140 * k, r=10, fill=RED, w=7)
                ctext(d, hx, hy - 170 * k, 'DUE', 38 * k, WHITE)
                ctext(d, hx, hy - 70 * k, 'FRI', 64 * k, INK)

if __name__ == '__main__':
    c.main(sys.modules[__name__], [(0, .05), (0, .9), (1, .6), (2, .9), (3, .7), (4, .8), (5, .8), (6, .1), (6, .95), (7, .25), (7, .45), (7, .97)])
